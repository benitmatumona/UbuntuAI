"""
Research Agent (Phase 1, extended Phase 5) — orchestrates the data-ingestion
scripts (Eskom, NERSA, Open-Meteo, OpenAQ), logs a run history so failures
are visible in the DB (not just server logs), then hands each row to the
Knowledge Agent to be embedded and stored for retrieval.

Live-data status per source (see each loader's docstring for details):
  - openmeteo: real live API call, no key needed.
  - eskom: real live API call if ESKOM_API_KEY is set (EskomSePush), else
    deterministic sample data.
  - openaq: real live API call if OPENAQ_API_KEY is set, else sample data.
  - nersa: still sample data — tariffs are published as PDFs/tables with no
    stable public API; treat as a manual quarterly update for now (see the
    roadmap doc's Research Agent section for what a real integration needs).

This is intentionally a thin orchestrator, not a rewrite: it reuses
backend/data/ingestion/*.py as-is. The Browser Agent (live-website
verification via browser-use + Playwright) is the natural next addition —
see the note at the bottom of this file.
"""
import csv
import os
from sqlalchemy.orm import Session
from data.ingestion import eskom_loader, nersa_loader, openmeteo_loader, openaq_loader
from app.agents import knowledge_agent
from app.models.ingestion_run import IngestionRun

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "data")

SOURCES = [
    ("eskom", eskom_loader.create_csv),
    ("nersa", nersa_loader.create_csv),
    ("openmeteo", openmeteo_loader.fetch_weather),
    ("openaq", openaq_loader.fetch_air_quality),
]

FILES = {
    "eskom": "eskom_loadshedding_sample.csv",
    "nersa": "nersa_tariffs_sample.csv",
    "openmeteo": "openmeteo_sample.csv",
    "openaq": "openaq_sample.csv",
}


def refresh_all_sources(db: Session | None = None) -> dict:
    """Runs every ingestion source independently so one failing doesn't
    block the others. If a db session is passed, logs each attempt to
    ingestion_runs (source, status, error) so failures are visible without
    digging through server logs. Returns a per-source status report."""
    results = {}

    for name, fn in SOURCES:
        row_count = None
        try:
            fn()
            # count rows written, if the file exists, for the run log
            path = os.path.join(DATA_DIR, FILES[name])
            if os.path.exists(path):
                with open(path, newline="") as f:
                    row_count = sum(1 for _ in csv.DictReader(f))
            results[name] = "ok"
            status, error = "ok", None
        except Exception as e:
            results[name] = f"failed: {e}"
            status, error = "failed", str(e)

        if db is not None:
            db.add(IngestionRun(source=name, status=status, row_count=row_count, error_message=error))

    if db is not None:
        db.commit()

    return results


def _row_to_sentence(source: str, row: dict) -> str:
    if source == "eskom":
        return (
            f"On {row['date']}, {row['municipality']} is on load-shedding stage "
            f"{row['stage']} (block {row['block']}), scheduled {row['start_time']}"
            f"-{row['end_time']}."
        )
    if source == "nersa":
        upper = row["kwh_to"] or "unlimited"
        return (
            f"In {row['municipality']}, tariff block {row['tariff_block']} covers "
            f"{row['kwh_from']}-{upper} kWh at R{row['price_per_kwh_zar']}/kWh."
        )
    if source == "openmeteo":
        return (
            f"In {row['municipality']} at {row['timestamp']}, temperature was "
            f"{row['temperature_c']}°C, humidity {row['humidity_pct']}%, "
            f"precipitation {row['precipitation_mm']}mm."
        )
    if source == "openaq":
        return (
            f"In {row['municipality']} at {row['timestamp']}, {row['parameter']} "
            f"air quality reading was {row['value']} {row['unit']}."
        )
    return str(row)


def embed_ingested_sources(db: Session) -> dict:
    """Reads the freshly-refreshed CSVs and embeds each row into the
    Knowledge Agent's store, so the Recommendation Agent can retrieve real
    evidence instead of only citing a household's own usage history.
    Call this right after refresh_all_sources()."""
    counts = {}

    for source, filename in FILES.items():
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            counts[source] = "skipped (file not found — run refresh_all_sources first)"
            continue

        n = 0
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                sentence = _row_to_sentence(source, row)
                knowledge_agent.add_chunk(
                    db, source=source, content=sentence, metadata=row
                )
                n += 1
        counts[source] = f"{n} chunks embedded"

    return counts


if __name__ == "__main__":
    print(refresh_all_sources())

# NOTE for the team's next step (not yet built):
# Browser Agent: use browser-use + Playwright to verify tariff/load-shedding
# pages are still current before trusting the CSVs above. See the full
# roadmap doc for what a live NERSA integration actually needs — there's no
# stable public API, so this is genuinely more work than the other sources.

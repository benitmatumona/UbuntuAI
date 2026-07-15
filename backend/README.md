# UbuntuAI Backend

Stack: FastAPI + PostgreSQL (pgvector + PostGIS) + SQLAlchemy + Alembic.

## Setup
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d          # starts Postgres with PostGIS + pgvector
uvicorn app.main:app --reload --port 8000
```

Visit http://localhost:8000/docs for auto-generated API docs (Swagger).

## Who owns what (Day 1–2)

**Member C — API + DB architecture**
- `app/db/session.py`, `app/db/base.py` — confirm DB connection
- `app/models/*.py` — SQLAlchemy models (users, households, municipalities, usage_readings, recommendations)
- `app/schemas/*.py` — Pydantic request/response schemas
- `app/routers/*.py` — endpoints: `GET /households/{id}/usage`, `GET /municipalities/{id}/kpis`, `POST /recommendations`
- `alembic.ini` + `app/migrations/` — run `alembic revision --autogenerate` once models exist

**Member D — Data ingestion + core logic stubs**
- `data/ingestion/*.py` — small scripts pulling sample data (Eskom, NERSA, Open-Meteo)
- `data/seed/seed_data.sql` — seed rows for local dev
- `data/seed/data_dictionary.md` — document every field as you go
- `app/services/prediction_stub.py` — rule-based demand forecast (stands in for the future Prediction Agent)
- `app/services/waste_classifier_stub.py` — rule-based waste lookup (stands in for the future CV Agent)
- `app/services/recommendation_service.py` — combines the two stubs into the `POST /recommendations` response

See `/docs/UbuntuAI_5Day_Sprint_Plan.md` at the project root for the full hour-by-hour task list.

## Populating the Knowledge Agent (Phase 1)
After your DB is up and migrated, run this once (and periodically after) to
give the Recommendation Agent real evidence to retrieve from:
```bash
python -m scripts.seed_knowledge
```
This refreshes the Eskom/NERSA/Open-Meteo sample data and embeds every row
into `knowledge_chunks`. Without an `OPENAI_API_KEY` set, embeddings use a
deterministic fallback (still functional for demoing the retrieval pipeline,
but not semantically meaningful) — set the key in `.env` for real semantic
retrieval.

## Research Agent scheduling (Phase 5)
By default, the app starts an in-process scheduler on boot that refreshes
all data sources and re-embeds them into the Knowledge Agent every 6 hours
(configurable via `RESEARCH_REFRESH_INTERVAL_HOURS`). Disable it with
`RESEARCH_AUTO_REFRESH=false` (e.g. useful for tests, or if you'd rather run
`scripts/seed_knowledge.py` manually or via an external scheduled job).

Every run — scheduled or manual — is logged to `ingestion_runs` (source,
status, row count, error message), so you can check what actually happened:
```sql
SELECT source, status, row_count, error_message, ran_at
FROM ingestion_runs ORDER BY ran_at DESC LIMIT 10;
```

For a real production deployment, prefer an external scheduled job (Azure
Function on a timer trigger, cron) over the in-process scheduler — it dies
whenever the web process restarts and doesn't coordinate across multiple
instances.

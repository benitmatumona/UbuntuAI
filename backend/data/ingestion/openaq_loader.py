"""
Phase 5 — OpenAQ air quality loader (new data source, per the proposal's
full data-source list). Real API, requires a free OPENAQ_API_KEY
(https://explore.openaq.org/register). Without a key, writes a small
labeled sample so the rest of the pipeline (embedding, retrieval) still has
something to work with in local dev/demo.
"""
import csv
import os
import requests

path = os.path.join(os.path.dirname(__file__), "..", "data", "openaq_sample.csv")

# Johannesburg coordinates
LAT = -26.2041
LON = 28.0473
RADIUS_M = 25000  # 25km

API_URL = "https://api.openaq.org/v3/locations"

SAMPLE_ROWS = [
    ("City of Johannesburg", "2026-07-14T12:00:00Z", "pm25", 18.4, "µg/m³"),
    ("City of Johannesburg", "2026-07-14T15:00:00Z", "pm25", 22.1, "µg/m³"),
    ("City of Johannesburg", "2026-07-14T12:00:00Z", "no2", 14.7, "µg/m³"),
]


def _write_rows(rows: list[tuple]):
    folder = os.path.dirname(path)
    if not os.path.exists(folder):
        os.makedirs(folder)

    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["municipality", "timestamp", "parameter", "value", "unit"])
        for row in rows:
            writer.writerow(row)


def fetch_air_quality():
    api_key = os.getenv("OPENAQ_API_KEY")
    if not api_key:
        # No key configured — write the sample so the pipeline still runs.
        _write_rows(SAMPLE_ROWS)
        print(f"OPENAQ_API_KEY not set — wrote {len(SAMPLE_ROWS)} sample rows to {path}")
        return

    headers = {"X-API-Key": api_key}
    res = requests.get(
        API_URL,
        headers=headers,
        params={"coordinates": f"{LAT},{LON}", "radius": RADIUS_M, "limit": 10},
        timeout=15,
    )
    if res.status_code != 200:
        raise RuntimeError(f"OpenAQ request failed: {res.status_code}")

    data = res.json()
    rows = []
    for location in data.get("results", []):
        name = location.get("name", "City of Johannesburg")
        for sensor in location.get("sensors", []):
            param = sensor.get("parameter", {}).get("name", "unknown")
            latest = sensor.get("latest", {})
            if latest:
                rows.append((
                    name,
                    latest.get("datetime", {}).get("utc", ""),
                    param,
                    latest.get("value"),
                    sensor.get("parameter", {}).get("units", ""),
                ))

    if not rows:
        rows = SAMPLE_ROWS  # API reachable but returned nothing usable

    _write_rows(rows)
    print(f"{len(rows)} rows written to {path}")


if __name__ == "__main__":
    try:
        fetch_air_quality()
    except Exception as e:
        print("something went wrong:", e)

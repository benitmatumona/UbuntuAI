import csv
import os
import requests


OUTPUT_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "eskom_loadshedding_sample.csv"
)
rows = [
    ("2026-07-08", "City of Johannesburg", 2, 4, "06:00", "08:30"),
    ("2026-07-08", "City of Johannesburg", 2, 4, "18:00", "20:30"),
    ("2026-07-08", "City of Tshwane", 2, 7, "08:00", "10:30"),
    ("2026-07-09", "City of Johannesburg", 3, 4, "02:00", "04:30"),
    ("2026-07-09", "City of Johannesburg", 3, 4, "10:00", "12:30"),
    ("2026-07-09", "Ekurhuleni", 3, 12, "14:00", "16:30"),
    ("2026-07-10", "City of Johannesburg", 1, 4, "22:00", "23:59"),
    ("2026-07-11", "City of Johannesburg", 1, 4, "00:00", "00:30"),
    ("2026-07-10", "City of Tshwane", 1, 7, "16:00", "18:30"),
    ("2026-07-10", "Ekurhuleni", 1, 12, "06:00", "08:30"),
]

# Phase 5: EskomSePush (https://sepush.co.za) offers a real load-shedding API
# with a free tier. Set ESKOM_API_KEY to use it instead of the sample rows
# below. Without a key, this still writes the deterministic sample data —
# same as it always has — so the pipeline keeps working either way.
ESKOM_API_URL = "https://developer.sepush.co.za/business/2.0/status"


def _fetch_live_rows() -> list[tuple]:
    api_key = os.getenv("ESKOM_API_KEY")
    if not api_key:
        return None

    res = requests.get(ESKOM_API_URL, headers={"Token": api_key}, timeout=15)
    if res.status_code != 200:
        raise RuntimeError(f"EskomSePush request failed: {res.status_code}")

    data = res.json()
    live_rows = []
    for area in data.get("status", {}).values():
        if not isinstance(area, dict):
            continue
        name = area.get("name", "Unknown")
        stage = area.get("stage", 0)
        for event in area.get("next_stages", []):
            live_rows.append((
                event.get("stage_start_timestamp", "")[:10],
                name,
                stage,
                None,
                event.get("stage_start_timestamp", ""),
                event.get("stage_end_timestamp", ""),
            ))
    return live_rows or None


def create_csv():
    folder = os.path.dirname(OUTPUT_PATH)

    if not os.path.exists(folder):
        os.makedirs(folder)

    output_rows = None
    try:
        output_rows = _fetch_live_rows()
    except Exception as e:
        print(f"EskomSePush live fetch failed, using sample data instead: {e}")

    if output_rows is None:
        output_rows = rows

    with open(OUTPUT_PATH, "w", newline="") as file:
        writer = csv.writer(file)

        # header
        writer.writerow([
            "date",
            "municipality",
            "stage",
            "block",
            "start_time",
            "end_time"
        ])

        for row in output_rows:
            writer.writerow(row)

    print(f"{len(output_rows)} rows written to {OUTPUT_PATH}")
if __name__ == "__main__":
    create_csv()
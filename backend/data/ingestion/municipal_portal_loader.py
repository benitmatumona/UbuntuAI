"""
Phase 7 — generic connector for municipal open-data portals.

Unlike Eskom/NERSA/Open-Meteo/OpenAQ (each a single national API), municipal
open-data portals vary per municipality: some run CKAN (a common open-data
platform used by several South African government bodies), others publish
raw CSV/Excel dumps, others have no API at all. There is no single
integration that covers all of them — this is a template + one working CKAN
client, not a finished multi-municipality pipeline.

Onboarding a new municipality means:
  1. Check if it runs CKAN (look for /api/3/action/... on their portal URL).
  2. If yes: register it in MUNICIPAL_PORTALS below and pick the dataset ID
     you want (browse the portal's UI to find it).
  3. If no: it needs a bespoke loader (like eskom_loader.py) instead of this
     generic one — CSV/Excel dumps need a human to check the schema first.

This is genuinely more manual, ongoing work per the roadmap doc — this file
gives the team a starting point, not a "done" integration.
"""
import csv
import os
import requests

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

# Register CKAN-based portals here as your team onboards them. `dataset_id`
# is the CKAN resource ID you want to pull — find it via the portal's UI.
# Example (illustrative — verify the actual portal URL and dataset ID
# before using in production; not verified against a live portal here):
MUNICIPAL_PORTALS = {
    # "city_of_joburg": {
    #     "base_url": "https://opendata.joburg.org.za",
    #     "dataset_id": "REPLACE_WITH_REAL_RESOURCE_ID",
    # },
}


def fetch_ckan_dataset(base_url: str, dataset_id: str) -> list[dict]:
    """Generic CKAN datastore_search client — works for any CKAN portal,
    not just a specific municipality's."""
    url = f"{base_url.rstrip('/')}/api/3/action/datastore_search"
    res = requests.get(url, params={"resource_id": dataset_id, "limit": 1000}, timeout=15)
    if res.status_code != 200:
        raise RuntimeError(f"CKAN request failed: {res.status_code}")

    data = res.json()
    if not data.get("success"):
        raise RuntimeError(f"CKAN API returned an error: {data.get('error')}")

    return data["result"]["records"]


def refresh_registered_portals() -> dict:
    """Pulls every portal registered in MUNICIPAL_PORTALS above. Returns an
    empty dict (not a failure) if none are registered yet — that's the
    honest default state until the team onboards at least one."""
    results = {}

    for name, config in MUNICIPAL_PORTALS.items():
        try:
            records = fetch_ckan_dataset(config["base_url"], config["dataset_id"])
            out_path = os.path.join(DATA_DIR, f"municipal_{name}.csv")
            if records:
                with open(out_path, "w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=records[0].keys())
                    writer.writeheader()
                    writer.writerows(records)
            results[name] = f"{len(records)} rows written"
        except Exception as e:
            results[name] = f"failed: {e}"

    return results


if __name__ == "__main__":
    result = refresh_registered_portals()
    if not result:
        print("No municipal portals registered yet — see MUNICIPAL_PORTALS in this file.")
    else:
        print(result)

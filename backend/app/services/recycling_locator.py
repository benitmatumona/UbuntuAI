"""
Phase 7 — nearest recycling drop-off point, using OpenRouteService for real
driving distance when ORS_API_KEY is set, falling back to straight-line
(haversine) distance otherwise — same graceful-fallback pattern as every
other agent in this codebase.

Drop-off points below are a small hand-curated sample (PETCO-style
collection points for Johannesburg). A real deployment would source these
from PETCO's own locator or a municipal open-data portal — see the note at
the bottom of this file.
"""
import os
import math
import requests

DROP_OFF_POINTS = [
    {"name": "Pikitup Recycling Centre — Marlboro", "latitude": -26.0764, "longitude": 28.1194},
    {"name": "PETCO Collection Point — Sandton City", "latitude": -26.1076, "longitude": 28.0567},
    {"name": "Soweto Recycling Depot — Jabulani", "latitude": -26.2678, "longitude": 27.9128},
    {"name": "Pikitup Recycling Centre — Roodepoort", "latitude": -26.1625, "longitude": 27.8727},
    {"name": "PETCO Collection Point — Randburg", "latitude": -26.0940, "longitude": 27.9990},
]

ORS_URL = "https://api.openrouteservice.org/v2/directions/driving-car"


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _driving_distance_km(lat1, lon1, lat2, lon2) -> float | None:
    api_key = os.getenv("ORS_API_KEY")
    if not api_key:
        return None
    try:
        res = requests.get(
            ORS_URL,
            params={
                "api_key": api_key,
                "start": f"{lon1},{lat1}",
                "end": f"{lon2},{lat2}",
            },
            timeout=10,
        )
        if res.status_code != 200:
            return None
        data = res.json()
        meters = data["features"][0]["properties"]["segments"][0]["distance"]
        return meters / 1000
    except Exception:
        return None


def find_nearest_drop_off(household_lat: float, household_lon: float) -> dict | None:
    if household_lat is None or household_lon is None:
        return None

    best = None
    for point in DROP_OFF_POINTS:
        driving_km = _driving_distance_km(household_lat, household_lon, point["latitude"], point["longitude"])
        distance_km = driving_km if driving_km is not None else _haversine_km(
            household_lat, household_lon, point["latitude"], point["longitude"]
        )
        candidate = {
            **point,
            "distance_km": round(distance_km, 2),
            "distance_type": "driving" if driving_km is not None else "straight_line",
        }
        if best is None or candidate["distance_km"] < best["distance_km"]:
            best = candidate

    return best

# NOTE for the team's next step (not yet built):
# Replace DROP_OFF_POINTS with a real source — PETCO publishes a collection
# point locator, and some municipal open-data portals list recycling depots.
# Both need per-municipality onboarding (format varies), which is why this
# stayed a hand-curated sample rather than a live integration for now.

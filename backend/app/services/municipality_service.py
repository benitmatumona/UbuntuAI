from sqlalchemy.orm import Session
from sqlalchemy import func
import os
from app.models.municipality import Municipality
from app.models.household import Household
from app.models.usage_reading import UsageReading

# POPIA-aware k-anonymity threshold: a "zone" average with too few households
# is effectively that household's exact reading, not an anonymised
# aggregate. Zones below this size are suppressed from municipality-facing
# output rather than exposed. Tune via env; 5 is a reasonable starting
# point, not a legal threshold — get this reviewed before real deployment.
MIN_ZONE_HOUSEHOLDS = int(os.getenv("POPIA_MIN_ZONE_SIZE", "5"))


def get_municipality_kpis(db: Session, municipality_id: int):
    muni = db.query(Municipality).filter(Municipality.id == municipality_id).first()
    if not muni:
        return None

    household_count = (
        db.query(func.count(Household.id))
        .filter(Household.municipality_id == municipality_id)
        .scalar()
    )

    avg_electricity = (
        db.query(func.avg(UsageReading.value))
        .join(Household, Household.id == UsageReading.household_id)
        .filter(Household.municipality_id == municipality_id,
                UsageReading.reading_type == "electricity")
        .scalar() or 0
    )

    return {
        "municipality_id": muni.id,
        "name": muni.name,
        "peak_demand_kwh": round(float(avg_electricity) * 1.4, 2),
        "water_stress_index": 0.62,   # placeholder until real data source lands Day 3
        "recycling_rate_pct": 38.5,   # placeholder until real data source lands Day 3
        "household_count": household_count,
    }


def get_municipality_zones(db: Session, municipality_id: int):
    rows = (
        db.query(
            Household.zone_name,
            func.count(Household.id).label("household_count"),
            func.avg(Household.latitude).label("lat"),
            func.avg(Household.longitude).label("lng"),
        )
        .filter(Household.municipality_id == municipality_id)
        .group_by(Household.zone_name)
        .all()
    )

    zones = []
    suppressed_zone_count = 0
    suppressed_household_count = 0

    for zone_name, household_count, lat, lng in rows:
        if household_count < MIN_ZONE_HOUSEHOLDS:
            # POPIA-aware: don't expose an "average" that's really just one
            # or two households' actual readings.
            suppressed_zone_count += 1
            suppressed_household_count += household_count
            continue

        elec_avg = (
            db.query(func.avg(UsageReading.value))
            .join(Household, Household.id == UsageReading.household_id)
            .filter(Household.zone_name == zone_name,
                    UsageReading.reading_type == "electricity")
            .scalar() or 0
        )
        water_avg = (
            db.query(func.avg(UsageReading.value))
            .join(Household, Household.id == UsageReading.household_id)
            .filter(Household.zone_name == zone_name,
                    UsageReading.reading_type == "water")
            .scalar() or 0
        )
        zones.append({
            "zone_name": zone_name,
            "household_count": household_count,
            "avg_electricity_kwh": round(float(elec_avg), 2),
            "avg_water_kl": round(float(water_avg), 2),
            "latitude": lat,
            "longitude": lng,
        })

    return {
        "municipality_id": municipality_id,
        "zones": zones,
        "suppressed_zone_count": suppressed_zone_count,
        "suppressed_household_count": suppressed_household_count,
    }


def get_municipality_zones_geojson(db: Session, municipality_id: int):
    """Same underlying data as get_municipality_zones(), reshaped to the
    GeoJSON FeatureCollection that frontend/src/components/MapView.tsx renders.
    Emits one point feature per zone per category (electricity, water)."""
    raw = get_municipality_zones(db, municipality_id)
    if not raw:
        return None

    features = []
    for zone in raw["zones"]:
        if zone["latitude"] is None or zone["longitude"] is None:
            continue
        coords = [zone["longitude"], zone["latitude"]]

        # Electricity point — severity scaled against a rough 0-30 kWh/day band
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": coords},
            "properties": {
                "id": f"{zone['zone_name']}-electricity",
                "name": zone["zone_name"],
                "category": "electricity",
                "severity": min(1.0, zone["avg_electricity_kwh"] / 30),
                "value": zone["avg_electricity_kwh"],
                "unit": "kWh",
            },
        })

        # Water point — severity scaled against a rough 0-1 kL/day band
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": coords},
            "properties": {
                "id": f"{zone['zone_name']}-water",
                "name": zone["zone_name"],
                "category": "water",
                "severity": min(1.0, zone["avg_water_kl"] / 1.0),
                "value": zone["avg_water_kl"],
                "unit": "kL",
            },
        })

    return {
        "type": "FeatureCollection",
        "features": features,
        "suppressed_zone_count": raw["suppressed_zone_count"],
        "suppressed_household_count": raw["suppressed_household_count"],
    }
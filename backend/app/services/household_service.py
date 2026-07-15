from sqlalchemy.orm import Session
from app.models.household import Household
from app.models.usage_reading import UsageReading


def get_household_usage(db: Session, household_id: int):
    household = db.query(Household).filter(Household.id == household_id).first()
    if not household:
        return None
    readings = (
        db.query(UsageReading)
        .filter(UsageReading.household_id == household_id)
        .order_by(UsageReading.recorded_at.desc())
        .all()
    )
    return {
        "household_id": household.id,
        "zone_name": household.zone_name,
        "readings": readings,
    }
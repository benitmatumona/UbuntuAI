"""
Phase 2 — household ownership enforcement.

A household-role user may only access their own household's data. To avoid
needing a separate "claim your household" flow for the seeded demo data
(where households.user_id starts NULL), the first authenticated household
user to touch an unclaimed household automatically becomes its owner. After
that, any other user gets a 403.

Municipality-role users never pass through here — they only ever see
aggregated, anonymised data via the municipality endpoints (which use
require_role("municipality") instead).
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.household import Household
from app.models.user import User


def authorize_household_access(db: Session, household: Household, current_user: dict) -> None:
    if current_user.get("role") != "household":
        raise HTTPException(status_code=403, detail="Municipality accounts cannot access individual household data")

    user = db.query(User).filter(User.email == current_user["sub"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    if household.user_id is None:
        household.user_id = user.id
        db.commit()
        return

    if household.user_id != user.id:
        raise HTTPException(status_code=403, detail="You don't have access to this household")

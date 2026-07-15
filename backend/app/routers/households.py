from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.household import Household
from app.services import household_service
from app.schemas.household import HouseholdUsageOut, NearestRecyclingPointOut
from app.services import recycling_locator
from app.auth.dependencies import get_current_user
from app.auth.ownership import authorize_household_access

router = APIRouter(prefix="/households", tags=["households"])


@router.get("/{household_id}/usage", response_model=HouseholdUsageOut)
def read_household_usage(
    household_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    household = db.query(Household).filter(Household.id == household_id).first()
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")

    authorize_household_access(db, household, current_user)

    result = household_service.get_household_usage(db, household_id)
    return result


@router.get("/{household_id}/nearest-recycling-point", response_model=NearestRecyclingPointOut)
def read_nearest_recycling_point(
    household_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    household = db.query(Household).filter(Household.id == household_id).first()
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")

    authorize_household_access(db, household, current_user)

    result = recycling_locator.find_nearest_drop_off(household.latitude, household.longitude)
    if result is None:
        raise HTTPException(status_code=404, detail="Household has no location on file")
    return result

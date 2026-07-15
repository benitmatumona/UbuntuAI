from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.household import Household
from app.models.recommendation import Recommendation
from app.services import recommendation_service
from app.schemas.recommendation import RecommendationFeedback, RecommendationCreate, RecommendationOut
from app.auth.dependencies import get_current_user
from app.auth.ownership import authorize_household_access

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("", response_model=List[RecommendationOut])
def create_recommendations(
    payload: RecommendationCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    household = db.query(Household).filter(Household.id == payload.household_id).first()
    if not household:
        raise HTTPException(status_code=404, detail="Household not found")

    authorize_household_access(db, household, current_user)

    recs = recommendation_service.generate_recommendations(db, payload.household_id)
    return recs


@router.post("/feedback")
def post_feedback(
    payload: RecommendationFeedback,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    rec = db.query(Recommendation).filter(Recommendation.id == payload.recommendation_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")

    household = db.query(Household).filter(Household.id == rec.household_id).first()
    authorize_household_access(db, household, current_user)

    updated = recommendation_service.submit_feedback(db, payload.recommendation_id, payload.feedback)
    return {"status": "updated", "recommendation_id": updated.id, "feedback": updated.user_feedback}

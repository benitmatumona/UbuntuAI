from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class RecommendationCreate(BaseModel):
    household_id: int


class RecommendationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    household_id: int
    category: str
    recommendation_text: str
    confidence_score: float
    evidence_source: Optional[str]
    created_at: datetime


class RecommendationFeedback(BaseModel):
    recommendation_id: int
    feedback: str   # "useful" | "not_useful"
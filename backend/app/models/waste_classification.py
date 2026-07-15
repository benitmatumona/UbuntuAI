"""
Phase 4 — stores each waste-photo classification result, so the most recent
one can feed the waste recommendation instead of the hardcoded demo item
used in Phase 1-3.
"""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float
from sqlalchemy.sql import func
from app.db.base import Base


class WasteClassification(Base):
    __tablename__ = "waste_classifications"

    id = Column(Integer, primary_key=True, index=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    category = Column(String, nullable=False)      # recyclable | organic | general | unknown
    source = Column(String, nullable=False)         # "cv_model" | "fallback_keyword"
    confidence = Column(Float, nullable=True)
    image_filename = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

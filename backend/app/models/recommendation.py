from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    category = Column(String, nullable=False)          # "electricity" | "water" | "waste"
    recommendation_text = Column(Text, nullable=False)
    confidence_score = Column(Float, nullable=False)
    evidence_source = Column(String, nullable=True)
    user_feedback = Column(String, nullable=True)      # "useful" | "not_useful" | null
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    household = relationship("Household", back_populates="recommendations")
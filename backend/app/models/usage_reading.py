from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class UsageReading(Base):
    __tablename__ = "usage_readings"

    id = Column(Integer, primary_key=True, index=True)
    household_id = Column(Integer, ForeignKey("households.id"), nullable=False)
    reading_type = Column(String, nullable=False)   # "electricity" | "water"
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)             # "kWh" | "kL"
    source = Column(String, nullable=True)             # "Eskom" | "seed" etc.
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())

    household = relationship("Household", back_populates="usage_readings")
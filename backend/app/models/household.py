from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class Household(Base):
    __tablename__ = "households"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    municipality_id = Column(Integer, ForeignKey("municipalities.id"), nullable=False)
    address = Column(String, nullable=True)
    zone_name = Column(String, index=True, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="households")
    
    municipality = relationship("Municipality", back_populates="households")
    usage_readings = relationship("UsageReading", back_populates="household")
    recommendations = relationship("Recommendation", back_populates="household")

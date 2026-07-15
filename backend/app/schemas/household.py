from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional


class UsageReadingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    reading_type: str
    value: float
    unit: str
    source: Optional[str] = None
    recorded_at: datetime


class HouseholdUsageOut(BaseModel):
    household_id: int
    zone_name: Optional[str]
    readings: List[UsageReadingOut]


class NearestRecyclingPointOut(BaseModel):
    name: str
    latitude: float
    longitude: float
    distance_km: float
    distance_type: str  # "driving" | "straight_line"
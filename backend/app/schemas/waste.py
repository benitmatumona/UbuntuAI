from pydantic import BaseModel
from datetime import datetime


class WasteClassificationOut(BaseModel):
    id: int
    household_id: int
    category: str
    source: str
    confidence: float | None
    created_at: datetime

    class Config:
        from_attributes = True

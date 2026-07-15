from pydantic import BaseModel
from typing import List, Optional


class MunicipalityKPIOut(BaseModel):
    municipality_id: int
    name: str
    peak_demand_kwh: float
    water_stress_index: float
    recycling_rate_pct: float
    household_count: int


class ZoneStatOut(BaseModel):
    zone_name: str
    household_count: int
    avg_electricity_kwh: float
    avg_water_kl: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class MunicipalityZonesOut(BaseModel):
    municipality_id: int
    zones: List[ZoneStatOut]
    suppressed_zone_count: int = 0
    suppressed_household_count: int = 0


# --- GeoJSON shapes consumed directly by frontend/src/components/MapView.tsx ---

class ZoneFeatureProperties(BaseModel):
    id: str
    name: str
    category: str  # "electricity" | "water" | "waste"
    severity: float  # 0-1, drives marker size in MapView
    value: float
    unit: str


class ZoneGeometry(BaseModel):
    type: str = "Point"
    coordinates: List[float]  # [lng, lat]


class ZoneFeature(BaseModel):
    type: str = "Feature"
    geometry: ZoneGeometry
    properties: ZoneFeatureProperties


class ZoneFeatureCollection(BaseModel):
    type: str = "FeatureCollection"
    features: List[ZoneFeature]
    # POPIA-aware: zones with too few households to anonymise are excluded
    # from `features` above rather than shown — these counts tell municipality
    # staff that suppression happened, without revealing which zone or whose data.
    suppressed_zone_count: int = 0
    suppressed_household_count: int = 0
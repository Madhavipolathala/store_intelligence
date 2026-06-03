# api/schemas/analytics.py
from pydantic import BaseModel
from typing import Optional

class HourlyZoneOut(BaseModel):
    zone: str
    hour: str
    count: int

class AnomalyOut(BaseModel):
    zone: str
    hour: str
    count: int
    type: str

class DwellOut(BaseModel):
    zone: str
    avg_dwell_seconds: float
    visits: int

class FootfallOut(BaseModel):
    hour: str
    entries: int
    exits: int

class SummaryOut(BaseModel):
    total_events: int
    zone_distribution: dict
    total_persons: int
    avg_dwell_seconds: Optional[float]

class POSCorrelationOut(BaseModel):
    hour: str
    footfall: int
    transactions: int
    revenue: float
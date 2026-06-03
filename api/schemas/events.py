# 📄 events.py  — Pydantic models
# api/schemas/events.py
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class EventIn(BaseModel):
    event_type: str
    track_id: Optional[int] = None
    camera_id: str
    zone_id: Optional[str] = None
    zone_name: Optional[str] = None
    timestamp: Optional[datetime] = None
    payload: Optional[dict] = {}

class EventOut(BaseModel):
    id: int
    event_type: str
    track_id: Optional[int]
    camera_id: str
    zone_id: Optional[str]
    zone_name: Optional[str]
    timestamp: datetime
    payload: Optional[dict]

    class Config:
        from_attributes = True
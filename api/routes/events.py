# api/routes/events.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db.session import get_db
from db import crud
from api.schemas.events import EventIn, EventOut
from typing import List

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/ingest", response_model=EventOut)
def ingest_event(event: EventIn, db: Session = Depends(get_db)):
    """Accept events from external sources or the JSONL sample file."""
    try:
        saved = crud.save_event(
            db,
            event_type=event.event_type,
            camera_id=event.camera_id,
            track_id=event.track_id,
            zone_id=event.zone_id,
            zone_name=event.zone_name,
            payload=event.payload or {}
        )
        return saved
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/recent", response_model=List[EventOut])
def recent_events(limit: int = 50, db: Session = Depends(get_db)):
    from db.models import Event
    events = db.query(Event).order_by(Event.timestamp.desc()).limit(limit).all()
    return events
# api/routes/analytics.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from db.session import get_db
from pipeline.analytics_engine import AnalyticsEngine
from api.schemas.analytics import (
    HourlyZoneOut, AnomalyOut, DwellOut,
    FootfallOut, SummaryOut, POSCorrelationOut
)
from pipeline.pos_loader import POSLoader
from typing import List
from sqlalchemy import func
from db.models import Event, Person

router = APIRouter(prefix="/analytics", tags=["analytics"])
analytics = AnalyticsEngine()
pos = POSLoader()


@router.get("/summary", response_model=SummaryOut)
def summary(db: Session = Depends(get_db)):
    try:
        total = db.query(func.count(Event.id)).scalar()
        zones = db.query(Event.zone_id, func.count(Event.id))\
            .filter(Event.zone_id != None)\
            .group_by(Event.zone_id).all()
        total_persons = db.query(func.count(Person.id)).scalar()
        dwell_data = analytics.avg_dwell(db)
        avg_dwell = sum(d["avg_dwell_seconds"] for d in dwell_data) / len(dwell_data) if dwell_data else None
        return {
            "total_events": total,
            "zone_distribution": {z: c for z, c in zones if z},
            "total_persons": total_persons,
            "avg_dwell_seconds": round(avg_dwell, 1) if avg_dwell else None
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/hourly", response_model=List[HourlyZoneOut])
def hourly(db: Session = Depends(get_db)):
    try:
        return analytics.hourly_zone_visits(db)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/anomalies", response_model=List[AnomalyOut])
def anomalies(
    threshold: int = Query(default=5, description="Crowd spike threshold"),
    db: Session = Depends(get_db)
):
    try:
        return analytics.detect_crowd_anomalies(db, threshold=threshold)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/dwell", response_model=List[DwellOut])
def dwell(db: Session = Depends(get_db)):
    try:
        return analytics.avg_dwell(db)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/footfall", response_model=List[FootfallOut])
def footfall(db: Session = Depends(get_db)):
    try:
        return analytics.footfall_over_time(db)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/loitering", response_model=List[AnomalyOut])
def loitering(
    threshold_seconds: int = Query(default=120, description="Seconds in zone to count as loitering"),
    db: Session = Depends(get_db)
):
    try:
        return analytics.detect_loitering(db, threshold_seconds=threshold_seconds)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/pos-correlation", response_model=List[POSCorrelationOut])
def pos_correlation():
    try:
        return pos.hourly_correlation()
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))
# 📄 main.py  — FastAPI app entry
from fastapi import FastAPI
from pipeline.analytics_engine import AnalyticsEngine
from sqlalchemy import func
from db.session import SessionLocal
from db.models import Event
from fastapi.middleware.cors import CORSMiddleware

# app = FastAPI()

app = FastAPI(
    title="Store Intelligence API",
    description="Real-time CCTV-based store analytics",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

analytics = AnalyticsEngine()


@app.get("/")
def home():
    return {
        "status": "Store Intelligence API Running",
        "docs": "/docs",
        "endpoints": ["/analytics/summary", "/analytics/hourly",
                      "/analytics/anomalies", "/analytics/dwell",
                      "/analytics/footfall", "/analytics/loitering",
                      "/analytics/pos-correlation", "/events/ingest"]
    }

@app.get("/analytics/hourly")
def hourly():
    return analytics.hourly_zone_visits()


@app.get("/analytics/anomalies")
def anomalies():
    return analytics.detect_crowd_anomalies()


@app.get("/analytics/summary")
def summary():
    db = SessionLocal()

    total = db.query(func.count(Event.id)).scalar()

    zones = db.query(Event.zone_id, func.count(Event.id)) \
        .group_by(Event.zone_id).all()

    return {
        "total_events": total,
        "zone_distribution": dict(zones)
    }
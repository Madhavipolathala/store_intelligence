# 📄 models.py  — SQLAlchemy ORM tables
# db/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from db.session import Base


# -----------------------------------------------
# Table 1: persons
# ఎవరెవరు వచ్చారు, ఎప్పుడు వచ్చారు వెళ్ళారు
# -----------------------------------------------
class Person(Base):
    __tablename__ = "persons"

    id          = Column(Integer, primary_key=True, index=True)
    track_id    = Column(Integer, unique=True, index=True)  # tracker ఇచ్చిన ID
    camera_id   = Column(String, nullable=False)
    first_seen  = Column(DateTime, default=datetime.utcnow)
    last_seen   = Column(DateTime, default=datetime.utcnow)
    entry_time  = Column(DateTime, nullable=True)
    exit_time   = Column(DateTime, nullable=True)

    zone_visits = relationship("ZoneVisit", back_populates="person")
    events      = relationship("Event", back_populates="person")


# -----------------------------------------------
# Table 2: zone_visits
# ఏ section కి వెళ్ళారు, ఎంత సేపు ఉన్నారు
# -----------------------------------------------
class ZoneVisit(Base):
    __tablename__ = "zone_visits"

    id             = Column(Integer, primary_key=True, index=True)
    track_id       = Column(Integer, ForeignKey("persons.track_id"), index=True)
    zone_id        = Column(String, nullable=False)
    zone_name      = Column(String, nullable=False)
    entered_at     = Column(DateTime, default=datetime.utcnow)
    exited_at      = Column(DateTime, nullable=True)
    dwell_seconds  = Column(Float, default=0.0)

    person = relationship("Person", back_populates="zone_visits")


# -----------------------------------------------
# Table 3: events
# ప్రతి ముఖ్యమైన సంఘటన record చేయడం
# -----------------------------------------------
class Event(Base):
    __tablename__ = "events"

    id          = Column(Integer, primary_key=True, index=True)
    event_type  = Column(String, index=True)  # person_enter, zone_exit, dwell_event ...
    track_id    = Column(Integer, ForeignKey("persons.track_id"), nullable=True)
    camera_id   = Column(String, nullable=False)
    zone_id     = Column(String, nullable=True)
    zone_name   = Column(String, nullable=True)
    timestamp   = Column(DateTime, default=datetime.utcnow)
    payload     = Column(JSON, nullable=True)  # extra details

    person = relationship("Person", back_populates="events")


# -----------------------------------------------
# Table 4: anomalies
# అసాధారణ సంఘటనలు
# -----------------------------------------------
class Anomaly(Base):
    __tablename__ = "anomalies"

    id            = Column(Integer, primary_key=True, index=True)
    anomaly_type  = Column(String)   # crowd_surge | loitering | queue_overflow
    camera_id     = Column(String)
    zone_id       = Column(String, nullable=True)
    detected_at   = Column(DateTime, default=datetime.utcnow)
    severity      = Column(String, default="medium")  # low | medium | high
    description   = Column(Text, nullable=True)
    snapshot_path = Column(String, nullable=True)    # frame screenshot path


# -----------------------------------------------
# Table 5: hourly_zone_metrics
# Dashboard కోసం pre-aggregated data
# -----------------------------------------------
class HourlyZoneMetric(Base):
    __tablename__ = "hourly_zone_metrics"

    id               = Column(Integer, primary_key=True, index=True)
    zone_id          = Column(String, index=True)
    zone_name        = Column(String)
    hour_bucket      = Column(DateTime, index=True)  # 2026-04-10 14:00:00
    visitor_count    = Column(Integer, default=0)
    avg_dwell_secs   = Column(Float, default=0.0)
    peak_occupancy   = Column(Integer, default=0)
# db/crud.py
from sqlalchemy.orm import Session
from datetime import datetime
from db.models import Person, ZoneVisit, Event, Anomaly, HourlyZoneMetric


# ---------- Person ----------

def get_or_create_person(db: Session, track_id: int, camera_id: str) -> Person:
    person = db.query(Person).filter(Person.track_id == track_id).first()
    if not person:
        person = Person(
            track_id=track_id,
            camera_id=camera_id,
            first_seen=datetime.utcnow(),
            entry_time=datetime.utcnow()
        )
        db.add(person)
        db.commit()
        db.refresh(person)
    else:
        # last_seen update చేయి
        person.last_seen = datetime.utcnow()
        db.commit()
    return person


def mark_person_exit(db: Session, track_id: int):
    person = db.query(Person).filter(Person.track_id == track_id).first()
    if person:
        person.exit_time = datetime.utcnow()
        person.last_seen = datetime.utcnow()
        db.commit()


# ---------- Zone Visit ----------

def start_zone_visit(db: Session, track_id: int, zone_id: str, zone_name: str) -> ZoneVisit:
    visit = ZoneVisit(
        track_id=track_id,
        zone_id=zone_id,
        zone_name=zone_name,
        entered_at=datetime.utcnow()
    )
    db.add(visit)
    db.commit()
    db.refresh(visit)
    return visit


def end_zone_visit(db: Session, track_id: int, zone_id: str):
    visit = db.query(ZoneVisit).filter(
        ZoneVisit.track_id == track_id,
        ZoneVisit.zone_id == zone_id,
        ZoneVisit.exited_at == None
    ).first()
    if visit:
        now = datetime.utcnow()
        visit.exited_at = now
        visit.dwell_seconds = (now - visit.entered_at).total_seconds()
        db.commit()


# ---------- Event ----------

# def save_event(db: Session, event_type: str, camera_id: str,
#                track_id: int = None, zone_id: str = None,
#                zone_name: str = None, payload: dict = None):
#     event = Event(
#         event_type=event_type,
#         track_id=track_id,
#         camera_id=camera_id,
#         zone_id=zone_id,
#         zone_name=zone_name,
#         timestamp=datetime.utcnow(),
#         payload=payload or {}
#     )
#     db.add(event)
#     db.commit()

# Change save_event to return the saved object (needed by /events/ingest)
def save_event(db: Session, event_type: str, camera_id: str,
               track_id: int = None, zone_id: str = None,
               zone_name: str = None, payload: dict = None):
    event = Event(
        event_type=event_type,
        track_id=track_id,
        camera_id=camera_id,
        zone_id=zone_id,
        zone_name=zone_name,
        timestamp=datetime.utcnow(),
        payload=payload or {}
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event          # ← add this line
# ---------- Anomaly ----------

def save_anomaly(db: Session, anomaly_type: str, camera_id: str,
                 zone_id: str = None, severity: str = "medium",
                 description: str = None, snapshot_path: str = None):
    anomaly = Anomaly(
        anomaly_type=anomaly_type,
        camera_id=camera_id,
        zone_id=zone_id,
        detected_at=datetime.utcnow(),
        severity=severity,
        description=description,
        snapshot_path=snapshot_path
    )
    db.add(anomaly)
    db.commit()
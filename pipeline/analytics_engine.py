from db.session import SessionLocal
from db.models import Event, ZoneVisit
from sqlalchemy import func
from datetime import datetime
from sqlalchemy.orm import Session

# class AnalyticsEngine:
    # def __init__(self):
    #     self.db = SessionLocal()

    # def hourly_zone_visits(self):
    #     result = (
    #         self.db.query(
    #             Event.zone_id,
    #             func.date_trunc('hour', Event.timestamp).label("hour"),
    #             func.count(Event.id)
    #         )
    #         .filter(Event.event_type == "zone_enter")
    #         .group_by("hour", Event.zone_id)
    #         .all()
    #     )

    #     return result

    # def detect_crowd_anomalies(self, threshold=5):
    #     result = (
    #         self.db.query(
    #             Event.zone_id,
    #             func.date_trunc('hour', Event.timestamp).label("hour"),
    #             func.count(Event.id).label("count")
    #         )
    #         .filter(Event.event_type == "zone_enter")
    #         .group_by("hour", Event.zone_id)
    #         .all()
    #     )

    #     anomalies = []

    #     for r in result:
    #         if r.count > threshold:
    #             anomalies.append({
    #                 "zone": r.zone_id,
    #                 "hour": str(r.hour),
    #                 "count": r.count,
    #                 "type": "CROWD_SPIKE"
    #             })

    #     return anomalies
    

from db.session import SessionLocal
from db.models import Event
from sqlalchemy import func


class AnalyticsEngine:

    def hourly_zone_visits(self):
        db = SessionLocal()

        result = (
            db.query(
                Event.zone_id,
                func.date_trunc('hour', Event.timestamp).label("hour"),
                func.count(Event.id).label("count")
            )
            .filter(Event.event_type == "zone_enter")
            .group_by(Event.zone_id, "hour")
            .all()
        )

        db.close()

        # ✅ convert to JSON-safe format
        return [
            {
                "zone": zone,
                "hour": str(hour),
                "count": count
            }
            for zone, hour, count in result
        ]

    def detect_crowd_anomalies(self, threshold=5):
        db = SessionLocal()

        result = (
            db.query(
                Event.zone_id,
                func.date_trunc('hour', Event.timestamp).label("hour"),
                func.count(Event.id).label("count")
            )
            .filter(Event.event_type == "zone_enter")
            .group_by("hour", Event.zone_id)
            .all()
        )

        db.close()

        anomalies = []

        for r in result:
            if r.count > threshold:
                anomalies.append({
                    "zone": r.zone_id,
                    "hour": str(r.hour),
                    "count": r.count,
                    "type": "CROWD_SPIKE"
                })

        return anomalies
    
    def avg_dwell(self, db: Session):
        result = (
            db.query(
                ZoneVisit.zone_name,
                func.avg(ZoneVisit.dwell_seconds).label("avg_dwell"),
                func.count(ZoneVisit.id).label("visits")
            )
            .filter(ZoneVisit.dwell_seconds > 0)
            .group_by(ZoneVisit.zone_name)
            .all()
        )
        return [
            {"zone": n, "avg_dwell_seconds": round(float(a), 1), "visits": v}
            for n, a, v in result
        ]
    
    def footfall_over_time(self, db: Session):
        entries = (
            db.query(
                func.date_trunc('hour', Event.timestamp).label("hour"),
                func.count(Event.id).label("entries")
            )
            .filter(Event.event_type == "zone_enter")
            .group_by("hour").all()
        )
        exits = (
            db.query(
                func.date_trunc('hour', Event.timestamp).label("hour"),
                func.count(Event.id).label("exits")
            )
            .filter(Event.event_type == "person_exit")
            .group_by("hour").all()
        )
        exit_map = {str(h): c for h, c in exits}
        return [
            {"hour": str(h), "entries": c, "exits": exit_map.get(str(h), 0)}
            for h, c in entries
        ]
    
    def detect_loitering(self, db: Session, threshold_seconds: int = 120):
        result = (
            db.query(
                ZoneVisit.zone_name,
                ZoneVisit.track_id,
                ZoneVisit.dwell_seconds
            )
            .filter(ZoneVisit.dwell_seconds >= threshold_seconds)
            .all()
        )
        return [
            {
                "zone": name,
                "hour": "N/A",
                "count": int(dwell),
                "type": f"LOITERING (track {tid}, {int(dwell)}s)"
            }
            for name, tid, dwell in result
        ]

# 📄 event_generator.py  — events తయారు చేయడం
# pipeline/event_generator.py
from datetime import datetime
from db.session import SessionLocal
from db import crud

class EventGenerator:
    def __init__(self, camera_id: str):
        self.camera_id = camera_id
        self.active_zones = {}   # track_id → zone_id
        self.db = SessionLocal()

        self.last_event_frame = {}

        # self.last_event_frame[track_id] = frame_num   # ← was .get(), result thrown away

    # def update(self, track_id: int, zone_id: str, zone_name: str, frame_num: int):

    #     crud.get_or_create_person(self.db, track_id, self.camera_id)
    #     # BLOCK SPAM EVENTS 
    #     last = self.last_event_frame.get(track_id,0)
    #     if frame_num - last < 10:
    #         return 
    #     self.last_event_frame.get(track_id, 0)
        
    #     # crud.get_or_create_person(self.db, track_id, self.camera_id)

    #     prev_zone = self.active_zones.get(track_id)

    #     # 🧠 IGNORE if same zone (prevents spam)
    #     if prev_zone == zone_id:
    #         return

    #     # 🚨 EXIT OLD ZONE
    #     if prev_zone is not None:
    #         crud.end_zone_visit(self.db, track_id, prev_zone)
    #         crud.save_event(
    #             self.db,
    #             "zone_exit",
    #             self.camera_id,
    #             track_id=track_id,
    #             zone_id=prev_zone
    #         )

    #     # 🚪 ENTER NEW ZONE
    #     if zone_id is not None:
    #         crud.start_zone_visit(self.db, track_id, zone_id, zone_name)
    #         crud.save_event(
    #             self.db,
    #             "zone_enter",
    #             self.camera_id,
    #             track_id=track_id,
    #             zone_id=zone_id,
    #             zone_name=zone_name
    #         )

    #     # update state
    #     self.active_zones[track_id] = zone_id

    def update(self, track_id: int, zone_id: str, zone_name: str, frame_num: int):
        last = self.last_event_frame.get(track_id, 0)
        if frame_num - last < 10:
            return
        self.last_event_frame[track_id] = frame_num

        with SessionLocal() as db:
            crud.get_or_create_person(db, track_id, self.camera_id)
            prev_zone = self.active_zones.get(track_id)
            if prev_zone == zone_id:
                return
            if prev_zone is not None:
                crud.end_zone_visit(db, track_id, prev_zone)
                crud.save_event(db, "zone_exit", self.camera_id,
                                track_id=track_id, zone_id=prev_zone)
            if zone_id is not None:
                crud.start_zone_visit(db, track_id, zone_id, zone_name)
                crud.save_event(db, "zone_enter", self.camera_id,
                                track_id=track_id, zone_id=zone_id, zone_name=zone_name)
            self.active_zones[track_id] = zone_id


    def flush(self):
        for track_id, zone_id in list(self.active_zones.items()):

            if zone_id:
                crud.end_zone_visit(self.db, track_id, zone_id)

            crud.mark_person_exit(self.db, track_id)

            crud.save_event(
                self.db,
                "person_exit",
                self.camera_id,
                track_id=track_id,
                zone_id = zone_id
            )

        self.db.close()
        print(f"Flushed {len(self.active_zones)} persons to DB")
# 📄 video_processor.py  — main orchestrator
# pipeline/video_processor.py
import cv2
from pipeline.tracker import PersonTracker
from pipeline.zone_mapper import ZoneMapper
from pipeline.event_generator import EventGenerator

def process_video(video_path: str, camera_id: str):
    print("🚀 Starting video processing")
    print("📂 Video:", video_path)

    cap = cv2.VideoCapture(video_path)

    print("📹 Video opened:", cap.isOpened())
    if not cap.isOpened():
        print("❌ ERROR: Cannot open video file")
        return

    tracker = PersonTracker()
    zone_mapper = ZoneMapper()
    event_gen = EventGenerator(camera_id=camera_id)

    frame_num = 0

    while True:
        ret, frame = cap.read()

        if not ret:
            print("🏁 End of video / no more frames")
            break

        frame_num += 1
        # skip frames (for testing)
        if frame_num % 30 != 0:
            continue 

        print(f"🎞 Processing frame {frame_num}")

        tracked_persons = tracker.track(frame)

        print(f"👥 Persons detected: {len(tracked_persons)}")

        for person in tracked_persons:
            cx, cy = person["centroid"]

            zone_id, zone_name = zone_mapper.get_zone(cx, cy)

            print(f"➡ Track {person['track_id']} in {zone_name}")

            event_gen.update(
                track_id=person["track_id"],
                zone_id=zone_id,
                zone_name=zone_name,
                frame_num=frame_num
            )

    cap.release()
    event_gen.flush()

    print(f"✅ Done processing: {video_path}")
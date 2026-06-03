# 📄 tracker.py  — ByteTrack, assigns track_id
# pipeline/tracker.py
# pip install lapx  అని కూడా install చేయాలి
from ultralytics import YOLO

class PersonTracker:
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)
        self.last_positions = {}   # track_id → centroid


    def track(self, frame):
        results = self.model.track(
            frame,
            classes=[0],
            persist=True,       # track_id persist అవుతుంది frames మధ్య
            tracker="bytetrack.yaml",
            verbose=False,
            conf=0.4
        )
        tracked = []
        for r in results:
            if r.boxes.id is None:
                continue
            for box, tid in zip(r.boxes.xyxy, r.boxes.id):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1+x2)//2 , (y1+y2)//2

                # smoothing logic 
                if tid in self.last_positions:
                    px,py = self.last_positions[tid]
                    if abs(cx-px) > 200 or abs(cy-py) > 200:
                        continue 
                self.last_positions[tid] = (cx,cy)
                tracked.append({
                    "track_id": int(tid),
                    "bbox": [x1, y1, x2, y2],
                    "centroid": (cx,cy)
                })
        return tracked
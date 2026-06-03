# 📄 detector.py  — YOLOv8 person detection
# pipeline/detector.py
from ultralytics import YOLO
import cv2

class PersonDetector:
    def __init__(self, model_path="yolov8n.pt"):
        self.model = YOLO(model_path)

    def detect(self, frame):
        results = self.model(frame, classes=[0], verbose=False)  # class 0 = person
        detections = []
        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])
                if conf > 0.4:
                    detections.append({
                        "bbox": [x1, y1, x2, y2],
                        "conf": conf
                    })
        return detections
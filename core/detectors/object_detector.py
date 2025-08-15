from ultralytics import YOLO
import numpy as np
from config.settings import AppConfig

class ObjectDetector:
    def __init__(self):
        self.model = YOLO('yolov8n.pt')
        if AppConfig.GPU_ENABLED:
            self.model.to('cuda')
        self.class_map = {v: k for k, v in self.model.names.items()}
        
    def detect(self, frame):
        results = self.model.predict(
            frame, 
            verbose=False, 
            conf=AppConfig.MIN_CONFIDENCE
        )[0]
        
        detections = []
        for box in results.boxes:
            class_id = int(box.cls)
            class_name = self.model.names[class_id]
            if class_name in AppConfig.OBJECT_CLASSES:
                detections.append({
                    "class": class_name,
                    "confidence": float(box.conf),
                    "bbox": list(map(int, box.xyxy[0])),
                    "id": f"obj_{len(detections)}"
                })
        return detections
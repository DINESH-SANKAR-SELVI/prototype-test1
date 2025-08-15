import mediapipe as mp
import cv2
from config.settings import AppConfig

class FaceDetector:
    def __init__(self):
        self.detector = mp.solutions.face_detection.FaceDetection(
            model_selection=1,
            min_detection_confidence=0.7
        )
    
    def detect(self, frame, bbox):
        x1, y1, x2, y2 = bbox
        roi = frame[y1:y2, x1:x2]
        if roi.size == 0:
            return None
            
        rgb_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
        results = self.detector.process(rgb_roi)
        
        if not results.detections:
            return None
            
        best_face = max(results.detections, key=lambda d: d.score[0])
        bbox = best_face.location_data.relative_bounding_box
        h, w = roi.shape[:2]
        
        return {
            "bbox": [
                x1 + int(bbox.xmin * w),
                y1 + int(bbox.ymin * h),
                x1 + int((bbox.xmin + bbox.width) * w),
                y1 + int((bbox.ymin + bbox.height) * h)
            ],
            "confidence": best_face.score[0]
        }
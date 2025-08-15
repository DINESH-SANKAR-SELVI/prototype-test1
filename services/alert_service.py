import logging
from config.settings import AppConfig

class AlertService:
    def __init__(self):
        self.alerts = []
        
    def check_alerts(self, results):
        if not AppConfig.ENABLE_ALERTS:
            return
            
        for obj in results["objects"]:
            # Face detection alert
            if obj["class"] == "person" and "face" in obj and obj["face"]:
                logging.warning(f"ALERT: Face detected (Confidence: {obj['face']['confidence']:.2f})")
                self.alerts.append({
                    "type": "face_detected",
                    "object_id": obj["id"],
                    "confidence": obj["face"]["confidence"]
                })
                
            # Suspicious action alert
            if "action" in obj and obj["action"] in ["falling", "running"]:
                logging.warning(f"ALERT: Suspicious action - {obj['action']}")
                self.alerts.append({
                    "type": "suspicious_action",
                    "object_id": obj["id"],
                    "action": obj["action"]
                })
                
            # Unauthorized object alert
            if obj["class"] in ["car", "motorcycle"] and obj["confidence"] > 0.8:
                logging.warning(f"ALERT: Unauthorized vehicle detected - {obj['class']}")
                self.alerts.append({
                    "type": "unauthorized_object",
                    "object_class": obj["class"],
                    "confidence": obj["confidence"]
                })
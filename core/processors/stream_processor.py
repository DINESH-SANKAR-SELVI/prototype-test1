import cv2
import threading
import queue
import time
import logging
from concurrent.futures import ThreadPoolExecutor
from config.settings import AppConfig
from core.detectors import ObjectDetector, FaceDetector, ActionRecognizer

class StreamProcessor:
    def __init__(self):
        self.frame_queue = queue.Queue(maxsize=AppConfig.MAX_FRAME_QUEUE)
        self.running = False
        self.object_detector = ObjectDetector()
        self.face_detector = FaceDetector()
        self.action_recognizer = ActionRecognizer()
        self.executor = ThreadPoolExecutor(max_workers=AppConfig.MAX_WORKERS)
        self.frame_count = 0
        self.connection_manager = None
        self.alert_service = None
        
    def start(self, source):
        self.running = True
        self.capture_thread = threading.Thread(target=self._capture_frames, args=(source,), daemon=True)
        self.process_thread = threading.Thread(target=self._process_frames, daemon=True)
        self.capture_thread.start()
        self.process_thread.start()
        
    def _capture_frames(self, source):
        cap = cv2.VideoCapture(source)
        while self.running:
            ret, frame = cap.read()
            if not ret:
                logging.error("Frame capture failed")
                time.sleep(1)
                continue
                
            if not self.frame_queue.full():
                self.frame_queue.put((self.frame_count, time.time(), frame))
                self.frame_count += 1
            else:
                logging.warning("Frame queue full")
                
    def _process_frames(self):
        while self.running:
            try:
                frame_id, timestamp, frame = self.frame_queue.get(timeout=1)
                self.executor.submit(self._analyze_frame, frame_id, timestamp, frame)
            except queue.Empty:
                continue
                
    def _analyze_frame(self, frame_id, timestamp, frame):
        # Object detection
        objects = self.object_detector.detect(frame)
        results = {"objects": []}
        
        # Process each object
        for obj in objects:
            obj_data = {
                "id": obj["id"],
                "class": obj["class"],
                "confidence": obj["confidence"],
                "bbox": obj["bbox"]
            }
            
            # Human-specific processing
            if obj["class"] == "person":
                # Face detection
                face_future = self.executor.submit(
                    self.face_detector.detect, frame, obj["bbox"]
                )
                
                # Action recognition
                action_future = self.executor.submit(
                    self.action_recognizer.recognize, 
                    frame, obj["id"], obj["bbox"]
                )
                
                obj_data["face"] = face_future.result()
                obj_data["action"] = action_future.result()
                
            results["objects"].append(obj_data)
        
        # Send results
        if self.connection_manager:
            self.connection_manager.broadcast({
                "type": "detection",
                "data": results
            })
            
        # Trigger alerts
        if self.alert_service:
            self.alert_service.check_alerts(results)
    
    def stop(self):
        self.running = False
        self.executor.shutdown(wait=False)
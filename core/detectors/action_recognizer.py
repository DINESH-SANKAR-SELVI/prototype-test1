import mediapipe as mp
import numpy as np
from config.settings import AppConfig

class ActionRecognizer:
    ACTION_MAP = {
        "standing": 0,
        "walking": 1,
        "running": 2,
        "sitting": 3,
        "falling": 4,
        "waving": 5
    }
    
    def __init__(self):
        self.pose = mp.solutions.pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.holistic = mp.solutions.holistic.Holistic(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.history = {}
        
    def recognize(self, frame, object_id, bbox):
        """Recognize action for specific human with temporal analysis"""
        try:
            # Crop to human region with padding
            x1, y1, x2, y2 = bbox
            padding = int((y2 - y1) * 0.2)
            roi = frame[
                max(0, y1-padding):min(frame.shape[0], y2+padding),
                max(0, x1-padding):min(frame.shape[1], x2+padding)
            ]
            
            if roi.size == 0:
                return "unknown"
                
            # Process with holistic model
            rgb_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
            results = self.holistic.process(rgb_roi)
            
            if not results.pose_landmarks:
                return "unknown"
            
            # Update action history
            if object_id not in self.history:
                self.history[object_id] = []
                
            # Extract keypoints
            landmarks = results.pose_landmarks.landmark
            keypoints = np.array([(lm.x, lm.y, lm.z, lm.visibility) 
                                 for lm in landmarks], dtype=np.float32)
            
            # Add to history (max 15 frames)
            self.history[object_id].append(keypoints)
            if len(self.history[object_id]) > AppConfig.ACTION_FRAME_WINDOW:
                self.history[object_id].pop(0)
                
            # Analyze temporal patterns
            return self._analyze_action(object_id)
            
        except Exception as e:
            print(f"Action recognition error: {str(e)}")
            return "unknown"
    
    def _analyze_action(self, object_id):
        """Determine action based on movement patterns"""
        history = self.history[object_id]
        if len(history) < 5:
            return "standing"
            
        # Calculate movement vectors
        current = history[-1]
        prev = history[-5]
        
        # Calculate vertical movement (falling detection)
        head_y_diff = abs(current[0][1] - prev[0][1])
        hip_y_diff = abs(current[23][1] - prev[23][1])
        
        # Calculate horizontal movement (walking/running)
        ankle_x_diff = abs(current[27][0] - prev[27][0]) + abs(current[28][0] - prev[28][0])
        
        # Calculate arm movement (waving)
        wrist_y_diff = abs(current[15][1] - prev[15][1]) + abs(current[16][1] - prev[16][1])
        
        # Action determination logic
        if hip_y_diff > 0.2 and head_y_diff > 0.15:
            return "falling"
        elif ankle_x_diff > 0.3:
            return "running" if ankle_x_diff > 0.5 else "walking"
        elif wrist_y_diff > 0.4:
            return "waving"
        elif abs(current[23][1] - current[11][1]) < 0.1:
            return "sitting"
        return "standing"
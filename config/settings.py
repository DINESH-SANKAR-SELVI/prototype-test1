class AppConfig:
    # Connection Settings
    SERVER_HOST = "0.0.0.0"
    SERVER_PORT = 8888
    MAX_CONNECTIONS = 100
    HEARTBEAT_INTERVAL = 10  # Seconds
    
    # Detection Settings
    OBJECT_CLASSES = {
        "person": {"face": True, "action": True},
        "bicycle": {"face": False, "action": False},
        "car": {"face": False, "action": False},
        "motorcycle": {"face": False, "action": False},
        "bottle": {"face": False, "action": False},
        "cup": {"face": False, "action": False},
        "water_can": {"face": False, "action": False},
        "milk": {"face": False, "action": False},
    }
    MIN_CONFIDENCE = 0.6
    ACTION_FRAME_WINDOW = 15  # Frames for action analysis
    
    # Performance Settings
    MAX_FRAME_QUEUE = 15
    MAX_WORKERS = 8
    GPU_ENABLED = False
    
    # Alert Settings
    ENABLE_ALERTS = True
    PRIVACY_MODE = False  # Enable face blurring
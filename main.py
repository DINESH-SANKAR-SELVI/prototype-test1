import cv2
import time
import logging
from config.settings import AppConfig
from core.processors.stream_processor import StreamProcessor
from services.connection_manager import ConnectionManager
from services.alert_service import AlertService

def main():
    # Configure logging
    logging.basicConfig(
        level=AppConfig.LOG_LEVEL,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Initialize components
    processor = StreamProcessor()
    connection_manager = ConnectionManager(processor)
    alert_service = AlertService()
    
    # Link components
    processor.set_connection_manager(connection_manager)
    processor.set_alert_service(alert_service)
    
    try:
        # Start connection manager
        connection_manager.start_server()
        
        # Start processing pipeline
        processor.start()
        
        # Main loop
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logging.info("Shutdown requested")
    finally:
        processor.stop()
        connection_manager.stop_server()
        alert_service.shutdown()

if __name__ == "__main__":
    main()



    '''import argparse
import logging
import time
from config.settings import AppConfig
from core.processors.stream_processor import StreamProcessor
from services.connection_manager import ConnectionManager
from services.alert_service import AlertService

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=str, default="0", help="Video source (0 for webcam)")
    args = parser.parse_args()
    
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    
    # Initialize components
    processor = StreamProcessor()
    connection_manager = ConnectionManager()
    alert_service = AlertService()
    
    # Link components
    processor.connection_manager = connection_manager
    processor.alert_service = alert_service
    
    try:
        connection_manager.start()
        processor.start(args.source)
        
        logging.info("System started. Press Ctrl+C to exit.")
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logging.info("Shutting down...")
    finally:
        processor.stop()
        connection_manager.stop()
        logging.info("System stopped")

if __name__ == "__main__":
    main()'''
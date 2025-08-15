# HashveNo's AI - Intelligent Video Analytics Platform

![System Architecture](docs/architecture.png)

Real-time video analysis system for object detection, human recognition, face identification, and action recognition with enterprise-grade scalability.

## Features

- **Real-time Object Detection**: Identify 80+ objects (cars, bikes, bottles, etc.)
- **Human-Centric Analysis**: 
  - Face detection and recognition
  - Action recognition (walking, sitting, waving, falling)
- **Enterprise Connectivity**:
  - Persistent WebSocket connections
  - Heartbeat monitoring
  - Configurable stream settings
- **Scalable Architecture**:
  - Multi-threaded processing
  - GPU acceleration support
  - Containerized deployment

## Quick Start

### Prerequisites
- Python 3.8+
- NVIDIA GPU (recommended)
- Docker (for container deployment)

### Installation
```bash
# Clone repository
git clone https://github.com/hashveno/ai-analytics.git
cd ai-analytics

# Install dependencies
pip install -r requirements.txt

# Start the server
python main.py

# Connect a client
python clients/python/client.py
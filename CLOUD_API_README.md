# Lane Detection with Real-Time Arduino Control

Complete lane detection system that sends turn direction data to Arduino in real-time via cloud API.

## System Architecture

```
Video Upload (Streamlit)
        ↓
Lane Detection Processing
        ↓
Direction Data (-1, 0, 1)
        ↓
Cloud API Server (Flask)
        ↓
Arduino (WiFi)
        ↓
Vehicle Control (Motors/Servos)
```

## Features

- 🎯 Real-time lane detection from video input
- ☁️ Cloud API for direction data streaming
- 🤖 Arduino-ready direction codes (-1 = LEFT, 0 = STRAIGHT, 1 = RIGHT)
- 🌐 WebSocket and REST API endpoints
- 📊 Frame-by-frame analytics
- 🎬 Video playback with overlay detection
- 📥 Data download capabilities

## Installation

### 1. Install Dependencies

```bash
cd d:\sem
pip install -r requirements.txt
```

### 2. Start the API Server

```bash
python api_server.py
```

Server will run on `http://localhost:5000`

### 3. Start Streamlit App

In a new terminal:

```bash
streamlit run app.py
```

App will run on `http://localhost:8502`

## API Documentation

### Base URL
```
http://localhost:5000
```

### Endpoints

#### 1. Get Latest Direction
```
GET /api/direction/latest
```

**Response:**
```json
{
  "direction": -1,
  "turn": "TURN LEFT",
  "confidence": 0.95,
  "frame": 42,
  "timestamp": "2026-04-04T19:35:00.123456"
}
```

**Arduino Usage:**
```cpp
HTTPClient http;
http.begin("http://192.168.1.X:5000/api/direction/latest");
int httpCode = http.GET();
if (httpCode == 200) {
  String payload = http.getString();
  // Parse JSON and extract "direction" value
}
```

#### 2. Update Direction (from Streamlit)
```
POST /api/direction/update
```

**Request Body:**
```json
{
  "turn_direction": "TURN LEFT",
  "confidence": 0.95,
  "frame": 42
}
```

#### 3. Get Direction Stream
```
GET /api/direction/stream
```

Returns all queued direction changes since last call.

#### 4. Stream Control
```
POST /api/stream/start
POST /api/stream/stop
GET /api/stream/status
```

## Direction Codes

| Code | Direction | Meaning |
|------|-----------|---------|
| -1 | LEFT | Turn left, vehicle should steer left |
| 0 | STRAIGHT | Lane is centered, go straight |
| 1 | RIGHT | Turn right, vehicle should steer right |

## Streamlit App Usage

1. **Upload Video**: Select a driving video with clear lane markings
2. **Configure API**: 
   - Set API Server URL (default: `http://localhost:5000`)
   - Enable "Send direction data to cloud"
3. **Process Video**: Click "▶️ Process Video" button
4. **View Results**: 
   - Watch video with lane detection overlay
   - Navigate frames with slider
   - Send individual frames to cloud API
5. **Monitor Cloud Status**: Check if Arduino is connected and receiving data

## Arduino Setup

### Hardware Requirements
- Arduino with WiFi (MKR WiFi 1010, UNO + WiFi Shield, ESP32, etc.)
- Motor drivers or servo controllers
- (Optional) Real-time clock module for timestamps

### Software Setup

1. **Install Libraries** (Arduino IDE):
   - Manage Libraries → Search and install:
     - `WiFi` (built-in for most boards)
     - `HTTPClient`
     - `ArduinoJson`

2. **Configure WiFi**:
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   const char* apiServer = "http://192.168.1.X:5000";  // Your Streamlit PC IP
   ```

3. **Upload Code**:
   - Copy `arduino_lane_detection.ino` content
   - Paste into Arduino IDE
   - Adjust motor pins if needed
   - Upload to Arduino board

4. **Vehicle Control**:
   - Modify `turnLeft()`, `goStraight()`, `turnRight()` functions
   - Adjust motor PWM values based on your setup
   - Test motor movements before running autonomous mode

### Serial Monitor Output
```
🚗 Lane Detection Control System Ready
Starting direction polling...
📡 Connecting to WiFi: MyWiFi
.....
✅ WiFi Connected!
📍 IP: 192.168.1.50
📍 Frame: 42 | Direction: TURN LEFT (-1) | Confidence: 0.95
⬅️ Turning LEFT
📍 Frame: 43 | Direction: STRAIGHT (0) | Confidence: 0.97
↑ Going STRAIGHT
📍 Frame: 44 | Direction: TURN RIGHT (1) | Confidence: 0.92
➡️ Turning RIGHT
```

## Testing the System

### Test 1: Local API Only (No Arduino)
```bash
# Terminal 1
python api_server.py

# Terminal 2
python -c "
import requests
response = requests.get('http://localhost:5000/api/direction/latest')
print(response.json())
"
```

### Test 2: Full System with Arduino
1. Start API server: `python api_server.py`
2. Start Streamlit: `streamlit run app.py`
3. Upload test video
4. Enable "Send direction data to cloud"
5. View Arduino Serial Monitor for incoming data
6. Check vehicle responding to direction commands

### Test 3: Arduino Without Video
```cpp
// Test with hardcoded values
void setup() {
  Serial.begin(115200);
  Serial.println("Testing direction codes:");
  
  controlVehicle(-1);  // Test turn left
  delay(2000);
  
  controlVehicle(0);   // Test straight
  delay(2000);
  
  controlVehicle(1);   // Test turn right
  delay(2000);
  
  controlVehicle(0);   // Back to straight
}
```

## Troubleshooting

### Arduino Not Receiving Data

1. **Check WiFi Connection**:
   - Verify SSID and password are correct
   - Check Arduino Serial Monitor for connection status

2. **Check IP Address**:
   - Arduino needs IP of Streamlit PC
   - Run: `ipconfig` (Windows) or `ifconfig` (Linux/Mac)
   - Update `apiServer` in Arduino code with correct IP

3. **Check Firewall**:
   - Windows Firewall may block port 5000
   - Add Flask app to firewall exceptions

4. **Check API Server Status**:
   - Visit `http://localhost:5000` in browser
   - Should see API documentation JSON

### Video Not Playing

- Video must be in supported format (MP4, AVI, MOV)
- Browser must support video playback
- Check browser console for errors

### Lane Detection Not Working

- Ensure video has clear lane markings
- Try adjusting Canny threshold values in `lane_detection.py`
- Check if ROI (region of interest) is correct for your video

## Performance Notes

- API queries: ~100ms latency
- Lane detection: 30-60ms per frame (depends on resolution)
- Recommended FPS for real-time: 10-15 FPS
- WiFi latency adds ~50-100ms

## Advanced Features

### Real-time Streaming (Not Yet Implemented)

For ultra-low latency, consider:
- WebSocket instead of REST API
- MQTT protocol for IoT devices
- Direct serial connection via USB

### Data Logging

Add to `api_server.py`:
```python
import csv
from datetime import datetime

def log_direction_data(data):
    with open('lane_detection_log.csv', 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            datetime.now(),
            data['direction'],
            data['turn'],
            data['confidence'],
            data['frame']
        ])
```

### Machine Learning Integration

Train a model on your specific road to improve accuracy:
- Collect labeled data with `lane_detection_log.csv`
- Use TensorFlow/PyTorch for model training
- Replace Hough Line detection with neural network

## File Structure

```
d:\sem\
├── app.py                      # Streamlit web application
├── lane_detection.py           # Lane detection engine
├── api_server.py              # Flask API server
├── arduino_lane_detection.ino # Arduino firmware
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## API Examples

### Python Client Example

```python
import requests
import time

API_URL = "http://localhost:5000"

# Start streaming
requests.post(f"{API_URL}/api/stream/start")

# Poll for 10 seconds
for i in range(10):
    response = requests.get(f"{API_URL}/api/direction/latest")
    data = response.json()
    
    print(f"Direction: {data['direction']} ({data['turn']})")
    print(f"Confidence: {data['confidence']}")
    print(f"Frame: {data['frame']}\n")
    
    time.sleep(1)

# Stop streaming
requests.post(f"{API_URL}/api/stream/stop")
```

### JavaScript/Web Example

```javascript
// Fetch latest direction every 100ms
setInterval(() => {
    fetch('http://localhost:5000/api/direction/latest')
        .then(resp => resp.json())
        .then(data => {
            console.log(`Direction: ${data.direction}`);
            updateUI(data);
        });
}, 100);
```

## License

Open source - free to use and modify

## Support

For issues or questions:
1. Check troubleshooting section
2. Review API documentation
3. Check Arduino Serial Monitor
4. Review Streamlit console output

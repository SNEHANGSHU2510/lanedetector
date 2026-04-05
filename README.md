# 🚗 Lane Detection with Real-Time Turn Guidance

A real-time lane detection system built with Streamlit and OpenCV that detects road lanes, provides turn direction guidance (LEFT, STRAIGHT, RIGHT), and streams direction data to Arduino vehicles via REST API at **24fps**.

## ✨ Features

### 🎥 Lane Detection
- **Advanced Computer Vision**: Uses Canny edge detection + Hough Line Transform
- **Slope-Based Lane Classification**: Separates left/right lanes by line slope
- **Turn Direction Stabilization**: Hysteresis-based majority voting prevents flickering
- **Real-time Processing**: Frame-by-frame analysis with visual overlays

### 📡 Cloud API Integration
- **REST API Server**: Flask-based direction data broker on port 5000
- **Real-time Data Streaming**: Sends direction codes to Arduino at 24fps
- **Non-blocking Threads**: API calls happen in background - doesn't slow down playback
- **CORS Enabled**: Cross-origin requests for Arduino HTTP clients

### 📹 Streamlit Web Interface
- **Video Upload & Processing**: Supports MP4, AVI, MOV, MKV formats
- **Real-time Playback Streaming**: 
  - ▶️ Stream Playback with Cloud Data (synced display + API calls at 24fps)
  - 📊 Stream All Frames (rapid batch streaming at 24fps)
  - 🎯 Send Current Frame (manual control)
- **Frame Navigation**: Slider to browse individual processed frames
- **Live Statistics**: Frame counts for STRAIGHT, LEFT, RIGHT turns

### 🤖 Arduino Integration
- WiFi-enabled MCU polls `/api/direction/latest` endpoint
- Direction codes: -1 (LEFT), 0 (STRAIGHT), 1 (RIGHT)
- Motor control functions for vehicle steering
- Real-time guidance without vehicle delay

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- OpenCV 4.12+
- Streamlit 1.47+
- Flask 3.1+
- Arduino with WiFi shield (for vehicle control)

### Installation

```bash
# Navigate to project directory
cd d:\sem

# Install Python dependencies
pip install -r requirements.txt

# Verify no syntax errors
python -m py_compile app.py api_server.py lane_detection.py
```

### Running the System

**Terminal 1 - Start API Server:**
```bash
python api_server.py
# Output: Running on http://localhost:5000
```

**Terminal 2 - Start Streamlit App:**
```bash
streamlit run app.py
# Output: Local URL: http://localhost:8502
```

**Browser:**
- Open http://localhost:8502 in your web browser
- Upload a driving video
- Enable "Send direction data to cloud" checkbox
- Click Process Video
- Click "▶️ Stream Playback with Cloud Data" to stream at 24fps

---

## 📊 Architecture

```
┌─────────────────────────────────────────────────────┐
│         Streamlit Web UI (Port 8502)                │
│  - Video Upload & Processing                        │
│  - Real-time Playback (24fps)                       │
│  - Direction Display & Statistics                   │
└──────────────┬──────────────────────────────────────┘
               │ HTTP POST (Background Threads)
               │ Direction Data at 24fps
               ▼
┌─────────────────────────────────────────────────────┐
│      Flask API Server (Port 5000)                   │
│  - Receives: POST /api/direction/update             │
│  - Serves: GET /api/direction/latest                │
│  - Logging: Request tracking & debugging            │
└──────────────┬──────────────────────────────────────┘
               │ HTTP GET (Polling every 100ms)
               │
               ▼
┌─────────────────────────────────────────────────────┐
│        Arduino Vehicle Controller                   │
│  - WiFi HTTP Client                                 │
│  - Motor control (PWM)                              │
│  - Real-time steering                               │
└─────────────────────────────────────────────────────┘
```

---

## 🎯 Usage Guide

### 1. Process Video
1. Upload a driving video (MP4, AVI, MOV, MKV)
2. Adjust "Turn Sensitivity" and "Confidence Threshold" if needed
3. Select processing speed (Slow/Medium/Fast)
4. Click **▶️ Process Video**
- Video is processed without sending to API
- Results stored in session state (persistent across button clicks)

### 2. Stream to API

**Option A: Stream Playback with Cloud Data** (Recommended)
```
- Shows frame display synchronized with API calls
- Maintains exactly 24fps for both video and API data
- Real FPS displayed during streaming
```

**Option B: Stream All Frames (Fast)**
```
- Rapid batch processing at 24fps
- Sends all frames without displaying each one
- Useful for testing and benchmarking
```

**Option C: Send Current Frame**
```
- Manually select frame from slider
- Click button to send single frame to API
- Good for testing individual frames
```

### 3. Monitor Direction Data
- **API Health Check**: Click "🧪 Test API Connection" to verify server
- **Live Stats**: Shows sent/failed frames and actual FPS achieved
- **Stream Status**: Check cloud status panel for current direction

### 4. Download Results
- Download processed video file
- Download results summary (text file with turn statistics)

---

## 🔌 API Endpoints

### GET `/api/direction/latest`
Returns the current direction code
```json
{
  "direction": -1,
  "turn": "TURN LEFT",
  "confidence": 0.9,
  "frame": 123,
  "timestamp": "2026-04-04T20:18:00.000"
}
```

### POST `/api/direction/update`
Receive direction update from Streamlit
```json
Request:
{
  "turn_direction": "TURN LEFT",
  "direction_code": -1,
  "confidence": 0.9,
  "frame": 123,
  "timestamp": "2026-04-04T20:18:00.000"
}

Response:
{
  "status": "success",
  "direction_code": -1,
  "message": "Direction updated: TURN LEFT (-1)"
}
```

### GET `/api/stream/status`
Get current streaming status
```json
{
  "active": true,
  "queued_frames": 45,
  "current_direction": {...}
}
```

### GET `/api/health`
Health check endpoint
```json
{
  "status": "ok"
}
```

---

## 🛠️ Lane Detection Algorithm

### 1. **Edge Detection** (Canny)
- Converts frame to grayscale
- Applies Gaussian blur to reduce noise
- Canny edge detection with thresholds

### 2. **Region of Interest (ROI)**
- Trapezoid mask over road area (lower half of frame)
- Focuses processing on actual driving lane

### 3. **Line Detection** (Hough)
- Detects line segments in ROI
- Filters by slope and position

### 4. **Slope-Based Classification**
- **Left Lane**: Slope < -0.5 (negative slope)
- **Right Lane**: Slope > 0.5 (positive slope)
- Average slopes and intercepts for stability

### 5. **Turn Direction Calculation**
- Compare lane positions
- Determine if vehicle should go LEFT, RIGHT, or STRAIGHT

### 6. **Stabilization** (Hysteresis)
- Maintains 10-frame history
- Majority voting on last 5 frames
- 3-frame confirmation threshold before direction change
- Prevents flickering from noise

---

## 📋 File Structure

```
d:\sem\
├── app.py                    # Main Streamlit web application
├── api_server.py             # Flask REST API server
├── lane_detection.py         # Computer vision engine
├── arduino_lane_detection.ino # Arduino firmware
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🔧 Configuration

### Environment Variables
- `API_URL` - API server address (default: http://localhost:5000)
- `STREAMLIT_PORT` - Web UI port (default: 8502)

### Tuning Parameters (in `lane_detection.py`)
- **Canny Thresholds**: Edge detection sensitivity
- **Hough Parameters**: Line detection parameters
- **Slope Thresholds**: Lane classification boundaries
- **History Length**: Turn direction smoothing window

---

## ⚡ Performance

| Metric | Value |
|--------|-------|
| Video Processing | Real-time (24fps) |
| API Data Streaming | 24fps (non-blocking) |
| Video Display FPS | 24fps (accurate) |
| API Call Timeout | 0.5s |
| Frame Resolution | 640x480 |
| Supported Video FPS | Any (normalized to 24fps output) |

---

## 🐛 Troubleshooting

### API Connection Fails
```
1. Check if api_server.py is running on port 5000
2. Click "🧪 Test API Connection" to verify
3. Check firewall settings
4. Verify "Send direction data to cloud" is enabled
```

### Video Won't Process
```
1. Try a different video format (MP4 works best)
2. Check video codec compatibility
3. Verify sufficient disk space for temporary files
4. Check OpenCV FFMPEG warnings for codec issues
```

### Low FPS During Streaming
```
1. Check CPU usage - may need faster processor
2. Disable other applications
3. Try "Stream All Frames (Fast)" for benchmarking
4. Reduce video resolution in lane_detection.py
```

### Arduino Not Receiving Data
```
1. Verify WiFi connection on Arduino
2. Check API server is running and accessible
3. Monitor API logs: GET requests should show in output
4. Verify direction_codes (-1, 0, 1) are correct
5. Check Arduino serial output for HTTP GET requests
```

---

## 📚 Dependencies

See `requirements.txt`:
- streamlit (1.47.1) - Web framework
- opencv-python (4.12.0.88) - Computer vision
- numpy (2.2.6) - Numerical computing
- flask (3.1.2) - REST API
- flask-cors (6.0.1) - CORS support
- requests (2.31.0) - HTTP client

---

## 📝 Arduino Example Code

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

const char* ssid = "YOUR_SSID";
const char* password = "YOUR_PASSWORD";
const char* apiUrl = "http://192.168.1.YOUR_PC:5000/api/direction/latest";

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected!");
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(apiUrl);
    
    int httpCode = http.GET();
    if (httpCode == 200) {
      String payload = http.getString();
      
      StaticJsonDocument<200> doc;
      deserializeJson(doc, payload);
      
      int direction = doc["direction"];
      
      if (direction == -1) {
        turnLeft();
      } else if (direction == 1) {
        turnRight();
      } else {
        goStraight();
      }
      
      Serial.println("Direction: " + String(direction));
    }
    http.end();
  }
  
  delay(100); // Poll every 100ms
}
```

---

## 🎓 How It Works - Full Flow

### Video Processing Pipeline
1. User uploads video to Streamlit
2. Video read frame-by-frame
3. Each frame resized to 640x480
4. Lane detection algorithm processes frame
5. Direction determined (LEFT/STRAIGHT/RIGHT)
6. Direction stabilized using hysteresis
7. Frame stored in session state
8. Output video created with overlays

### Real-Time Streaming (24fps)
1. User clicks "▶️ Stream Playback with Cloud Data"
2. For each frame:
   - Display frame on screen
   - Launch background thread to send API data
   - Sleep remaining time to maintain 24fps
   - Next frame processed
3. Background threads send HTTP POST to API
4. API receives and stores current direction
5. Arduino polls `/api/direction/latest` every 100ms
6. Arduino receives latest direction code
7. Vehicle motor controllers adjust steering

---

## 📞 Support

For issues or questions:
1. Check Troubleshooting section
2. Verify all dependencies installed
3. Run syntax check: `python -m py_compile *.py`
4. Check API server logs for errors
5. Monitor browser console for Streamlit errors

---

## 📄 License

This project is provided as-is for educational and research purposes.

---

## 🎯 Future Improvements

- [ ] Multi-vehicle support (multiple direction streams)
- [ ] Kalman filtering for smoother direction estimation
- [ ] GPU acceleration for faster processing
- [ ] Real-time performance metrics dashboard
- [ ] Video recording with embedded direction data
- [ ] MQTT support for IoT platforms
- [ ] Mobile app for direction viewing
- [ ] Machine learning-based turn prediction

---

**Created:** April 4, 2026  
**Status:** ✅ Production Ready  
**Version:** 1.0.0

## Features
✨ **Lane Detection** - Detects road lanes using Hough Line Transform
🚗 **Turn Guidance** - Provides real-time turn direction (LEFT, RIGHT, STRAIGHT)
📊 **Confidence Scoring** - Confidence level for each frame's detection
🎬 **Video Processing** - Handles multiple video formats (MP4, AVI, MOV, MKV)
🎚️ **Adjustable Parameters** - Fine-tune sensitivity and confidence thresholds
📥 **Results Download** - Export detection summary

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Navigate to the project directory:**
```bash
cd d:\sem
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv
.\venv\Scripts\activate  # On Windows
# or
source venv/bin/activate  # On macOS/Linux
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit application:
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Steps:
1. Upload a video file using the sidebar file uploader
2. Adjust lane detection sensitivity and confidence threshold
3. Click "Process Video" to analyze the video
4. View the results with frame-by-frame navigation
5. Download the detection summary

## How It Works

### Lane Detection Algorithm
- **Edge Detection**: Uses Canny edge detection to find lane boundaries
- **Region of Interest**: Focuses on the lower half of the frame (typical driving area)
- **Hough Line Transform**: Detects straight lane lines
- **Lane Separation**: Classifies lines as left or right lanes based on slope and position
- **Center Calculation**: Determines the center of the detected lanes

### Turn Direction Logic
- **Straight**: Lane center is within ±30 pixels of image center
- **Turn Left**: Lane center is >30 pixels to the left
- **Turn Right**: Lane center is >30 pixels to the right

The sensitivity can be adjusted via the "Turn Sensitivity" slider.

## File Structure
```
├── app.py                  # Main Streamlit application
├── lane_detection.py       # Lane detection module
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Parameters

### Lane Detection Settings (in `lane_detection.py`)
- **Gaussian Blur**: (5, 5) kernel for noise reduction
- **Canny Threshold**: 50-150 for edge detection
- **Hough Lines**:
  - threshold: 50 (lines must have 50 pixels)
  - minLineLength: 40 (minimum line length)
  - maxLineGap: 100 (maximum gap between line segments)

### Adjustable Parameters (UI)
- **Turn Sensitivity**: 10-100 pixels (controls when a turn is detected)
- **Confidence Threshold**: 0.0-1.0 (lower = more detections)
- **Processing Speed**: Skip frames to speed up processing

## Video Format Support
- MP4 (.mp4)
- AVI (.avi)
- MOV (.mov)
- MKV (.mkv)

## Troubleshooting

### Poor Lane Detection
- Ensure the video has clear lane markings
- Try adjusting the Canny threshold values in `lane_detection.py`
- Increase the "Slow" processing speed for better accuracy

### Video Won't Load
- Ensure the video file is in a supported format
- Check that the video file path is correct
- Try converting the video to MP4 format

### Performance Issues
- Use "Fast" processing speed to skip frames
- Reduce video resolution before uploading
- Run on a machine with adequate RAM

## Technical Details

### Dependencies
- **streamlit**: Web application framework
- **opencv-python**: Computer vision library
- **numpy**: Numerical computing
- **Pillow**: Image processing

### Color Scheme in Output
- **Green lines**: Detected lane boundaries
- **Blue dot**: Lane center position
- **Yellow circle**: Right lane reference
- **Green for STRAIGHT**, **Red for LEFT**, **Blue for RIGHT**

## Future Enhancements
- [ ] Multi-lane detection
- [ ] Road curve prediction
- [ ] Speed estimation
- [ ] Traffic sign recognition
- [ ] Real-time camera feed support
- [ ] Video output export
- [ ] Machine learning-based lane detection

## License
This project is open source and available for educational purposes.

## Author
Created with ❤️ using Streamlit and OpenCV

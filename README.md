<p align="center">
  <img src="assets/banner.png" alt="Lane Detection Banner" width="100%" />
</p>

<h1 align="center">🚗 Lane Detection & Real-Time Steering System</h1>

<p align="center">
  AI + Computer Vision + Embedded Systems 🚀
</p>

---

<p align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=for-the-badge&logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.12-green?style=for-the-badge&logo=opencv)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red?style=for-the-badge&logo=streamlit)
![Flask](https://img.shields.io/badge/Flask-API-black?style=for-the-badge&logo=flask)
![Arduino](https://img.shields.io/badge/Arduino-Hardware-teal?style=for-the-badge&logo=arduino)
![Status](https://img.shields.io/badge/Status-Production_Ready-brightgreen?style=for-the-badge)
![License](https://img.shields.io/badge/License-Educational-blueviolet?style=for-the-badge)

</p>

---

## ✨ Overview

A **real-time lane detection and steering system** built using **Streamlit, OpenCV, Flask, and Arduino**.  
It detects lanes, predicts steering direction, and controls a **physical servo motor in real-time**.

---

# 🧠 System Architecture

## 🌐 WiFi Mode (Cloud API)
```

Streamlit → Flask API → Arduino (WiFi)

```

## 🔌 Serial Mode (No WiFi) ⭐
```

Streamlit → serial_bridge.py → Arduino (USB)

````

---

# 🚀 Quick Start

## 🔧 Installation

```bash
pip install -r requirements.txt
````

---

## ▶️ Run System (WiFi Mode)

**Terminal 1**

```bash
python api_server.py
```

**Terminal 2**

```bash
streamlit run app.py
```

---

## 🔌 Run WITHOUT WiFi (Serial Mode)

**Terminal 1**

```bash
streamlit run app.py
```

**Terminal 2**

```bash
python serial_bridge.py
```

---

# 🔥 serial_bridge.py (No WiFi Mode)

This script connects your model output directly to Arduino via USB.

### 📌 What it does:

* Reads direction from API
* Converts direction → steering angle
* Sends angle to Arduino via serial

---

## 🔁 Direction Mapping

| Direction | Code | Angle |
| --------- | ---- | ----- |
| LEFT      | -1   | 60    |
| STRAIGHT  | 0    | 90    |
| RIGHT     | 1    | 120   |

---

## 📡 Serial Format

```
90\n
120\n
60\n
```

---

# 🤖 Arduino Integration

### Features:

* Servo motor steering
* LED indicators (LEFT / RIGHT / CENTER)
* Real-time response

---

# 🛠️ Lane Detection Algorithm

1. Grayscale conversion
2. Gaussian blur
3. Canny edge detection
4. ROI masking
5. Hough Line Transform
6. Slope-based lane classification
7. Direction calculation
8. Hysteresis stabilization

---

# 📊 Streamlit Dashboard

* 🎥 Video playback
* 🎮 Steering visualization
* 📈 Live stats
* 🔄 Direction updates

---

# 🔌 API Endpoints

### GET `/api/direction/latest`

```json
{
  "direction": -1,
  "turn": "TURN LEFT"
}
```

---

# ⚡ Performance

| Feature    | Value     |
| ---------- | --------- |
| FPS        | 24        |
| Resolution | 640x480   |
| Latency    | Low       |
| Mode       | Real-time |

---

# 🐛 Troubleshooting

### Arduino not responding

* Check COM port
* Close Serial Monitor
* Ensure newline (`\n`) is sent

### Servo not moving

* Check power supply
* Verify wiring

### API not working

* Ensure `api_server.py` is running
* Check port 5000

---

# 📁 Project Structure

```
├── app.py
├── api_server.py
├── serial_bridge.py   ⭐ (No WiFi Mode)
├── lane_detection.py
├── arduino_code.ino
├── requirements.txt
├── assets/
│   └── banner.png
└── README.md
```

---

# 🎯 Demo Flow

1. Upload video
2. Process video
3. Start streaming
4. Run serial bridge
5. Observe servo + LEDs

---

# 🚀 Future Improvements

* Deep learning lane detection (CNN)
* Webcam live driving
* Full car dashboard UI
* MQTT IoT integration
* Multi-vehicle system

---

# 🧠 How It Works (Viva Answer)

```
We detect lanes using OpenCV,
calculate lane center deviation,
convert it into steering angle,
and send it to Arduino via serial or API
to control a servo motor in real time.
```

---

# 📌 Status

✅ Production Ready
🔥 Demo Ready
🚀 Portfolio-Level Project

---

# ❤️ Credits

Built using:

* Streamlit
* OpenCV
* Flask
* Arduino

---

# ⭐ Final Note

This project supports:

| Mode   | Description                              |
| ------ | ---------------------------------------- |
| WiFi   | Cloud-based IoT system                   |
| Serial | Direct USB control (faster, no internet) |

```


import requests
import serial
import time

ser = serial.Serial('COM9', 9600)
time.sleep(2)

API_URL = "http://127.0.0.1:5000/api/direction/latest"

prev_angle = None

while True:
    try:
        response = requests.get(API_URL, timeout=0.2)
        data = response.json()

        direction = data["direction"]

        # 🎯 Mapping (wide + clear)
        if direction == -1:
            angle = 40
        elif direction == 1:
            angle = 140
        else:
            angle = 90

        # 🚀 SEND ONLY IF CHANGED
        if angle != prev_angle:
            ser.write((str(angle) + '\n').encode())
            print(f"Sent → Direction: {direction}, Angle: {angle}")
            prev_angle = angle

    except Exception as e:
        print("Error:", e)

    time.sleep(0.05)  # faster but stable
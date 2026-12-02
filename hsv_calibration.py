"""
HSV Calibration - Simple
- Trackbar HSV + Save (JSON)
- 3 windows: Original | Mask | Result
- Bounding box + centroid di tengah bounding box (Result)
- OpenCV 4.5+ / 5.x compatible
- JSON disimpan di folder file .py
"""

import cv2
import json
import os
import time
import numpy as np

# JSON selalu di folder file .py ini
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(SCRIPT_DIR, "hsv_calibration.json")

DEFAULT = {"h_min": 0, "h_max": 179, "s_min": 0, "s_max": 255, "v_min": 0, "v_max": 255}


def load():
    """Load HSV values from JSON, pastikan selalu return dict"""
    if os.path.exists(CONFIG):
        try:
            with open(CONFIG) as f:
                data = json.load(f)
            # Pastikan data adalah dict
            if isinstance(data, dict):
                return data
            print("⚠️ JSON format salah, gunakan default")
        except Exception as e:
            print(f"⚠️ Error baca JSON: {e}, gunakan default")
    return DEFAULT.copy()


def save(hsv):
    with open(CONFIG, "w") as f:
        json.dump(hsv, f, indent=2)
    print("💾 Saved ke", CONFIG)


hsv = load()

cv2.namedWindow("Calibration")
for name, key, mx in [
    ("H Min", "h_min", 179),
    ("H Max", "h_max", 179),
    ("S Min", "s_min", 255),
    ("S Max", "s_max", 255),
    ("V Min", "v_min", 255),
    ("V Max", "v_max", 255),
]:
    cv2.createTrackbar(name, "Calibration", hsv[key], mx, lambda _: None)

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Tidak ada camera"); exit()

TARGET_W, TARGET_H = 480, 360
for window, x in (("Original", 0), ("Mask", TARGET_W), ("Result", TARGET_W * 2)):
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window, TARGET_W, TARGET_H)
    cv2.moveWindow(window, x, 0)

print("Controls: s=save  r=reset  q=quit")

# FPS pakai EMA (smooth, update tiap frame)
fps = 0.0
prev_time = time.perf_counter()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h = {
        "h_min": cv2.getTrackbarPos("H Min", "Calibration"),
        "h_max": cv2.getTrackbarPos("H Max", "Calibration"),
        "s_min": cv2.getTrackbarPos("S Min", "Calibration"),
        "s_max": cv2.getTrackbarPos("S Max", "Calibration"),
        "v_min": cv2.getTrackbarPos("V Min", "Calibration"),
        "v_max": cv2.getTrackbarPos("V Max", "Calibration"),
    }

    small = cv2.resize(frame, (TARGET_W, TARGET_H))

    hsv_f = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(
        hsv_f,
        np.array([h["h_min"], h["s_min"], h["v_min"]]),
        np.array([h["h_max"], h["s_max"], h["v_max"]]),
    )
    result = cv2.bitwise_and(small, small, mask=mask)

    # Centroid + bounding box (di Original dan Result)
    cnts = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = cnts[0] if len(cnts) == 2 else cnts[1]
    if cnts:
        c = max(cnts, key=cv2.contourArea)
        if cv2.contourArea(c) > 500:
            x, y, w, h_bb = cv2.boundingRect(c)
            # Bounding box di Original dan Result
            cv2.rectangle(small, (x, y), (x + w, y + h_bb), (0, 255, 0), 2)
            cv2.rectangle(result, (x, y), (x + w, y + h_bb), (0, 255, 0), 2)
            # Centroid di tengah bounding box di Original dan Result
            cx, cy = x + w // 2, y + h_bb // 2
            cv2.circle(small, (cx, cy), 8, (0, 255, 0), -1)
            cv2.circle(result, (cx, cy), 8, (0, 255, 0), -1)
            cv2.putText(small, f"({cx},{cy})", (cx + 15, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            cv2.putText(result, f"({cx},{cy})", (cx + 15, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # FPS real-time: ukur interval frame-to-frame (kamera + proses)
    now = time.perf_counter()
    dt = now - prev_time
    prev_time = now
    if dt > 0:
        inst_fps = 1.0 / dt
        fps = 0.9 * fps + 0.1 * inst_fps  # EMA alpha=0.1

    cv2.putText(small, f"FPS: {fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    cv2.imshow("Original", small)
    cv2.imshow("Mask", mask)
    cv2.imshow("Result", result)

    k = cv2.waitKey(1) & 0xFF
    if k == ord("q"):
        break
    elif k == ord("s"):
        save(h)
        hsv = h
    elif k == ord("r"):
        hsv = DEFAULT.copy()
        for name, key, mx in [
            ("H Min", "h_min", 179),
            ("H Max", "h_max", 179),
            ("S Min", "s_min", 255),
            ("S Max", "s_max", 255),
            ("V Min", "v_min", 255),
            ("V Max", "v_max", 255),
        ]:
            cv2.setTrackbarPos(name, "Calibration", hsv[key])

cap.release()
cv2.destroyAllWindows()
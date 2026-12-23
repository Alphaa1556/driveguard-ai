import argparse
import time
from collections import deque

import cv2

from road_perception.detector import RoadDetector
from road_perception.ahead_zone import AheadZone

parser = argparse.ArgumentParser()
parser.add_argument("--source", default="data/dashcam.mp4")
parser.add_argument("--model", default="yolov8n.pt")
parser.add_argument("--every", type=int, default=3)
parser.add_argument("--near-ratio", type=float, default=0.35)
args = parser.parse_args()

source = int(args.source) if args.source.isdigit() else args.source
cap = cv2.VideoCapture(source)
if not cap.isOpened():
    raise SystemExit(f"Could not open source: {args.source}")

detector = RoadDetector(model_name=args.model, every_n=args.every)
zone = AheadZone(near_ratio=args.near_ratio)

frame_times = deque(maxlen=30)
prev = time.time()
while True:
    ok, frame = cap.read()
    if not ok:
        break

    h, w = frame.shape[:2]
    frame = cv2.resize(frame, (640, int(h * 640 / w)))
    h, w = frame.shape[:2]

    detections = detector.process(frame)
    state = zone.evaluate(detections, w, h)

    for d in detections:
        color = (0, 0, 255) if d is state.nearest and state.object_near else (0, 255, 0)
        cv2.rectangle(frame, (d.x1, d.y1), (d.x2, d.y2), color, 2)
        cv2.putText(frame, f"{d.label} {d.confidence:.2f}",
                    (d.x1, max(d.y1 - 6, 14)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    zx1, zy1, zx2, zy2 = state.zone
    cv2.rectangle(frame, (zx1, zy1), (zx2, zy2 - 1), (255, 255, 0), 2)

    banner = (0, 0, 255) if state.object_near else (0, 160, 0)
    text = "OBJECT_NEAR" if state.object_near else "ROAD CLEAR"
    cv2.rectangle(frame, (0, 0), (w, 40), banner, -1)
    cv2.putText(frame, f"{text}   nearest {state.nearest_height_ratio:.2f}",
                (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    now = time.time()
    frame_times.append(now - prev)
    prev = now
    fps = len(frame_times) / max(sum(frame_times), 1e-6)
    cv2.putText(frame, f"FPS {fps:.0f}", (w - 100, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("DriveGuard - ahead zone", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
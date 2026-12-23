from collections import deque
import argparse
import time

import cv2

from road_perception.detector import RoadDetector

parser = argparse.ArgumentParser()
parser.add_argument("--source", default="data/dashcam.mp4",
                    help="video path or camera index")
parser.add_argument("--model", default="yolov8n.pt")
parser.add_argument("--every", type=int, default=3,
                    help="run detection on every Nth frame")
args = parser.parse_args()

source = int(args.source) if args.source.isdigit() else args.source
cap = cv2.VideoCapture(source)
if not cap.isOpened():
    raise SystemExit(f"Could not open source: {args.source}")

detector = RoadDetector(model_name=args.model, every_n=args.every)

frame_times = deque(maxlen=30)
prev = time.time()
while True:
    ok, frame = cap.read()
    if not ok:
        break

    h, w = frame.shape[:2]
    frame = cv2.resize(frame, (640, int(h * 640 / w)))

    for d in detector.process(frame):
        cv2.rectangle(frame, (d.x1, d.y1), (d.x2, d.y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{d.label} {d.confidence:.2f}",
                    (d.x1, max(d.y1 - 6, 14)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    now = time.time()
    frame_times.append(now - prev)
    prev = now
    fps = len(frame_times) / max(sum(frame_times), 1e-6)
    cv2.putText(frame, f"FPS {fps:.1f}  every {args.every}  {args.model}",
                (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

    cv2.imshow("DriveGuard - road detector", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
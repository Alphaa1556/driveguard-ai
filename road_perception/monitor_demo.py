import argparse

import cv2

from road_perception.monitor import RoadMonitor

parser = argparse.ArgumentParser()
parser.add_argument("--source", default="data/dashcam.mp4")
args = parser.parse_args()

source = int(args.source) if args.source.isdigit() else args.source
cap = cv2.VideoCapture(source)
if not cap.isOpened():
    raise SystemExit(f"Could not open source: {args.source}")

monitor = RoadMonitor()

while True:
    ok, frame = cap.read()
    if not ok:
        break

    h, w = frame.shape[:2]
    frame = cv2.resize(frame, (640, int(h * 640 / w)))
    state = monitor.process(frame)

    for d in state.detections:
        cv2.rectangle(frame, (d.x1, d.y1), (d.x2, d.y2), (0, 255, 0), 2)
    zx1, zy1, zx2, zy2 = state.zone
    cv2.rectangle(frame, (zx1, zy1), (zx2, zy2 - 1), (255, 255, 0), 2)

    color = (0, 0, 255) if state.object_near else (0, 160, 0)
    cv2.rectangle(frame, (0, 0), (frame.shape[1], 40), color, -1)
    label = "OBJECT_NEAR" if state.object_near else "ROAD CLEAR"
    cv2.putText(frame, f"{label}   nearest {state.nearest_height_ratio:.2f}",
                (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("DriveGuard - road monitor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
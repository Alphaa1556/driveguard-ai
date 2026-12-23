import sys
import time

import cv2
from ultralytics import YOLO

VIDEO = sys.argv[1] if len(sys.argv) > 1 else "data/dashcam.mp4"

# COCO class ids: person, bicycle, car, motorcycle, bus, truck
CLASSES = [0, 1, 2, 3, 5, 7]

model = YOLO("yolov8s.pt")   # small pretrained model, downloads on first run

cap = cv2.VideoCapture(VIDEO)
if not cap.isOpened():
    raise SystemExit(f"Could not open video: {VIDEO}")

prev = time.time()
while True:
    ok, frame = cap.read()
    if not ok:
        break   # end of video

    # shrink to 960 px wide so detection stays fast on a laptop CPU
    h, w = frame.shape[:2]
    frame = cv2.resize(frame, (960, int(h * 960 / w)))

    result = model.predict(frame, classes=CLASSES, conf=0.4, imgsz=960, verbose=False)[0]

    for box in result.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        name = model.names[int(box.cls[0])]
        conf = float(box.conf[0])
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{name} {conf:.2f}", (x1, max(y1 - 6, 14)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    now = time.time()
    fps = 1.0 / max(now - prev, 1e-6)
    prev = now
    cv2.putText(frame, f"FPS {fps:.1f}", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    cv2.imshow("DriveGuard - road detection test", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
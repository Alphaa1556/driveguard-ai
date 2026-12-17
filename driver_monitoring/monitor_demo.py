import cv2

from driver_monitoring.monitor import DriverMonitor
from driver_monitoring.ear import RIGHT_EYE, LEFT_EYE

monitor = DriverMonitor()

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    raise SystemExit("Could not open the camera. Try index 1.")

while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]
    state = monitor.process(frame)

    if state.landmarks is not None:
        for i in RIGHT_EYE + LEFT_EYE:
            lm = state.landmarks[i]
            cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 2, (0, 255, 0), -1)

    flags = []
    if state.drowsy:
        flags.append("DROWSY")
    if state.distracted:
        flags.append("DISTRACTED")

    color = (0, 0, 255) if flags else (0, 160, 0)
    cv2.rectangle(frame, (0, 0), (w, 80), color, -1)
    cv2.putText(frame, " + ".join(flags) if flags else "DRIVER OK",
                (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

    ear_text = f"{state.ear:.2f}" if state.ear is not None else "--"
    turn_text = f"{state.turn_ratio:.2f}" if state.turn_ratio is not None else "--"
    cv2.putText(frame, f"EAR {ear_text}   turn {turn_text}   "
                       f"closed {state.eyes_closed_s:.1f}s   away {state.away_s:.1f}s",
                (15, 66), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    cv2.imshow("DriveGuard - driver monitor", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

monitor.close()
cap.release()
cv2.destroyAllWindows()
import cv2
import mediapipe as mp

from head_pose import head_turn_ratio, NOSE_TIP, LEFT_CHEEK, RIGHT_CHEEK
from distraction import DistractionDetector

mp_face_mesh = mp.solutions.face_mesh
detector = DistractionDetector(low=0.28, high=0.58, seconds=2.0)

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    raise SystemExit("Could not open the camera. Try index 1.")

with mp_face_mesh.FaceMesh(max_num_faces=1,
                           refine_landmarks=True,
                           min_detection_confidence=0.5,
                           min_tracking_confidence=0.5) as face_mesh:
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]
        results = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        ratio = None
        if results.multi_face_landmarks:
            lm = results.multi_face_landmarks[0].landmark
            ratio = head_turn_ratio(lm)
            for i in (NOSE_TIP, LEFT_CHEEK, RIGHT_CHEEK):
                cv2.circle(frame, (int(lm[i].x * w), int(lm[i].y * h)),
                           4, (0, 255, 0), -1)

        away_for, distracted = detector.update(ratio)

        color = (0, 0, 255) if distracted else (0, 160, 0)
        cv2.rectangle(frame, (0, 0), (w, 50), color, -1)
        status = "DISTRACTED" if distracted else "FOCUSED"
        ratio_text = f"{ratio:.2f}" if ratio is not None else "--"
        cv2.putText(frame, f"{status}   turn {ratio_text}   away {away_for:.1f}s",
                    (15, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        cv2.imshow("DriveGuard - distraction test", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()
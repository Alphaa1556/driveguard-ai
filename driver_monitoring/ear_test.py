import cv2
import mediapipe as mp

from ear import average_ear, RIGHT_EYE, LEFT_EYE

mp_face_mesh = mp.solutions.face_mesh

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

        text = "No face"
        if results.multi_face_landmarks:
            lm = results.multi_face_landmarks[0].landmark
            ear = average_ear(lm, w, h)
            text = f"EAR: {ear:.2f}"
            for i in RIGHT_EYE + LEFT_EYE:
                cv2.circle(frame, (int(lm[i].x * w), int(lm[i].y * h)),
                           2, (0, 255, 0), -1)

        cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 255), 2)
        cv2.imshow("DriveGuard - EAR test", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()
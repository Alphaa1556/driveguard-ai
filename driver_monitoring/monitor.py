from dataclasses import dataclass
from typing import Any

import cv2
import mediapipe as mp

from driver_monitoring.ear import average_ear
from driver_monitoring.head_pose import head_turn_ratio
from driver_monitoring.drowsiness import DrowsinessDetector
from driver_monitoring.distraction import DistractionDetector


@dataclass
class DriverState:
    face_found: bool
    ear: float | None
    turn_ratio: float | None
    eyes_closed_s: float
    away_s: float
    drowsy: bool
    distracted: bool
    landmarks: Any = None   # kept so callers can draw on the face if they want


class DriverMonitor:
    """Takes a camera frame, returns the driver's current state."""

    def __init__(self, ear_threshold=0.20, closed_seconds=1.5,
                 turn_low=0.28, turn_high=0.58, away_seconds=2.0):
        self._face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5)
        self._drowsiness = DrowsinessDetector(ear_threshold, closed_seconds)
        self._distraction = DistractionDetector(turn_low, turn_high, away_seconds)

    def process(self, frame):
        """frame is a BGR image from OpenCV. Returns a DriverState."""
        h, w = frame.shape[:2]
        results = self._face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        ear = None
        turn = None
        landmarks = None
        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0].landmark
            ear = average_ear(landmarks, w, h)
            turn = head_turn_ratio(landmarks)

        closed_s, drowsy = self._drowsiness.update(ear)
        away_s, distracted = self._distraction.update(turn)

        return DriverState(
            face_found=landmarks is not None,
            ear=ear,
            turn_ratio=turn,
            eyes_closed_s=closed_s,
            away_s=away_s,
            drowsy=drowsy,
            distracted=distracted,
            landmarks=landmarks,
        )

    def close(self):
        self._face_mesh.close()
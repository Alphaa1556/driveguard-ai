from road_perception.detector import RoadDetector
from road_perception.ahead_zone import AheadZone, RoadState


class RoadMonitor:
    """Takes a road camera frame, returns the road state."""

    def __init__(self, model_name="yolov8n.pt", every_n=3, near_ratio=0.35):
        self._detector = RoadDetector(model_name=model_name, every_n=every_n)
        self._zone = AheadZone(near_ratio=near_ratio)

    def process(self, frame) -> RoadState:
        """frame is a BGR image from OpenCV. Coordinates in the result are
        pixels of that same frame."""
        h, w = frame.shape[:2]
        detections = self._detector.process(frame)
        return self._zone.evaluate(detections, w, h)
from dataclasses import dataclass

from ultralytics import YOLO

# COCO class ids: person, bicycle, car, motorcycle, bus, truck
ROAD_CLASSES = [0, 1, 2, 3, 5, 7]


@dataclass
class Detection:
    label: str
    confidence: float
    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def height(self):
        return self.y2 - self.y1


class RoadDetector:
    """Runs YOLO on road frames. Detects on every Nth frame and reuses the
    last result in between, to keep the pipeline fast."""

    def __init__(self, model_name="yolov8n.pt", imgsz=640, conf=0.4, every_n=3):
        self._model = YOLO(model_name)
        self.imgsz = imgsz
        self.conf = conf
        self.every_n = every_n
        self._frame_count = 0
        self._last = []

    def process(self, frame):
        """frame is a BGR image. Returns a list of Detection in pixel coordinates."""
        if self._frame_count % self.every_n == 0:
            result = self._model.predict(frame, classes=ROAD_CLASSES,
                                         conf=self.conf, imgsz=self.imgsz,
                                         verbose=False)[0]
            self._last = [
                Detection(
                    label=result.names[int(box.cls[0])],
                    confidence=float(box.conf[0]),
                    x1=int(box.xyxy[0][0]), y1=int(box.xyxy[0][1]),
                    x2=int(box.xyxy[0][2]), y2=int(box.xyxy[0][3]),
                )
                for box in result.boxes
            ]
        self._frame_count += 1
        return self._last
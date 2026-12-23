from dataclasses import dataclass, field


@dataclass
class RoadState:
    object_near: bool
    nearest: object | None        # the Detection that triggered, or None
    nearest_height_ratio: float   # box height / frame height, 0 if none in zone
    zone: tuple                   # (x1, y1, x2, y2) in pixels
    detections: list = field(default_factory=list)   # everything detected


class AheadZone:
    """A box in front of the vehicle. A detection inside it that is tall
    enough in the frame (so, close) counts as OBJECT_NEAR."""

    def __init__(self, x_min=0.30, x_max=0.70, y_min=0.30, near_ratio=0.35):
        self.x_min = x_min          # zone spans the central 40% of the width
        self.x_max = x_max
        self.y_min = y_min          # and the lower 70% of the height
        self.near_ratio = near_ratio

    def evaluate(self, detections, frame_w, frame_h):
        zone = (int(self.x_min * frame_w), int(self.y_min * frame_h),
                int(self.x_max * frame_w), frame_h)

        nearest = None
        best_ratio = 0.0
        for d in detections:
            center_x = (d.x1 + d.x2) / 2
            in_zone = (zone[0] <= center_x <= zone[2]) and (d.y2 >= zone[1])
            if not in_zone:
                continue
            ratio = d.height / frame_h
            if ratio > best_ratio:
                best_ratio = ratio
                nearest = d

                return RoadState(
            object_near=best_ratio >= self.near_ratio,
            nearest=nearest,
            nearest_height_ratio=best_ratio,
            zone=zone,
            detections=list(detections),
        )
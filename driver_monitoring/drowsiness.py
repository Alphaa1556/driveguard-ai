import time


class DrowsinessDetector:
    """Flags drowsiness when EAR stays below a threshold for a set time."""

    def __init__(self, ear_threshold=0.20, closed_seconds=1.5):
        self.ear_threshold = ear_threshold
        self.closed_seconds = closed_seconds
        self._closed_since = None

    def update(self, ear, now=None):
        """ear is a float, or None if no face was found.
        Returns (eyes_closed_for_seconds, is_drowsy)."""
        now = time.monotonic() if now is None else now

        if ear is not None and ear < self.ear_threshold:
            if self._closed_since is None:
                self._closed_since = now          # eyes just closed
            closed_for = now - self._closed_since
        else:
            self._closed_since = None             # eyes open (or no face): reset
            closed_for = 0.0

        return closed_for, closed_for >= self.closed_seconds
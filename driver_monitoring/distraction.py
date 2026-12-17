import time


class DistractionDetector:
    """Flags distraction when the head stays turned away (or the face is
    missing) for a set time."""

    def __init__(self, low=0.28, high=0.58, seconds=2.0):
        self.low = low
        self.high = high
        self.seconds = seconds
        self._away_since = None

    def update(self, ratio, now=None):
        """ratio is a float, or None if no face was found.
        Returns (looking_away_for_seconds, is_distracted)."""
        now = time.monotonic() if now is None else now

        looking_away = ratio is None or ratio < self.low or ratio > self.high

        if looking_away:
            if self._away_since is None:
                self._away_since = now
            away_for = now - self._away_since
        else:
            self._away_since = None
            away_for = 0.0

        return away_for, away_for >= self.seconds
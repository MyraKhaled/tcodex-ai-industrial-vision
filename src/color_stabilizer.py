"""
Color Stabilizer - Tcodex Internship Project
Smooths out flickering detections by requiring a clear majority among the
last N frames before changing the displayed color. This filters out
single-frame false positives (e.g. a stray large box on the background)
and avoids the light color flipping every frame.
"""

from collections import deque, Counter


class ColorStabilizer:
    def __init__(self, buffer_size=15, agreement_threshold=0.6):
        self.buffer = deque(maxlen=buffer_size)
        self.agreement_threshold = agreement_threshold
        self.stable_color = None

    def update(self, new_reading):
        """Feed in the latest raw detection (can be None). Returns the
        current STABLE color, which only changes when a clear majority of
        the recent buffer agrees on a new color."""
        self.buffer.append(new_reading)

        counts = Counter(self.buffer)
        most_common_color, count = counts.most_common(1)[0]

        if most_common_color is not None and count / len(self.buffer) >= self.agreement_threshold:
            self.stable_color = most_common_color

        return self.stable_color
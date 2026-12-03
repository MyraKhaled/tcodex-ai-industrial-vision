from collections import deque, Counter


class ColorStabilizer:
    def __init__(self, buffer_size=15, agreement_threshold=0.6, none_reset_frames=30):
        self.buffer = deque(maxlen=buffer_size)
        self.agreement_threshold = agreement_threshold
        self.none_reset_frames = none_reset_frames
        self.stable_color = None
        self._none_streak = 0

    def update(self, new_reading):
        """Feed in the latest raw detection (can be None). Returns the
        current STABLE color, which only changes when a clear majority of
        the recent buffer agrees on a new color, and goes back to None
        after a long enough run of frames with no detection."""
        self.buffer.append(new_reading)

        if new_reading is None:
            self._none_streak += 1
        else:
            self._none_streak = 0

        if self._none_streak >= self.none_reset_frames:
            self.stable_color = None
            return None

        counts = Counter(self.buffer)
        most_common_color, count = counts.most_common(1)[0]

        if most_common_color is not None and count / len(self.buffer) >= self.agreement_threshold:
            self.stable_color = most_common_color

        return self.stable_color
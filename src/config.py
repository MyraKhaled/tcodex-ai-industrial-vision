# ---- Model paths (relative to src/) ----
STACKLIGHT_MODEL_PATH = "../models/stacklightBest.pt"
GAUGE_MODEL_PATH = "../models/gaugeBest.pt"

MACHINE_ID = "machine-01"

#Camera
CAMERA_INDEX = 0
CONFIDENCE_THRESHOLD = 0.25

# ---- Gauge calibration ----
# PLACEHOLDER values - must be replaced with real calibration once an
# actual Tcodex gauge is available (see Chapter 2, Section 2.4.2 in the report)
ANGLE_MIN = -135
ANGLE_MAX = 135
VALUE_MIN = 0
VALUE_MAX = 100

# Gauge "normal" operating range, used to compute the gauge severity score
GAUGE_NORMAL_MIN = 0
GAUGE_NORMAL_MAX = 70

# ---- Performance ----
# Gauge model is heavier (2 keypoints) than stack light (1 classification),
# so it's checked less frequently to keep the camera loop responsive.
GAUGE_CHECK_INTERVAL = 5  # check gauge every N frames

# ---- Fusion weights ----
# Light is weighted higher since it's the indicator operators already rely
# on today (see Chapter 2 justification).
WEIGHT_LIGHT = 0.6
WEIGHT_GAUGE = 0.4
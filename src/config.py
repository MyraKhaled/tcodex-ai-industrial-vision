# ---- Model paths (relative to src/) ----
STACKLIGHT_MODEL_PATH = "../models/stacklightBest.pt"
GAUGE_MODEL_PATH = "../models/gaugeBest.pt"

MACHINE_ID = "machine-01"

#Camera
CAMERA_INDEX = 0
CONFIDENCE_THRESHOLD = 0.25

# ---- Gauge calibration ----

ANGLE_MIN = -135
ANGLE_MAX = 135
VALUE_MIN = 0
VALUE_MAX = 100

GAUGE_NORMAL_MIN = 0
GAUGE_NORMAL_MAX = 70

GAUGE_CHECK_INTERVAL = 5  # check gauge every N frames

# ---- Fusion weights ----
WEIGHT_LIGHT = 0.6
WEIGHT_GAUGE = 0.4
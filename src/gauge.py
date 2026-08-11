"""
Gauge Detection - Tcodex Internship Project
Detects the gauge's Center and Needle points from a camera frame, computes
the needle angle, maps it to a physical value, and converts that value to
a severity score (0-100).

Note: the "Center" class is detected unreliably by the model (low
confidence). Since the "Gauge" class (the full dial bounding box) is
detected much more reliably, we use the center of that bounding box as a
geometric approximation of the needle's pivot point whenever the "Center"
class itself is not confidently detected.
"""

import math


def detect_gauge_points(model, image, conf=0.25, verbose=True):
    """Runs the gauge model and extracts Center and Needle coordinates.
    'image' can be a file path OR a live camera frame (numpy array) -
    YOLO accepts both transparently."""
    results = model(image, conf=conf, verbose=False)
    names = model.names
    center_point = None
    needle_point = None
    gauge_box_center = None

    for box in results[0].boxes:
        cls_name = names[int(box.cls[0])]
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        conf_score = float(box.conf[0])
        if verbose:
            print(f"  Gauge model detected: {cls_name} at ({cx:.1f}, {cy:.1f}), confidence={conf_score:.2f}")
        if cls_name == 'Center':
            center_point = (cx, cy)
        elif cls_name == 'Needle':
            needle_point = (cx, cy)
        elif cls_name == 'Gauge':
            gauge_box_center = (cx, cy)

    # Fallback: the "Center" class is detected unreliably (low confidence).
    # The "Gauge" box (the whole dial) is detected much more reliably, and
    # its bounding-box center is a good geometric approximation of the
    # needle's pivot point, so we use it when "Center" itself is missing.
    if center_point is None and gauge_box_center is not None:
        center_point = gauge_box_center

    return center_point, needle_point, results


def compute_angle(center_point, needle_point):
    """Computes the needle angle in degrees given center and tip coordinates."""
    dx = needle_point[0] - center_point[0]
    dy = needle_point[1] - center_point[1]
    return math.degrees(math.atan2(dy, dx))


def angle_to_value(angle_deg, angle_min, angle_max, value_min, value_max):
    """Maps a needle angle to a physical gauge value, given calibration bounds."""
    angle_deg = max(min(angle_deg, angle_max), angle_min)
    ratio = (angle_deg - angle_min) / (angle_max - angle_min)
    return value_min + ratio * (value_max - value_min)


def gauge_value_to_score(value, normal_min, normal_max, value_max):
    """Maps a gauge reading to a 0-100 severity score based on how far it
    deviates from the defined 'normal' operating range."""
    if normal_min <= value <= normal_max:
        return 0
    elif value > normal_max:
        overshoot = min((value - normal_max) / (value_max - normal_max), 1.0)
        return overshoot * 100
    else:
        undershoot = min((normal_min - value) / (normal_min + 1e-6), 1.0)
        return undershoot * 100
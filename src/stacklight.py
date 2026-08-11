"""
Stack Light Detection - Tcodex Internship Project
Detects the stack light color from a camera frame and converts it to a
severity score (0-100).

The physical stack light has 3 fixed colored segments (red/yellow/green),
but only one is actually lit at a time. The detection box from the model
often covers the whole column (all 3 segments visible), which makes the
model's raw class prediction unstable - it can "see" all 3 colors in the
same box and flip between them frame to frame.

To fix this, YOLO is used only to LOCATE the stack light box. The actual
color is then determined by analyzing which pixels inside that box are
truly bright/lit (a lit LED is much brighter than unlit plastic of the
same color), using the same brightness + hue-voting approach used to
clean up the training dataset.
"""

import cv2
import numpy as np


def _brightest_color_in_crop(crop_bgr):
    """Finds the dominant color among the BRIGHTEST pixels in a crop
    (i.e. the lit segment), ignoring dimmer unlit plastic of other
    colors that may also be visible in the same box."""
    if crop_bgr is None or crop_bgr.size == 0:
        return None

    hsv = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    # Only consider the brightest pixels (top 15% of brightness in this
    # crop) - this isolates the actually-lit segment from dimmer unlit
    # plastic of the other two colors.
    brightness_threshold = np.percentile(v, 85)
    mask = (v >= brightness_threshold) & (s > 60)

    if mask.sum() < 5:
        return None

    hues = h[mask]
    red_count = int(((hues < 12) | (hues > 165)).sum())
    yellow_count = int(((hues >= 12) & (hues < 35)).sum())
    green_count = int(((hues >= 35) & (hues < 85)).sum())

    counts = {'lightred': red_count, 'lightyellow': yellow_count, 'lightgreen': green_count}
    best_color = max(counts, key=counts.get)

    if counts[best_color] < 0.3 * mask.sum():
        return None

    return best_color


def detect_light_color(model, frame, conf=0.25):
    """Runs the stack light model to LOCATE candidate boxes, then picks
    the one that is truly LIT (highest overall average brightness) and
    determines its color via hue analysis.

    Important: the model sometimes outputs multiple boxes at once (one
    per colored segment, since the physical stack light has 3 fixed
    segments but only one is actually lit). Picking the box with the
    highest model CONFIDENCE is unreliable when two segments have very
    close confidence scores (e.g. 0.80 vs 0.82), causing frame-to-frame
    flicker. Picking the box with the highest overall MEAN brightness is
    much more stable: a lit segment glows uniformly bright, while an
    unlit segment only has occasional bright pixels from reflections.

    Boxes covering an implausibly large share of the frame are ignored -
    a handheld/mounted stack light is a small elongated object, so a box
    spanning most of the image is almost always a false positive on the
    background (e.g. a colored wall) rather than the real light."""
    results = model(frame, conf=conf, verbose=False)

    frame_area = frame.shape[0] * frame.shape[1]
    max_box_area_ratio = 0.5  # reject boxes covering more than 50% of the frame

    best_mean_brightness = -1
    best_crop = None

    for box in results[0].boxes:
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        x1, y1 = max(0, int(x1)), max(0, int(y1))
        x2, y2 = min(frame.shape[1], int(x2)), min(frame.shape[0], int(y2))

        box_area = max(0, x2 - x1) * max(0, y2 - y1)
        if box_area > max_box_area_ratio * frame_area or box_area == 0:
            continue  # likely a false positive on the background, skip it

        crop = frame[y1:y2, x1:x2]
        if crop.size == 0:
            continue

        mean_brightness = float(cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)[:, :, 2].mean())
        if mean_brightness > best_mean_brightness:
            best_mean_brightness = mean_brightness
            best_crop = crop

    if best_crop is None:
        return None, results

    detected_color = _brightest_color_in_crop(best_crop)
    return detected_color, results


def light_color_to_score(color_name):
    """Maps a detected color class to a 0-100 severity score."""
    mapping = {
        'lightgreen': 0,
        'lightyellow': 50,
        'lightred': 100,
    }
    return mapping.get(color_name, 0)  # default 0 (no detection = treated as normal)
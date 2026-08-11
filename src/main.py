"""
Main Application - Tcodex Internship Project
AI Industrial Vision System - Live Camera Pipeline

Loads both trained models (stack light + gauge), runs detection on every
webcam frame, and displays the fused priority score live.

Setup (run once in a terminal, inside src/):
    pip install ultralytics opencv-python pyttsx3

Usage (from inside src/):
    python main.py

Controls:
    - Show the stack light (or a photo of one) to the camera: light score
      updates every frame.
    - Show a gauge image/photo to the camera: gauge score updates every
      GAUGE_CHECK_INTERVAL frames (marked [LIVE] when freshly read).
    - Press 'q' to quit.
"""

import cv2
from ultralytics import YOLO

import config
from stacklight import detect_light_color, light_color_to_score
from gauge import detect_gauge_points, compute_angle, angle_to_value, gauge_value_to_score
from fusion_pipe import fuse_scores, score_to_status
from voice_alert import speak_alert
from color_stabilizer import ColorStabilizer


def main():
    print("Loading models...")
    stacklight_model = YOLO(config.STACKLIGHT_MODEL_PATH)
    gauge_model = YOLO(config.GAUGE_MODEL_PATH)
    print("Models loaded.")

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print(f"ERROR: Could not open camera index {config.CAMERA_INDEX}.")
        return

    print("\nCamera opened. Both models run automatically on every frame.")
    print("Show the stack light OR a gauge image to the camera at any time.")
    print("Press 'q' to quit.\n")

    # Persistent state: keeps the last known reading for whichever signal
    # is not currently visible in the frame, so the fused score stays
    # meaningful even when only one object is in view at a time.
    last_light_score = 0
    last_gauge_value = None
    last_gauge_score = 0
    light_stabilizer = ColorStabilizer(buffer_size=15, agreement_threshold=0.6)

    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame. Exiting.")
            break

        frame_count += 1

        # --- Stack light: checked every frame, smoothed via majority vote ---
        raw_color, light_results = detect_light_color(stacklight_model, frame, config.CONFIDENCE_THRESHOLD)
        previous_stable_color = light_stabilizer.stable_color
        color = light_stabilizer.update(raw_color)
        if color is not None:
            last_light_score = light_color_to_score(color)
        if color != previous_stable_color and color is not None:
            print(f"[Stack light] Couleur confirmee : {color}")

        # --- Gauge: checked periodically to save compute ---
        gauge_detected_this_frame = False
        if frame_count % config.GAUGE_CHECK_INTERVAL == 0:
            center, needle, _ = detect_gauge_points(gauge_model, frame, config.CONFIDENCE_THRESHOLD, verbose=False)
            if center and needle:
                angle = compute_angle(center, needle)
                last_gauge_value = angle_to_value(
                    angle, config.ANGLE_MIN, config.ANGLE_MAX, config.VALUE_MIN, config.VALUE_MAX
                )
                last_gauge_score = gauge_value_to_score(
                    last_gauge_value, config.GAUGE_NORMAL_MIN, config.GAUGE_NORMAL_MAX, config.VALUE_MAX
                )
                gauge_detected_this_frame = True

        # --- Fusion ---
        final_score = fuse_scores(last_light_score, last_gauge_score, config.WEIGHT_LIGHT, config.WEIGHT_GAUGE)
        status_label = score_to_status(final_score)

        # --- Voice alert (only speaks when status is CRITICAL, with cooldown) ---
        speak_alert(status_label)

        # --- Display ---
        annotated_frame = light_results[0].plot()

        gauge_display = f"{last_gauge_value:.1f}" if last_gauge_value is not None else "not seen yet"
        status_marker = " [LIVE]" if gauge_detected_this_frame else ""
        overlay_text = [
            f"Light: {color or 'none'} (score={last_light_score})",
            f"Gauge: {gauge_display} (score={last_gauge_score:.1f}){status_marker}",
            f"FUSED SCORE: {final_score:.1f} -> {status_label}",
        ]
        y0 = 30
        for i, line in enumerate(overlay_text):
            cv2.putText(annotated_frame, line, (10, y0 + i * 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.imshow("Tcodex Vision Pipeline - press 'q' to quit", annotated_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Done.")


if __name__ == "__main__":
    main()
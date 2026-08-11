"""
Diagnostic - Tcodex Internship Project
Teste le modele gauge en direct : affiche les points Center/Needle
detectes, l'angle calcule, et la valeur convertie, pour verifier que la
lecture du cadran fonctionne correctement.

Usage (depuis src/):
    python debug_gauge.py
"""

import cv2
from ultralytics import YOLO

import config
from gauge import detect_gauge_points, compute_angle, angle_to_value, gauge_value_to_score


def main():
    print("Loading gauge model...")
    model = YOLO(config.GAUGE_MODEL_PATH)
    print("Model loaded. Classes:", model.names)

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print(f"ERROR: Could not open camera index {config.CAMERA_INDEX}.")
        return

    print("Press 'q' to quit.\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame. Exiting.")
            break

        center, needle, results = detect_gauge_points(
            model, frame, config.CONFIDENCE_THRESHOLD, verbose=True
        )

        if center and needle:
            angle = compute_angle(center, needle)
            value = angle_to_value(
                angle, config.ANGLE_MIN, config.ANGLE_MAX, config.VALUE_MIN, config.VALUE_MAX
            )
            score = gauge_value_to_score(
                value, config.GAUGE_NORMAL_MIN, config.GAUGE_NORMAL_MAX, config.VALUE_MAX
            )
            print(f"  -> angle={angle:.1f} deg | valeur={value:.1f} | score={score:.1f}")
        else:
            missing = []
            if not center:
                missing.append("Center")
            if not needle:
                missing.append("Needle")
            print(f"  Detection incomplete, manque : {', '.join(missing)}")

        annotated = results[0].plot()
        cv2.imshow("Debug gauge - press 'q' to quit", annotated)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
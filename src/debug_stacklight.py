"""
Diagnostic - Tcodex Internship Project
Montre TOUTES les detections du modele stack light, meme avec une
confiance tres faible, pour comprendre pourquoi rien ne se declenche
dans main.py.

Usage (depuis src/):
    python debug_stacklight.py
"""

import cv2
from ultralytics import YOLO

import config


def main():
    print("Loading stacklight model...")
    model = YOLO(config.STACKLIGHT_MODEL_PATH)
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

        # conf=0.01 : on affiche tout, meme les detections tres peu sures
        results = model(frame, conf=0.01, verbose=False)
        names = model.names

        if len(results[0].boxes) == 0:
            print("Aucune detection du tout, meme a conf=0.01")
        else:
            for box in results[0].boxes:
                cls_name = names[int(box.cls[0])]
                conf_score = float(box.conf[0])
                print(f"  -> {cls_name} : confiance = {conf_score:.3f}")

        annotated = results[0].plot()
        cv2.imshow("Debug stacklight - press 'q' to quit", annotated)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
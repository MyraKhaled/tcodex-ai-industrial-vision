"""
Diagnostic v2 - Tcodex Internship Project
Montre EXACTEMENT ce que le code analyse : la boite detectee par YOLO
(affichee separement, zoomee), et la couleur choisie par l'analyse de
luminosite - pour comprendre pourquoi la detection reste instable.

Usage (depuis src/):
    python debug_stacklight_v2.py
"""

import cv2
import numpy as np
from ultralytics import YOLO

import config


def brightest_color_in_crop(crop_bgr, verbose=True):
    if crop_bgr is None or crop_bgr.size == 0:
        return None

    hsv = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    brightness_threshold = np.percentile(v, 85)
    mask = (v >= brightness_threshold) & (s > 60)

    if mask.sum() < 5:
        if verbose:
            print(f"    pas assez de pixels valides (mask={mask.sum()})")
        return None

    hues = h[mask]
    red_count = int(((hues < 12) | (hues > 165)).sum())
    yellow_count = int(((hues >= 12) & (hues < 35)).sum())
    green_count = int(((hues >= 35) & (hues < 85)).sum())

    if verbose:
        print(f"    seuil luminosite={brightness_threshold:.0f} | pixels retenus={mask.sum()} "
              f"| red={red_count} yellow={yellow_count} green={green_count}")

    counts = {'lightred': red_count, 'lightyellow': yellow_count, 'lightgreen': green_count}
    best_color = max(counts, key=counts.get)

    if counts[best_color] < 0.3 * mask.sum():
        if verbose:
            print(f"    couleur gagnante '{best_color}' trop faible ({counts[best_color]}/{mask.sum()}) -> ignore")
        return None

    return best_color


def main():
    print("Loading stacklight model...")
    model = YOLO(config.STACKLIGHT_MODEL_PATH)
    print("Model loaded.\n")

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print(f"ERROR: Could not open camera index {config.CAMERA_INDEX}.")
        return

    print("Press 'q' to quit.\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame, conf=config.CONFIDENCE_THRESHOLD, verbose=False)

        best_box_conf = 0
        best_crop = None
        best_box_coords = None

        for box in results[0].boxes:
            box_conf = float(box.conf[0])
            if box_conf > best_box_conf:
                best_box_conf = box_conf
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                x1, y1 = max(0, int(x1)), max(0, int(y1))
                x2, y2 = min(frame.shape[1], int(x2)), min(frame.shape[0], int(y2))
                best_crop = frame[y1:y2, x1:x2]
                best_box_coords = (x1, y1, x2, y2)

        annotated = results[0].plot()

        if best_crop is not None and best_crop.size > 0:
            print(f"Boite: {best_box_coords} (conf={best_box_conf:.2f}, taille={best_crop.shape[1]}x{best_crop.shape[0]})")
            color = brightest_color_in_crop(best_crop, verbose=True)
            print(f"  -> couleur choisie: {color}\n")

            # Show the crop zoomed in, in its own window
            zoomed = cv2.resize(best_crop, (200, 300), interpolation=cv2.INTER_NEAREST)
            cv2.imshow("Crop analyse (zoome)", zoomed)
        else:
            print("Aucune boite detectee.\n")

        cv2.imshow("Camera complete", annotated)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
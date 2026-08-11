"""
API Application - Tcodex Internship Project
Runs the vision pipeline (stack light + gauge + fusion) in a background
thread, and exposes the latest result through a small REST API.

Setup (run once in a terminal, inside src/):
    pip install fastapi uvicorn

Usage (from inside src/):
    uvicorn api_main:app --reload

Then open in a browser:
    http://127.0.0.1:8000/status   -> latest reading, as JSON
    http://127.0.0.1:8000/docs     -> interactive API documentation (Swagger UI)
"""

import threading
import time

import cv2
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from ultralytics import YOLO

import config
from stacklight import detect_light_color, light_color_to_score
from gauge import detect_gauge_points, compute_angle, angle_to_value, gauge_value_to_score
from fusion_pipe import fuse_scores, score_to_status
from voice_alert import speak_alert
from mqtt_publisher import publish_status
from color_stabilizer import ColorStabilizer


# --- Shared state, updated by the background thread, read by the API ---
latest_state = {
    "machine_id": config.MACHINE_ID,
    "light_color": None,
    "light_score": 0,
    "gauge_value": None,
    "gauge_score": 0,
    "fused_score": 0.0,
    "status": "NORMAL",
    "last_updated": None,
}
state_lock = threading.Lock()

# --- Shared JPEG frame, updated by the background thread, streamed by /video_feed ---
latest_jpeg_frame = None
frame_lock = threading.Lock()


def detection_loop():
    """Runs continuously in the background: reads the camera, runs both
    models, fuses the scores, and updates latest_state."""
    global latest_jpeg_frame
    print("Loading models...")
    stacklight_model = YOLO(config.STACKLIGHT_MODEL_PATH)
    gauge_model = YOLO(config.GAUGE_MODEL_PATH)
    print("Models loaded.")

    print(f"Opening camera index {config.CAMERA_INDEX}...")
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print(f"ERROR: Could not open camera index {config.CAMERA_INDEX}. "
              f"Check that no other program (main.py, test_camera.py, etc.) "
              f"is currently using the camera.")
        return
    print("Camera opened successfully. Starting detection loop...")

    last_light_score = 0
    last_gauge_value = None
    last_gauge_score = 0
    light_stabilizer = ColorStabilizer(buffer_size=15, agreement_threshold=0.6)
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame. Retrying...")
            time.sleep(0.5)
            continue

        frame_count += 1
        if frame_count % 30 == 0:
            print(f"[loop alive] frame {frame_count}, last_light_score={last_light_score}")

        raw_color, _ = detect_light_color(stacklight_model, frame, config.CONFIDENCE_THRESHOLD)
        color = light_stabilizer.update(raw_color)
        if color is not None:
            last_light_score = light_color_to_score(color)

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

        final_score = fuse_scores(last_light_score, last_gauge_score, config.WEIGHT_LIGHT, config.WEIGHT_GAUGE)
        status_label = score_to_status(final_score, last_light_score)
        speak_alert(status_label)

        # --- Build the annotated frame for the live video stream ---
        overlay_text = [
            f"Light: {color or 'none'} (score={last_light_score})",
            f"Gauge: {last_gauge_value:.1f}" if last_gauge_value is not None else "Gauge: not seen yet",
            f"FUSED: {final_score:.1f} -> {status_label}",
        ]
        annotated = frame.copy()
        for i, line in enumerate(overlay_text):
            cv2.putText(annotated, line, (10, 30 + i * 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)
        ok, jpeg = cv2.imencode('.jpg', annotated)
        if ok:
            with frame_lock:
                latest_jpeg_frame = jpeg.tobytes()

        with state_lock:
            latest_state["light_color"] = color
            latest_state["light_score"] = last_light_score
            latest_state["gauge_value"] = last_gauge_value
            latest_state["gauge_score"] = last_gauge_score
            latest_state["fused_score"] = round(final_score, 1)
            latest_state["status"] = status_label
            latest_state["last_updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
            state_to_publish = dict(latest_state)

        publish_status(state_to_publish)


# --- FastAPI app ---
app = FastAPI(title="Tcodex Vision API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def start_background_thread():
    thread = threading.Thread(target=detection_loop, daemon=True)
    thread.start()


@app.get("/status")
def get_status():
    """Returns the latest fused reading (light + gauge + status)."""
    with state_lock:
        return dict(latest_state)


@app.get("/health")
def health_check():
    return {"status": "ok"}


def _mjpeg_generator():
    while True:
        with frame_lock:
            frame_bytes = latest_jpeg_frame
        if frame_bytes is not None:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.05)  # ~20 fps cap on the stream


@app.get("/video_feed")
def video_feed():
    """Live MJPEG video stream of the camera with detection overlay."""
    return StreamingResponse(
        _mjpeg_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
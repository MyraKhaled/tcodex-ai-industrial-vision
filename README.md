# TCodex AI Industrial Vision System

An AI-based computer vision pipeline that monitors an industrial machine's status from a single camera — detecting the color of a stack light and reading an analog gauge, fusing both into one live status (`NORMAL` / `WARNING` / `CRITICAL`), and streaming it to a dashboard in real time.

Built during an internship at [TCodex](https://tcodex.com), as an internal exploration of an edge-first monitoring pipeline.

## What it does

- **Stack light detection** — a custom-trained YOLO11n model locates the light; its color is decided by a brightness + hue analysis (not the model's raw class output), stabilized over a rolling 15-frame majority vote to avoid flicker.
- **Gauge reading** — a second YOLO model detects the dial, its center pivot, and the needle tip; the needle angle is mapped linearly to a physical value.
- **Fusion** — both signals combine into a single priority score (`0.6 × light_score + 0.4 × gauge_score`), thresholded into a status, with a hardcoded safety override: a red light always forces `CRITICAL`.
- **Alerting** — a local voice alert (`pyttsx3`) announces `CRITICAL` status out loud.
- **Communication** — the status is published over MQTT and also exposed directly via a small REST API (including a live MJPEG camera stream).
- **Storage & dashboard** — a NestJS backend subscribes over MQTT, deduplicates, and stores readings in MongoDB; a React dashboard displays the live status and history.

## Architecture

```
Camera → YOLO (stack light + gauge) → FastAPI (fusion + status)
                                          │
                              ┌───────────┴───────────┐
                              │                        │
                         MQTT publish            REST (/status, /video_feed)
                              │
                        NestJS backend
                        (MQTT subscribe, dedup, save)
                              │
                           MongoDB
                              │
                       React dashboard
```

## Project structure

```
.
├── src/                    # Vision pipeline (Python)
│   ├── api_main.py         # FastAPI app + background detection loop
│   ├── main.py              # Standalone live camera window (no API)
│   ├── stacklight.py        # Stack light color detection logic
│   ├── gauge.py              # Gauge angle/value detection logic
│   ├── fusion_pipe.py        # Fusion formula + status thresholds
│   ├── mqtt_publisher.py     # MQTT publishing
│   ├── voice_alert.py        # Background-thread voice alerts
│   ├── color_stabilizer.py   # Temporal majority-vote smoothing
│   ├── config.py              # All tunable parameters
│   └── debug_*.py             # Diagnostic/visualization scripts
├── models/                  # Trained YOLO weights (.pt) — see note below
├── backend/                 # NestJS + Prisma + MongoDB
│   ├── src/
│   │   ├── mqtt.service.ts
│   │   ├── prisma.service.ts
│   │   └── readings.controller.ts
│   └── prisma/schema.prisma
└── frontend/                # React + Vite dashboard
```

## Getting started

### 1. Vision pipeline (Python)

```bash
cd src
pip install ultralytics opencv-python fastapi uvicorn paho-mqtt pyttsx3
uvicorn api_main:app --reload
```

- `http://127.0.0.1:8000/status` — latest fused reading (JSON)
- `http://127.0.0.1:8000/video_feed` — live camera stream with detection overlay
- `http://127.0.0.1:8000/docs` — interactive API docs

Model paths and camera index are set in `src/config.py`.

### 2. Backend (NestJS)

```bash
cd backend
npm install
npx prisma generate
npm run start:dev
```

Requires a `DATABASE_URL` environment variable pointing to a MongoDB instance (MongoDB Atlas free tier works fine).

> **Note:** Prisma 7 does not yet support MongoDB — this project pins `prisma`/`@prisma/client` to `^6.19.3`.

### 3. Dashboard (React)

```bash
cd frontend
npm install
npm run dev
```

## Known limitations

- Gauge angle-to-value calibration is currently placeholder — no real physical gauge was available during the internship to calibrate against.
- Digital-display OCR reading was planned but not implemented.
- Visual anomaly detection (third planned signal) was explored separately against the MVTec benchmark but not integrated — no matching production-line data was available.
- Not yet deployed on real Jetson/edge hardware; TensorRT conversion of both YOLO models is future work.

See the full internship report for the detailed writeup, including the training process, a class-mapping bug found and fixed during dataset preparation, and the reasoning behind each design decision.

## Author

Amira Khaled — internship at TCodex, supervised by Ghassen Khaled.

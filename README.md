# ExamGuard Lite

ExamGuard Lite is a lightweight academic integrity assistant built with **FastAPI**, **SQLite / SQLAlchemy**, **ONNX Runtime** (`onnx:minilm-mrpc-int8`), and a same-origin web frontend. It pairs privacy-first browser-side camera telemetry (compact per-second COCO-SSD detection metadata without uploading raw webcam video) with semantic text-similarity triage for subjective exam answers.

- **Live Deployment:** https://examguard-2i1t.onrender.com
- **Repository:** https://github.com/Vishaal1409/examguard

## Key Features

- **Authentication & User Scoping:** JWT Bearer authentication (`/register`, `/login`) with user-isolated session, event, and stats access (`401` on unauthorized requests, `404` on cross-user access).
- **Privacy-First Camera Telemetry & Interval Merging:** Evaluates webcam frames locally in the browser via TensorFlow.js / COCO-SSD without uploading raw video frames, ingests compact per-second metadata (`POST /camera-sessions`), filters isolated single-second blips, merges contiguous anomaly intervals (`start_s`, `end_s`, `confidence`, `risk`), and supports human examiner review (`PATCH /events/{id}`).
- **Answer Similarity & Sentence Matching:** Filters short answers (`< 8` words), computes embeddings using the INT8-quantized MiniLM model (`onnx:minilm-mrpc-int8`) via `model/score_pairs.py` and `backend/similarity.py`, scores answer pairs using calibrated thresholds (`>= 0.70` medium, `>= 0.85` high), returns up to the top 20 pairs with sentence-level matches (`POST /analyze-text`), and reports skipped student IDs.
- **Same-Origin Serving & Metrics:** Serves the web UI and REST API from a single origin, with model/service status on `/health` and summary metrics on `/stats`.
- **Human-in-the-Loop Triage:** Automated scores and camera flags act strictly as non-punitive signals for human examiners to confirm or dismiss.

## Project Structure

- `backend/` — FastAPI application (`main.py`), JWT authentication (`auth.py`), SQLAlchemy models & DB setup (`models.py`, `database.py`), Pydantic schemas (`schemas.py`), similarity scoring (`similarity.py`), unit/integration tests (`tests/test_api.py`), and live smoke check (`smoke_test.py`).
- `model/` — Quantized ONNX model (`model_int8.onnx`), tokenizer (`tokenizer.json`), threshold/version config (`config.json`), and scoring helper (`score_pairs.py`).
- `frontend/` — Static web UI views and JavaScript controllers served by the backend.
- `docs/` — Evaluation datasets/fixtures, threshold notes, verification reports, and UI captures.
- `Dockerfile` — Container build copying `backend/`, `frontend/`, and `model/` for deployment.

## Local Setup & Running Tests

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt

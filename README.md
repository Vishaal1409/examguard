# ExamGuard Lite

ExamGuard Lite is a lightweight exam integrity assistant built with **FastAPI**, **SQLite**, **ONNX Runtime** (`onnx:minilm-mrpc-int8`), and a same-origin web frontend. It pairs privacy-first browser-side camera telemetry (per-second COCO-SSD metadata without uploading raw webcam video) with semantic text-similarity analysis for exam answer submissions.

**Live Deployment:** https://examguard-2i1t.onrender.com

## Key Features
- **Authentication & User Scoping:** JWT Bearer authentication (`/register`, `/login`) with user-isolated session and event access (`401` on unauthorized requests, `404` on cross-user access).
- **Camera Session Event Merging:** Accepts compact per-second detection metadata (`POST /camera-sessions`), filters out single-second transient blips, merges contiguous anomaly spans into timeline events (`start_s`, `end_s`, `confidence`, `risk`), and supports human-in-the-loop review (`PATCH /events/{id}`).
- **Answer Similarity & Sentence Matching:** Filters short answers (`< min_words`), scores answer pairs using the quantized `model/model_int8.onnx` MiniLM model via `model/score_pairs.py` and `backend/similarity.py`, assigns risk bands (`0.70` medium / `0.85` high), and extracts sentence matches for the top 20 pairs (`POST /analyze-text`).
- **Single-Origin Serving & Dashboard Stats:** Serves both the frontend and API from one origin, with `/health` model status reporting and `/stats` summary metrics.

## Project Structure
- `backend/` — FastAPI app (`main.py`), auth (`auth.py`), SQLAlchemy models & DB (`models.py`, `database.py`), Pydantic schemas (`schemas.py`), similarity engine (`similarity.py`), `pytest` suite (`tests/test_api.py`), and live smoke check (`smoke_test.py`).
- `model/` — Quantized ONNX model (`model_int8.onnx`), tokenizer (`tokenizer.json`), threshold/version config (`config.json`), and scoring helper (`score_pairs.py`).
- `frontend/` — Static web UI served by the backend.
- `docs/` — Model evaluation CSVs, threshold notes, and training/evaluation artifacts.
- `Dockerfile` — Container build copying `backend/`, `frontend/`, and `model/`.

## Local Setup & Running Tests

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt

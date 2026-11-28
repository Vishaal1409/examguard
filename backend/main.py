import hashlib
import itertools
import json
import os
import time
from collections import Counter
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session, selectinload
from starlette.exceptions import HTTPException as StarletteHTTPException

from auth import create_token, get_current_user, hash_password, verify_password
from database import Base, engine, get_db
from models import AnalysisSession, Event, User
from schemas import (CameraRequest, CameraSessionOut, Credentials, EventOut, ReviewUpdate,
                     SessionDetail, SessionItem, TextAnalysisOut, TextRequest, TokenOut)
from similarity import engine_singleton

MIN_WORDS = engine_singleton.min_words


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="ExamGuard API", version="0.2.0-lite", lifespan=lifespan)

# ---------- CORS (only matters when the frontend runs on another origin, e.g. local dev) ----------
ALLOWED_ORIGINS = [
    "http://localhost:3000", "http://127.0.0.1:3000",
    "http://localhost:5500", "http://127.0.0.1:5500",
    "http://localhost:8000", "http://127.0.0.1:8000",
    "https://examguard-2i1t.onrender.com",
]
extra = os.getenv("EXTRA_ORIGINS")          # optional, comma separated
if extra:
    ALLOWED_ORIGINS += [o.strip() for o in extra.split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
@app.middleware("http")
async def log_request_duration(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    print(f"{request.method} {request.url.path} -> {response.status_code} ({duration_ms:.1f} ms)")
    return response

# ---------- consistent error format ----------
ERROR_NAMES = {400: "bad_request", 401: "unauthorized", 403: "forbidden", 404: "not_found",
               409: "conflict", 413: "file_too_large", 415: "unsupported_media_type", 422: "invalid_input"}


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code,
                        content={"error": ERROR_NAMES.get(exc.status_code, "error"), "detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    msgs = [f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in jsonable_encoder(exc.errors())]
    return JSONResponse(status_code=422, content={"error": "invalid_input", "detail": "; ".join(msgs)})


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    print("Unhandled error:", repr(exc))
    return JSONResponse(status_code=500, content={"error": "server_error",
                                                  "detail": "Something went wrong on our side. Please try again."})


# ---------- health ----------
@app.get("/health", tags=["system"])
def health():
    return {
        "status": "ok",
        "model_loaded": engine_singleton.model_loaded,
        "model_version": engine_singleton.model_version,
        "backend": engine_singleton.active_backend,
    }


# ---------- auth ----------
@app.post("/register", response_model=TokenOut, status_code=201, tags=["auth"])
def register(body: Credentials, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(status_code=422, detail="Enter a valid email address.")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="This email is already registered.")
    user = User(email=email, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenOut(access_token=create_token(user.id))


@app.post("/login", response_model=TokenOut, tags=["auth"])
def login(body: Credentials, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.strip().lower()).first()
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    return TokenOut(access_token=create_token(user.id))


# ---------- helpers ----------
def loads(s):
    try:
        return json.loads(s) if s else {}
    except ValueError:
        return {}


def event_out(e: Event) -> dict:
    return {"id": e.id, "kind": e.kind, "label": e.label, "start_s": e.start_s, "end_s": e.end_s,
            "score": e.score, "review_status": e.review_status or "pending", "detail": loads(e.detail_json)}


def session_item(s: AnalysisSession) -> dict:
    rc = Counter((e.review_status or "pending") for e in s.events)
    return {"id": s.id, "kind": s.kind, "title": s.title, "created_at": s.created_at,
            "n_events": len(s.events),
            "review_counts": {k: rc.get(k, 0) for k in ("pending", "confirmed", "dismissed")},
            "summary": loads(s.summary_json)}


def merge_events(timeline: List[dict], min_len_s: int = 2):
    """Merge consecutive seconds with the same non-normal label into events (reused from Day 1)."""
    events, cur = [], None
    for p in timeline + [{"t": None, "label": "normal", "confidence": 0.0}]:   # sentinel flushes the last run
        if cur and p["label"] == cur["label"] and p["t"] == cur["last_t"] + 1:
            cur["last_t"] = p["t"]
            cur["confs"].append(p["confidence"])
            continue
        if cur and (cur["last_t"] + 1 - cur["start"]) >= min_len_s:
            avg = sum(cur["confs"]) / len(cur["confs"])
            events.append({"label": cur["label"], "start_s": float(cur["start"]),
                           "end_s": float(cur["last_t"] + 1), "confidence": round(avg, 3),
                           "risk": "high" if avg >= 0.85 else "medium"})
        cur = None
        if p["label"] != "normal":
            cur = {"label": p["label"], "start": p["t"], "last_t": p["t"], "confs": [p["confidence"]]}
    return events


# ---------- camera check ----------
@app.post("/camera-sessions", response_model=CameraSessionOut, tags=["camera"])
def camera_session(body: CameraRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    by_t = {d.t: d for d in body.detections}          # duplicate seconds: last one wins
    dets = [by_t[t] for t in sorted(by_t)]

    phone_tl = [{"t": d.t, "label": "phone_detected" if d.phone else "normal",
                 "confidence": d.phone_score if d.phone else 0.0} for d in dets]
    multi_tl = [{"t": d.t, "label": "multiple_people" if d.persons >= 2 else "normal",
                 "confidence": 0.9} for d in dets]     # count based, so a fixed confidence

    events = merge_events(phone_tl) + merge_events(multi_tl)
    for e in events:                                   # camera risk depends on duration, not confidence
        e["risk"] = "high" if (e["end_s"] - e["start_s"]) >= 5 else "medium"
    events.sort(key=lambda e: e["start_s"])

    summary = {"n_events": len(events),
               "phone_seconds": sum(1 for d in dets if d.phone),
               "multi_person_seconds": sum(1 for d in dets if d.persons >= 2)}
    duration = body.duration_s if body.duration_s is not None else dets[-1].t + 1

    sess = AnalysisSession(user_id=user.id, kind="camera", title=body.title or "Camera check",
                           summary_json=json.dumps({**summary, "duration_s": round(duration, 1)}))
    db.add(sess)
    db.flush()
    rows = []
    for e in events:
        row = Event(session_id=sess.id, kind="camera", label=e["label"], start_s=e["start_s"],
                    end_s=e["end_s"], score=e["confidence"], detail_json=json.dumps({"risk": e["risk"]}))
        db.add(row)
        rows.append((row, e))
    db.flush()                                         # gives every row its id
    out = [{"id": r.id, **e} for r, e in rows]
    db.commit()
    return {"session_id": sess.id, "events": out, "summary": summary}


# ---------- text (still dummy until Tuesday) ----------
def fake_similarity(a: str, b: str) -> float:
    h = hashlib.md5("|".join(sorted([a, b])).encode()).hexdigest()
    return round(0.30 + (int(h[:6], 16) / 0xFFFFFF) * 0.65, 3)


def risk_level(sim: float) -> str:
    return "high" if sim >= 0.85 else "medium" if sim >= 0.70 else "low"


@app.post("/analyze-text", response_model=TextAnalysisOut, tags=["text"])
def analyze_text(body: TextRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pairs, skipped = engine_singleton.score_submissions([(s.student_id, s.answer) for s in body.submissions])
    usable_count = len(body.submissions) - len(skipped)
    if usable_count < 2:
        raise HTTPException(
            status_code=422,
            detail=f"Need at least 2 answers with {engine_singleton.min_words}+ words. Short answers are skipped.",
        )

    sess = AnalysisSession(
        user_id=user.id,
        kind="text",
        title=body.title or "Text analysis",
        summary_json=json.dumps({"n_answers": usable_count, "n_skipped": len(skipped)}),
    )
    db.add(sess)
    db.flush()
    for p in pairs:
        db.add(Event(
            session_id=sess.id,
            kind="text",
            label="similar_pair",
            score=p["similarity"],
            detail_json=json.dumps({
                "student_a": p["student_a"],
                "student_b": p["student_b"],
                "risk": p["risk"],
            }),
        ))
    db.commit()
    return {"session_id": sess.id, "pairs": pairs, "skipped": skipped}


# ---------- history ----------
@app.get("/sessions", response_model=List[SessionItem], tags=["history"])
def list_sessions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (db.query(AnalysisSession).options(selectinload(AnalysisSession.events))
            .filter(AnalysisSession.user_id == user.id)
            .order_by(AnalysisSession.created_at.desc(), AnalysisSession.id.desc()).all())
    return [session_item(s) for s in rows]


@app.get("/sessions/{session_id}", response_model=SessionDetail, tags=["history"])
def get_session(session_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    s = (db.query(AnalysisSession).options(selectinload(AnalysisSession.events))
         .filter(AnalysisSession.id == session_id, AnalysisSession.user_id == user.id).first())
    if s is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return {**session_item(s), "events": [event_out(e) for e in sorted(s.events, key=lambda e: e.id)]}


# ---------- review ----------
@app.patch("/events/{event_id}", response_model=EventOut, tags=["history"])
def review_event(event_id: int, body: ReviewUpdate, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    e = (db.query(Event).join(AnalysisSession, Event.session_id == AnalysisSession.id)
         .filter(Event.id == event_id, AnalysisSession.user_id == user.id).first())   # ownership check
    if e is None:
        raise HTTPException(status_code=404, detail="Event not found.")
    e.review_status = body.review_status
    db.commit()
    db.refresh(e)
    return event_out(e)


# ---------- dashboard ----------
@app.get("/stats", tags=["history"])
def stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(AnalysisSession).filter(AnalysisSession.user_id == user.id).all()
    events = (db.query(Event).join(AnalysisSession, Event.session_id == AnalysisSession.id)
              .filter(AnalysisSession.user_id == user.id).all())
    today = datetime.now(timezone.utc).date()
    per_day = Counter(s.created_at.date() for s in sessions if s.created_at)
    return {
        "totals": {"sessions": len(sessions), "events": len(events),
                   "by_kind": dict(Counter(s.kind for s in sessions))},
        "by_label": dict(Counter(e.label for e in events)),
        "by_risk": dict(Counter(loads(e.detail_json).get("risk", "unknown") for e in events)),
        "by_review": dict(Counter((e.review_status or "pending") for e in events)),
        "sessions_per_day": [{"date": str(d), "sessions": per_day.get(d, 0)}
                             for d in (today - timedelta(days=i) for i in range(13, -1, -1))],
    }


# ---------- frontend (MUST stay last, after every API route) ----------
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
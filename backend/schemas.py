from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


# ---- auth ----
class Credentials(BaseModel):
    email: str = Field(min_length=5, max_length=120)
    password: str = Field(min_length=8, max_length=64)   # bcrypt only uses the first 72 bytes


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---- camera check (browser sends numbers only) ----
class Detection(BaseModel):
    t: int = Field(ge=0)
    phone: bool
    phone_score: float = Field(default=0.0, ge=0, le=1)
    persons: int = Field(ge=0)


class CameraRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=120)
    duration_s: Optional[float] = Field(default=None, ge=0)
    detections: List[Detection] = Field(min_length=1, max_length=600)


class CameraEvent(BaseModel):
    id: int
    label: str
    start_s: float
    end_s: float
    confidence: float
    risk: str


class CameraSummary(BaseModel):
    n_events: int
    phone_seconds: int
    multi_person_seconds: int


class CameraSessionOut(BaseModel):
    session_id: int
    events: List[CameraEvent]
    summary: CameraSummary


# ---- history / review / stats ----
class EventOut(BaseModel):
    id: int
    kind: str
    label: Optional[str] = None
    start_s: Optional[float] = None
    end_s: Optional[float] = None
    score: Optional[float] = None
    review_status: str
    detail: Dict[str, Any]


class SessionItem(BaseModel):
    id: int
    kind: str
    title: Optional[str] = None
    created_at: datetime
    n_events: int
    review_counts: Dict[str, int]
    summary: Dict[str, Any]


class SessionDetail(SessionItem):
    events: List[EventOut]


class ReviewUpdate(BaseModel):
    review_status: Literal["confirmed", "dismissed", "pending"]


# ---- text analysis ----
class Submission(BaseModel):
    student_id: str = Field(min_length=1, max_length=50)
    answer: str = Field(max_length=3000)


class TextRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=120)
    submissions: List[Submission] = Field(min_length=2, max_length=200)


class SentenceMatch(BaseModel):
    a_sentence: str
    b_sentence: str
    score: float


class TextPair(BaseModel):
    student_a: str
    student_b: str
    similarity: float
    risk: str
    matches: List[SentenceMatch]


class TextAnalysisOut(BaseModel):
    session_id: int
    pairs: List[TextPair]
    skipped: List[str]
import pytest
from fastapi.testclient import TestClient

from database import Base, engine
from main import app


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


client = TestClient(app)


def register_and_auth(email: str = "examiner@examguard.local", password: str = "StrongPass123"):
    res = client.post("/register", json={"email": email, "password": password})
    assert res.status_code == 201
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_1_health_endpoint():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "model_loaded" in data
    assert "model_version" in data


def test_2_auth_register_login_and_401():
    headers = register_and_auth()
    assert "Authorization" in headers

    login = client.post("/login", json={"email": "examiner@examguard.local", "password": "StrongPass123"})
    assert login.status_code == 200
    assert "access_token" in login.json()

    wrong_pw = client.post("/login", json={"email": "examiner@examguard.local", "password": "WrongPassword"})
    assert wrong_pw.status_code == 401

    unauth = client.get("/sessions")
    assert unauth.status_code == 401


def test_3_camera_session_event_merging():
    headers = register_and_auth()
    detections = [
        {"t": 0, "phone": False, "phone_score": 0.05, "persons": 1},
        {"t": 1, "phone": True, "phone_score": 0.90, "persons": 1},
        {"t": 2, "phone": True, "phone_score": 0.88, "persons": 1},
        {"t": 3, "phone": True, "phone_score": 0.91, "persons": 1},
        {"t": 4, "phone": True, "phone_score": 0.87, "persons": 1},
        {"t": 5, "phone": False, "phone_score": 0.10, "persons": 1},
    ]
    r = client.post("/camera-sessions", headers=headers, json={"title": "Cam Check", "duration_s": 6, "detections": detections})
    assert r.status_code == 200
    body = r.json()
    assert len(body["events"]) == 1
    assert body["events"][0]["label"] == "phone_detected"
    assert body["summary"]["phone_seconds"] == 4


def test_4_camera_session_validation_422():
    headers = register_and_auth()
    bad_empty = client.post("/camera-sessions", headers=headers, json={"title": "Empty", "duration_s": 5, "detections": []})
    assert bad_empty.status_code == 422

    bad_persons = client.post(
        "/camera-sessions",
        headers=headers,
        json={"title": "Neg", "duration_s": 5, "detections": [{"t": 0, "phone": False, "phone_score": 0.1, "persons": -1}]},
    )
    assert bad_persons.status_code == 422


def test_5_analyze_text_skips_short_and_scores_pairs():
    headers = register_and_auth()
    payload = {
        "title": "Quiz Check",
        "submissions": [
            {"student_id": "S1", "answer": "Neural networks use interconnected layers to learn patterns from training examples."},
            {"student_id": "S2", "answer": "Neural networks use interconnected layers to learn patterns from training examples."},
            {"student_id": "S3", "answer": "Photosynthesis converts sunlight and carbon dioxide into glucose inside plant cells."},
            {"student_id": "S4", "answer": "Too short"},
        ],
    }
    r = client.post("/analyze-text", headers=headers, json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["skipped"] == ["S4"]
    assert len(data["pairs"]) == 3


def test_6_sessions_list_and_detail():
    headers = register_and_auth()
    client.post(
        "/camera-sessions",
        headers=headers,
        json={
            "title": "Session 1",
            "duration_s": 4,
            "detections": [
                {"t": 0, "phone": True, "phone_score": 0.8, "persons": 1},
                {"t": 1, "phone": True, "phone_score": 0.85, "persons": 1},
                {"t": 2, "phone": True, "phone_score": 0.9, "persons": 1},
            ],
        },
    )
    lst = client.get("/sessions", headers=headers)
    assert lst.status_code == 200
    sessions = lst.json()
    assert len(sessions) == 1

    sid = sessions[0]["id"]
    detail = client.get(f"/sessions/{sid}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["id"] == sid


def test_7_patch_event_review_status():
    headers = register_and_auth()
    res = client.post(
        "/camera-sessions",
        headers=headers,
        json={
            "title": "Review Test",
            "duration_s": 3,
            "detections": [
                {"t": 0, "phone": True, "phone_score": 0.9, "persons": 1},
                {"t": 1, "phone": True, "phone_score": 0.9, "persons": 1},
                {"t": 2, "phone": True, "phone_score": 0.9, "persons": 1},
            ],
        },
    )
    ev_id = res.json()["events"][0]["id"]
    patch = client.patch(f"/events/{ev_id}", headers=headers, json={"review_status": "confirmed"})
    assert patch.status_code == 200
    assert patch.json()["review_status"] == "confirmed"


def test_8_ownership_404_and_stats():
    headers_a = register_and_auth("usera@examguard.local", "StrongPass123")
    headers_b = register_and_auth("userb@examguard.local", "StrongPass123")

    created = client.post(
        "/camera-sessions",
        headers=headers_a,
        json={
            "title": "User A Session",
            "duration_s": 3,
            "detections": [
                {"t": 0, "phone": True, "phone_score": 0.85, "persons": 1},
                {"t": 1, "phone": True, "phone_score": 0.85, "persons": 1},
                {"t": 2, "phone": True, "phone_score": 0.85, "persons": 1},
            ],
        },
    )
    sid = created.json()["session_id"]

    other_get = client.get(f"/sessions/{sid}", headers=headers_b)
    assert other_get.status_code == 404

    stats = client.get("/stats", headers=headers_a)
    assert stats.status_code == 200
    assert stats.json()["totals"]["sessions"] == 1

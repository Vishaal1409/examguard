"""End-to-end check of the ExamGuard Lite API.
Usage:  python smoke_test.py http://127.0.0.1:8000
        python smoke_test.py https://examguard-2i1t.onrender.com
Needs: pip install requests
"""
import random
import sys
import requests

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")
results = []


def check(name, cond, extra=""):
    results.append(cond)
    print(("PASS  " if cond else "FAIL  ") + name + (f"   ({extra})" if extra and not cond else ""))


def new_user():
    email = f"test{random.randint(10000, 99999)}@example.com"
    r = requests.post(f"{BASE}/register", json={"email": email, "password": "StrongPass123"})
    return email, r


email, r = new_user()
check("register new user", r.status_code == 201 and "access_token" in r.json(), r.text)
r = requests.post(f"{BASE}/register", json={"email": email, "password": "StrongPass123"})
check("duplicate email -> 409", r.status_code == 409 and r.json().get("error") == "conflict", r.text)
r = requests.post(f"{BASE}/login", json={"email": email, "password": "WrongPass999"})
check("wrong password -> 401", r.status_code == 401, r.text)
r = requests.post(f"{BASE}/login", json={"email": email, "password": "StrongPass123"})
token = r.json().get("access_token", "")
check("login -> token", r.status_code == 200 and token != "", r.text)
H = {"Authorization": f"Bearer {token}"}

r = requests.get(f"{BASE}/health"); check("GET /health", r.status_code == 200 and r.json().get("status") == "ok", r.text)
r = requests.get(f"{BASE}/sessions"); check("no token -> 401", r.status_code == 401, r.text)
r = requests.post(f"{BASE}/analyze-video", headers=H, files={"file": ("a.mp4", b"x", "video/mp4")})
check("/analyze-video is gone", r.status_code in (404, 405), r.status_code)

# camera: phone seconds 3..6 (4 s in a row), one 1-second blip at 10, two persons for 6 s
dets = []
for t in range(15):
    dets.append({"t": t, "phone": 3 <= t <= 6 or t == 10, "phone_score": 0.9,
                 "persons": 2 if 8 <= t <= 13 else 1})
r = requests.post(f"{BASE}/camera-sessions", headers=H, json={"title": "Cam test", "duration_s": 15, "detections": dets})
j = r.json() if r.status_code == 200 else {}
ev = j.get("events", [])
phone = [e for e in ev if e["label"] == "phone_detected"]
multi = [e for e in ev if e["label"] == "multiple_people"]
check("camera: one 4s phone event, 1s blip ignored",
      len(phone) == 1 and phone[0]["end_s"] - phone[0]["start_s"] == 4 and phone[0]["risk"] == "medium", r.text[:200])
check("camera: 6s multi-person event is high risk", len(multi) == 1 and multi[0]["risk"] == "high", r.text[:200])
check("camera: events have ids", all("id" in e for e in ev) and len(ev) == 2, r.text[:200])
cam_id = j.get("session_id")

r = requests.post(f"{BASE}/camera-sessions", headers=H, json={"detections": []})
check("camera: empty detections -> 422", r.status_code == 422, r.text)
r = requests.post(f"{BASE}/camera-sessions", headers=H, json={"detections": [{"t": 0, "phone": False, "persons": -1}]})
check("camera: negative persons -> 422", r.status_code == 422, r.text)
r = requests.post(f"{BASE}/camera-sessions", headers=H,
                  json={"detections": [{"t": i, "phone": False, "persons": 1} for i in range(601)]})
check("camera: 601 detections -> 422", r.status_code == 422, r.text)

subs = [{"student_id": "S01", "answer": "A neural network is a model made of layers of connected nodes that learn patterns."},
        {"student_id": "S02", "answer": "A neural network is a model made of layers of connected nodes that learn patterns."},
        {"student_id": "S03", "answer": "Photosynthesis lets plants turn sunlight water and carbon dioxide into glucose daily."},
        {"student_id": "S04", "answer": "Short one"}]
r = requests.post(f"{BASE}/analyze-text", headers=H, json={"title": "Quiz 1", "submissions": subs})
j = r.json() if r.status_code == 200 else {}
check("analyze-text -> 3 pairs, S04 skipped", r.status_code == 200 and len(j.get("pairs", [])) == 3
      and j.get("skipped") == ["S04"], r.text[:200])
r = requests.post(f"{BASE}/analyze-text", headers=H, json={"submissions": subs[:1]})
check("analyze-text: 1 submission -> 422", r.status_code == 422, r.text)

r = requests.get(f"{BASE}/sessions", headers=H)
lst = r.json() if r.status_code == 200 else []
check("GET /sessions newest first with counts", r.status_code == 200 and len(lst) == 2
      and lst[0]["kind"] == "text" and lst[1]["n_events"] == 2
      and lst[1]["review_counts"]["pending"] == 2, r.text[:200])

r = requests.get(f"{BASE}/sessions/{cam_id}", headers=H)
check("GET /sessions/{id}", r.status_code == 200 and len(r.json().get("events", [])) == 2, r.text[:200])
event_id = ev[0]["id"]

r = requests.patch(f"{BASE}/events/{event_id}", headers=H, json={"review_status": "confirmed"})
check("PATCH event -> confirmed", r.status_code == 200 and r.json()["review_status"] == "confirmed", r.text)
r = requests.patch(f"{BASE}/events/{event_id}", headers=H, json={"review_status": "guilty"})
check("PATCH invalid status -> 422", r.status_code == 422, r.text)

r = requests.get(f"{BASE}/stats", headers=H)
s = r.json() if r.status_code == 200 else {}
check("GET /stats", r.status_code == 200 and s["totals"]["sessions"] == 2
      and s["by_review"].get("confirmed") == 1 and len(s["sessions_per_day"]) == 14, r.text[:200])

# ownership: user B must not see or change user A's data
_, r = new_user()
HB = {"Authorization": f"Bearer {r.json()['access_token']}"}
r = requests.get(f"{BASE}/sessions/{cam_id}", headers=HB); check("user B GET A's session -> 404", r.status_code == 404, r.text)
r = requests.patch(f"{BASE}/events/{event_id}", headers=HB, json={"review_status": "dismissed"})
check("user B PATCH A's event -> 404", r.status_code == 404, r.text)
r = requests.get(f"{BASE}/sessions", headers=HB); check("user B sees empty history", r.status_code == 200 and r.json() == [], r.text)

r = requests.get(f"{BASE}/"); check("frontend served at /", r.status_code == 200 and "html" in r.headers.get("content-type", ""), r.status_code)

print(f"\n{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)
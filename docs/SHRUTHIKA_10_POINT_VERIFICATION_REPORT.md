# Shruthika — 10-Point Verification Report

Verification date: 2026-11-29  
Live application: https://examguard-2i1t.onrender.com  
Repository branch at verification: `main`

## 1. Camera session creation — POST /camera-sessions.
**Status: PASS**

**Testing procedure:** POSTed authenticated metadata-only JSON containing `title`, `duration_s`, and per-second `detections` (`t`, `phone`, `phone_score`, `persons`) to `/camera-sessions`. Frontend camera implementations were updated to send this exact schema and no video data.

**Actual observed output:** Live API created session `4`, with 1 merged event. The browser camera workflow was visually available, but webcam-device inference was NOT TESTED in this headless browser environment.

**Screenshot evidence:** `docs/screenshots/shruthika-final-submission/08-camera-detection.png`; `09-camera-timeline.png`.

**Remaining issues:** Hardware-level camera permission and physical phone/multi-person detection require a physical webcam test. The deployed frontend currently uses demo/auth fallback behavior, so browser camera persistence needs deployment of the repository changes.

## 2. Session retrieval — GET /sessions/{id}.
**Status: PASS**

**Testing procedure:** Used the bearer token returned by live `/login`, then GET `/sessions/4` and listed `/sessions`.

**Actual observed output:** `/sessions/4` returned kind `camera` and 1 event. `/sessions` returned 4 sessions. `/stats` returned sessions=4, events=42, and pending=42 at verification time.

**Screenshot evidence:** `10-session-history.png`; `11-session-details.png`.

**Remaining issues:** Browser history/details screenshots are demo-data views; live session data was verified through direct HTTP.

## 3. Merged timeline events.
**Status: PASS**

**Testing procedure:** POSTed 4 per-second detections: phone on 1–2 s and 2 persons at 3 s. The backend merged same labels into events according to its camera merge rules.

**Actual observed output:** Session `4` returned 1 event. The camera UI and uploaded-video code now transform local timelines into detection metadata before POST.

**Screenshot evidence:** `09-camera-timeline.png`.

**Remaining issues:** End-to-end merged-event rendering with real webcam data was NOT TESTED; browser device access is environment-dependent.

## 4. Text analysis — POST /analyze-text.
**Status: PASS (API); PARTIAL (deployed browser demo)**

**Testing procedure:** Authenticated live POST tests with 2, 10, and 50 answers. Browser loading and result UI were exercised on the live page. Direct text and CSV upload UI were checked.

**Actual observed output:** 2 answers: 573 ms; 10 answers: 2,262 ms; 50 answers: 3,786 ms. The browser loading screenshot captured the real request state, while the deployed text result screenshot used mock/demo data rather than the 50-answer live result.

**Separate performance subsection:**
- 2-answer: 573 ms.
- 10-answer: 2,262 ms.
- 50-answer: 3,786 ms.
- Comparison: the teammate's reported 8–8.4 s benchmark was **not reproduced**; this warm verification was faster (3.786 s). It is not evidence that cold-start or free-tier future runs cannot take longer.
- Loading spinner: verified as visible during a real browser request; deployed demo UI showed the old generic loading copy.
- Timeout configuration: repository text analysis now uses 40 seconds via `AbortController`, with the submit button disabled during the request and re-enabled in `finally`.

**Screenshot evidence:** `04-text-analysis-input.png`; `05-text-analysis-loading-spinner.png`; `06-text-analysis-results.png`; `07-csv-upload.png`.

**Remaining issues:** The deployed Render frontend had not yet incorporated the repository changes at verification time. 50-answer browser results must be re-captured after deployment.

## 5. Ranked answer pairs.
**Status: PASS**

**Testing procedure:** POSTed 50 submissions and inspected returned `pairs`, and POSTed/checked direct text through the browser.

**Actual observed output:** Live 50-answer response returned 20 ranked pairs (the backend contract limits results to top-ranked pairs). One live 2-answer response returned 1 pair. Similarity fields and student IDs were returned in the actual schema.

**Screenshot evidence:** `06-text-analysis-results.png` shows pair-card ranking in the UI, but it is demo/mock data rather than the measured 50-answer response.

**Remaining issues:** Browser evidence should be replaced after deployment with a real 50-answer response card set.

## 6. Matched sentences.
**Status: PASS (schema); PARTIAL (browser evidence)**

**Testing procedure:** Inspected live text response cards and the `matches` array. Browser cards were also inspected.

**Actual observed output:** Live response items expose `student_a`, `student_b`, `similarity`, `risk`, and `matches`; `matches` contains `a_sentence`, `b_sentence`, and `score` where sentence-level matches exist.

**Screenshot evidence:** `06-text-analysis-results.png` (demo sentence overlap card).

**Remaining issues:** Real deployed 50-answer matched-sentence evidence was not browser-captured because the live page was in demo mode. Direct API evidence was captured from response data.

## 7. Skipped student IDs.
**Status: PASS**

**Testing procedure:** POSTed short answers and missing-ID submissions. Inspected skipped IDs in the live 2/10/50 tests.

**Actual observed output:** Empty, short, and missing-ID cases returned 422. All 2/10/50 valid tests had `skipped=[]`.

**Screenshot evidence:** No screenshot; API output and HTTP status are recorded above.

**Remaining issues:** Invalid CSV and browser file picker edge cases were not fully automated beyond successful CSV parsing UI.

## 8. Authentication and Bearer token verification.
**Status: PASS**

**Testing procedure:** Registered a throwaway account, logged in, extracted the bearer token, called protected endpoints, and called an endpoint without a token.

**Actual observed output:** `/register` and `/login` succeeded. `/stats`, `/sessions`, `/sessions/{id}`, `/camera-sessions`, and event PATCH worked with `Authorization: Bearer <token>`. `/analyze-text` without a token returned 401.

**Screenshot evidence:** `02-login.png`; `03-dashboard.png`.

**Remaining issues:** Browser login initially encountered the deployed frontend's localhost fallback and demo mode. Credentials were never stored in GitHub or screenshots.

## 9. Remaining issues and limitations.
**Status: PARTIAL**

**Testing procedure:** Browser console/network review, API edge testing, camera UI review, and Git/diff review.

**Actual observed output:** Tailwind CDN production warning was present. The deployed frontend's demo fallback interfered with real browser authentication and text/camera data. Webcam inference and physical phone/multiple-person detection were NOT TESTED in a physical environment. Cold-start 8–8.4 s behavior was not reproduced; a warm 50-answer call measured 3.786 s.

**Screenshot evidence:** `01-homepage.png` through `12-event-review.png` where applicable.

**Remaining issues:** Deploy repository changes; replace demo screenshots with genuine real-backend screenshots; conduct webcam testing on a browser with camera permission; verify the 50-answer route during a cold start; remove CDN or production dependencies as appropriate.

## 10. Files changed and contributions.
**Status: PASS**

**Testing procedure:** Reviewed repository diffs and Git status before editing and after implementation.

**Actual observed output:** Modified `frontend/js/text-analysis.js`, `frontend/text-analysis.html`, `frontend/js/config.js`, `frontend/js/video-analysis.js`, and `frontend/live-proctor.html`. Added this report, contribution log, presentation notes, and screenshots.

**Screenshot evidence:** `docs/screenshots/shruthika-final-submission/`.

**Remaining issues:** The push result must be confirmed separately in Git output.
# Section 4 — Frontend Implementation

## Scope and evidence

This section describes the frontend implementation in the ExamGuard Lite repository and distinguishes it from the behavior observed on the deployed application at `https://examguard-2i1t.onrender.com`. The repository includes API-backed authentication, camera, session review, dashboard, and text-analysis flows. During live verification on 2026-11-29, text analysis and authentication were exercised against the deployed service; the deployed dashboard and history pages still displayed demo/static content, event-review controls were unavailable in the rendered page, and webcam inference was not tested. See the [10-point verification report](../SHRUTHIKA_10_POINT_VERIFICATION_REPORT.md) and [Appendix B evidence index](appendix-b-ui-evidence.md).

## 4.1 Authentication and Login Flow

The login and registration pages provide the user-facing forms for creating an account and signing in. The shared authentication code supports normal API-backed registration/login as well as an explicitly selectable demo-mode path. Demo mode is separate from bearer-token authentication and should not be mistaken for a successful authenticated API session.

The shared API helper stores a successful access token in browser `localStorage` or `sessionStorage` according to the remember-session choice. Protected API calls include the token as `Authorization: Bearer <token>`. Requests use the configured API base URL, which defaults to a relative URL so a same-origin frontend can call the API without hard-coded deployment hosts.

The API helper returns HTTP responses for caller-specific handling. For a `401` from a protected endpoint, it clears the saved authentication state and redirects to login (except on the login, registration, and public entry pages). Network failures are surfaced as a service-unavailable error; an `AbortError` is preserved so callers can display a timeout-specific message.

In the deployed verification, registration returned HTTP 201 and login returned HTTP 200 with demo mode disabled. A protected request without a token returned HTTP 401. The bearer token was used for API verification but is not reproduced in this report or screenshots.

## 4.2 Camera Monitoring

The live-proctor page contains a browser-side webcam workflow built around TensorFlow.js and the COCO-SSD object-detection model. The intended flow obtains a camera stream in the browser, analyzes frames locally, and tracks detections as per-second timeline metadata. The implementation distinguishes cell-phone detections and person counts, including multiple people in frame. It also records no-person observations and ordinary single-person intervals for the visual timeline.

When the operator stops monitoring, the client maps each timeline point to compact metadata (`t`, `phone`, `phone_score`, and `persons`) and sends the session title, duration, and detections to `POST /camera-sessions`. It does not upload the original webcam video frames; the page states that frames are evaluated in memory and discarded, and the request contains detection metadata rather than image/video content.

The deployed API accepted a synthetic metadata-only camera request and returned a session with merged events. That verifies the API contract, not live inference from a physical camera. On the verification browser, the deployed camera UI remained in standby and physical camera permission, COCO-SSD inference, phone detection, and multiple-person detection were not exercised. Screenshot 04 shows the empty, zero-second timeline state and is not evidence of a completed webcam session.

## 4.3 Timeline and Event Review UI

The repository history controller retrieves the user's session list through `GET /sessions` and loads a selected session through `GET /sessions/{id}`. Session detail responses include events and summary/review counts. Camera detections are merged into contiguous event intervals by the backend; the frontend uses event labels and start/end seconds to render timeline bars and event cards.

Event cards present the event label, time interval, confidence/score, risk classification, and current review status. Text-analysis events can also include the student pair and matched-sentence detail. The repository UI provides Confirm, Dismiss, and Pending actions. Each action sends `PATCH /events/{id}` with the requested `review_status` and updates the displayed status after a successful response.

Live API verification retrieved a session containing two merged camera events and changed one event to `confirmed` and then `dismissed` through the PATCH endpoint. The currently deployed history page did not expose the expected working review controls or show the newly created test session; it displayed demo/static records. Thus the API behavior passed, while the deployed UI's end-to-end timeline and review workflow remain unverified.

## 4.4 Dashboard and Statistics

The repository dashboard requests `GET /stats` and `GET /sessions`. It presents total sessions and events, session type totals, risk counts, confirmed/dismissed/pending review counts, due-process ratios, and recent sessions. The dashboard also requests the public `/health` endpoint to display model/service status. Loading and error states are present in the repository controller.

The deployed `/health` endpoint returned `model_loaded: true`, `model_version: "onnx:minilm-mrpc-int8"`, and `backend: "trained"` during verification. However, the deployed dashboard continued to show static sample values (18 sessions, 42 events, 9 confirmed, and 27 dismissed) rather than the verified test account's API data. Dashboard screenshot 02 records what the deployed page displayed; it should not be cited as proof that live statistics are integrated correctly.

## 4.5 Answer Check — Text Analysis

The Answer Check page accepts a JSON array of student IDs and answers, pasted CSV, or a CSV file selected or dropped onto the upload area. The client parser handles quoted fields and commas within CSV text and validates that at least two submissions with the expected fields are available before sending a request.

The frontend sends the submission batch to `POST /analyze-text`. Returned pairs are shown in ranked order with student IDs, similarity percentages, and risk classifications. Where available, the UI shows matched sentence excerpts and their sentence-match score. The result summary also reports skipped student IDs so shorter or otherwise unusable submissions are visible instead of silently appearing as analyzed.

The deployed browser successfully submitted a synthetic batch of 50 answers and displayed the returned ranked results. The live response contained 20 ranked pairs and skipped student `S50`; the displayed top pair was `S37`/`S38` with a 98.6% similarity value. The browser also parsed the repository's synthetic CSV fixture (16 submissions); the resulting request returned 20 pairs and skipped IDs `10`, `11`, and `12`. These are test fixtures, not real student records.

## 4.6 Loading Spinner and Request Timeout

The text-analysis page shows a loading overlay with MiniLM-specific copy while the request runs. The submit button is disabled during processing to prevent duplicate submissions and is restored in a `finally` block. On success, the loading state is replaced with ranked results. On request failure, the UI displays an error while preserving the input.

The repository implementation uses an `AbortController` with a verified 40,000 ms timeout for `POST /analyze-text`. An abort produces a timeout-specific message that tells the user the backend may be waking or processing and keeps the entered input available for retry. HTTP errors and other request failures are displayed separately. This timeout gives normal multi-second model processing room to complete; the client does not treat the reported 8–10 seconds as a failure threshold.

The live health response identified the active model as `onnx:minilm-mrpc-int8` and reported it loaded with the trained backend. One authenticated 50-answer API request completed in 3,488 ms. The team's reported 8–10 second Render processing time was not reproduced in that single run; 3,488 ms is one observation, not a cold-start, concurrency, or service-level performance guarantee. A browser screenshot captured the actual loading state and another captured the actual results.

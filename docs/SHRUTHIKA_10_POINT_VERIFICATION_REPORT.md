# Shruthika — 10-Point Verification Report

**Verification date:** 2026-11-29
**Live application:** https://examguard-2i1t.onrender.com
**Repository branch:** `main`
**Scope:** Live API and browser checks using disposable test accounts and synthetic student/camera data. No real student information was used.

## 1. Camera session creation — `POST /camera-sessions`

**Status: PASS (API); NOT TESTED (webcam inference)**
**Test performed:** Sent an authenticated synthetic camera payload containing timestamped detection metadata (`t`, `phone`, `phone_score`, `persons`) to the deployed endpoint.
**Actual result:** The service created camera session 3. The submitted metadata produced two merged events: cell-phone detection from 0–3 seconds and multiple-person detection from 7–10 seconds. Original video was not sent.
**Evidence:** Live API response and subsequent session-detail GET. Screenshot [03_camera_monitoring.png](screenshots/shruthika/03_camera_monitoring.png) shows camera standby, not a successful webcam POST.
**Limitation:** No physical camera permission, COCO-SSD inference, phone-in-frame, or multiple-person browser test was performed.

## 2. Session retrieval — `GET /sessions/{id}`

**Status: PASS (API); PARTIAL (deployed history UI)**
**Test performed:** Retrieved `/sessions/3` using the test account's bearer token.
**Actual result:** HTTP success; the returned session included both camera events and session summary data.
**Evidence:** Live JSON response. Screenshot [12_session_history.png](screenshots/shruthika/12_session_history.png) shows the deployed history page, which displayed demo rows rather than session 3.
**Limitation:** Direct API retrieval passed; deployed history did not display the test session.

## 3. Merged timeline events

**Status: PASS (API merge); NOT TESTED (deployed populated UI timeline)**
**Test performed:** Submitted ordered synthetic per-second detections with consecutive phone and multiple-person intervals, then fetched the resulting session.
**Actual result:** Two contiguous intervals were returned: phone detection at 0–3 seconds and multiple persons at 7–10 seconds. Both were classified medium risk under the backend's duration rules.
**Evidence:** Camera-session POST and session-detail GET responses. Screenshot [04_camera_session_timeline.png](screenshots/shruthika/04_camera_session_timeline.png) shows the deployed page's empty 0-second timeline only.
**Limitation:** The screenshot must not be cited as a visual rendering of those API events.

## 4. Text analysis — `POST /analyze-text`

**Status: PASS**
**Test performed:** Submitted 50 synthetic student answers to the deployed API and repeated the workflow through the deployed Answer Check page.
**Actual result:** The API returned HTTP 200. One authenticated 50-answer API request measured 3,488 ms. The browser submission also completed and rendered results.
**Evidence:** API response and browser screenshots [06_answer_check_direct_input.png](screenshots/shruthika/06_answer_check_direct_input.png), [07_answer_check_loading_spinner.png](screenshots/shruthika/07_answer_check_loading_spinner.png), and [08_answer_check_ranked_pairs.png](screenshots/shruthika/08_answer_check_ranked_pairs.png).
**Performance qualification:** The reported 8–10 seconds was not reproduced by this single run. The measurement is not a cold-start or performance guarantee.

## 5. Ranked answer pairs

**Status: PASS**
**Test performed:** Inspected the actual 50-answer API response and the rendered browser result cards.
**Actual result:** The response contained 20 ranked pairs. The browser displayed S37/S38 first at 98.6% similarity.
**Evidence:** [08_answer_check_ranked_pairs.png](screenshots/shruthika/08_answer_check_ranked_pairs.png), backed by the API response.

## 6. Matched sentences

**Status: PASS**
**Test performed:** Checked the returned `matches` arrays and the corresponding result-card content.
**Actual result:** All 20 returned pairs had sentence-match data in this request. The browser showed a matched sentence pair with a displayed score of 0.985.
**Evidence:** [09_matched_sentences.png](screenshots/shruthika/09_matched_sentences.png).

## 7. Skipped student IDs

**Status: PASS**
**Test performed:** Inspected skipped IDs from the 50-answer direct-input request and from a CSV upload request using `docs/mock_answers.csv`.
**Actual result:** The direct-input request skipped `S50`. The CSV flow parsed 16 submissions and its API result skipped IDs `10`, `11`, and `12`.
**Evidence:** [10_skipped_student_ids.png](screenshots/shruthika/10_skipped_student_ids.png) and [11_csv_upload.png](screenshots/shruthika/11_csv_upload.png).

## 8. Authentication and Bearer token verification

**Status: PASS**
**Test performed:** Registered and logged in through the live UI with demo mode disabled; used the returned token for protected requests and repeated a protected request without a token.
**Actual result:** Registration returned HTTP 201, login returned HTTP 200, and protected API requests used `Authorization: Bearer <token>`. Unauthenticated `GET /sessions` returned HTTP 401. The token and password are excluded from this report and screenshots.
**Evidence:** API/UI results and [01_login_authentication.png](screenshots/shruthika/01_login_authentication.png).
**Cleanup note:** Browser-side authentication storage was cleared after verification. Disposable test accounts and synthetic server records may remain because no cleanup endpoint was identified.

## 9. Remaining issues and testing limitations

**Status: PARTIAL**
**Test performed:** Compared repository implementation with live browser pages and API responses; checked health status, page behavior, loading/results, history, dashboard, and camera standby.
**Actual result and unresolved items:**

1. **Dashboard integration is not reflected in the deployment.** The repository dashboard controller requests `/stats` and `/sessions`, but the live dashboard displayed static values of 18 sessions, 42 events, 9 confirmed, and 27 dismissed instead of the test account's API data. See [02_dashboard_stats.png](screenshots/shruthika/02_dashboard_stats.png).
2. **History is still demo/static in the deployed UI.** The test session did not appear in the rendered list; the page identified its rows as demo data. The video filter did not reduce the displayed rows, and the session detail deep link did not show the created test session. See [05_event_review_confirm_dismiss.png](screenshots/shruthika/05_event_review_confirm_dismiss.png) and [12_session_history.png](screenshots/shruthika/12_session_history.png).
3. **Deployed event-review controls are unavailable.** The repository contains Confirm/Dismiss/Pending controls that call `PATCH /events/{id}`, but these controls were not available in the tested deployed page. The API itself was verified: event 6 changed to `confirmed` and then to `dismissed`. Screenshot 05 documents the deployed UI state; it does not demonstrate successful browser review actions.
4. **No physical webcam test was performed.** The deployed camera page remained in standby. Browser permission, model loading/inference on camera frames, and real phone/multiple-person detections remain unverified. The synthetic API POST in point 1 does not close this gap. See [03_camera_monitoring.png](screenshots/shruthika/03_camera_monitoring.png) and [04_camera_session_timeline.png](screenshots/shruthika/04_camera_session_timeline.png).
5. **The deployed camera UI did not show a populated saved timeline.** The captured page showed a zero-second empty timeline; only the backend API's merged events were verified.
6. **Performance coverage is limited.** The live health endpoint reported `model_loaded: true`, `model_version: "onnx:minilm-mrpc-int8"`, and `backend: "trained"`. One 50-answer API request took 3,488 ms. This did not reproduce the team's reported 8–10 seconds and does not measure cold starts, concurrent load, or a distribution of requests.
7. **Timeout failure behavior was code-verified, not forced live.** The repository uses a 40,000 ms `AbortController` timeout, preserves input, and reports a timeout-specific message. A request exceeding that limit was not induced.
8. **A production console warning remains.** The browser logged the Tailwind CDN warning that the CDN should not be used in production.
9. **Test data cleanup is incomplete.** Disposable accounts and synthetic camera/text sessions may persist in the hosted service; no deletion endpoint or cleanup procedure was verified.
10. **Deployment/repository parity needs follow-up.** The deployed Answer Check and authentication paths worked, but dashboard/history/review behavior did not match the repository controllers. A deployment/version check is needed before claiming those page integrations are live.
11. **CSV edge-case coverage is limited.** Successful parsing and analysis were verified for the repository fixture; malformed-file and unusual quoting cases were not exhaustively tested.

**Evidence:** Screenshots 02–05 and 12 in [docs/screenshots/shruthika/](screenshots/shruthika/), successful text results in screenshots 07–11, direct API responses, and the live `/health` response.

## 10. Files changed for this report package

**Status: PASS**
**Test performed:** Checked the worktree and reviewed the deliverable paths before staging. Application source was not changed as part of this documentation/evidence package. Pre-existing unrelated worktree changes were excluded from the package commit.
**Actual result:** The package consists of these 17 paths:

**Documentation**
- `docs/report/section-4-frontend-implementation.md` — repository-grounded frontend implementation and live/deployment caveats.
- `docs/report/appendix-b-ui-evidence.md` — screenshot descriptions, feature mapping, and suggested report placement.
- `docs/report/SHRUTHIKA_FINAL_SUBMISSION_INDEX.md` — assembly index linking all deliverables and screenshots.
- `docs/SHRUTHIKA_10_POINT_VERIFICATION_REPORT.md` — verified API/browser outcomes and detailed unresolved issues.
- `docs/SHRUTHIKA_CONTRIBUTION_LOG.md` — authored commit history, file attribution, uncommitted-work note, and verification.

**Screenshots**
- `docs/screenshots/shruthika/01_login_authentication.png`
- `docs/screenshots/shruthika/02_dashboard_stats.png`
- `docs/screenshots/shruthika/03_camera_monitoring.png`
- `docs/screenshots/shruthika/04_camera_session_timeline.png`
- `docs/screenshots/shruthika/05_event_review_confirm_dismiss.png`
- `docs/screenshots/shruthika/06_answer_check_direct_input.png`
- `docs/screenshots/shruthika/07_answer_check_loading_spinner.png`
- `docs/screenshots/shruthika/08_answer_check_ranked_pairs.png`
- `docs/screenshots/shruthika/09_matched_sentences.png`
- `docs/screenshots/shruthika/10_skipped_student_ids.png`
- `docs/screenshots/shruthika/11_csv_upload.png`
- `docs/screenshots/shruthika/12_session_history.png`

**Evidence:** The files listed above and the final Git diff/status. Screenshots 02, 05, and 12 intentionally preserve the observed static/demo UI behavior rather than depicting successful live UI integrations.

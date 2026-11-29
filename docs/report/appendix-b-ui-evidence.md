# Appendix B — UI Evidence Index

**Application:** [ExamGuard Lite deployed frontend](https://examguard-2i1t.onrender.com)
**Capture date:** 2026-11-29
**Evidence standard:** Screenshots are direct browser captures of the deployed application. Synthetic test data is identified below. No screenshot was fabricated or edited to imply a result that was not observed. Authentication tokens and passwords are not included.

Some deployed pages showed demo/static data or incomplete integrations. The screenshots document the observed page state; they are not substitutes for API response evidence. In particular, camera standby, the zero-second timeline, static dashboard counts, and demo session history must not be presented as successful end-to-end camera, statistics, or review tests.

| No. | Screenshot | What it demonstrates | Feature supported / limitation | Suggested report location |
|---|---|---|---|---|
| 01 | [01_login_authentication.png](../screenshots/shruthika/01_login_authentication.png) | Deployed login interface and authentication entry point. | Authentication UI only; credentials and access tokens are not shown. Separate live API tests verified registration, login, and bearer-protected requests. | Section 4.1 |
| 02 | [02_dashboard_stats.png](../screenshots/shruthika/02_dashboard_stats.png) | Dashboard presentation and its displayed totals. | Shows static/demo values (18 sessions, 42 events, 9 confirmed, 27 dismissed), not the verified account's live `/stats` result. | Section 4.4; note limitation |
| 03 | [03_camera_monitoring.png](../screenshots/shruthika/03_camera_monitoring.png) | Live-proctor page in camera standby with privacy-first explanatory copy. | UI availability only. No webcam permission or local inference was completed. | Section 4.2 |
| 04 | [04_camera_session_timeline.png](../screenshots/shruthika/04_camera_session_timeline.png) | Timeline legend and empty session summary showing 0 seconds. | Captures the deployed standby/empty state; it is not evidence of a persisted camera timeline. | Section 4.2 or limitations |
| 05 | [05_event_review_confirm_dismiss.png](../screenshots/shruthika/05_event_review_confirm_dismiss.png) | Deployed history page and its available session-level navigation. | Shows demo/static records; no per-event Confirm/Dismiss controls are present. Clicking the Video filter did not remove Text rows. API PATCH was verified separately. | Section 4.3; include as limitation evidence |
| 06 | [06_answer_check_direct_input.png](../screenshots/shruthika/06_answer_check_direct_input.png) | Answer Check direct-input interface with synthetic submissions. | Demonstrates input UI; the data is synthetic. | Section 4.5 |
| 07 | [07_answer_check_loading_spinner.png](../screenshots/shruthika/07_answer_check_loading_spinner.png) | Actual MiniLM loading state during a deployed text-analysis request. | Genuine browser request state; loading is not a mock progress animation. | Section 4.6 |
| 08 | [08_answer_check_ranked_pairs.png](../screenshots/shruthika/08_answer_check_ranked_pairs.png) | Ranked pair cards returned by the deployed text-analysis service. | Genuine results from synthetic 50-answer input; top displayed pair was S37/S38. | Section 4.5 |
| 09 | [09_matched_sentences.png](../screenshots/shruthika/09_matched_sentences.png) | Sentence-level match excerpt and score in an actual result card. | Synthetic answers; the displayed match score was 0.985. | Section 4.5 |
| 10 | [10_skipped_student_ids.png](../screenshots/shruthika/10_skipped_student_ids.png) | Skipped student IDs reported with the actual analysis result. | Synthetic 50-answer request; S50 was skipped. | Section 4.5 |
| 11 | [11_csv_upload.png](../screenshots/shruthika/11_csv_upload.png) | CSV upload/parsing status and resulting Answer Check view. | Repository synthetic fixture parsed 16 submissions; API response contained 20 pairs and skipped IDs 10, 11, and 12. | Section 4.5 |
| 12 | [12_session_history.png](../screenshots/shruthika/12_session_history.png) | Deployed session-history table with all five visible demo rows. | Shows mixed Video/Text demo records; the newly created test sessions were not reflected. | Section 4.3 or limitations |

## Evidence interpretation

- Screenshots 07–10 show actual deployed text-analysis request/result UI with synthetic input. API verification independently confirmed HTTP 200, 20 returned pairs, sentence matches, and skipped IDs.
- Screenshots 02, 05, and 12 expose deployment/UI integration gaps rather than successful live statistics/history/review behavior.
- Screenshots 03 and 04 show camera standby and an empty timeline. Camera API creation was tested separately using synthetic metadata; a physical webcam and local inference were not tested.
- The screenshots are linked individually in the [submission index](SHRUTHIKA_FINAL_SUBMISSION_INDEX.md).

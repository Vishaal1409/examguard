# Shruthika — Presentation Notes

## Frontend architecture
The frontend is a static multi-page vanilla JavaScript application in `frontend/`. Shared `config.js` and `navbar.js` provide API/auth helpers and navigation. Tailwind utilities plus `css/styles.css` provide responsive styling. `dashboard.js`, `history.js`, `text-analysis.js`, and `video-analysis.js` handle page behavior.

## Backend communication
Pages call the FastAPI backend with relative URLs or `CONFIG.API_BASE`. `apiFetch` attaches `Authorization: Bearer <token>` for protected endpoints. Protected API calls include `/stats`, `/sessions`, `/sessions/{id}`, `/camera-sessions`, `/analyze-text`, and `/events/{id}`.

## MiniLM text analysis
POST `/analyze-text` sends a title and submissions containing `student_id` and `answer`. The backend engine scores pairs, ranks similarity, filters short answers, and returns `session_id`, `pairs`, and `skipped`. Each pair contains student IDs, similarity, risk, and matched sentences.

## Loading and timeout handling
The text submit handler immediately hides the empty/result states and shows the MiniLM loading overlay. `AbortController` uses a 40-second timeout. Duplicate submits are disabled. The timeout and finally paths re-enable the button and preserve the textarea/CSV-loaded input. Genuine backend and network errors are displayed without fabricated data.

## Camera detection
The browser loads TensorFlow.js and COCO-SSD and detects person and cell-phone classes locally. It records per-second metadata and merges consecutive labeled detections into timeline events. Raw video and webcam frames stay in the browser.

## Timeline events
Local timeline entries contain time, label, and confidence. The live and video workflows convert them to `detections` entries (`t`, `phone`, `phone_score`, `persons`) for POST `/camera-sessions`. The backend merges detections, creates events, and returns IDs, labels, start/end times, confidence, and risk.

## Privacy safeguards
No original video file or webcam stream is uploaded by the implemented camera requests. Only lightweight JSON detection metadata is sent. UI copy identifies this as data minimization and reviewer due process.

## Individual contribution
I completed the final text-loading integration, timeout protection, camera metadata integration, live/API verification, browser evidence, and submission documentation. I also distinguish verified live API behavior from demo UI data.

## Potential faculty questions
**Why 40 seconds instead of 8 seconds?** It covers cold starts and slow Render free-tier processing while remaining materially bounded.

**Did you reproduce the 8–8.4-second benchmark?** No. The measured warm 50-answer call was 3.786 seconds, so the report does not claim reproduction.

**Is a similarity score proof of cheating?** No. It is an investigative signal for examiner review, not an automated accusation.

**Is video uploaded?** No. The camera requests contain only per-second detection metadata.

**What happens on timeout?** AbortController cancels the client request at 40 seconds, shows a clear timeout message, keeps input intact, hides loading, and re-enables the submit button.

**How are timeline events merged?** Consecutive same-label detections lasting at least the backend minimum duration are merged; the backend also assigns review status pending when created.

**How is authentication used?** Login returns a bearer token that `apiFetch` adds to protected requests.

**What was verified and what was not?** API authentication, text timing, camera session creation, session retrieval, stats/history, event review, and validation were verified. Physical webcam, phone, multi-person, cold-start, and post-deployment browser evidence remain environment/deployment-dependent.
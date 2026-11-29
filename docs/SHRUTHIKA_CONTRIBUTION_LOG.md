# Section 10.3 — Shruthika Contribution Log

**Contributor:** Shruthika (Git author: `Shruthika-nair`)
**Project:** ExamGuard Lite
**Verification date:** 2026-11-29

The entries below are attributed from Git author, commit message, and changed-file history. The Nov 22 commit is present in the local repository history but is not reachable from the verified `origin/main` branch. No other contributor's commits are attributed to Shruthika.

## Team Contributions table

| Contributor | Task / Responsibility | Features implemented or supported | Files modified | Verification performed | GitHub commit hash | Commit date |
|---|---|---|---|---|---|---|
| Shruthika | Initial frontend foundation, navigation/shared styling, authentication and API review, video/camera UI, competitor and academic-integrity research | Responsive page foundation; shared CSS/navigation; login/registration UI; initial browser video-analysis module; API contract review and research documentation | Exact list under [Commit 1](#commit-1--day-1-frontend-foundation) | Repository files and authored commit inspected; not a claim of current deployment verification | `4f07d38a767b4dc50d89afaef245f873fb67f82d` (on `origin/main`) | 2026-11-12 |
| Shruthika | Frontend integration and business research | Dashboard/history integration; API/schema integration; text-analysis and CSV UI; camera metadata integration; event review; customer segmentation, pricing, break-even, acquisition, and Business Model Canvas research | Exact list under [Commit 2](#commit-2--frontend-integration-and-business-research) | Commit/file history inspected. Commit is local-only and was not found on `origin/main`; do not present it as a GitHub-pushed commit. | `09677b0211a9dbd5bc6af2124773793cec95b9f2` (local only; not on `origin/main`) | 2026-11-22 |
| Shruthika | Final frontend integration, model loading/timeout behavior, API request handling, and verification evidence | MiniLM loading UI and 40-second abort handling; answer analysis UI; camera request metadata; verification report and prior screenshots | Exact list under [Commit 3](#commit-3--final-frontend-integration-and-verification) | Commit is on `origin/main`. Current 2026-11-29 browser/API verification is reported separately in the [10-point report](SHRUTHIKA_10_POINT_VERIFICATION_REPORT.md). | `2d0cfb73cb20052884a4dbe7182aadab766356a3` (on `origin/main`) | 2026-11-29 |
| Shruthika | Final browser verification and report package | Live API/browser checks, authentic screenshot evidence, Section 4, Appendix B, 10-point verification and this contribution log | The five documentation files and 12 screenshots listed in point 10 of the [verification report](SHRUTHIKA_10_POINT_VERIFICATION_REPORT.md) | Browser and API evidence described in the report; staged and commit hashes are reported in the final handoff / Git history | Report-package commit hash is resolved after commit; the log amendment is recorded in its subsequent commit | 2026-11-29 |

## Commit 1 — Day 1 frontend foundation

**Hash:** `4f07d38a767b4dc50d89afaef245f873fb67f82d`
**Date:** 2026-11-12
**Message:** `Day 1: Frontend skeleton, video analysis module, API review & research documentation`
**Remote status:** Present in `origin/main`.

Files added by this commit:

- `docs/api-frontend-review.md`
- `docs/frontend-guide.md`
- `docs/openapi.json`
- `docs/research/competitor-analysis.md`
- `docs/research/india-academic-integrity.md`
- `docs/research/source-links.md`
- `frontend/css/styles.css`
- `frontend/dashboard.html`
- `frontend/history.html`
- `frontend/index.html`
- `frontend/js/auth.js`
- `frontend/js/config.js`
- `frontend/js/navbar.js`
- `frontend/js/video-analysis.js`
- `frontend/live-proctor.html`
- `frontend/login.html`
- `frontend/register.html`
- `frontend/text-analysis.html`
- `frontend/video-analysis.html`

These files support the initial responsive frontend, shared styling/navigation, authentication screens and shared request configuration, camera/video UI, and research/API documentation.

## Commit 2 — Frontend integration and business research

**Hash:** `09677b0211a9dbd5bc6af2124773793cec95b9f2`
**Date:** 2026-11-22
**Message:** `Complete ExamGuard Lite frontend integration and business research`
**Remote status:** Local repository history only; not found on `origin/main`. The commit is not represented as a pushed GitHub contribution.

Files added or modified by this commit:

- `.gitignore`
- `backend/main.py`
- `backend/models.py`
- `backend/schemas.py`
- `docs/SHRUTHIKA_DAY1_DAY2_COMPLETION.md`
- `docs/business/acquisition-plan.md`
- `docs/business/break-even-analysis.md`
- `docs/business/business-model-canvas.md`
- `docs/business/customer-segments.md`
- `docs/business/pricing-strategy.md`
- `docs/research/competitor-analysis.md`
- `frontend/dashboard.html`
- `frontend/history.html`
- `frontend/index.html`
- `frontend/js/auth.js`
- `frontend/js/config.js`
- `frontend/js/dashboard.js`
- `frontend/js/history.js`
- `frontend/js/navbar.js`
- `frontend/js/text-analysis.js`
- `frontend/js/video-analysis.js`
- `frontend/live-proctor.html`
- `frontend/login.html`
- `frontend/register.html`
- `frontend/text-analysis.html`
- `frontend/video-analysis.html`
- `tests/test_backend.py`

The file changes support frontend/API integration, CSV/text analysis, dashboard and session/event review flows, browser camera metadata, backend/schema alignment and tests, plus competitor research and the named business-planning deliverables.

## Commit 3 — Final frontend integration and verification

**Hash:** `2d0cfb73cb20052884a4dbe7182aadab766356a3`
**Date:** 2026-11-29
**Message:** `Finalize frontend integration, loading states and verification report`
**Remote status:** `origin/main` at verification.

Files added by this commit:

- `docs/SHRUTHIKA_10_POINT_VERIFICATION_REPORT.md`
- `docs/SHRUTHIKA_CONTRIBUTION_LOG.md`
- `docs/SHRUTHIKA_PRESENTATION_NOTES.md`
- `docs/screenshots/shruthika-final-submission/01-homepage.png`
- `docs/screenshots/shruthika-final-submission/02-login.png`
- `docs/screenshots/shruthika-final-submission/03-dashboard.png`
- `docs/screenshots/shruthika-final-submission/04-text-analysis-input.png`
- `docs/screenshots/shruthika-final-submission/05-text-analysis-loading-spinner.png`
- `docs/screenshots/shruthika-final-submission/06-text-analysis-results.png`
- `docs/screenshots/shruthika-final-submission/07-csv-upload.png`
- `docs/screenshots/shruthika-final-submission/08-camera-detection.png`
- `docs/screenshots/shruthika-final-submission/09-camera-timeline.png`
- `docs/screenshots/shruthika-final-submission/10-session-history.png`
- `docs/screenshots/shruthika-final-submission/11-session-details.png`
- `docs/screenshots/shruthika-final-submission/12-event-review.png`
- `frontend/js/config.js`
- `frontend/js/text-analysis.js`
- `frontend/js/video-analysis.js`
- `frontend/live-proctor.html`
- `frontend/text-analysis.html`

These files support the final API helper and frontend integration, text-analysis loading/timeout and result UI, camera request metadata, and the earlier report/evidence package. The current report revision corrects claims where the live deployed UI did not match the intended repository behavior.

## Responsibilities supported by repository evidence

- Responsive frontend pages, shared navigation, and CSS.
- Authentication UI, token-aware API integration, and error handling.
- Answer Check direct input, CSV parsing, analysis requests, and result rendering.
- Browser-side camera detection UI and metadata submission.
- Timeline/session history, dashboard statistics, and event-review workflow implementation.
- Competitor research, customer segmentation, pricing, break-even analysis, acquisition planning, and Business Model Canvas.
- Final live browser/API verification and screenshot documentation (current report package).

## Pre-existing uncommitted worktree changes

The following changes were present before this reporting package was prepared. They are kept separate from the report-package commit and are not represented here as newly committed work. Git status alone does not establish when each was authored or verify the deployed behavior:

- Modified: `docs/research/competitor-analysis.md`
- Modified: `frontend/dashboard.html`
- Modified: `frontend/history.html`
- Modified: `frontend/index.html`
- Modified: `frontend/js/auth.js`
- Modified: `frontend/js/navbar.js`
- Modified: `frontend/login.html`
- Modified: `frontend/register.html`
- Modified: `frontend/video-analysis.html`
- Untracked: `.gitignore`
- Untracked: `docs/SHRUTHIKA_DAY1_DAY2_COMPLETION.md`
- Untracked business documents: `docs/business/acquisition-plan.md`, `docs/business/break-even-analysis.md`, `docs/business/business-model-canvas.md`, `docs/business/customer-segments.md`, `docs/business/pricing-strategy.md`
- Untracked frontend controllers: `frontend/js/dashboard.js`, `frontend/js/history.js`

The new evidence screenshots and requested report files are this task's deliverables and are listed separately in the verification report.

## Commit-hash note

A commit cannot contain its own final Git hash without changing that hash. The report-package commit hash is therefore recorded in the subsequent contribution-log update commit and final handoff; the hash of that subsequent update is provided in Git history and the handoff rather than embedded recursively in this document.

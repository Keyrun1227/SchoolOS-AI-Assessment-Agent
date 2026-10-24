## SchoolOS AI v0.10.22 — targeted homepage polish and AI paper audit

# SchoolOS AI — Assessment Agent v0.10.10 (targeted retest mapping + timetable + revision UX)

# Windows quick start (one double-click)

1. Extract the **entire ZIP** to a writable folder (for example `C:\SchoolOS`).
2. Double-click **`START-SCHOOLOS.bat`** in the extracted project root.
3. On the first run, it creates a private `.env`, generates the authentication secret, offers to save your optional Gemini key (hidden input), creates a separate `database\schoolos_manual_test.sqlite` only if one does not already exist, installs/checks Python and Node packages, runs the repeatable migration, starts the backend and frontend in separate command windows, and opens the browser.
4. Use `http://localhost:3000`. Backend health is `http://127.0.0.1:8000/health`.

Requirements: Python 3.11+ and Node.js 20+ (npm included), plus internet access for the first dependency install. Keep both server windows open. To stop, press **Ctrl+C** in each server window. The launcher preserves your `.env` and local test database on later runs; it does not replace either. If no AI key is entered, the demo can use the app's local-template fallback; provider-backed AI generation needs your own valid key. Never share `.env` or use this demo with real student data.

The original manual setup remains documented in `RUN-LOCALLY.md` for troubleshooting.

---


**Functional test release; not production-ready.** This is an incremental update of the existing connected SchoolOS application. The v0.9.0, v0.10.3, v0.10.4 and v0.10.5 ZIPs remain untouched.

## v0.10.10 demo-readiness updates

- Targeted retest topic IDs now carry into the created assessment scope. Questions are auto-mapped to those topics as **suggested / pending teacher review** rather than silently approved.
- The timetable supports Monday–Saturday. Saturday is populated in the packaged fictional demo database; older local databases without Saturday rows use a day-only Friday-pattern fallback rather than showing every weekday at once.
- Teacher revision work is grouped by assessment/class with student and topic totals; individual student-topic tasks are available inside expandable groups.
- Student Home summarizes revision by plan, My revision groups topic tasks by assessment, and My progress includes a compact learning-plan summary using published results and reviewed topic mappings.
- Backend regression tests: 51 passed. Frontend bridge syntax check passed. `npm install` timed out in this packaging environment, so a Next.js production build and full browser end-to-end acceptance are not verified in this checkpoint.

This remains a fictional-data demo. Complete browser acceptance and production security/deployment checks before hosting for customers.

## What changed in v0.10.6

### Simplified Assessment Studio
- Removed existing-exam-paper upload UI and retired the corresponding upload, extraction and correction APIs. The only paper creation path is AI generation; marks-sheet `.xlsx` upload remains available.
- Preserved the single authoritative draft and active wizard step, with Back/Continue and curriculum selections retained.
- Added the required **Custom Test** type and kept the standard Unit Test sample blueprint editable and clearly labelled as a school suggestion, not an official board pattern.
- Added batched question editing: add/remove/reorder, question text/type/marks/difficulty/options/answer key/rubric and curriculum topic. One **Save all changes** action replaces per-question save buttons. **Create Assessment** validates, saves the draft, approves the teacher-reviewed mappings and publishes it for marks entry. Unsaved edits prompt before close/navigation.
- Live total checks disable Create Assessment while question maximums do not reconcile. AI generation rejects invalid structure and falls back to deterministic code templates when the provider fails or returns invalid output.

### Curriculum mapping and generated paper
- AI topic suggestions receive stable curriculum IDs only when they match the selected scope; a non-match stays unmapped instead of receiving an invented ID.
- The tested code fallback generated the requested 20-mark pattern (5×1 MCQ, 3×2 short, 1×4 long, 1×5 structured), answer keys, rubrics and topic IDs from selected preview curriculum records.
- Preview curriculum is explicitly unverified. It cannot establish official textbook alignment. Live Gemini generation was not exercised in this run.

### Marks import, analysis and revision
- Added an assessment-specific Excel marks workbook download with actual assessment identifier, class/subject/type, student IDs and names, stable question IDs, per-question maximums, attendance dropdown, formulas and hidden metadata.
- Added real `.xlsx` upload parsing and preview. It validates assessment/school IDs, roster membership, question IDs/maximums, duplicate/unknown students, attendance, missing marks and invalid values. Nothing is saved until **Confirm Marks** is clicked. Existing saved marks are retained for blank cells where possible; changes to already saved marks trigger a separate explicit overwrite approval, and absence is not converted into zero.
- After online or imported marks are confirmed, the app opens evidence-based analysis. The teacher can generate/edit a revision plan and explicitly approve/assign it.
- Verified that the existing student account **Aarav Reddy — ST-0801** sees the same persisted test result and teacher-approved revision task. Parent/principal/teacher/student dashboards and access restrictions remain in place.

## Setup

Use `RUN-LOCALLY-CMD-v0.10.6.txt` for exact Windows CMD commands, demo login details, the 20-mark test blueprint and the Excel marks download/fill/upload procedure. Use a disposable database copy for testing. No new database migration is required; the implementation reuses the existing assessment, question, topic, marks and revision-plan tables.

## Verification actually run

- `pytest -q backend/tests`: **51 passed**.
- `frontend/tests/browser_mobile_assessment_wizard.py`: **passed**. Exercises search-selection of Force/Friction/Synthetic Fibres and Plastics, Back/Continue, standard/custom pattern changes, exact 20-mark/10-question blueprint, fallback question/topic validation, batched edits, Create Assessment, workbook download/fill/upload/preview/confirm, automatic analysis, teacher-approved revision plan, and Aarav ST-0801 result/revision views. No browser errors; no horizontal overflow at 390px.
- `frontend/tests/browser_authenticated_smoke.py`: **passed**. Four roles, 20 role-pages checked, 104 API calls; no page failures or browser errors (two expected unauthenticated startup probes returned 401).
- `frontend/tests/browser_workflow_acceptance.py`: **passed**. Existing marks register/print sheet, student doubt/reply, parent meeting routing, child privacy, parent progress and attendance.
- `python -m py_compile backend/app/main.py backend/tests/test_api.py frontend/tests/browser_mobile_assessment_wizard.py`: **passed**.
- `node --check frontend/public/schoolos-api-bridge.js`: **passed**.
- `npm install`: **timed out**. `npm run typecheck` and `npm run build` were attempted and failed because dependencies (`next`, React/TypeScript typings) are unavailable. A successful Next.js build is **not verified**.
- Live Gemini generation and photo-based OCR: **not tested / not implemented**. The deterministic fallback was tested with simulated provider outage and invalid provider output.

## Preserved release checksums

- v0.9.0: `c7dddf41b4ca34b8c570a155cc5f9f6c025f42fd75bb6d4095e67880c91bfed7`
- v0.10.3: `92aaae0bf9ceba2b07d9cc6ca85c54c2cb30ae3b08e879f561a616fa14d157d2`
- v0.10.4: `a1b87d3dc2c2d1d89eac6ec8518983f1d10b16535a498a4f7e4bfdf024665a0e`
- v0.10.5: `f0242edef457ef9c9bdd483d42a04fbae29fcb6c2f009a3c019c77c307902a7b`

The new v0.10.6 archive has its own adjacent `.sha256` file. Never place AI keys or `SCHOOL_OS_AUTH_SECRET` in frontend configuration, screenshots or source control.


## Windows one-click launcher troubleshooting (v0.10.9)

1. Extract the entire ZIP before running `START-SCHOOLOS.bat`.
2. Double-click `START-SCHOOLOS.bat`; the launcher now stays open on success and failure so the message is visible.
3. If it reports Python missing, install Python 3.11+ and enable “Add Python to PATH”. If it reports Node/npm missing, install Node.js 20 LTS or newer.
4. The first run needs internet access to install Python and npm packages. Re-run the same launcher after fixing a failed download.
5. Keep the two server windows open. Visit `http://localhost:3000`.
6. Do not share `.env`; it can contain your private AI API key and authentication secret.

The launcher is a Windows batch file and has not been executed on a real Windows desktop as part of this packaging check.


## Brand experience and safe local testing

The frontend brand homepage is the first screen. It includes the product story, a three-scenario interactive mini-mission, fictional demo credentials for Principal/Teacher/Student/Parent, and a contact finale with an animated clickable SchoolOS guide character. Selecting a role opens `/workspace?role=...`; the workspace has a return-to-brand action.

### Local Windows test

1. Install Python 3.12+ and Node.js 20+.
2. Double-click `START-SCHOOLOS-LOCAL.bat`.
3. It creates/reuses `backend\\.venv`, installs dependencies, creates a separate `database\\schoolos_manual_test.sqlite` copy from the packaged seed (only if the local test DB does not exist), refreshes the four fictional local demo accounts, creates a temporary local auth secret, and starts frontend/backend in separate windows.
4. Open `http://localhost:3000`. API docs are at `http://127.0.0.1:8000/docs`.
5. Keep both server windows open. The local launcher does not connect to or modify Render.

The contact email defaults to `hello@schoolos.ai` as a **placeholder only**. Replace it with an email address you control before production deployment by setting `NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL` in the Render frontend environment and rebuilding. Also update `frontend/.env.local.example` and the local launcher if you want that address in local tests. Do not assume the placeholder mailbox exists.

### Safe pre-push workflow

- Run `CHECK-BEFORE-PUSH.bat` to run TypeScript checks, a Next.js production build, Python syntax checks, and `git diff --check`.
- `PUSH-FEATURE-BRANCH.bat` repeats checks and can commit/push only the current non-main feature branch after explicit confirmation. It refuses `main`/`master` and never merges branches.
- Review the resulting GitHub feature branch and open a Pull Request. Render remains unchanged while changes are only on a feature branch, assuming the Render service is configured to deploy from `main`. Merge only after the PR and production checks are reviewed.

### Brand and URL

Keep the product name **SchoolOS AI**. Keep the current Render URL while testing. Renaming a Render service or changing the public hostname can change the URL and requires updating the backend `CORS_ORIGINS` to include the new exact frontend origin, then redeploying the backend. Do not change the hostname just to change the displayed brand name.


## Discovery arcade and anonymous visitor counter

The brand homepage includes an interactive Scout navigation map, persistent mission progress in the current browser, and a public unique-browser counter. The counter stores a SHA-256 hash of a random browser-local identifier, not names, email addresses, IP addresses, or device fingerprints. It counts browser profiles, not people; clearing browser storage or using another browser can create another count. The count is only as durable as the backend SQLite database storage configured by the deployment. For a durable production count on Render, ensure the database is stored on a persistent disk or move this small analytics table to a persistent managed database.

The counter uses `POST /api/public/visit` and `GET /api/public/visit-count`. These endpoints are public and do not require a SchoolOS login. The local startup script points the frontend at the local API and uses an isolated local demo database.

## Academy Simulation redesign (October 2026)

The public homepage now uses a cinematic, responsive game-world visual system: a layered 3D-style academy scene built with CSS perspective, orbital structures and a sci-fi grid; a freely roaming Scout companion; a command-console interaction; and interactive role-specific holographic diagrams for Principal, Teacher, Student and Parent. The four role portals still lead to the existing `/workspace?role=...` flow and preserve the existing backend/authentication implementation. The role diagram is a concept visualization using example values, not live school data. Scout's command console is a guided demo helper, not a connected LLM chat service.

### Anonymous visitor counter and persistence

The browser creates a random local ID and sends it to `POST /api/public/visit`. The backend stores only its SHA-256 hash in `schoolos_public_visitors`; `GET /api/public/visit-count` reads the count. This counts browser profiles, not verified individual people. Clearing browser storage or using another profile can create another count. No names, emails, or device fingerprints are collected.

The counter is only persistent across backend restarts/deployments if `SCHOOL_OS_DB_PATH` points to a database file on persistent storage. On Render, attach a persistent disk to the backend service and set `SCHOOL_OS_DB_PATH` to a file path under that disk (for example `/var/data/schoolos_demo_v3.sqlite`), then ensure the existing database is present at that path before switching the application to it. Do not point the production app at an empty SQLite file without copying/migrating the current database, because this application uses that DB for school and auth data too. Back up the DB before changing the path. If the service is not configured with persistent storage, visitor counts may reset when its filesystem is replaced.

Set frontend environment variables on the deployed frontend:
- `NEXT_PUBLIC_API_BASE_URL=https://schoolos-backend-api.onrender.com` (use your actual backend URL).
- `NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL` to an inbox you control; the default `hello@schoolos.ai` is only a placeholder.

Keep `SCHOOL_OS_AUTH_SECRET` configured as a strong, stable backend secret, and ensure backend `CORS_ORIGINS` includes the exact frontend origin. Never commit `.env` or secrets.

### Safe local review and feature branch workflow

1. Extract this ZIP and copy its contents over the existing clone; preserve the clone's `.git` directory, local `.env` files and local database.
2. Run `START-SCHOOLOS-LOCAL.bat` and inspect the page on desktop and mobile.
3. Run `CHECK-BEFORE-PUSH.bat` to run frontend typecheck/build, Python checks and backend tests.
4. Run `PUSH-FEATURE-BRANCH.bat` from a non-main feature branch. It stages the main app/style/backend/test/docs and helper scripts, asks for explicit confirmation, and pushes only the current branch. Open a PR and review it before merging. It never merges to main itself.

## 3D Academy redesign checkpoint — 2026-10-24

This checkpoint is a **local review build**. It does not push to GitHub, merge to `main`, or deploy to Render. Start with `START-SCHOOLOS.bat` / `START-SCHOOLOS-LOCAL.bat` and review locally before requesting a separate deployment step.

### Design and interactions
- Refined the public academy to a midnight navy, cyan, teal and indigo visual system; retained the existing CSS-built layered academy scene and Scout character while improving the atmosphere and contrast.
- Scout now opens a curated guided-tour console with real selectable routes for SchoolOS overview, Teacher, Student, Parent, Principal, assessment workflow, learning mission and Contact Station. Free-text responses explicitly disclose that no generative AI provider is connected.
- Added an eight-stage interactive assessment-to-improvement workflow.
- Added `/contact`, with purpose selection, validation and an email-app fallback. It does **not** claim to send messages through a backend; set `NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL` to a real inbox before testing that path.
- Added `/puzzle`, a keyboard/touch-friendly three-step learning mission with correct/incorrect feedback, progress, reset and completion.
- Removed the prohibited internal visitor-count wording and old generic footer line. Visitor count remains subdued in the footer.
- Preserved existing API/backend source and role workspace route. Public role charts are labelled illustrative in context; they are not live school records.

### Known limitations
- The academy scene and Scout remain CSS-rendered layered artwork, **not a Three.js/WebGL scene**. This checkpoint did not add a large 3D dependency because package installation could not complete in this environment. It should be treated as an improved game-style web experience, not a verified true-3D game engine implementation.
- Contact messages use the visitor's email application; there is no verified contact submission endpoint in the inspected backend.
- Visitor analytics count stable anonymous browser identifiers, not guaranteed unique people. Deployment persistence depends on the configured SQLite path and persistent disk. Do not change the production DB path without verifying the school/authentication database contents.
- Demo role visualizations contain illustrative sample values. They do not represent live records.

### Verification for this checkpoint
- `python -m pytest -q backend/tests`: **52 passed**.
- Python compile check for `backend/app/main.py`: **passed**.
- TypeScript transpile/syntax check for the home, contact, puzzle and layout TSX files: **passed**.
- Public source check for both prohibited footer phrases: **passed**.
- `npm ci --no-audit --no-fund`: **timed out after 300 seconds** in this environment; therefore `npm run typecheck`, `next build`, browser automation, WebGL fallback and responsive visual browser review are **not verified**. Run `CHECK-BEFORE-PUSH.bat` on the local Windows machine after dependency installation and do not push if it fails.

## Scout Gemini assistant (v0.10.8 immersive refresh)

Scout's chat requests are sent to the FastAPI backend at `POST /api/scout/chat`. The API key is server-only; it must never be added to a `NEXT_PUBLIC_*` variable or committed to source control.

- `SCOUT_GEMINI_API_KEY` — separate Gemini key for Scout. It does not fall back to `GEMINI_API_KEY`; if missing, guided navigation remains available but Gemini-generated Scout answers are disabled.
- `SCOUT_GEMINI_MODEL` — optional model override for Scout; Scout defaults independently to `gemini-2.5-flash`. The local startup checker may select and persist a model supported by that Scout key.
- `GEMINI_API_KEY` and `GEMINI_MODEL` are reserved for question-paper generation; Scout does not borrow the paper-generation key or model setting.
- Add these values in Render's **backend service** Environment settings, then redeploy the backend. Do not place Gemini keys in frontend environment variables.
- If no key is configured, Scout returns a clearly labelled guided fallback and allowlisted navigation still works. Gemini failures, quota limits and timeouts also return a fallback response.
- Scout is intentionally a SchoolOS product guide, not an unrestricted chatbot. Navigation actions are constrained to an allowlist and client registry; public demo numbers remain illustrative.
- The current Contact Station prepares an email draft; there is no verified server-side contact submission endpoint in this baseline. Configure `NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL` in the frontend service to an inbox you control.
- Public visitor analytics use the existing SQLite database. Configure `SCHOOL_OS_DB_PATH` to the same persistent database volume used by the application; do not point it at a new empty database because authentication and school records share that database.

### Local verification

Run backend checks from `backend` with `pytest -q`. Run frontend checks from `frontend` with `npm ci`, `npm run typecheck`, and `npm run build`. `CHECK-BEFORE-PUSH.bat` runs the consolidated checks on a Windows development machine. The 3D-like public environment currently uses CSS spatial composition and animated layers; it does not yet include a Three.js/WebGL renderer. WebGL-specific validation therefore does not apply to this build.

## v0.10.15 local Gemini startup verification

Run `START-SCHOOLOS.bat` on Windows. If either key is missing, the local setup asks for it with hidden terminal input. After backend dependencies are ready, startup runs `backend/scripts/check_gemini_keys.py` and sends a small live request separately for `GEMINI_API_KEY` (question-paper generation) and `SCOUT_GEMINI_API_KEY` (Scout). The output says `CONNECTED` only after a model returns text; a configured value alone is not considered ready.

If a configured model is not available to a key, the checker queries models accessible to that key, tests compatible `generateContent` models and saves a working model choice to the corresponding local setting (`GEMINI_MODEL` or `SCOUT_GEMINI_MODEL`). These settings remain separate, and the keys are never shared or printed. If a provider check fails, startup reports the affected feature as not ready but continues with the local demo and any non-AI fallback. The check requires internet access and uses a tiny test prompt.

The homepage also includes the optional **SchoolOS Intelligence Experience** and a multi-phase interactive learning investigation. Their public demo signals are illustrative and do not read or modify real school records.


## v0.10.16 Scout and mission reliability update

See `IMPLEMENTATION-REPORT-v0.10.16-SCOUT-MISSION-INTELLIGENCE.md` for the Scout response compatibility fix, local demo environment precedence, clearer homepage mission, whole-site intelligence mode, and verification limits.

### v0.10.17 — Cinematic Scout & Mission Rewards
See `IMPLEMENTATION-REPORT-v0.10.17-CINEMATIC-SCOUT-MISSIONS.md` for Scout response cleanup, mission score/celebration, whole-site Intelligence Active effects, contact theme alignment, validation results, and deployment status.


## v0.10.18 — Three-mission cinematic Scout update

See `IMPLEMENTATION-REPORT-v0.10.18-THREE-MISSION-CINEMATIC-SCOUT.md` for the game scoring/progression, full-page Intelligence Active transit, Scout roaming changes, checks performed, and browser-build limitations.


## v0.10.19 — Robot Arrival, Scout Controls and Reality Break

See `IMPLEMENTATION-REPORT-v0.10.19-ROBOT-REALITY-BREAK.md` for scope, preserved areas, tests and explicit browser/build limitations. This update has not been deployed.


## v0.10.20 — Persistent hero robot and Scout response safety

See `IMPLEMENTATION-REPORT-v0.10.20-PERSISTENT-ROBOT-AND-SCOUT-SAFETY.md` for root-cause findings, changed files, test results and verification limitations. This build has not been deployed.

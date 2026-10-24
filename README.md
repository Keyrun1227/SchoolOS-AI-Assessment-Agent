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

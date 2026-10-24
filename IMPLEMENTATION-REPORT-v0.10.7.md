# SchoolOS AI v0.10.7 — Revision programme workflow

## Baseline protection
- Created from the v0.10.6 working copy at a separate v0.10.7 workspace.
- v0.10.5 and v0.10.6 archives were not overwritten.

## Implemented in this increment
- Revision action now builds a whole-class plan and automatically prepares personal plan drafts for each eligible student with below-threshold topic evidence, instead of requiring the teacher to select and generate each student's plan individually.
- When no topic has a class average below the threshold but reviewed topic evidence is complete, the class plan uses the assessment's approved mapped topics as a general reinforcement plan rather than failing with “No class-level weak topics”.
- The teacher can review/edit the class plan, then explicitly confirm approval of the programme. The action approves the class plan and generated personal plans and creates their persisted revision tasks through the existing approval API.
- Student/parent portals continue to read shared persisted assessment result and revision task records; results notifications are created by the existing marks-confirmation flow.
- No existing schema migration added.

## Verification performed
- `node --check frontend/public/schoolos-api-bridge.js` — passed.
- `python -m pytest -q backend/tests` — 51 passed.
- Backend route and data behavior is covered by the existing suite. The new multi-plan browser interaction has not yet been exercised in a real browser against a running server.
- Next.js build remains unverified because npm dependencies were not installed in the prior environment (npm install timed out). No claim of a successful Next.js build is made.

## Important limitations
- The batch approval loops over individual existing approval endpoints; if a later request fails, earlier plans may already be approved. The UI reports the failure and advises checking statuses before retrying. A future improvement should make programme approval transactional/idempotent as a single backend endpoint.
- This is a functional demo/test release, not production-ready. Curriculum preview data remains unverified against official textbooks; synthetic demo marks are not real student results.


## Windows one-click startup added after v0.10.7 implementation

- `START-SCHOOLOS.bat` checks Python/Node/npm, creates/reuses `.venv`, invokes `scripts/windows_first_run.py`, installs backend/frontend dependencies when needed, runs the idempotent migration, then opens backend and frontend in separate command windows and launches the browser.
- `scripts/windows_first_run.py` creates `.env` only when missing, generates a random auth secret if missing/too short, offers a hidden optional Gemini-key prompt only when no provider key exists, and copies the packaged synthetic database to `database/schoolos_manual_test.sqlite` only if the disposable DB does not exist. Existing local settings and demo changes are preserved.
- `RUN-BACKEND.bat` and `RUN-FRONTEND.bat` are the two server entry points. `STOP-SCHOOLOS.md` documents safe shutdown and intentional demo reset.
- Launcher scripts were reviewed and the Python helper syntax-checked in packaging; they were not executed on a Windows host in this environment. First-run package installation requires working internet and can fail if the package registry is unavailable.


## v0.10.9 packaging addendum — Windows launcher
- Fixed the one-click launcher batch script to avoid unescaped parentheses inside grouped command blocks, a likely cause of CMD parsing problems.
- Startup success and failure paths now pause so the console does not immediately disappear and users can read errors.
- Updated launcher guidance and version marker.
- Static checks performed in the packaging environment; actual execution on Windows remains unverified.

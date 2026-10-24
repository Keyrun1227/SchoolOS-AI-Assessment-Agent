# SchoolOS AI — connected-workflow release candidate setup (v0.9)

# Easiest Windows setup

For normal local testing, you do **not** need to open two terminals or type all commands manually:

1. Extract the full ZIP.
2. Double-click `START-SCHOOLOS.bat` in the project root.
3. Wait for dependency installation and migration to finish. The script opens backend and frontend windows and opens `http://localhost:3000`.

Requires Python 3.11+, Node.js 20+ and internet access for first-time package installation. First run creates `.env` and a disposable test database only if missing. Existing `.env` keys and the test database are preserved on later runs. A Gemini key is optional for local demo fallback; provider-backed AI features require your own key. Keep the two server windows open and press Ctrl+C in each to stop.

The detailed manual instructions below are retained for troubleshooting.

---


**Status: interim checkpoint, not production-ready.** The original demo UI is preserved and a number of sections use the SQLite API. This release includes CSV/PDF/XLSX report exports and clearly labelled synthetic Anika Class 5B results/attendance, plus connected demo identities and parent updates/meeting requests. It is not fully accepted. See `docs/IMPLEMENTATION-ACCEPTANCE-TRACKER-v0.9.md` for the per-page status.

## Requirements

- Windows 10/11, 64-bit.
- Python 3.11+ and Node.js 20+ with npm.
- Internet access to install Python and frontend packages.
- Optional: Tesseract OCR for scanned image/PDF extraction; optional backend-only `GEMINI_API_KEY` (recommended for your planned Gemini testing) or `OPENAI_API_KEY` for live AI paper generation.

## 1. Extract and protect the database

Extract the ZIP to a writable path, for example `C:\SchoolOS-AI-Assessment-Agent-v0.10.4`, then open PowerShell:

```powershell
cd C:\SchoolOS-AI-Assessment-Agent-v0.10.4
Copy-Item .\database\schoolos_demo_v3.sqlite .\database\schoolos_manual_test.sqlite
$env:SCHOOL_OS_DB_PATH = (Resolve-Path .\database\schoolos_manual_test.sqlite).Path
```

The app should use the disposable `schoolos_manual_test.sqlite`, not the packaged source copy. The packaged database contains synthetic demo data and four local test accounts. Do not use this app with real student records.
The packaged database includes generated historical comparison data for Principal Reports and School performance, plus clearly labelled synthetic Class 5B results and attendance for Anika and a 13-student demo cohort. If you are updating an existing v0.4.4 `schoolos_manual_test.sqlite`, first stop the backend and run this idempotent seeder once after extracting this checkpoint:

```powershell
cd C:\SchoolOS-AI-Assessment-Agent-v0.10.4\backend
$env:SCHOOL_OS_DB_PATH = (Resolve-Path ..\database\schoolos_manual_test.sqlite).Path
python .\scripts\seed_historical_performance_baselines.py
```

This adds only missing synthetic prior-year comparison records and the historical Grade 10 alumni cohort; it does not delete or replace current records. If you want to keep your existing local folder, copy `backend\scripts\seed_historical_performance_baselines.py` from this checkpoint into that folder and run it with `SCHOOL_OS_DB_PATH` pointing to your existing manual-test database.

## 2. Configure AI (optional)

For the exact Windows CMD commands (including Gemini API key setup), use `RUN-LOCALLY-CMD-v0.10.4.txt`.

Copy `.env.example` to `.env` in the project root and set `GEMINI_API_KEY` to your own key. The default `AI_PROVIDER=auto` selects Gemini when that key is present. `GEMINI_MODEL` defaults to `gemini-2.5-flash`; change it in `.env` if your Google AI Studio project has a different available model. Keep `.env` private; never put the key in frontend configuration, source code or a ZIP. The backend has a local-template fallback when no AI key is configured.

The AI key enables provider-backed paper generation and AI-targeted retest generation. It does not replace teacher review, topic mapping approval or the normal marks-entry workflow. Free-tier quotas vary by model/account and can be exhausted.

## 3. Start the backend

In Terminal A:

```powershell
cd C:\SchoolOS-AI-Assessment-Agent-v0.10.4\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
# Additive v0.10 migration (safe to rerun; preserve a backup before migrating a database)
python .\scripts\migrate_v010.py
$authBytes = New-Object byte[] 48
[System.Security.Cryptography.RandomNumberGenerator]::Fill($authBytes)
$env:SCHOOL_OS_AUTH_SECRET = [Convert]::ToBase64String($authBytes)
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Leave this terminal open. Check `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/docs`. Health should report database integrity `ok`. Keep the secret in the same terminal session as Uvicorn; it must be at least 32 bytes and is not stored in the ZIP.

## 4. Start the frontend

In Terminal B:

```powershell
cd C:\SchoolOS-AI-Assessment-Agent-v0.10.4\frontend
Copy-Item .env.local.example .env.local -ErrorAction SilentlyContinue
Set-Content .env.local 'NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000'
npm install
npm run typecheck
npm run build
npm run dev
```

Open `http://localhost:3000`. If `npm install` fails with `EAI_AGAIN`, `ENOTFOUND`, or a registry timeout, resolve internet/DNS/proxy access and retry. The frontend install, typecheck and production build could not be verified in the packaging environment because npm install timed out; do not treat the ZIP as a verified production build until these commands pass on your machine.

## 5. Local demo logins

These credentials are for fictional demo data only:

| Role | Email | Password |
|---|---|---|
| Principal | `principal.demo@schoolos.test` | `Principal-Demo-2026!` |
| Teacher | `teacher.demo@schoolos.test` | `Teacher-Demo-2026!` |
| Student | `student.demo@schoolos.test` | `Student-Demo-2026!` |
| Parent | `parent.demo@schoolos.test` | `Parent-Demo-2026!` |

Sign out before testing another role. The role preview selector is not authentication. A School Admin login/provisioning workflow is not included in the four-role acceptance scope and remains incomplete.

## 6. Backend tests

```powershell
cd C:\SchoolOS-AI-Assessment-Agent-v0.10.4\backend
.\.venv\Scripts\Activate.ps1
pytest -q
```

For v0.10.4, run the targeted assessment and authentication tests listed in RUN-LOCALLY-CMD-v0.10.4.txt. The full backend suite was attempted but did not complete reliably in suite-order execution in the packaging environment; do not treat it as fully passing. These are automated API/unit/integration/security tests, not exhaustive proof of every endpoint, every IDOR vector, or every browser action.

## 7. Browser smoke test (optional)

The repository includes `frontend\tests\browser_authenticated_smoke.py` and `frontend\tests\browser_workflow_acceptance.py`. In the packaging environment with Chromium and a disposable SQLite copy, the authenticated smoke test checked navigation/content for 20 role pages with no post-login browser errors. The workflow test verified the question-wise marks register and print sheet, student question submission, teacher reply, student reply visibility, parent meeting request persistence and child switching. To run it locally, install Playwright for Python and a Chromium browser, keep the backend running, and set `SCHOOLOS_TEST_API_URL` to the backend URL. On Windows, set `SCHOOLOS_CHROMIUM_PATH` to your Chromium/Chrome executable path if it is not discovered automatically. This smoke test does not replace manual verification of every form, filter, export and full academic workflow.

## Known limitations

- Some original sections/actions still contain static demo text or partial interactions; see `docs/IMPLEMENTATION-ACCEPTANCE-TRACKER-v0.8.md`.
- CSV, PDF and XLSX performance exports are implemented; PDF/XLSX generation is covered by backend tests.
- Parent meeting requests are routed to the selected teacher or Principal in the in-app inbox; parent status updates are saved and surfaced in-app. External email/SMS delivery is not configured.
- After marks are confirmed, SchoolOS creates deduplicated in-app result notifications for linked students and parents and class/school follow-up notifications for authorised staff. Notifications are not external push/email/SMS delivery.
- With no backend AI key, paper generation uses a deterministic local-template draft that must be reviewed and corrected by a teacher. Gemini is supported through `GEMINI_API_KEY`; OpenAI remains supported through `OPENAI_API_KEY`. No key is bundled.
- OCR is best-effort; scanned files require Tesseract and every extracted question requires teacher review.
- The School Admin UI/account-provisioning workflow is not complete.
- The app uses SQLite. PostgreSQL/RLS migration files are references only and have not been applied to a live database.


For connected workflow records, run `python .\scripts\seed_connected_demo_workflows.py` with `SCHOOL_OS_DB_PATH` pointing to the disposable DB. This is idempotent and non-destructive.

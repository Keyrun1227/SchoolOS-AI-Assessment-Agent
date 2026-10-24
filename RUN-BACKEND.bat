@echo off
setlocal
set "ROOT=%~dp0"
set "SCHOOL_OS_DB_PATH=%ROOT%database\schoolos_manual_test.sqlite"
cd /d "%ROOT%backend"
echo SchoolOS backend starting. Keep this window open.
"%ROOT%.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
echo Backend stopped. Press any key to close this window.
pause >nul

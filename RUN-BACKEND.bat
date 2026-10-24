@echo off
setlocal EnableExtensions EnableDelayedExpansion
set "ROOT=%~dp0"
if not defined SCHOOL_OS_DB_PATH set "SCHOOL_OS_DB_PATH=%ROOT%database\schoolos_manual_test.sqlite"
if not defined CORS_ORIGINS set "CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000"
set "SCHOOLOS_LOCAL_DEMO=1"

if exist "%ROOT%backend\.venv\Scripts\python.exe" (
  set "PYTHON_EXE=%ROOT%backend\.venv\Scripts\python.exe"
) else if exist "%ROOT%\.venv\Scripts\python.exe" (
  set "PYTHON_EXE=%ROOT%\.venv\Scripts\python.exe"
) else (
  echo ERROR: Python virtual environment missing. Run START-SCHOOLOS-LOCAL.bat first.
  pause
  exit /b 1
)

if not defined SCHOOL_OS_AUTH_SECRET (
  set "SCHOOL_OS_AUTH_SECRET_FILE=%TEMP%\schoolos-auth-secret-%RANDOM%-%RANDOM%.txt"
  "%PYTHON_EXE%" -c "import secrets; print(secrets.token_urlsafe(48))" > "!SCHOOL_OS_AUTH_SECRET_FILE!"
  if errorlevel 1 (
    echo ERROR: Could not generate a local auth secret.
    del "!SCHOOL_OS_AUTH_SECRET_FILE!" >nul 2>nul
    pause
    exit /b 1
  )
  set /p "SCHOOL_OS_AUTH_SECRET="<"!SCHOOL_OS_AUTH_SECRET_FILE!"
  del "!SCHOOL_OS_AUTH_SECRET_FILE!" >nul 2>nul
  set "SCHOOL_OS_AUTH_SECRET_FILE="
)
if not defined SCHOOL_OS_AUTH_SECRET (
  echo ERROR: Authentication secret is missing.
  pause
  exit /b 1
)

cd /d "%ROOT%backend"
echo SchoolOS LOCAL backend starting at http://127.0.0.1:8000
echo Database: %SCHOOL_OS_DB_PATH%
echo Keep this window open.
"%PYTHON_EXE%" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
echo Backend stopped. Press any key to close.
pause >nul

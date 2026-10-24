@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"
title SchoolOS AI - Local Demo Launcher
echo ============================================================
echo         SCHOOLOS AI - LOCAL DEMO STARTUP
echo ============================================================
echo This starts a LOCAL disposable SQLite demo, not Render.
echo Project: %CD%
echo.
echo [0/7] Checking local Gemini configuration...
if defined SCHOOLOS_SKIP_GEMINI (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0CONFIGURE-GEMINI-LOCAL.ps1" -NonInteractive
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0CONFIGURE-GEMINI-LOCAL.ps1"
)
if errorlevel 1 (
  echo WARNING: Gemini setup could not be completed. Startup will continue; AI features may be unavailable.
)
echo.

where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo ERROR: Python 3.12+ was not found. Install Python and retry.
    goto :fail
  )
  set "PY_CMD=python"
) else (
  set "PY_CMD=py -3.12"
)

where node >nul 2>nul
if errorlevel 1 (
  echo ERROR: Node.js 20+ was not found. Install Node.js and retry.
  goto :fail
)
where npm >nul 2>nul
if errorlevel 1 (
  echo ERROR: npm was not found. Reinstall Node.js with npm included.
  goto :fail
)

if not exist "backend\.venv\Scripts\python.exe" (
  echo [1/7] Creating backend virtual environment...
  %PY_CMD% -m venv backend\.venv
  if errorlevel 1 goto :fail
) else (
  echo [1/7] Reusing backend virtual environment.
)
set "PYTHON_EXE=%CD%\backend\.venv\Scripts\python.exe"

echo [2/7] Installing/checking backend dependencies...
"%PYTHON_EXE%" -m pip install -r backend\requirements.txt
if errorlevel 1 goto :fail
echo.
echo [2.5/7] Testing both Gemini keys with live provider requests...
"%PYTHON_EXE%" backend\scripts\check_gemini_keys.py
if errorlevel 1 (
  echo WARNING: One or both Gemini integrations are NOT READY. Read the diagnostics above.
  echo The local demo will still start; guided Scout actions and non-AI fallbacks may remain available.
) else (
  echo Both Gemini integrations returned successful test responses.
)
echo.
if not exist "database\schoolos_manual_test.sqlite" (
  echo [3/7] Creating isolated LOCAL demo database from the packaged seed...
  copy /y "database\schoolos_demo_v3.sqlite" "database\schoolos_manual_test.sqlite" >nul
  if errorlevel 1 goto :fail
) else (
  echo [3/7] Reusing local-only demo database.
)

set "SCHOOL_OS_DB_PATH=%CD%\database\schoolos_manual_test.sqlite"
set "CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000"
set "SCHOOL_OS_AUTH_SECRET_FILE=%TEMP%\schoolos-auth-secret-%RANDOM%-%RANDOM%.txt"
"%PYTHON_EXE%" -c "import secrets; print(secrets.token_urlsafe(48))" > "%SCHOOL_OS_AUTH_SECRET_FILE%"
if errorlevel 1 (
  echo ERROR: Could not generate a local auth secret.
  del "%SCHOOL_OS_AUTH_SECRET_FILE%" >nul 2>nul
  goto :fail
)
set /p "SCHOOL_OS_AUTH_SECRET="<"%SCHOOL_OS_AUTH_SECRET_FILE%"
del "%SCHOOL_OS_AUTH_SECRET_FILE%" >nul 2>nul
set "SCHOOL_OS_AUTH_SECRET_FILE="
if "%SCHOOL_OS_AUTH_SECRET%"=="" (
  echo ERROR: Could not generate a local auth secret.
  goto :fail
)


echo [4/7] Preparing LOCAL fictional demo accounts...
"%PYTHON_EXE%" backend\scripts\create_demo_accounts.py
if errorlevel 1 goto :fail

echo [5/7] Configuring frontend to use localhost only...
(
  echo NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
  echo NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL=schoolosai.education@gmail.com
) > "frontend\.env.local"

if not exist "frontend\node_modules\next\package.json" (
  echo [6/7] Installing frontend dependencies...
  pushd frontend
  call npm ci
  if errorlevel 1 (
    popd
    goto :fail
  )
  popd
) else (
  echo [6/7] Frontend dependencies already installed.
)

echo [7/7] Starting backend and frontend in separate windows...
start "SchoolOS Local Backend" "%ComSpec%" /k ""%CD%\RUN-BACKEND.bat""
if errorlevel 1 goto :fail
start "SchoolOS Local Frontend" "%ComSpec%" /k ""%CD%\RUN-FRONTEND.bat""
if errorlevel 1 goto :fail

echo.
echo Waiting 10 seconds for local services...
timeout /t 10 /nobreak >nul
start "" "http://localhost:3000"
echo.
echo ============================================================
echo Local frontend: http://localhost:3000
echo Backend health: http://127.0.0.1:8000/health
echo API docs:       http://127.0.0.1:8000/docs
echo.
echo Keep both server windows open. Nothing is pushed to GitHub.
echo Render environment and live database are not changed by this BAT.
echo Contact email: schoolosai.education@gmail.com
echo Set NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL in the Render FRONTEND service for production.
echo ============================================================
pause
exit /b 0

:fail
echo.
echo STARTUP FAILED. Read the error above.
echo No GitHub push or Render deployment was started.
pause
exit /b 1

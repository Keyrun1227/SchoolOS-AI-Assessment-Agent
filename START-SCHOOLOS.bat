@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title SchoolOS AI - One Click Launcher

 echo ============================================================
 echo             SCHOOLOS AI - ONE CLICK START
 echo ============================================================
 echo Project folder: %CD%
 echo.

where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo ERROR: Python was not found.
    echo Install Python 3.11 or newer from python.org and select Add Python to PATH.
    goto :fail
  )
  set "PYTHON_CMD=python"
) else (
  set "PYTHON_CMD=py"
)

where node >nul 2>nul
if errorlevel 1 (
  echo ERROR: Node.js was not found.
  echo Install Node.js 20 LTS or newer from nodejs.org, then retry.
  goto :fail
)
where npm >nul 2>nul
if errorlevel 1 (
  echo ERROR: npm was not found.
  echo Reinstall Node.js with npm included, then retry.
  goto :fail
)

if not exist "scripts\windows_first_run.py" (
  echo ERROR: Setup helper is missing. Extract the entire ZIP first.
  goto :fail
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/6] Creating Python virtual environment...
  %PYTHON_CMD% -m venv .venv
  if errorlevel 1 goto :fail
) else (
  echo [1/6] Reusing existing Python virtual environment.
)

set "SCHOOL_OS_DB_PATH=%CD%\database\schoolos_manual_test.sqlite"
echo [2/6] Preparing private settings and a separate demo database...
.venv\Scripts\python.exe scripts\windows_first_run.py
if errorlevel 1 goto :fail

echo [3/6] Installing/checking backend packages. First run may take several minutes...
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if errorlevel 1 goto :fail

echo [4/6] Applying database migrations...
.venv\Scripts\python.exe backend\scripts\migrate_v010.py
if errorlevel 1 goto :fail

if not exist "frontend\node_modules\next\package.json" (
  echo [5/6] Installing frontend packages. First run may take several minutes...
  pushd frontend
  call npm install
  if errorlevel 1 (
    popd
    goto :fail
  )
  popd
) else (
  echo [5/6] Reusing installed frontend packages.
)

if not exist "frontend\.env.local" (
  if exist "frontend\.env.local.example" copy /y "frontend\.env.local.example" "frontend\.env.local" >nul
)

echo [6/6] Starting backend and frontend in separate windows...
start "SchoolOS Backend - keep this window open" "%ComSpec%" /k ""%CD%\RUN-BACKEND.bat""
if errorlevel 1 goto :fail
start "SchoolOS Frontend - keep this window open" "%ComSpec%" /k ""%CD%\RUN-FRONTEND.bat""
if errorlevel 1 goto :fail

echo.
echo Waiting 8 seconds before opening the browser...
timeout /t 8 /nobreak >nul
start "" "http://localhost:3000"
echo.
echo ============================================================
echo SchoolOS startup commands have been launched.
echo Frontend:       http://localhost:3000
echo Backend health: http://127.0.0.1:8000/health
echo API docs:       http://127.0.0.1:8000/docs
echo ============================================================
echo Keep both server windows open while using SchoolOS.
echo This launcher will stay open so you can read this message.
echo Press any key to close this launcher window.
pause >nul
exit /b 0

:fail
echo.
echo ============================================================
echo STARTUP FAILED. Read the error above.
echo Install missing prerequisites, check internet access, and retry.
echo This window will stay open until you press a key.
echo ============================================================
pause
exit /b 1

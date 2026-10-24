@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title SchoolOS - Pre-push checks
echo ============================================================
echo             SCHOOLOS - PRE-PUSH CHECKS
echo ============================================================
echo This script validates local source only. It never deploys to Render.
echo.

where node >nul 2>nul
if errorlevel 1 (echo ERROR: Node.js is missing.& goto :fail)
where npm >nul 2>nul
if errorlevel 1 (echo ERROR: npm is missing.& goto :fail)
where py >nul 2>nul
if errorlevel 1 (echo ERROR: Python launcher is missing.& goto :fail)

if not exist "frontend\node_modules\next\package.json" (
  echo Installing frontend dependencies...
  pushd frontend
  call npm ci
  if errorlevel 1 (popd& goto :fail)
  popd
)

echo [1/6] TypeScript check...
pushd frontend
call npm run typecheck
if errorlevel 1 (popd& goto :fail)

echo [2/6] Production build...
call npm run build
if errorlevel 1 (popd& goto :fail)
popd
git restore -- frontend/tsconfig.tsbuildinfo >nul 2>nul

echo [3/6] Python syntax check...
py -3.12 -m compileall -q backend\app backend\scripts
if errorlevel 1 (
  python -m compileall -q backend\app backend\scripts
  if errorlevel 1 goto :fail
)

echo [4/6] Backend API tests...
if exist "backend\.venv\Scripts\python.exe" (
  "backend\.venv\Scripts\python.exe" -m pytest backend\tests -q
  if errorlevel 1 goto :fail
) else (
  py -3.12 -m pytest backend\tests -q
  if errorlevel 1 goto :fail
)

echo [5/6] Git whitespace check...
git diff --check
if errorlevel 1 goto :fail

echo [6/6] Current branch and changed files...
git branch --show-current
git status --short

echo.
echo CHECKS PASSED. Review the changed files before pushing.
echo This script did not commit, push, merge, or deploy anything.
pause
exit /b 0

:fail
echo.
echo CHECKS FAILED. Do not push until the error is fixed.
pause
exit /b 1

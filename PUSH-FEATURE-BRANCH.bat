@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title SchoolOS - Safe feature branch push
echo ============================================================
echo         SCHOOLOS - SAFE FEATURE BRANCH PUSH
echo ============================================================
echo This script refuses to push main/master. It never merges or deploys.
echo.
for /f %%B in ('git branch --show-current') do set "CURRENT_BRANCH=%%B"
if "%CURRENT_BRANCH%"=="" (echo ERROR: Not inside a Git repository.& goto :fail)
if /i "%CURRENT_BRANCH%"=="main" (echo ERROR: You are on main. Switch to a feature branch first.& goto :fail)
if /i "%CURRENT_BRANCH%"=="master" (echo ERROR: You are on master. Switch to a feature branch first.& goto :fail)
echo Current branch: %CURRENT_BRANCH%
echo.
call "%~dp0CHECK-BEFORE-PUSH.bat"
if errorlevel 1 goto :fail

echo.
echo Only the following project files will be staged:
echo - 3D academy homepage, styles, layout and workspace
echo - API bridge
echo - anonymous visitor counter API, tests, documentation and local test/check scripts
echo.
git add backend/app/main.py backend/tests/test_api.py frontend/app/page.tsx frontend/app/globals.css frontend/app/layout.tsx frontend/app/workspace/page.tsx frontend/public/schoolos-api-bridge.js frontend/public/schoolos-dynamic-demo.html frontend/package.json frontend/.env.local.example START-SCHOOLOS.bat START-SCHOOLOS-LOCAL.bat RUN-BACKEND.bat RUN-FRONTEND.bat CHECK-BEFORE-PUSH.bat PUSH-FEATURE-BRANCH.bat README.md
if errorlevel 1 goto :fail

git diff --cached --check
if errorlevel 1 goto :fail
git diff --cached --stat
echo.
set /p "CONFIRM=Type PUSH to commit and push this feature branch only: "
if /i not "%CONFIRM%"=="PUSH" (
  echo Cancelled. Files remain staged; nothing was committed or pushed.
  pause
  exit /b 0
)
set /p "COMMIT_MESSAGE=Commit message (Enter for default): "
if "%COMMIT_MESSAGE%"=="" set "COMMIT_MESSAGE=Rebuild SchoolOS as 3D AI academy game world"
git commit -m "%COMMIT_MESSAGE%"
if errorlevel 1 goto :fail
git push -u origin "%CURRENT_BRANCH%"
if errorlevel 1 goto :fail
echo.
echo Feature branch pushed successfully. No merge to main was performed.
echo Render should not redeploy if its service is configured to deploy from main.
echo Create a Pull Request and merge only after review.
pause
exit /b 0

:fail
echo.
echo FAILED or CANCELLED. Review the message above.
echo No main-branch merge was performed by this script.
pause
exit /b 1

@echo off
setlocal
set "ROOT=%~dp0"
cd /d "%ROOT%frontend"
echo SchoolOS frontend starting. Keep this window open.
call npm run dev
echo Frontend stopped. Press any key to close this window.
pause >nul

@echo off
setlocal EnableExtensions
set "ROOT=%~dp0"
cd /d "%ROOT%frontend"
if not exist "node_modules\next\package.json" (
  echo Frontend packages are missing. Installing...
  call npm ci
  if errorlevel 1 (
    echo npm ci failed.
    pause
    exit /b 1
  )
)
if not exist ".env.local" (
  echo NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000>"%ROOT%frontend\.env.local"
  echo NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL=hello@schoolos.ai>>"%ROOT%frontend\.env.local"
)
echo SchoolOS LOCAL frontend starting at http://localhost:3000
echo Keep this window open.
call npm run dev
echo Frontend stopped. Press any key to close.
pause >nul

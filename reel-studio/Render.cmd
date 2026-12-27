@echo off
setlocal
cd /d "%~dp0"
where npm >nul 2>nul || (echo Install Node.js 24 LTS from nodejs.org first & pause & exit /b 1)
if exist reel.mp4 (echo Move your existing reel.mp4 first. & pause & exit /b 1)
call npm ci --ignore-scripts --no-fund || (pause & exit /b 1)
call npm run render
pause

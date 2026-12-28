@echo off
setlocal
if "%~1"=="" (
  echo Drag local video files onto Finish.cmd or see README.md for ordered editing.
  pause
  exit /b 1
)
where py >nul 2>&1
if errorlevel 1 (
  python "%~dp0finish.py" %*
) else (
  py -3 "%~dp0finish.py" %*
)
set "rc=%errorlevel%"
pause
exit /b %rc%

@echo off
setlocal
cd /d "%~dp0"
echo Ink Reels - Windows x64 motion setup
echo Installs Python 3.11 and Blender if missing, plus a local pose environment.
echo Downloads come from WinGet, PyPI and Google. Review Windows prompts.
choice /m "Continue"
if errorlevel 2 exit /b 1
if not errorlevel 1 exit /b 1
call :findpython
if defined PYTHON311 goto ready
winget install -e --id Python.Python.3.11 --scope user --source winget
call :findpython
if not defined PYTHON311 goto missing
:ready
"%PYTHON311%" -I motion_setup.py
if errorlevel 1 goto failed
echo Setup checks passed.
pause
exit /b 0
:findpython
set "PYTHON311="
for %%P in ("%LOCALAPPDATA%\Programs\Python\Python311\python.exe" "%ProgramFiles%\Python311\python.exe") do if exist "%%~P" set "PYTHON311=%%~P"
if defined PYTHON311 exit /b 0
for /f "delims=" %%P in ('py -3.11 -I -c "import sys; print(sys.executable)" 2^>nul') do if exist "%%P" set "PYTHON311=%%P"
exit /b 0
:missing
echo Install Windows App Installer and 64-bit Python 3.11, then retry.
:failed
echo Setup incomplete. Check the error above.
pause
exit /b 1

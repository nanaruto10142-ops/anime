@echo off
setlocal
cd /d "%~dp0"
where winget >nul 2>&1 || (echo Windows App Installer is required. & pause & exit /b 1)
set "missing="
for %%A in (Git.Git Python.Python.3.11 Gyan.FFmpeg OpenJS.NodeJS.LTS BlenderFoundation.Blender KDE.Krita DWANGO.OpenToonz KDE.Kdenlive Audacity.Audacity Comfy.ComfyUI-Desktop) do call :ensure %%A
if defined missing echo Check these packages before continuing: %missing%
echo Open a new terminal in this folder to run py -3.11 studio.py check
echo Run Setup.cmd option 1 for the original Node renderer. Add-ons and models are separate.
pause
if defined missing exit /b 1
exit /b 0
:ensure
winget list --exact --source winget --id "%~1" >nul 2>&1
if not errorlevel 1 exit /b 0
winget install --exact --source winget --id "%~1"
if errorlevel 1 set "missing=%missing% %~1"
exit /b 0

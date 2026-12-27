@echo off
setlocal
cd /d "%~dp0"
where winget >nul 2>&1 || (echo Install App Installer from Microsoft Store and retry. & pause & exit /b 1)
echo Ink Reels for Windows 11
echo 1. Renderer only - Node.js LTS and local dependencies
echo 2. Drawing and editing - adds Krita, OpenToonz, Kdenlive and Audacity
echo 3. Full studio - also adds Blender and ComfyUI Desktop, without models
choice /c 123Q /m "Choose setup or Q to quit"
if errorlevel 4 exit /b 1
if errorlevel 3 goto full
if errorlevel 2 goto art
if errorlevel 1 goto renderer
exit /b 1
:full
call :install BlenderFoundation.Blender
call :install Comfy.ComfyUI-Desktop
:art
for %%P in (KDE.Krita DWANGO.OpenToonz KDE.Kdenlive Audacity.Audacity) do call :install %%P
:renderer
node -e "process.exit(Number(process.versions.node.split('.')[0])>=22?0:1)" >nul 2>&1
if errorlevel 1 call :install OpenJS.NodeJS.LTS
if exist "%ProgramFiles%\nodejs\npm.cmd" set "PATH=%ProgramFiles%\nodejs;%PATH%"
where npm >nul 2>&1 || (echo Reopen Setup after installing Node.js LTS. & pause & exit /b 1)
call npm ci --ignore-scripts --no-fund --no-audit
if errorlevel 1 (echo Dependency installation failed. & pause & exit /b 1)
if defined failed (echo Check these packages manually %failed% & pause & exit /b 1)
echo Renderer ready. Double-click Render.cmd to render the project.
pause
exit /b 0
:install
winget list --id "%~1" --exact --source winget >nul 2>&1
if not errorlevel 1 exit /b 0
winget install --id "%~1" --exact --source winget
if errorlevel 1 set "failed=%failed% %~1"
exit /b 0

@echo off
setlocal
cd /d "%~dp0"
set "BLENDER=blender.exe"
where blender.exe >nul 2>&1
if errorlevel 1 (
  for /d %%B in ("%ProgramFiles%\Blender Foundation\Blender *") do if exist "%%~fB\blender.exe" set "BLENDER=%%~fB\blender.exe"
)
if not exist "Ember-Gate.blend" (
  "%BLENDER%" -b --python-exit-code 1 -P ember.py
  if errorlevel 1 goto fail
)
echo 1 Open editable scene
echo 2 Render vertical MP4 and save reference frames
choice /c 12
if errorlevel 2 goto render
start "" "%BLENDER%" "%CD%\Ember-Gate.blend"
exit /b
:render
where ffmpeg.exe >nul 2>&1 || goto fail
set "DEST=render-%RANDOM%-%RANDOM%"
mkdir "%DEST%" || goto fail
"%BLENDER%" -b Ember-Gate.blend -o "//%DEST%/####" -F PNG -s 1 -e 120 -a || goto fail
ffmpeg -nostdin -n -framerate 24 -i "%DEST%\%%04d.png" -frames:v 120 -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "%DEST%\Ember-Gate.mp4" || goto fail
start "" "%CD%\%DEST%"
exit /b
:fail
echo Check Blender installation, FFmpeg on PATH, and any errors above.
pause
exit /b 1

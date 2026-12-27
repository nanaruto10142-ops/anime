@echo off
setlocal
cd /d "%~dp0"
where git >nul 2>nul || (echo Install Git for Windows first. & pause & exit /b 1)
echo This publishes the six studio source files and the lockfile on a NEW PUBLIC branch of nanaruto10142-ops/anime.
echo Use this before adding private edits. Artwork and rendered videos are excluded.
choice /M "Publish reels-studio"
if errorlevel 2 exit /b 0
set "work=%TEMP%\ink-reels-%RANDOM%-%RANDOM%"
set "remote=https://github.com/nanaruto10142-ops/anime.git"
mkdir "%work%" || goto fail
git -C "%work%" init -q || goto fail
git -C "%work%" remote add origin "%remote%" || goto fail
git -C "%work%" fetch --depth=1 --filter=blob:none origin refs/heads/master || goto fail
git -C "%work%" read-tree FETCH_HEAD || goto fail
mkdir "%work%\reel-studio" || goto fail
for %%F in (package.json package-lock.json render.mjs reel.json README.md Render.cmd Publish.cmd) do (
  copy /Y "%%F" "%work%\reel-studio\%%F" >nul || goto fail
  git -C "%work%" add -f -- "reel-studio/%%F" || goto fail
)
git -C "%work%" write-tree > "%work%\tree.txt" || goto fail
set /p tree=<"%work%\tree.txt"
git -C "%work%" -c user.name=InkReels -c user.email=inkreels@localhost commit-tree %tree% -p FETCH_HEAD -m "Add vertical reel studio" > "%work%\commit.txt" || goto fail
set /p commit=<"%work%\commit.txt"
git -C "%work%" push --force-with-lease=refs/heads/reels-studio: origin %commit%:refs/heads/reels-studio || goto fail
git -C "%work%" ls-remote origin refs/heads/reels-studio | findstr /B "%commit%" >nul || goto fail
echo Verified https://github.com/nanaruto10142-ops/anime/tree/reels-studio/reel-studio
pause
exit /b 0
:fail
echo Publish stopped or could not be verified. Check the Git output above. No existing branch is overwritten.
pause
exit /b 1

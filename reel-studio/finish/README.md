# Finish an anime reel offline

Export your approved Google Flow shots or save a recording you own from Happy Oyster. Keep private clips outside this public repository. No accounts, uploads, model downloads or generation credits are used by this tool. It handles local videos only. Check the displayed generation cost separately before using either provider.

## Windows 11

Use Python 3.11+ and a full FFmpeg build with ffprobe and libx264. The Node renderer alone does not supply both command-line tools. If needed, install FFmpeg with `winget install --id Gyan.FFmpeg -e` and reopen your terminal.

Drag one or more files onto **Finish.cmd**. Look beside the first file for its name followed by `-reel.mp4`. For precise shot order, run this from the finish directory in PowerShell.

```powershell
py -3 finish.py "D:\Shots\01-platform.mp4" "D:\Shots\02-chase.webm" -o "D:\Shots\final.mp4"
```

Linux and macOS users can run `python3 finish.py shot1.mp4 shot2.mov -o final.mp4`.

## Output

- H.264 MP4, 1080 × 1920 at 30 fps with stereo AAC. Use `--width 720` for a smaller export. Resizing does not reconstruct missing detail.
- Default fitting keeps the action visible and fills unused space with a blurred copy. Use `--fit crop` for a centered full-screen crop.
- Inputs play in argument order with straight cuts. The first audio track is trimmed or padded to each shot. Missing audio becomes silence.
- Use short, square-pixel SDR clips with known duration. All clips are opened together, so work in batches for large projects. Output names must be new. Keep originals.
- Run `python -m unittest` here to test both layouts, audio placement and missing-file handling using temporary synthetic footage.

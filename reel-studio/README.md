# Ink Reels

This is a vertical compositor for original animation. It combines Anime.js 5.1 camera easing, Canvas drawing, simplex-noise scenery and FFmpeg CPU encoding. It includes a six-second silent eclipse demo. You supply character drawings or animation frames, dialogue and any music you have rights to use. It does not generate character performances or post to Instagram.

## Render

Extract the entire ZIP. On Windows x64 install Node.js 24 LTS and double-click Render.cmd. The first installation needs internet. On Linux or macOS use npm ci --ignore-scripts then npm run render. Run npm run preview for 540 × 960. Move an existing output before rendering again. The full export is reel.mp4 at 1080 × 1920. Use FFMPEG_PATH to select your own recent FFmpeg executable. Use trusted local media.

## Animate your own shot

Edit reel.json. Each shot has a duration in seconds, start and end zoom, optional caption and layers ordered from back to front. Empty layers draw the demo scene. For example use this as one shot in the shots array.

```json
{
  "seconds": 3,
  "zoom": [1.04, 1.16],
  "ease": "inOutQuad",
  "caption": "I HEARD IT AGAIN.",
  "particles": false,
  "layers": [
    {"file":"art/sky.png","scale":1.1,"dx":-24},
    {"folder":"art/hero","fps":12},
    {"file":"art/rain.png","scale":1.3,"dx":130}
  ]
}
```

Export transparent full-frame PNGs from Krita or Blender Grease Pencil into art/hero with zero-padded names such as 0001.png. The sequence restarts per shot and loops. Use matching 9:16 canvases. Offsets x and y and movements dx and dy are in 1080 × 1920 coordinates. Keep captions short. Set audio in reel.json to a local file such as art/voice.wav to include mixed sound. No audio is supplied.

## Optional GitHub publication

Run Publish.cmd with Git for Windows and sign in to the target account through Git Credential Manager. Review the seven files before publishing. This creates only the public reels-studio branch on nanaruto10142-ops/anime. It uses an empty expected reference to reject an existing branch and verifies the remote commit. It leaves a temporary Git directory in Windows TEMP. No tokens belong in these files. Installing dependencies and rendering happen on the computer running Render.cmd, independently of GitHub.

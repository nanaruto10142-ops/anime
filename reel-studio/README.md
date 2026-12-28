# Ink Reels

## Windows motion setup

Extract the entire ink-motion-3d branch ZIP. In reel-studio, double-click **MotionSetup.cmd**. Use Windows 11 x64 with App Installer (WinGet) and internet access. Review installation prompts. This installs missing Python 3.11 and Blender, creates an isolated environment under %LOCALAPPDATA%\\InkReels\\Motion and verifies the downloaded MediaPipe Lite pose model. It tests Blender limb transfer and runs pose inference on a blank frame. It leaves existing footage alone. The separate Setup.cmd option 3 is optional for drawing, editing and ComfyUI.

After setup passes, open Command Prompt in reel-studio. Replace the video and output paths below with your own. Use a fresh output filename and a video showing one person.

```bat
set "M=%LOCALAPPDATA%\InkReels\Motion"
"%M%\venv311\Scripts\python.exe" motion3d\assets.py capture "C:\Shots\take.mp4" "%M%\pose_landmarker_lite.task" "C:\Shots\take.json"
```

Use the resulting JSON with the transfer instructions below. The character rig and bone map are supplied by the artist.

## Character animation

This branch links 17 source projects. The ten core projects are listed below. Setup.cmd covers the original Windows apps only. Optional tools have separate dependencies, models and licenses. MotionSetup.cmd fetches only the pose model. Generative model weights are separate.

| Extra source | Use |
| --- | --- |
| [VRM Add-on for Blender](https://github.com/saturday06/VRM-Addon-for-Blender/releases) | Import the same original rigged character into each shot for consistent proportions and materials |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe) | Capture a single performer's body landmarks |
| [TripoSR](https://github.com/VAST-AI-Research/TripoSR) | Prototype background props from a reference |
| [Krita AI Diffusion](https://github.com/Acly/krita-ai-diffusion) | Refine painted backgrounds |
| [ControlNet preprocessors](https://github.com/Fannovel16/comfyui_controlnet_aux) | Prepare pose and depth guides |
| [AnimateDiff Evolved](https://github.com/Kosinkadink/ComfyUI-AnimateDiff-Evolved) | Experiment with short motion studies in ComfyUI |
| [RIFE NCNN Vulkan](https://github.com/nihui/rife-ncnn-vulkan) | Optional interpolation within shots. Inspect fast cuts for artifacts |

### Download only the source you need

In a fresh terminal with Git and Python 3.11 installed, run the following commands. Skip the clone if already on this branch. The last command is an example. Use the exact names from the listing. This fetches code and checks the revision. Use release packages for Blender add-ons.

```
git clone --single-branch --branch ink-motion-3d --filter=blob:none https://github.com/nanaruto10142-ops/anime.git
cd anime
python reel-studio/sources.py
python reel-studio/sources.py VRM-Addon-for-Blender
```

### Transfer a performance

Work outside the public repository for personal footage. Use a dedicated Python environment with mediapipe and OpenCV, a [Pose Landmarker task model](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker), and Blender on PATH. Export a constant-frame-rate clip showing one full body. Save a clean upright character in a T pose with applied transforms, no animation or constraints and a forward-kinematics armature. Copy bones.json and change the values to the exact bone names in that character. The example assumes the armature object is called Armature.

From reel-studio/motion3d run these commands with your own local paths.

```
python assets.py capture C:/Shots/take.mp4 C:/Shots/pose.task C:/Shots/take.json
blender -b C:/Shots/hero.blend --python-exit-code 1 -P transfer.py -- Armature C:/Shots/take.json C:/Shots/bones.json C:/Shots/shot.blend
```

This bakes eight limb directions while preserving bone lengths. It leaves root travel, torso, wrist twist, foot planting and facial acting for the animator. Review left and right, occlusions and motion between sparse frames. For a synthetic check run `blender -b --factory-startup --python-exit-code 1 -P test_transfer.py`.

This is a vertical compositor for original animation. It combines Anime.js 5.1 camera easing, Canvas drawing, simplex-noise scenery and FFmpeg CPU encoding. It includes a six-second silent eclipse demo. You supply character drawings or animation frames, dialogue and any music you have rights to use. It does not generate character performances or post to Instagram.

## Windows 11 quick start

Download the ink-reels branch ZIP, extract it and enter reel-studio. Run Setup.cmd. Choose 1 for the renderer, 2 for hand-drawn production or 3 for the full set including Blender and optional AI software. WinGet checks installed packages first and may ask for approval. Review any prompts. It installs current packaged builds independently of the source snapshots. It does not install models, Blender add-ons, Rhubarb or Real-ESRGAN. Publish.cmd is a legacy publishing helper. Skip it.

Run Render.cmd to check the eclipse demo. For your first original reel, duplicate the folder without node_modules or exports. On an 8 GB GPU, preview one shot at a time at half resolution, close other GPU-intensive apps and reserve full resolution for the final cut. The compositor uses CPU encoding.

## Core source repositories

The sources directory contains pinned Git submodules. GitHub ZIP downloads omit the submodule contents. The renderer works without them. To inspect one source checkout from a Git clone on this branch, run `git submodule update --init --depth 1 -- reel-studio/sources/storytools` from the root. Each project has its own license.

| Project | Use | Setup |
| --- | --- | --- |
| [Krita](https://github.com/KDE/krita) | Design the character sheet, palette and layered backgrounds | 2 or 3 |
| [OpenToonz](https://github.com/opentoonz/opentoonz) | Draw key poses and in-betweens, export PNGs | 2 or 3 |
| [Kdenlive](https://github.com/KDE/kdenlive) | Cut, mix and compare alternate openings | 2 or 3 |
| [Audacity](https://github.com/audacity/audacity) | Record dialogue and clean up sound effects | 2 or 3 |
| [Blender](https://github.com/blender/blender) | Stage perspective shots and draw with Grease Pencil | 3 |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Optional background concepts with separately licensed models | 3 |
| [Storytools](https://github.com/Pullusb/storytools) | Board camera angles | Blender Get Extensions |
| [NijiGPen](https://github.com/chsh2/nijiGPen) | Assist Grease Pencil line and fill work | Check Blender compatibility at the project page |
| [Rhubarb](https://github.com/DanielSWolf/rhubarb-lip-sync/releases) | Time mouth drawings from voice | Optional Windows release |
| [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN/releases) | Upscale a background before compositing | Optional portable release |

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

Export transparent full-frame PNGs from Krita or Blender Grease Pencil into art/hero with zero-padded names such as 0001.png. The sequence restarts per shot and loops by default. Set `"loop":false` on a layer to hold its final drawing. Use matching 9:16 canvases. Offsets x and y and movements dx and dy are in 1080 × 1920 coordinates. Keep captions short. Set audio in reel.json to a local file such as art/voice.wav to include mixed sound. No audio is supplied.

## Dialogue

From reel-studio, use the extracted Rhubarb executable on your PATH with a voice-only WAV. Run `rhubarb -f json -o art/cues.json art/voice.wav`. For non-English dialogue try the phonetic recognizer with `-r phonetic`. Review timing by ear. Set audio to art/voice.wav or a mix with identical timing. Draw transparent full-frame mouth poses A.png through H.png and X.png (rest) under art/mouth. Place this layer over a matching face with the same transform.

```json
{"folder":"art/mouth","mouthCues":"art/cues.json","offsetSeconds":0}
```

Cues follow the full track across cuts. Positive offset delays the poses. Render a moving or turning head in the animation app first if the mouth position changes. Run `node --test timing.test.mjs` to check timing.

## First original shot plan

Try a 12-second loop called Last Train. Animate at 12 drawings per second on a 24 fps timeline. Hold the anticipation, then spend extra drawings on the impact.

| Seconds | Visual | Sound |
| --- | --- | --- |
| 0–1 | A commuter blinks. Their reflection keeps staring. | A single relay click |
| 1–4 | Track the train lights across the face and keep the reflection one pose behind. | Quiet wheels on rails |
| 4–7 | The reflection mouths “Get off.” Hold on the real face. | A close whisper |
| 7–10 | The doors open onto the same carriage. The reflection steps out. | Door chime, then silence |
| 10–12 | A passing pillar covers the frame. Match the first eye pose. | Bring the wheels back before the loop |

Compare a second cut that starts at the door reveal. Keep the rest of the edit consistent. Compare watch time, completion, replays and shares before choosing the next opening.

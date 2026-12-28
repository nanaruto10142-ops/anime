# Ink Studio on Windows

Run InstallStudio.cmd to check Windows packages and install missing apps via WinGet. Read the installer prompts. If OpenToonz is unavailable, use [its official release](https://opentoonz.github.io/e/index.html). Open a new terminal in reel-studio. Use Python 3.11 and add your installed executables to PATH if needed. The setup does not install model weights or plugins. Keep all inputs, workflows containing private information and exports outside the public Git checkout.

## Check and plan

    py -3.11 studio.py check
    py -3.11 studio.py quote flow 10
    py -3.11 studio.py quote adventure 10
    py -3.11 studio.py quote directing 10

The 720p estimates use the observed rates of 3 Flow credits per second for up to ten seconds, and 60 Adventure or 165 Directing credits per 30 seconds. Oyster estimates round up to whole blocks for budgeting. The billing minimum is unverified. Open the printed URL and confirm the current cost before generating. Web accounts remain separate. Use approved exports with finish.

## Local generation

Start ComfyUI with a local model you are authorized to use. Copy keyframe.json outside the repo and replace REPLACE_WITH_LOCAL_SD15.safetensors with its exact SD 1.5 checkpoint filename. For animation, use a trusted local AnimateDiff API export with a single SaveImage output containing the ordered frames. Supply the positive CLIPTextEncode node ID in place of 6. The first command only checks the graph structure. The second submits a job to the local server and collects PNGs. Multiple frames are encoded as shot.mp4 at 12 fps by default. Change --port to match the local server.

    py -3.11 studio.py generate D:/Shots/keyframe.json 6 "Indian courier in blue, amber station lights, hand drawn anime" D:/Shots/scene01
    py -3.11 studio.py generate D:/Shots/keyframe.json 6 "Indian courier in blue, amber station lights, hand drawn anime" D:/Shots/scene01 --port 8188 --run-local
    py -3.11 studio.py finish D:/Shots/scene02/shot.mp4 D:/Shots/flow.mp4 -o D:/Shots/reel.mp4

Only run trusted local graphs. The launcher rejects nodes marked as API nodes, but third-party extensions may execute code or access services independently. ComfyUI also keeps its own output. Use a fresh output folder for each job. Inspect history before retrying failures.

## Tool connections

    py -3.11 studio.py open blender D:/Shots/hero.blend
    py -3.11 studio.py lipsync D:/Shots/voice.wav D:/Shots/cues.json
    py -3.11 studio.py upscale D:/Shots/still.png D:/Shots/large.png
    py -3.11 studio.py interpolate D:/Shots/frames D:/Shots/smooth
    py -3.11 studio.py capture D:/Shots/take.mp4 D:/Shots/pose.task D:/Shots/take.json
    py -3.11 studio.py fetch TripoSR
    py -3.11 studio.py prop D:/Shots/prop.png D:/Shots/mesh

- Open accepts opentoonz, krita, blender, kdenlive and audacity. Use native project files.
- Install Rhubarb, Real-ESRGAN NCNN Vulkan and RIFE NCNN Vulkan releases separately with their required models. Run capture and prop in their respective Python environments as explained in the main README. TripoSR may fetch weights.
- Install nijiGPen, Storytools and VRM in Blender, AI Diffusion in Krita, ControlNet Aux and AnimateDiff Evolved in ComfyUI using compatible host releases. The check lists their intended hosts and checks Git revisions only. Verify activation in each host.
- Fetch requires a Git clone of ink-studio and downloads selected pinned sources only. See README for dependency details.
- Run python -m unittest test_studio for local checks. The generation test simulates ComfyUI and uses real FFmpeg.

## Google Colab

[Open Ink Studio in Colab](https://colab.research.google.com/github/nanaruto10142-ops/anime/blob/ink-studio/reel-studio/InkStudio.ipynb) for a hardware check and CPU video assembly. Opening alone does not request a runtime. Running a cell can consume resources.

For Codex or a terminal, install the [official Google Colab CLI](https://github.com/googlecolab/google-colab-cli) with `uv tool install google-colab-cli`. Sign in through the CLI when prompted. Browser sign-in is separate. Run from reel-studio.

    python studio.py colab open
    python studio.py colab sessions
    python studio.py colab run gpu_check.py --gpu T4

The last command is a local syntax check and preview. Only after checking the account, unit balance and GPU cost, append `--approve-runtime` to submit. The CLI requests a temporary VM and releases it on completion. Verify sessions after interruptions. This sends the selected Python script to Google. Use only trusted self-contained jobs, without embedded credentials. Local files and models are not transferred automatically. Save remote artifacts before the job exits. This does not run GPT weights on Colab.

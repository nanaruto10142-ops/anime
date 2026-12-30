# Ember Gate

A silent five-second 3D motion study for Ink Reels. The demo renders locally in Blender, without model weights, submodules or cloud credits.

## Windows

Install Blender (scene tested with 4.3.2 on Linux) and put FFmpeg with libx264 on PATH. Extract the branch ZIP and double-click Motion.cmd in reel-studio/motion3d. Choose 1 to edit or 2 to render a 1080 × 1920 MP4 and 120 reference frames. The first launch creates Ember-Gate.blend. Subsequent launches use your saved edits. Keep 24 fps and frames 1–120 for this preset. Move your edited blend file to a safe location before rebuilding.

Press Space in Blender to play the shot. Select Ember | performance in the Outliner and use Pose Mode for joint edits. The bones move rigid pieces independently in world space. The motion is baked on every frame. For major timing changes edit wind, strike, recover and the timed effects in ember.py and regenerate in a fresh folder. Use the Orbit camera for reframing. Flat emission materials provide graphic colour bands, so adding lights alone will not change the look.

## Cross-platform render

Run in a fresh folder. Calling ember.py directly regenerates the scene.

    blender -b --python-exit-code 1 -P ember.py
    blender -b Ember-Gate.blend -o //frames/#### -a
    ffmpeg -framerate 24 -i frames/%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart Ember-Gate.mp4

## Optional AI tools

Use trusted local checkouts and separate Python environments. No weights or credentials are included. Run inference and Blender separately on an 8 GB laptop.

### Image to prop

Create a single object reference, such as a lantern on a plain background. Set up [TripoSR](https://github.com/VAST-AI-Research/TripoSR) in its own environment. Run these commands from this folder with that environment active. Inference may download model weights. Adjust the OBJ path if needed.

    python assets.py prop C:\Tools\TripoSR lantern.png lantern-output
    blender -b --python-exit-code 1 -P assets.py -- lantern-output/0/mesh.obj lantern.blend

Append the mesh from lantern.blend through File > Append > Object. Check hidden surfaces, scale and materials. Single-view reconstruction estimates the unseen side.

### Video to pose reference

In another environment install mediapipe and opencv-python. Download a compatible pose_landmarker_lite.task from [Google's Pose Landmarker guide](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker). Use a constant-rate clip of one consenting performer in full view.

    python assets.py capture take.mp4 pose_landmarker_lite.task take.json
    blender -b --python-exit-code 1 -P assets.py -- take.json take.blend

Append the Capture reference armature. These 16 segments provide hip-relative pose guides. Missing detections interpolate between keys. Correct jitters, add world travel and match poses manually. This helper does not automatically retarget motion or lock feet.

### Google Flow

Try frames 0001 and 0042 as start and end images in a compatible Frames to Video model. Request a continuous camera arc around the masked swordsman, wind driving the red scarf and a slow raised guard. Compare the hat silhouette, grip and eye line with the Blender sequence. Preserve the Blender blade contact at frame 0054 if a generated take drifts. This is a manual handoff. Check the cost before generating.

The OBJ and pose JSON importers were tested with synthetic data. Windows launch and actual AI inference still need local verification.

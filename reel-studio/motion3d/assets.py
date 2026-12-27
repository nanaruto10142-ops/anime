"""Optional local capture and prop adapters. See README.md for environments."""
import json
import subprocess
import sys
from pathlib import Path


def capture(video, model, dest):
    import cv2
    import mediapipe as mp
    vision = mp.tasks.vision
    options = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=model),
        running_mode=vision.RunningMode.VIDEO, num_poses=1)
    stream = cv2.VideoCapture(video)
    fps = stream.get(cv2.CAP_PROP_FPS)
    if not 0 < fps <= 240:
        raise ValueError('Video must be readable with a valid frame rate')
    frames = {}
    try:
        with vision.PoseLandmarker.create_from_options(options) as detector:
            index = 0
            while True:
                ok, frame = stream.read()
                if not ok:
                    break
                image = mp.Image(image_format=mp.ImageFormat.SRGB,
                                 data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                result = detector.detect_for_video(image, round(1000 * index / fps))
                if result.pose_world_landmarks:
                    frames[index + 1] = [[p.x, p.z, -p.y]
                                         for p in result.pose_world_landmarks[0]]
                index += 1
    finally:
        stream.release()
    if not frames:
        raise ValueError('No pose detected')
    with open(dest, 'x') as file:
        json.dump(dict(fps=fps, frames=frames), file)


def scene(source, dest):
    import bpy
    from mathutils import Vector
    if Path(dest).exists() or not dest.endswith('.blend'):
        raise ValueError('Use a fresh .blend destination')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if source.lower().endswith('.obj'):
        bpy.ops.wm.obj_import(filepath=str(Path(source).resolve()))
    else:
        data = json.loads(Path(source).read_text())
        s = bpy.context.scene
        s.render.fps = round(data['fps'])
        s.render.fps_base = s.render.fps / data['fps']
        s.frame_end = max(map(int, data['frames']))
        bones = [(11,12),(11,13),(13,15),(12,14),(14,16),(11,23),
                 (12,24),(23,24),(23,25),(25,27),(24,26),(26,28),
                 (27,31),(28,32),(15,19),(16,20)]
        bpy.ops.object.armature_add(enter_editmode=True)
        rig = bpy.context.object
        rig.name = 'Capture reference'
        rig.data.edit_bones.remove(rig.data.edit_bones[0])
        for start, end in bones:
            bone = rig.data.edit_bones.new(f'{start}-{end}')
            bone.tail = (0,1,0)
        bpy.ops.object.mode_set(mode='POSE')
        for index, points in data['frames'].items():
            for start, end in bones:
                bone = rig.pose.bones[f'{start}-{end}']
                bone.location = points[start]
                v = Vector(points[end]) - Vector(points[start])
                bone.rotation_quaternion = v.to_track_quat('Y','Z')
                bone.scale = (.25, v.length, .25)
                for attr in ('location','rotation_quaternion','scale'):
                    bone.keyframe_insert(data_path=attr, frame=int(index))
        bpy.ops.object.mode_set(mode='OBJECT')
        s.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(dest).resolve()))


if __name__ == '__main__':
    if '--' in sys.argv:
        scene(*sys.argv[sys.argv.index('--')+1:])
    elif sys.argv[1:2] == ['capture']:
        capture(*sys.argv[2:])
    elif sys.argv[1:2] == ['prop']:
        repo, image, output = map(lambda s: Path(s).resolve(), sys.argv[2:])
        if not image.is_file() or not (repo/'run.py').is_file():
            raise ValueError('Expected a TripoSR checkout and an image')
        output.mkdir(exist_ok=False)
        subprocess.run([sys.executable,'run.py',str(image),'--output-dir',str(output)],
                       cwd=repo, check=True)
    else:
        raise SystemExit('See README.md for prop, capture and Blender commands')

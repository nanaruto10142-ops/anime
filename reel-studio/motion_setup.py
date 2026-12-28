"""Local pose setup for Windows x64. Run through MotionSetup.cmd."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import venv

HERE = Path(__file__).resolve().parent
MODEL = 'pose_landmarker_lite.task'
URL = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/' + MODEL
SHA = '59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a'


def install_model(path):
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=90) as response:
            data = response.read(8000000)
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError(f'Pose model verification failed. Check {path} and retry.')
    if not path.exists():
        with path.open('xb') as out:
            out.write(data)


def find_blender():
    root = Path(os.environ['ProgramFiles']) / 'Blender Foundation'
    choices = sorted(root.glob('Blender */blender.exe'), reverse=True)
    return choices[0] if choices else shutil.which('blender.exe')


def setup():
    if sys.platform != 'win32' or sys.version_info[:2] != (3, 11) or sys.maxsize < 2**32:
        raise SystemExit('Use 64-bit Python 3.11 on Windows.')
    test = HERE / 'motion3d' / 'test_transfer.py'
    if not test.is_file():
        raise SystemExit('Extract the full studio folder before running setup.')
    blender = find_blender()
    if not blender:
        subprocess.run(['winget','install','--id','BlenderFoundation.Blender','-e','--source','winget'],check=True)
        blender = find_blender()
    if not blender:
        raise SystemExit('Add blender.exe to PATH and retry.')
    subprocess.run([blender,'-b','--factory-startup','--python-exit-code','1','-P',test],check=True)
    home = Path(os.environ['LOCALAPPDATA']) / 'InkReels' / 'Motion'
    home.mkdir(parents=True, exist_ok=True)
    env = home / 'venv311'
    python = env / 'Scripts' / 'python.exe'
    if not python.exists():
        venv.create(env, with_pip=True)
    subprocess.run([python,'-I','-m','pip','install','--no-cache-dir','--only-binary=:all:',
                    'numpy==1.26.4','opencv-contrib-python==4.11.0.86',
                    'mediapipe==0.10.21','jax==0.4.35','jaxlib==0.4.35'],check=True)
    subprocess.run([python,'-I','-m','pip','check'],check=True)
    model = home / MODEL
    install_model(model)
    subprocess.run([python,'-I','-c',"""
import sys, cv2, mediapipe as mp, numpy as np
v = mp.tasks.vision
options = v.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(
    model_asset_buffer=open(sys.argv[1], 'rb').read()), running_mode=v.RunningMode.VIDEO)
with v.PoseLandmarker.create_from_options(options) as detector:
    detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,
        data=np.zeros((256,256,3),dtype=np.uint8)), 0)
print('Pose inference passed')
""",model],check=True)
    print('Blender:', blender, 'Python:', python, 'Model:', model, sep='\\n')


if __name__ == '__main__':
    setup()

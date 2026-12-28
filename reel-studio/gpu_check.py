import shutil
import subprocess

if shutil.which('nvidia-smi'):
    subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv'], check=True)
else:
    print('No NVIDIA GPU detected. CPU reel assembly is available with FFmpeg.')

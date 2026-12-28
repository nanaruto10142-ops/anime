"""Google Colab entry points. Opening the notebook never submits a job."""
import argparse
from pathlib import Path
import shutil
import subprocess
import webbrowser

NOTEBOOK = 'https://colab.research.google.com/github/nanaruto10142-ops/anime/blob/ink-studio/reel-studio/InkStudio.ipynb'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['open', 'sessions', 'run'])
    parser.add_argument('script', type=Path, nargs='?')
    parser.add_argument('--gpu', choices=['T4', 'L4', 'A100'], default='T4')
    parser.add_argument('--approve-runtime', action='store_true')
    args = parser.parse_args(argv)
    if args.mode == 'open':
        print(NOTEBOOK)
        webbrowser.open(NOTEBOOK)
        return
    if args.mode == 'run':
        if not args.script or args.script.suffix != '.py' or not args.script.is_file():
            parser.error('Select a trusted local Python script')
        script = args.script.resolve()
        compile(script.read_bytes(), str(script), 'exec')
        print(f'Colab job: {script.name} on {args.gpu}. Allocation may use compute units.')
        if not args.approve_runtime:
            print('Preview only. No upload or runtime request.')
            return
        cmd = ['run', '--gpu', args.gpu, str(script)]
    else:
        cmd = ['sessions']
    cli = shutil.which('colab')
    if not cli:
        parser.error('Install google-colab-cli first or use the notebook.')
    subprocess.run([cli, *cmd], check=True)


if __name__ == '__main__':
    main()

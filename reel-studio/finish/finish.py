"""Offline vertical assembly for downloaded clips. No network or generation."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def probe(path):
    data = subprocess.check_output([
        'ffprobe', '-v', 'error', '-protocol_whitelist', 'file',
        '-show_streams', '-of', 'json', str(path)])
    streams = json.loads(data)['streams']
    video = next((s for s in streams if s['codec_type'] == 'video'
                  and not s.get('disposition', {}).get('attached_pic')), None)
    if not video:
        raise ValueError(f'No video in {path.name}')
    return video, any(s['codec_type'] == 'audio' for s in streams)


def compose(paths, output, width, fit):
    height = width * 16 // 9
    size = f'{width}:{height}'
    command = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n']
    filters, pairs = [], []
    expected = 0
    for i, path in enumerate(paths):
        if not path.is_file() or path.suffix.lower() not in ('.mp4', '.mov', '.webm', '.mkv'):
            raise ValueError(f'Expected a local MP4, MOV, WebM or MKV file: {path}')
        video, audio = probe(path)
        duration = float(video.get('duration', 0))
        if duration <= 0 or not math.isfinite(duration):
            # WebM often has duration only at container level.
            duration = float(subprocess.check_output([
                'ffprobe', '-v', 'error', '-protocol_whitelist', 'file',
                '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)]))
        if duration <= 0 or not math.isfinite(duration):
            raise ValueError(f'Unknown duration for {path.name}')
        expected += duration
        print(f'{i+1}. {path.name}   {duration:.2f}s   {"audio" if audio else "silence"}', flush=True)
        command += ['-protocol_whitelist', 'file', '-i', str(path)]
        start = f'[{i}:{video["index"]}]setpts=PTS-STARTPTS,fps=30,format=yuv420p'
        cover = f'scale={size}:force_original_aspect_ratio=increase,crop={size},setsar=1'
        if fit == 'crop' or video['width'] * 16 == video['height'] * 9 and not video.get('side_data_list'):
            filters.append(f'{start},{cover}[v{i}]')
        else:
            filters.extend([
                f'{start},split=2[bg{i}][fg{i}]',
                f'[bg{i}]{cover},boxblur=20:2,eq=brightness=-0.24[b{i}]',
                f'[fg{i}]scale={size}:force_original_aspect_ratio=decrease,setsar=1[f{i}]',
                f'[b{i}][f{i}]overlay=(W-w)/2:(H-h)/2,setsar=1[v{i}]'])
        source = f'[{i}:a:0]aresample=48000' if audio else 'anullsrc=r=48000:cl=stereo'
        filters.append(f'{source},aformat=sample_fmts=fltp:channel_layouts=stereo,'
                       f'asetpts=PTS-STARTPTS,apad,atrim=duration={duration}[a{i}]')
        pairs.append(f'[v{i}][a{i}]')
    filters.append(''.join(pairs) + f'concat=n={len(paths)}:v=1:a=1[v][a]')
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        tmp = Path(folder) / 'render.mp4'
        subprocess.run(command + [
            '-filter_complex_threads', '3', '-filter_complex', ';'.join(filters),
            '-map', '[v]', '-map', '[a]', '-map_metadata', '-1', '-map_chapters', '-1',
            '-c:v', 'libx264', '-threads', '6', '-preset', 'fast', '-crf', '17',
            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
            '-movflags', '+faststart', str(tmp)], check=True)
        result, sound = probe(tmp)
        if (not sound or (result['width'], result['height']) != (width, height)
                or abs(float(result['duration']) - expected) > 0.1 + len(paths)/30):
            raise ValueError('Output validation failed. Check input timestamps.')
        with tmp.open('rb') as source, output.open('xb') as dest:
            shutil.copyfileobj(source, dest)
    print(f'Saved {output} ({width}x{height}, 30 fps)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clips', nargs='+', type=Path, help='Local clips in playback order')
    parser.add_argument('--width', type=int, choices=(720, 1080), default=1080)
    parser.add_argument('--fit', choices=('blur', 'crop'), default='blur')
    parser.add_argument('-o', '--output', type=Path)
    args = parser.parse_args()
    clips = [p.resolve() for p in args.clips]
    out = (args.output or clips[0].with_name(clips[0].stem + '-reel.mp4')).absolute()
    if out.exists() or out.suffix.lower() != '.mp4':
        parser.error('Use a new .mp4 output name. Existing files are never replaced.')
    if not all(shutil.which(tool) for tool in ('ffmpeg', 'ffprobe')):
        parser.error('Install FFmpeg including ffprobe and reopen the terminal. See README.md.')
    compose(clips, out, args.width, args.fit)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Could not finish reel: {exc}')

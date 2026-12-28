"""Run from reel-studio. Store all productions outside the Git checkout."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import sources

ROOT = Path(__file__).resolve().parent
APPS = dict(zip(('opentoonz','krita','blender','kdenlive','audacity','rhubarb-lip-sync',
                 'Real-ESRGAN','rife-ncnn-vulkan'),
                ('OpenToonz','krita','blender','kdenlive','audacity','rhubarb',
                 'realesrgan-ncnn-vulkan','rife-ncnn-vulkan'), strict=True))
HOSTS = {'storytools':'Blender', 'nijiGPen':'Blender','VRM-Addon-for-Blender':'Blender',
         'krita-ai-diffusion':'Krita','comfyui_controlnet_aux':'ComfyUI',
         'ComfyUI-AnimateDiff-Evolved':'ComfyUI','ComfyUI':'local server',
         'TripoSR':'motion3d prop', 'mediapipe':'motion3d capture'}
PROVIDERS = {'flow':'https://flow.google.com/', 'adventure':'https://www.happyoyster.com/create',
             'directing':'https://www.happyoyster.com/create/directing'}


def quote(mode, seconds):
    if seconds < 1:
        raise ValueError('Duration must be positive')
    if mode == 'flow':
        if seconds > 10:
            raise ValueError('Quote a Flow shot of up to 10 seconds')
        return seconds * 3
    return ((seconds + 29)//30) * {'adventure':60, 'directing':165}[mode]


def check():
    for name in ('ffmpeg','ffprobe','git','node'):
        print(name, shutil.which(name) or 'missing from PATH')
    catalog = sources.catalog()
    for name, rel in catalog.items():
        folder = ROOT.parent / rel
        status = 'source absent'
        if (folder/'.git').exists():
            status = 'revision OK' if sources.git('-C',str(folder),'rev-parse','HEAD') == sources.git('rev-parse','HEAD:'+rel) else 'revision differs'
        runtime = (shutil.which(APPS[name]) or 'missing from PATH') if name in APPS else 'verify in '+HOSTS[name]
        print(name, status, runtime, sep=' | ')
    print(len(catalog), 'source entries. Source status does not imply installation.')


def local(port, route, data=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(f'http://127.0.0.1:{port}/'+route, body,
                                 {'Content-Type':'application/json'})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args):
            return None
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with client.open(req, timeout=30) as response:
        return response.read()


def generate(args):
    graph = json.loads(args.graph.read_text(encoding='utf-8-sig'))
    if not isinstance(graph,dict) or not graph or not all(isinstance(n,dict) and 'class_type' in n for n in graph.values()):
        raise ValueError('Expected a ComfyUI API-format graph')
    prompt = graph.get(args.node, {})
    if prompt.get('class_type') != 'CLIPTextEncode':
        raise ValueError('Choose the positive CLIPTextEncode node ID')
    prompt['inputs']['text'] = args.text
    if not any(n['class_type']=='SaveImage' for n in graph.values()):
        raise ValueError('Include a SaveImage node for PNG output')
    if not args.run_local:
        print('Validated locally. No job submitted.')
        return
    if sum(n['class_type']=='SaveImage' for n in graph.values()) != 1:
        raise ValueError('Use exactly one SaveImage output')
    info = json.loads(local(args.port, 'object_info'))
    for n in graph.values():
        kind = n['class_type']
        if kind not in info or info[kind].get('api_node'):
            raise ValueError('Missing or hosted node: '+kind)
    args.out.mkdir(parents=True, exist_ok=False)
    job = json.loads(local(args.port,'prompt',{'prompt':graph}))['prompt_id']
    print('Queued', job, flush=True)
    deadline = time.monotonic()+1800
    while time.monotonic() < deadline:
        entry = json.loads(local(args.port,'history/'+urllib.parse.quote(job,safe=''))).get(job)
        if entry:
            if entry.get('status',{}).get('status_str') == 'error':
                raise ValueError('Generation failed. Inspect ComfyUI history.')
            frames = [im for output in entry['outputs'].values() for im in output.get('images',[]) if im.get('type')=='output']
            if not frames:
                raise ValueError('No saved images found')
            for index, im in enumerate(frames):
                data = local(args.port,'view?'+urllib.parse.urlencode(im))
                if not data.startswith(b'\x89PNG\r\n\x1a\n'):
                    raise ValueError('Expected PNG')
                with (args.out/f'{index:06}.png').open('xb') as file:
                    file.write(data)
            if len(frames)>1:
                subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-framerate',str(args.fps),
                                '-i',str(args.out/'%06d.png'),'-c:v','libx264','-pix_fmt','yuv420p',
                                str(args.out/'shot.mp4')],check=True)
            print(len(frames),'frames saved in',args.out)
            return
        time.sleep(2)
    raise TimeoutError('Check local history before resubmitting. Job may still run.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action',required=True)
    sub.add_parser('check')
    sub.add_parser('colab').add_argument('params', nargs=argparse.REMAINDER)
    cost = sub.add_parser('quote')
    cost.add_argument('provider',choices=PROVIDERS)
    cost.add_argument('seconds',type=int)
    app = sub.add_parser('open')
    app.add_argument('app',choices=list(APPS)[:5])
    app.add_argument('file',type=Path)
    for action in ['finish','fetch','capture','prop','upscale','interpolate','lipsync']:
        sub.add_parser(action).add_argument('params',nargs=argparse.REMAINDER)
    gen = sub.add_parser('generate')
    gen.add_argument('graph',type=Path)
    gen.add_argument('node')
    gen.add_argument('text')
    gen.add_argument('out',type=Path)
    gen.add_argument('--port',type=int,default=8188)
    gen.add_argument('--fps',type=int,default=12)
    gen.add_argument('--run-local',action='store_true')
    a = parser.parse_args()
    if a.action=='colab':
        import colab_bridge
        return colab_bridge.main(a.params)
    if a.action=='check':
        return check()
    if a.action=='quote':
        print('720p planning estimate:',quote(a.provider,a.seconds),'credits. Verify live pricing before sending.',PROVIDERS[a.provider])
        return
    if a.action=='generate':
        if not 1 <= a.fps <= 60:
            parser.error('Use 1 to 60 fps')
        return generate(a)
    if a.action=='open':
        subprocess.Popen([APPS[a.app],str(a.file.resolve(strict=True))])
        return
    if a.action in ('upscale','interpolate','lipsync'):
        if len(a.params)!=2:
            parser.error('Supply input and a fresh output path')
        src,dst = [Path(p).resolve() for p in a.params]
        if dst.exists() or not src.exists():
            parser.error('Check input and choose unused output')
        if a.action=='lipsync':
            cmd = ['rhubarb','-f','json','-o',dst,src]
        else:
            if a.action=='interpolate':
                dst.mkdir()
            cmd = [APPS['Real-ESRGAN' if a.action=='upscale' else 'rife-ncnn-vulkan'],'-i',src,'-o',dst]
    else:
        prefix = {'finish':[ROOT/'finish/finish.py'],'fetch':[ROOT/'sources.py'],
                  'prop':[ROOT/'motion3d/assets.py','prop',ROOT/'sources/TripoSR'],
                  'capture':[ROOT/'motion3d/assets.py','capture']}
        cmd = [sys.executable,*prefix[a.action],*a.params]
    subprocess.run(cmd,check=True)


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as err:
        sys.exit(str(err))

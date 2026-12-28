"""Inspect pinned source links or fetch named projects in a Git checkout."""
import argparse
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent.parent
def git(*args):
    return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()

def catalog():
    lines = git('config','--file','.gitmodules','--get-regexp',r'^submodule\..*\.path$')
    return {path.split('/')[-1]:path for line in lines.splitlines()
            for path in [line.split(None,1)[1]] if path.startswith('reel-studio/sources/')}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='*')
    args = parser.parse_args()
    paths = catalog()
    if not args.names:
        print(*sorted(paths,key=str.lower),sep='\n')
    else:
        missing = set(args.names)-set(paths)
        if missing:
            parser.error('Unknown source: '+', '.join(sorted(missing)))
        if not (root/'.git').exists():
            parser.error('Fetch requires a Git clone of ink-motion-3d, not the ZIP.')
        for name in args.names:
            path = paths[name]
            expected = git('rev-parse','HEAD:'+path)
            git('submodule','update','--init','--depth','1','--',path)
            if git('-C',path,'rev-parse','HEAD') != expected:
                raise SystemExit('Revision mismatch for '+name)
            print(name, expected)

"""Resume local capture, build the audited dataset and train the Phase 2 model."""
import argparse
import os
import subprocess
import sys
from pathlib import Path
from phase2_routes import ROOT, SCENES

repo=ROOT.parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--blender',default='/Applications/Blender.app/Contents/MacOS/Blender')
parser.add_argument('--epochs',type=int,default=10)
parser.add_argument('--reuse-sources',action='store_true')
args=parser.parse_args()
if args.epochs<1:
    parser.error('Epochs must be positive')

def run(*cmd):
    subprocess.run(cmd,cwd=repo,check=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))

if not args.reuse_sources:
    base=[args.blender,'-b','--factory-startup','--python-exit-code','1']
    for scene in SCENES:
        blend=(repo if scene=='North_Studio' else ROOT/'scenes')/(scene+'.blend')
        if not blend.exists():
            if scene=='North_Studio':
                run(*base,'-P','scripts/blender_corridor.py','--','--build-only')
            else:
                run(*base,'-P','scripts/phase2_scenes.py','--',scene)
        run(*base,str(blend),'-P','scripts/phase2_capture.py')
run(sys.executable,'scripts/phase2_dataset.py')
run(sys.executable,'scripts/phase2_viewer.py')
run(sys.executable,'scripts/phase2_train.py','--epochs',str(args.epochs))
run(sys.executable,'scripts/phase2_viewer.py')

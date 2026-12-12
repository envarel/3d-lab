"""Create a new Bay V runtime build under build/ without touching tracked outputs."""
import sys, subprocess,tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[1]
ROOT=SOURCE.parents[2]
out=ROOT/'build'
out.mkdir(exist_ok=True)
job=Path(tempfile.mkdtemp(prefix='bay-runtime-',dir=out))
print(job,flush=True)

def run(*args):
    subprocess.run(args,check=True,cwd=job)

def blender(script,scene=None,*extra):
    run('blender','-b','--factory-startup','--disable-autoexec',
        *([scene] if scene else []),'-t','4','--python-exit-code','1','-P',HERE/script,'--',*extra)

blender('Prepare.py',SOURCE/'blender/Bay-IV.blend')
run(sys.executable,HERE/'Maps.py')
for level in range(4):
    blender('Rig.py',job/'Rest.blend',str(level))
run(sys.executable,HERE/'PatchTangents.py')
run(sys.executable,ROOT/'tools/glb.py',*sorted(job.glob('Bay-LOD*.glb')))
blender('Static.py')
blender('QA.py')
print('Checked',job,flush=True)

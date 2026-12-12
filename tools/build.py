"""Run the selected Blender recipe in a fresh ignored directory."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RECIPES = {p.parent.name: p for p in ROOT.glob('experiments/*/*/experiment.json')}
FORD = RECIPES['ford-bronco-dr'].parent
RIDGE = FORD / 'ridge'


def build(target):
    if target == 'ridge':
        source = RIDGE
        steps = ['build.py', 'Bronco-DR.blend fix.py', 'Ridge.blend extract.py',
                 'Ridge.blend finish.py']
        result = 'Bronco-Ridge.blend'
    else:
        recipe = RECIPES[target]
        source = recipe.parent
        config = json.loads(recipe.read_text())
        steps, result = config['steps'], config['scene']
    out = ROOT / 'build'
    out.mkdir(exist_ok=True)
    job = Path(tempfile.mkdtemp(dir=out, prefix=target + '-'))
    print(job, flush=True)
    shutil.copytree(source / 'src', job, dirs_exist_ok=True)
    (job / 'film').mkdir()
    if target == 'red-canyon':
        shutil.copyfile(RIDGE / 'blender/Bronco-Ridge.blend', job / 'in.blend')
    env = dict(os.environ, PWD=str(job), SAVE='1', SIZE='100', SPP='24', SHOTS='')
    for step in steps:
        *scene, script = step.split()
        subprocess.run(['blender', '-b', '--factory-startup', '--disable-autoexec',
                        *[str(job / name) for name in scene], '-t', '4', '--python-exit-code', '1', '-P', str(job / script)],
                       check=True, cwd=job, env=env)
    if not (job / result).is_file():
        raise FileNotFoundError(job / result)
    print('Created', job / result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=[*RECIPES, 'ridge'])
    build(parser.parse_args().target)

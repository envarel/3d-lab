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


def build(target, glb=False, ridge=None, *, source_dir=None, parameters=None):
    if target == 'strider-06':
        source = ROOT / 'experiments/robots/strider-06'
        steps, result = ['animate.py'], 'Strider06.blend'
    elif target == 'ridge':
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
    shutil.copytree(source_dir or source / 'src', job, dirs_exist_ok=True)
    if parameters is not None:
        (job / 'parameters.json').write_text(json.dumps(parameters))
    (job / 'film').mkdir()
    if target == 'red-canyon':
        shutil.copyfile(ridge or RIDGE / 'blender/Bronco-Ridge.blend', job / 'in.blend')
    outputs = ['Kestrel.glb'] if target == 'kestrel' else []
    if target == 'strider-06':
        steps.append('normalize.py')
        outputs.append('Strider06.glb')
    elif glb:
        step, output = {
            'kestrel': ('Build_LOD1.py', 'Kestrel_LOD1.glb'),
            'ford-bronco-dr': ('Bronco-DR.blend export.py', 'Bronco-DR.glb'),
            'ridge': ('Ridge.blend export.py', 'Stage.glb'),
            'red-canyon': (result + ' export.py', 'Red-Canyon.glb'),
        }[target]
        steps.append(step)
        outputs.append(output)
    env = dict(os.environ, PWD=str(job), SAVE='1', SIZE='100', SPP='24', SHOTS='')
    for step in steps:
        *scene, script = step.split()
        subprocess.run(['blender', '-b', '--factory-startup', '--disable-autoexec',
                        *[str(job / name) for name in scene], '-t', '4', '--python-exit-code', '1',
                        '--python-expr', f'import sys; sys.path.insert(0, {str(ROOT)!r})',
                        '-P', str(job / script)],
                       check=True, cwd=job, env=env)
    if not (job / result).is_file():
        raise FileNotFoundError(job / result)
    subprocess.run(['blender', '-b', '--factory-startup', '--disable-autoexec',
                    job / result, '--python-exit-code', '1', '-P', ROOT / 'tools/check_scene.py'],
                   check=True, cwd=job, env=env)
    print('Created', job / result)
    for output in outputs:
        from glb import validate
        validate(job / output)
    return job / result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=[*RECIPES, 'strider-06', 'ridge', 'all'])
    parser.add_argument('--glb', action='store_true', help='Export animated GLBs including Kestrel LOD1')
    args = parser.parse_args()
    if args.target == 'all':
        rebuilt = build('ridge', args.glb)
        build('red-canyon', args.glb, rebuilt)
        build('ford-bronco-dr', args.glb)
        build('kestrel', args.glb)
    else:
        build(args.target, args.glb)

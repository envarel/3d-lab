"""Create and build private local projects. Only run source you trust."""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROJECTS = ROOT/'projects'
BUILD = ROOT/'build'
TEMPLATES = HERE/'templates'
TYPES = {'robot':'kestrel', 'vehicle':'ford-bronco-dr', 'environment':'red-canyon'}
DEFAULTS = {
    'kestrel':dict(shell=[.68,.56,.44],accent=[.98,.205,.013],blades=9,spin_multiplier=1),
    'ford-bronco-dr':dict(spring_scale=1,accent=[.011,.132,.66]),
    'red-canyon':dict(sun_energy=4.5,sun_color=[1,.829,.654],seed=33),
}
LIMITS = {'blades':(5,12), 'spin_multiplier':(1,2), 'spring_scale':(.7,1.3),
          'seed':(0,2147483647), 'sun_energy':(.1,12)}
sys.path.insert(0,str(HERE))
import parts
from kit_checks import check_zip, LICENSE


def slug(value):
    if not isinstance(value,str) or len(value)>60 or not re.fullmatch('[a-z][a-z0-9]*(-[a-z0-9]+)*',value):
        raise ValueError(f'Invalid ID {value!r}. Use lowercase words and hyphens.')
    return value


def number(x, low, high):
    return type(x) in (int,float) and low<=x<=high and math.isfinite(x)


def validate(project):
    if isinstance(project,dict):
        # Projects created before license metadata was introduced inherit the same asset terms.
        if project.setdefault('license',LICENSE)!=LICENSE:
            raise ValueError('Invalid asset license')
    fields = {'license','id','template','parameters','components','review','release'}
    if not isinstance(project,dict) or project.keys()!=fields:
        raise ValueError(f'Expected fields {sorted(fields)}')
    base = project['template']
    if not isinstance(base,str) or base not in DEFAULTS or slug(project['id']) in DEFAULTS:
        raise ValueError('Unknown template or reserved project name')
    if project['review']!='pending' or project['release'] is not False:
        raise ValueError('Local projects must stay private')
    params = project['parameters']
    if not isinstance(params,dict) or set(params)!=set(DEFAULTS[base]):
        raise ValueError(f'Expected parameters {sorted(DEFAULTS[base])}')
    for key,value in params.items():
        if key in LIMITS:
            valid = number(value,*LIMITS[key])
            if key in ('blades','spin_multiplier','seed'):
                valid = valid and type(value) is int
        else:
            valid = isinstance(value,list) and len(value)==3 and all(number(v,0,1) for v in value)
        if not valid:
            raise ValueError(f'Invalid {key} value {value!r}')
    keys = project['components']
    if not isinstance(keys,list) or any(not isinstance(k,str) or k not in parts.inventory() for k in keys):
        raise ValueError('Unknown component. Run lab.py parts for valid IDs.')
    if len(keys)!=len(set(keys)):
        raise ValueError('Duplicate components')
    return project


def defaults(name,base):
    return dict(id=name,template=base,license=LICENSE,parameters=DEFAULTS[base].copy(),components=[],
                review='pending',release=False)


def create(name,base):
    project = validate(defaults(name,base))
    path = PROJECTS/name
    path.mkdir(parents=True,exist_ok=False)
    src = next(ROOT.glob(f'experiments/*/{base}/src'))
    shutil.copytree(src,path/'src',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copytree(TEMPLATES/base,path/'variants')
    (path/'project.json').write_text(json.dumps(project,indent=2)+'\n')
    preset = next((path/'variants').glob('*.json')).stem
    for doc in ['AGENTS.md','README.md']:
        text = (TEMPLATES/doc).read_text()
        (path/doc).write_text(text.replace('@ID@',name).replace('@BASE@',base).replace('@PRESET@',preset))
    print('Created',path)


def resolve(name,variant=None):
    slug(name)
    if name in DEFAULTS:
        project = defaults(name+'-local',name)
        presets,src = TEMPLATES/name,None
    else:
        path = PROJECTS/name
        project = validate(json.loads((path/'project.json').read_text()))
        if project['id']!=name:
            raise ValueError('ID must match project directory')
        presets,src = path/'variants',path/'src'
    if variant:
        override = json.loads((presets/(slug(variant)+'.json')).read_text())
        if not isinstance(override,dict):
            raise ValueError('Preset must be a parameter object')
        project['parameters'].update(override)
        project['id']=name+'-'+variant
    return validate(project),src


def register(archive):
    check_zip(archive)
    key = slug(archive.stem)
    if key in DEFAULTS:
        raise ValueError('Cannot shadow a tracked kit')
    directory = BUILD/'registry'
    directory.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=directory,delete=False) as f:
        json.dump({'job':archive.parent.name},f)
    Path(f.name).replace(directory/(key+'.json'))
    print('Registered locally',key,archive,flush=True)


def generate(project,src):
    import build
    from library import package
    base = project['template']
    BUILD.mkdir(exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix='lab-',dir=BUILD))
    if project['components']:
        if src is None:
            raise ValueError('Use a local project for extra components')
        src = shutil.copytree(src,job/'inputs')
        for key in project['components']:
            parts.extract(key,src/'components')
    scene = build.build(base,glb=True,source_dir=src,parameters=project['parameters'])
    archive = package.build(job,base,scene_input=scene,project=project)
    register(archive)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command',required=True)
    new = commands.add_parser('create',help='Copy an editable template into projects/')
    new.add_argument('name')
    new.add_argument('--type',choices=TYPES,required=True)
    commands.add_parser('parts',help='List reusable kit components')
    take = commands.add_parser('extract',help='Extract one static GLB into build/components')
    take.add_argument('key',choices=sorted(parts.inventory()))
    for command in ['build','generate','check']:
        sub = commands.add_parser(command)
        sub.add_argument('name')
        if command!='build':
            sub.add_argument('--variant',required=command=='generate')
    args = parser.parse_args()
    if args.command=='create':
        create(args.name,TYPES[args.type])
    elif args.command=='parts':
        for key,(_,part) in parts.inventory().items():
            print(key,part['triangles'],'triangles')
    elif args.command=='extract':
        print(parts.extract(args.key,BUILD/'components'))
    else:
        project,src = resolve(args.name,getattr(args,'variant',None))
        if args.command=='check':
            print(json.dumps(project,indent=2))
        else:
            generate(project,src)


if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,zipfile.BadZipFile) as error:
        sys.exit(str(error))

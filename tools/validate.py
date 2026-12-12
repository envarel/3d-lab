"""Check the private catalog. Use --full with Git LFS assets downloaded."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {'ford-bronco-dr', 'kestrel', 'red-canyon'}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def inspect_asset(path):
    ext = path.suffix.lower()
    with path.open('rb') as f:
        header = f.read(20)
        require(not header.startswith(b'version https://'), f'Fetch LFS for {path}')
        if ext == '.glb':
            magic, version, total, size, kind = struct.unpack('<4sIII4s', header)
            require((magic, version, total, kind) == (b'glTF', 2, path.stat().st_size, b'JSON'), path)
            info = json.loads(f.read(size))
            require(info.get('meshes') and info.get('animations'), path)
            if path.name.startswith('Kestrel'):
                require(len(info['animations']) == 18 and info.get('skins'), path)
        elif ext == '.mp4':
            data = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_entries', 'stream=width,height,r_frame_rate,nb_frames', '-of', 'json', path])
            video = json.loads(data)['streams'][0]
            if path.name.startswith('Red-Canyon'):
                require((video['width'], video['height'], video['r_frame_rate'], video['nb_frames'])
                        == (1920, 1080, '60/1', '780'), video)
        elif ext == '.blend':
            subprocess.run(['blender','-b','--factory-startup','--disable-autoexec',path,
                '--python-exit-code','1','-P',ROOT/'tools/check_scene.py'],check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true')
    args = parser.parse_args()
    catalog = list(ROOT.glob('experiments/*/*/experiment.json'))
    require(len(catalog) == len(EXPECTED) and {p.parent.name for p in catalog} == EXPECTED, catalog)
    for path in catalog:
        folder = path.parent
        m = json.loads(path.read_text())
        require(m['id'] == folder.name and m['release'] is False and m['review']=='pending', path)
        require(m['dependency'] in EXPECTED | {None}, path)
        for p in [folder/'README.md', folder/'blender'/m['scene'],ROOT/'gallery'/(folder.name+'.webp')]:
            require(p.is_file(), p)
        for step in m['steps']:
            require((folder/'src'/step.split()[-1]).is_file(), step)
    for folder in ('tools','experiments','renderers'):
        for f in (ROOT/folder).rglob('*.py'):
            ast.parse(f.read_text(),filename=str(f))
    for md in [*ROOT.glob('*.md'),*(ROOT/'docs').glob('*.md'),*(ROOT/'experiments').rglob('*.md')]:
        for dest in re.findall(r'\]\(([^ )]+)\)',md.read_text()):
            if not dest.startswith(('https://','http://','#')):
                require((md.parent/dest.split('#')[0]).exists(), (md,dest))
    if args.full:
        for line in (ROOT/'assets.sha256').read_text().splitlines():
            digest, relative = line.split('  ',1)
            file = ROOT / relative
            require(hashlib.sha256(file.read_bytes()).hexdigest()==digest, relative)
            inspect_asset(file)
    print('OK',sorted(EXPECTED),'full' if args.full else 'catalog')


if __name__ == '__main__':
    main()

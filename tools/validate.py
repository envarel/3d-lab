"""Check the private catalog. Use --full with Git LFS assets downloaded."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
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
            from glb import validate
            validate(path)
        elif ext == '.zip':
            from kit_checks import check_zip
            import studio
            (studio.check if path.stem in studio.STUDIOS else check_zip)(path)
        elif ext == '.mp4':
            data = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_entries', 'stream=width,height,r_frame_rate,nb_frames', '-of', 'json', path])
            video = json.loads(data)['streams'][0]
            require(min(video['width'],video['height']) >= 1080
                    and video['r_frame_rate']=='60/1' and int(video['nb_frames']) >= 60, (path,video))
            if path.parent.parent.name in ('iris','cobra-alpine','f22-afterrain'):
                streams = subprocess.check_output(['ffprobe','-v','error','-select_streams','a',
                    '-show_entries','stream=index','-of','csv=p=0',path])
                require(not streams.strip(), (path,'Unexpected audio'))
            if path.name=='turntable.mp4':
                require(video['nb_frames']=='240', (path,video))
            if path.name.startswith('Red-Canyon'):
                require((video['width'], video['height'], video['r_frame_rate'], video['nb_frames'])
                        == (1920, 1080, '60/1', '780'), video)
        elif ext == '.blend':
            subprocess.run(['blender','-b','--factory-startup','--disable-autoexec',path,
                '--python-exit-code','1','-P',ROOT/'tools/check_scene.py','--','--final'],check=True)


def check_previews():
    """Inspect actual output files and prevent packaged preview downscaling."""
    import tempfile
    import zipfile
    from PIL import Image

    stills = list(ROOT.glob('experiments/*/*/exports/*.png'))
    stills.extend(ROOT.glob('experiments/*/*/previews/Views/*.png'))
    stills.extend(ROOT.glob('experiments/*/*/exports/*.jpg'))
    stills.append(ROOT/'renderers/red-canyon/Canyon-431.png')
    for path in stills:
        with Image.open(path) as im:
            require(min(im.size)>=1080 and max(im.size)>=1920, (path, im.size))
            im.verify()
    for slug in EXPECTED:
        folder, = ROOT.glob('experiments/*/'+slug)
        movie, = (folder/'exports').glob('*.mp4')
        scene, = (folder/'blender').glob('*.blend')
        with zipfile.ZipFile(ROOT/'packages'/(slug+'.zip')) as kit:
            for member,src in [('previews/animation.mp4',movie), (scene.name,scene),
                               ('previews/cover.webp',ROOT/'gallery'/(slug+'.webp'))]:
                with kit.open(slug+'/'+member) as f, src.open('rb') as g:
                    require(hashlib.file_digest(f,'sha256').digest()==hashlib.file_digest(g,'sha256').digest(),
                            (slug, 'Stale kit member',member))
            with kit.open(slug+'/previews/wireframe.png') as f, Image.open(f) as im:
                require(min(im.size)>=1080,(slug, im.size))
                im.verify()
            with tempfile.TemporaryDirectory() as temp:
                film = Path(kit.extract(slug+'/previews/turntable.mp4',temp))
                inspect_asset(film)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true')
    args = parser.parse_args()
    import release
    release.plan()
    catalog = list(ROOT.glob('experiments/*/*/experiment.json'))
    require(len(catalog) == len(EXPECTED) and {p.parent.name for p in catalog} == EXPECTED, catalog)
    inventory = (ROOT/'assets.sha256').read_text().splitlines()
    import studio
    ids = EXPECTED | set(studio.STUDIOS)
    require(len(ids)==len(catalog)+len(list(ROOT.glob('experiments/*/*/studio.json'))), 'Duplicate ID')
    for slug,source in studio.STUDIOS.items():
        studio.inputs(slug)
        for p in [source/'README.md',ROOT/'gallery'/(slug+'.webp'),ROOT/'packages'/(slug+'.zip')]:
            require(p.is_file(),p)
    kits = {line.split('  ',1)[1] for line in inventory if line.endswith('.zip')}
    require(kits == {f'packages/{asset}.zip' for asset in ids}, 'Kit checksum coverage')
    for path in catalog:
        folder = path.parent
        m = json.loads(path.read_text())
        require(m['id'] == folder.name and m['release'] is False and m['review']=='pending', path)
        require(m['dependency'] in EXPECTED | {None}, path)
        for p in [folder/'README.md', folder/'blender'/m['scene'],ROOT/'gallery'/(folder.name+'.webp')]:
            require(p.is_file(), p)
        from kit_checks import check_manifest, LICENSE
        require(m.get("license")==LICENSE, path)
        kit = ROOT/'packages'/folder.name
        require(kit.with_suffix('.zip').is_file(), kit)
        check_manifest(json.loads(kit.with_suffix('.json').read_bytes()),folder.name)
        for step in m['steps']:
            require((folder/'src'/step.split()[-1]).is_file(), step)
    for folder in ('tools','experiments','renderers','shared','tests'):
        for f in (ROOT/folder).rglob('*.py'):
            ast.parse(f.read_text(),filename=str(f))
    for md in [*ROOT.glob('*.md'),*(ROOT/'docs').glob('*.md'),*(ROOT/'experiments').rglob('*.md')]:
        for dest in re.findall(r'\]\(([^ )]+)\)',md.read_text()):
            if not dest.startswith(('https://','http://','#')):
                require((md.parent/dest.split('#')[0]).exists(), (md,dest))
    if args.full:
        check_previews()
        for line in inventory:
            digest, relative = line.split('  ',1)
            file = ROOT / relative
            with file.open('rb') as f:
                require(hashlib.file_digest(f, 'sha256').hexdigest()==digest, relative)
            inspect_asset(file)
    print('OK',sorted(ids),'full' if args.full else 'catalog')


if __name__ == '__main__':
    main()

"""Package standalone Blender scenes by category without running Blender."""
import argparse
from hashlib import sha256
import json
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from kit_checks import ROOT, LICENSE, notice_files, require

STUDIOS = {p.parent.name:p.parent for p in ROOT.glob('experiments/*/*/studio.json')}


def inputs(slug):
    source = STUDIOS[slug]
    meta = json.loads((source/'studio.json').read_bytes())
    require(meta['asset']==slug and meta['format']=='studio' and meta['license']==LICENSE
            and meta['release'] is False and meta['review']=='pending', 'Studio metadata')
    require(re.fullmatch(r'blender/[\w-]+\.blend',meta['scene']) and meta['renders']
            and all(re.fullmatch(r'[\w-]+\.png',r) for r in meta['renders'])
            and meta['fps']>0 and meta['frames']>0, 'Studio scene mismatch')
    files = notice_files(slug)
    if slug == 'elias-renn':
        files['README.md'] = source/'README.md'
        files['LICENSE'] = ROOT/'LICENSE'
        for part in ('README.md','export.py','fixuv.py','motion.py','polish.py','rig.py','turn.py'):
            files['src/'+part] = source/'src'/part
    for name in ('Readme.txt','studio.json','CREDITS.md','THIRD_PARTY.md',meta['scene'],
                 *('exports/'+r for r in meta['renders'])):
        files[name] = source/name
    for name in meta.get('deliverables', []):
        require(isinstance(name, str) and re.fullmatch(
            r'exports/(?:textures/(?:256|512|1024|2048)/)?[A-Za-z0-9_-]+\.(?:glb|fbx|obj|mtl|json|png|mp4)', name
        ) and name not in files, 'Invalid or duplicate studio deliverable')
        path = source/name
        require(path.resolve().is_relative_to(source.resolve()), 'Deliverable outside studio')
        files[name] = path
    require(all(p.is_file() for p in files.values()), 'Missing studio files')
    return files


def check(path):
    files = inputs(path.stem)
    with ZipFile(path) as z:
        require(sorted(z.namelist())==sorted([*files,'SHA256SUMS']), 'Studio ZIP inventory')
        for name,p in files.items():
            require(z.read(name)==p.read_bytes(), 'Stale studio file '+name)
        require(z.read('SHA256SUMS')==checksums(files), 'Studio checksums')


def checksums(files):
    return ''.join(f'{sha256(p.read_bytes()).hexdigest()}  {n}\n' for n,p in files.items()).encode()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset',choices=sorted(STUDIOS))
    slug = parser.parse_args().asset
    files = inputs(slug)
    for path in files.values():
        with path.open('rb') as f:
            require(not f.read(20).startswith(b'version https://'), 'Fetch LFS assets first')
    archive = ROOT/'packages'/(slug+'.zip')
    with ZipFile(archive,'w',compression=ZIP_DEFLATED) as z:
        for name,path in files.items():
            z.writestr(ZipInfo(name),path.read_bytes(),compress_type=ZIP_DEFLATED)
        z.writestr(ZipInfo('SHA256SUMS'),checksums(files),compress_type=ZIP_DEFLATED)
    check(archive)

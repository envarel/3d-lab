"""Read-only validation for the private library. No Blender or npm required."""
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import zipfile


ROOT = Path(__file__).resolve().parents[1]
LICENSE = json.loads((ROOT/'asset-license.json').read_bytes())
NOTICES = ('TRADEMARKS.md','DISCLAIMER.md','ASSET-LICENSE.md','CREDITS.md','THIRD_PARTY.md','docs/DejaVu-LICENSE.txt','asset-license.json')


ASSET_NOTICES = {
    'ford-bronco-dr': 'cars/ford-bronco-dr',
    'red-canyon': 'environments/red-canyon',
    'm4-studio': 'props/m4-studio',
}


def notice_files(template):
    files = {name: ROOT / name for name in NOTICES}
    if template in ASSET_NOTICES:
        files['LICENSE.md'] = ROOT / 'experiments' / ASSET_NOTICES[template] / 'LICENSE.md'
    return files


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_manifest(meta, asset):
    require(meta['asset']==asset and meta['review']=='pending' and meta['release'] is False,
            'Asset identity or review status changed')
    require(meta.get('license')==LICENSE and LICENSE['spdx']=='CC-BY-4.0', 'Invalid asset license')
    dims = meta['dimensions_m']
    require(len(dims)==3 and all(math.isfinite(v) and v>0 for v in dims), 'Invalid dimensions')
    levels = meta['lods']
    require([v['file'] for v in levels]==[f'LOD{i}.glb' for i in range(4)], 'Missing LOD')
    for key in ('triangles','placed_triangles'):
        counts = [v[key] for v in levels]
        require(all(a>b>0 for a,b in zip(counts,counts[1:])), 'Invalid triangle progression')
    require(0 < meta['collision']['triangles'] < levels[-1]['triangles'], 'Invalid proxy')
    require(len(meta['clips'])==(18 if meta.get('template',asset)=='kestrel' else 1), 'Missing clips')
    require(all(c['seconds']>0 and c['channels']>0 for c in meta['clips']), 'Empty clip')
    require(meta['materials'] and meta['parts'] and meta['textures'], 'Incomplete asset')
    for row in meta['textures']:
        require(row['variants'] and all(int(PurePosixPath(p).parent.name[:-1])*1024 <= max(row['size'])
                                       for p in row['variants']), 'Upscaled texture')


def check_zip(path):
    asset = path.stem
    meta = json.loads(path.with_suffix('.json').read_bytes())
    check_manifest(meta,asset)
    with zipfile.ZipFile(path) as z:
        members = z.namelist()
        require(len(members)==len(set(members)), 'Duplicate archive entries')
        require(all(p.startswith(asset+'/') and '..' not in PurePosixPath(p).parts
                    and '\\' not in p for p in members), 'Unsafe ZIP paths')
        names = {p[len(asset)+1:] for p in members}
        require(json.loads(z.read(asset+'/asset.json'))==meta, 'Package metadata mismatch')
        required = {'asset.json','CLIPS.md','README.md','ASSET-LICENSE.md','CREDITS.md','THIRD_PARTY.md',
                    'docs/DejaVu-LICENSE.txt','previews/turntable.mp4','previews/animation.mp4',
                    'previews/wireframe.png','previews/cover.webp'}
        for notice, source in notice_files(meta.get('template',asset)).items():
            require(notice in names and z.read(asset+'/'+notice)==source.read_bytes(),
                    'Missing or stale notice '+notice)
        if 'template' in meta:
            require('project.json' in names, 'Missing project settings')
            project = json.loads(z.read(asset+'/project.json'))
            require(project['id']==asset and project['template']==meta['template']
                    and project['parameters']==meta['parameters'] and project.get('license')==LICENSE
                    and project['review']=='pending' and project['release'] is False,
                    'Project settings mismatch')
        for item in [*meta['lods'], *meta['parts'], meta['collision']]:
            require(z.getinfo(asset+'/'+item['file']).file_size==item['bytes'], 'GLB size mismatch')
        for row in meta['textures']:
            required.add('textures/native/'+row['source'])
            required.update(row['variants'])
        require(required <= names, 'Missing package contents')
        for suffix in ('.blend','.fbx','.mtl','.obj'):
            require(sum(n.endswith(suffix) for n in names)==1, 'Missing or duplicate '+suffix)
        checks = z.read(asset+'/SHA256SUMS').decode().splitlines()
        expected = {file:sha for sha,file in (line.split('  ',1) for line in checks)}
        require(set(expected)==names-{'SHA256SUMS'}, 'Checksum inventory mismatch')
        for file,sha in expected.items():
            with z.open(asset+'/'+file) as f:
                require(hashlib.file_digest(f,'sha256').hexdigest()==sha, 'Checksum mismatch '+file)

"""Read reusable GLB components directly from the three private kits."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def inventory():
    items = {}
    for path in sorted((ROOT/'packages').glob('*.json')):
        meta = json.loads(path.read_bytes())
        for part in meta['parts']:
            key = path.stem+'/'+Path(part['file']).stem
            items[key] = (path.with_suffix('.zip'), part)
    return items


def extract(key, directory):
    archive, part = inventory()[key]
    asset, name = key.split('/')
    filename = f'parts/{name}.glb'
    if part['file'] != filename or directory.resolve() != directory.absolute():
        raise ValueError('Unexpected component location')
    directory.mkdir(parents=True, exist_ok=True)
    output = directory/f'{asset}-{name}.glb'
    with zipfile.ZipFile(archive) as z:
        sums = {p:d for d,p in (line.split('  ',1) for line in
                z.read(asset+'/SHA256SUMS').decode().splitlines())}
        data = z.read(asset+'/'+filename)
    if not data.startswith(b'glTF') or hashlib.sha256(data).hexdigest()!=sums[filename]:
        raise ValueError('Component integrity failure')
    license_path = output.with_suffix('.license.json')
    if license_path.exists() or output.exists():
        raise FileExistsError(output)
    with output.open('xb') as f:
        f.write(data)
    meta = json.loads(archive.with_suffix('.json').read_bytes())
    with license_path.open('x') as f:
        json.dump(dict(component=key,license=meta['license']),f,indent=2)
    return output

"""Stage or verify the RC 1 selection or a standalone kit. Never publishes or touches Git."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
VERSION = 'v1.0.0-rc.1'
FLAGGED = {'f22-afterrain', 'cobra-alpine', 'ford-bronco-dr', 'red-canyon', 'm4-studio'}
ELIGIBLE = FLAGGED | {'elias-renn', 'nova', 'orbit', 'iris', 'strider-06', 'kestrel', 'bay-horse', 'vesper'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def plan(root=ROOT):
    rows = json.loads((root/'release-plan.json').read_bytes())
    pins = {name: digest for digest, name in
            (line.split('  ', 1) for line in (root/'assets.sha256').read_text().splitlines())}
    kits = {p.stem for p in (root/'packages').glob('*.zip')}
    require(set(rows) == kits and ELIGIBLE <= kits, 'Release inventory mismatch')
    for key, row in rows.items():
        choices = ('approved', 'pending', 'hold') if key in ELIGIBLE else ('hold',)
        require(row['decision'] in choices and
                row['sha256'] == pins['packages/'+key+'.zip'], 'Review required for '+key)
    require(rows['f22-afterrain'].get('release_tag') == 'f22-afterrain-v1.0.0',
            'Afterrain ships separately from RC 1')
    require(rows['elias-renn'].get('release_tag') == 'elias-renn-v1.0.0',
            'Elias Renn ships separately from RC 1')
    if rows['red-canyon']['decision'] == 'approved':
        require(rows['ford-bronco-dr']['decision'] == 'approved', 'Review included vehicle')
    return rows


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def contents(source, key, approved):
    prefix = key+'/' if key in {'kestrel', 'ford-bronco-dr', 'red-canyon'} else ''
    manifest = prefix + ('asset.json' if prefix else 'studio.json')
    sums = prefix+'SHA256SUMS'
    hashes = []
    with ZipFile(source) as z:
        names = z.namelist()
        require(len(set(names)) == len(names) and {manifest, sums, prefix+'asset-license.json',
                prefix+'ASSET-LICENSE.md', prefix+'CREDITS.md', prefix+'THIRD_PARTY.md'}
                <= set(names), 'Missing notices or duplicate names')
        for info in z.infolist():
            name = info.filename
            require(name.startswith(prefix) and not stat.S_ISLNK(info.external_attr >> 16)
                    and not info.is_dir() and not name.startswith('/') and ':' not in name
                    and '\\' not in name and '..' not in PurePosixPath(name).parts
                    and str(PurePosixPath(name)) == name, 'Unsafe ZIP member')
            if name == sums:
                continue
            data = z.read(name)
            if approved and name == 'Readme.txt':
                data = data.replace(b'This private package', b'This package').replace(
                    b'This private review package', b'This package')
            if name == manifest:
                meta = json.loads(data)
                require(meta['asset'] == key and meta['release'] is False
                        and meta['review'] == 'pending' and 'template' not in meta
                        and meta['license'] == json.loads(z.read(prefix+'asset-license.json'))
                        and meta['license']['spdx'] == 'CC-BY-4.0', 'Invalid source metadata')
                if approved:
                    meta.update(review='approved', release=True)
                    data = (json.dumps(meta, indent=2, ensure_ascii=False)+'\n').encode()
            hashes.append(hashlib.sha256(data).hexdigest()+'  '+name[len(prefix):]+'\n')
            yield name, data
    yield sums, ''.join(hashes).encode()


def bundle(root, out, rows, review=False, verify=False, tag=VERSION):
    choice = 'pending' if review else 'approved'
    selected = sorted(k for k, v in rows.items() if v['decision'] == choice
                      and v.get('release_tag', VERSION) == tag)
    require(selected and set(selected) <= ELIGIBLE, 'Empty or ineligible selection')
    files = {}
    for key in selected:
        name = key+'.zip'
        src, dest = root/'packages'/name, out/name
        require(digest(src) == rows[key]['sha256'], 'Source changed '+key)
        if not verify:
            with ZipFile(dest, 'x') as archive:
                for member, data in contents(src, key, not review):
                    archive.writestr(ZipInfo(member), data, compress_type=ZIP_DEFLATED)
        require(dest.is_file() and not dest.is_symlink(), 'Missing regular ZIP')
        with ZipFile(dest) as archive:
            expected = []
            for member, data in contents(src, key, not review):
                expected.append(member)
                require(archive.read(member) == data, 'Changed member '+member)
            require(archive.namelist() == expected, 'Unexpected ZIP contents')
        files[name] = digest(dest)
    index = {'version': tag, 'review': choice, 'packages': files,
             'third_party_design_notices': sorted(FLAGGED.intersection(selected))}
    docs = {'index.json': json.dumps(index, indent=2)+'\n',
            'README.md': '# Envarel 3D Lab · '+tag+'\n\n'+
            ('Private candidate. Bundle approval pending.' if review else
             'Owner-approved selection. Publication pending.')+
            '\n\nOriginal asset content is CC BY 4.0 to the extent of rights held. '
            'Keep the license, attribution and third-party notices in each kit. Third-party designs and trademarks are excluded. '
            'See the included manifests for individual asset versions and motion details.\n'}
    if tag != VERSION:
        docs = {}
    checks = dict(files)
    checks.update({k: hashlib.sha256(v.encode()).hexdigest() for k, v in docs.items()})
    docs['SHA256SUMS'] = ''.join(h+'  '+k+'\n' for k, h in checks.items())
    for name, data in docs.items():
        path = out/name
        if not verify:
            with path.open('x') as f:
                f.write(data)
        require(not path.is_symlink() and path.read_bytes() == data.encode(), 'Changed '+name)
    require({p.name for p in out.iterdir()} == set(files)|set(docs), 'Unexpected output files')
    print(choice, len(files), 'ZIPs, bytes', sum((out/n).stat().st_size for n in files))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--review', action='store_true', help='Isolate pending kits for private inspection')
    parser.add_argument('--tag', default=VERSION, choices=[VERSION, 'f22-afterrain-v1.0.0', 'elias-renn-v1.0.0'])
    args = parser.parse_args()
    rows = plan()
    dest = ROOT/'build'/'phase7'/(args.tag+('-review' if args.review else ''))
    if args.verify:
        bundle(ROOT, dest, rows, args.review, True, args.tag)
    else:
        require(not dest.exists(), 'Use --verify or move the existing candidate first')
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            folder = Path(tmp)/'candidate'
            folder.mkdir()
            bundle(ROOT, folder, rows, args.review, tag=args.tag)
            folder.rename(dest)
    print(dest)

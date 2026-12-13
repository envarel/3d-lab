import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools.release import bundle, digest, plan, ELIGIBLE


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root/'output'
        self.out.mkdir()
        kits = self.root/'packages'
        kits.mkdir()
        self.src = kits/'iris.zip'
        license_info = {'spdx': 'CC-BY-4.0'}
        with ZipFile(self.src, 'w') as z:
            z.writestr('studio.json', json.dumps(dict(asset='iris', release=False,
                       review='pending', license=license_info)))
            z.writestr('asset-license.json', json.dumps(license_info))
            for name in ('SHA256SUMS', 'ASSET-LICENSE.md', 'CREDITS.md', 'THIRD_PARTY.md'):
                z.writestr(name, name)
        self.rows = {'iris': {'sha256': digest(self.src), 'decision': 'approved'}}

    def test_isolated_approval_and_extra_files(self):
        bundle(self.root, self.out, self.rows)
        bundle(self.root, self.out, self.rows, verify=True)
        with ZipFile(self.out/'iris.zip') as z:
            manifest = json.loads(z.read('studio.json'))
            self.assertIs(manifest['release'], True)
            self.assertEqual(manifest['review'], 'approved')
        self.assertEqual(digest(self.src), self.rows['iris']['sha256'])
        (self.out/'extra').touch()
        with self.assertRaises(ValueError):
            bundle(self.root, self.out, self.rows, verify=True)

    def test_standalone_excluded_from_rc(self):
        self.rows['iris']['release_tag'] = 'iris-v1'
        with self.assertRaises(ValueError):
            bundle(self.root, self.out, self.rows)
        bundle(self.root, self.out, self.rows, tag='iris-v1')
        self.assertEqual({p.name for p in self.out.iterdir()}, {'iris.zip','SHA256SUMS'})

    def test_pending_never_promoted(self):
        self.rows['iris']['decision'] = 'pending'
        with self.assertRaises(ValueError):
            bundle(self.root, self.out, self.rows)
        bundle(self.root, self.out, self.rows, review=True)
        with ZipFile(self.out/'iris.zip') as z:
            self.assertIs(json.loads(z.read('studio.json'))['release'], False)

    def test_reject_modified_package(self):
        with self.src.open('ab') as f:
            f.write(b'changed')
        with self.assertRaises(ValueError):
            bundle(self.root, self.out, self.rows)

    def test_forbidden_asset(self):
        for key in ELIGIBLE | {'held'}:
            (self.root/'packages'/(key+'.zip')).touch()
        rows = {key: self.rows['iris'] for key in ELIGIBLE | {'held'}}
        (self.root/'release-plan.json').write_text(json.dumps(rows))
        (self.root/'assets.sha256').write_text(''.join(
            row['sha256']+'  packages/'+key+'.zip\n' for key, row in rows.items()))
        with self.assertRaises(ValueError):
            plan(self.root)

    def test_reject_extra_member(self):
        bundle(self.root, self.out, self.rows)
        with ZipFile(self.out/'iris.zip', 'a') as z:
            z.writestr('unreviewed', b'extra')
        with self.assertRaises(ValueError):
            bundle(self.root, self.out, self.rows, verify=True)

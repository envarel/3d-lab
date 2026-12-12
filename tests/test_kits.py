import json
from pathlib import Path
import unittest

from tools.kit_checks import check_manifest

PACKAGES = Path(__file__).resolve().parents[1]/'packages'


class KitTests(unittest.TestCase):
    def setUp(self):
        self.meta = json.loads((PACKAGES/'kestrel.json').read_text())

    def test_lod_progression(self):
        self.meta['lods'].reverse()
        with self.assertRaisesRegex(ValueError, 'LOD'):
            check_manifest(self.meta,'kestrel')

    def test_no_upscaling(self):
        self.meta['textures'][0]['variants'] = ['textures/4K/Etch.png']
        with self.assertRaisesRegex(ValueError, 'Upscaled'):
            check_manifest(self.meta,'kestrel')

    def test_missing_animation(self):
        self.meta['clips'].pop()
        with self.assertRaisesRegex(ValueError, 'clips'):
            check_manifest(self.meta,'kestrel')

    def test_private_status(self):
        self.meta['release'] = True
        with self.assertRaisesRegex(ValueError, 'review'):
            check_manifest(self.meta,'kestrel')

    def test_scoped_asset_license(self):
        license = self.meta['license']
        self.assertEqual(license['spdx'],'CC-BY-4.0')
        self.assertEqual(license['credit'],'Envarel 3D Lab')
        self.assertIn('third-party content',license['excludes'])
        license['spdx']='MIT'
        with self.assertRaisesRegex(ValueError,'license'):
            check_manifest(self.meta,'kestrel')

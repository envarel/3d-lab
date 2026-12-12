"""Offline tests for private generation, manifests and registry boundaries."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from catalog.server import local_kits
from tools import lab


class ProjectTests(unittest.TestCase):
    def test_builtin_presets_and_defaults(self):
        for base,preset,field,value in [('kestrel','arctic','blades',7),
                ('ford-bronco-dr','trail','spring_scale',1.1),('red-canyon','dusk','seed',52)]:
            with self.subTest(base=base):
                variant,source = lab.resolve(base,preset)
                self.assertIsNone(source)
                self.assertEqual(variant['parameters'][field],value)
                self.assertEqual(variant['id'],base+'-'+preset)
                normal,_ = lab.resolve(base)
                self.assertNotEqual(normal['parameters'][field],value)
                self.assertFalse(variant['release'])

    def test_rejects_bad_ids(self):
        for token in ['../outside','a/b','a--b',' bad','<b>','a'*61,'','A']:
            with self.assertRaises(ValueError):
                lab.slug(token)
        with self.assertRaises(ValueError):
            lab.validate(lab.defaults('kestrel','kestrel'))

    def test_rejects_invalid_options(self):
        for key,value in [('spin_multiplier',False),('blades',8.5),('blades',0),
                          ('accent',[1,0]),('shell',[1,0,float('nan')]),('external',True)]:
            spec = lab.defaults('example','kestrel')
            spec['parameters'][key] = value
            with self.assertRaises(ValueError):
                lab.validate(spec)

    def test_scaffold_and_edit(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(lab,'PROJECTS',Path(tmp)):
            with contextlib.redirect_stdout(io.StringIO()):
                lab.create('demo','ford-bronco-dr')
            with self.assertRaises(FileExistsError):
                lab.create('demo','ford-bronco-dr')
            project,src = lab.resolve('demo','trail')
            self.assertTrue((src/'build.py').is_file())
            self.assertTrue((src.parent/'AGENTS.md').is_file())
            self.assertEqual(project['id'],'demo-trail')
            (src.parent/'variants/test.json').write_text('{"spring_scale":1.25}')
            self.assertEqual(lab.resolve('demo','test')[0]['parameters']['spring_scale'],1.25)

    def test_parts(self):
        inventory = lab.parts.inventory()
        self.assertEqual(len(inventory),8)
        spec = lab.defaults('example','kestrel')
        spec['components'] = ['red-canyon/mesa','ford-bronco-dr/wheel']
        lab.validate(spec)
        spec['components'].append('unknown/component')
        with self.assertRaises(ValueError):
            lab.validate(spec)

    def test_registry_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            build = root/'build'
            job = build/'lab-123'
            job.mkdir(parents=True)
            archive = job/'example.zip'
            with zipfile.ZipFile(archive,'w') as z:
                z.writestr('example/item','test')
            info = json.loads((lab.ROOT/'packages/kestrel.json').read_text())
            info.update(asset='example',template='kestrel')
            archive.with_suffix('.json').write_text(json.dumps(info))
            with patch.object(lab,'BUILD',build), patch.object(lab,'check_zip') as verify:
                with contextlib.redirect_stdout(io.StringIO()):
                    lab.register(archive)
                self.assertEqual(next(local_kits(root))[0],'example')
                verify.side_effect = ValueError('failed build')
                with self.assertRaises(ValueError):
                    lab.register(build/'lab-999/example.zip')
                self.assertEqual(next(local_kits(root))[3],archive)
            marker = build/'registry/example.json'
            marker.write_text('{"job":"../lab-123"}')
            self.assertFalse(list(local_kits(root)))

    def test_project_license(self):
        spec,_ = lab.resolve('kestrel','arctic')
        self.assertEqual(spec['license']['spdx'],'CC-BY-4.0')
        spec.pop('license')
        self.assertEqual(lab.validate(spec)['license'],lab.LICENSE)
        spec['license']={'spdx':'CC0-1.0'}
        with self.assertRaisesRegex(ValueError,'license'):
            lab.validate(spec)

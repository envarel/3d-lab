"""Keep Bay Horse runtime metadata and ZIP file boundaries intact."""
import json
from pathlib import Path
import sys, tempfile, unittest
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
try:
    import studio
finally:
    sys.path.pop(0)


class BayTests(unittest.TestCase):
    def test_runtime_files(self):
        files = studio.inputs('bay-horse')
        data = json.loads(files['studio.json'].read_text())
        self.assertEqual({clip['name'] for clip in data['animations']},
                         {'Idle','Walk','Trot','Canter','Gallop','Jump','Graze'})
        self.assertEqual(len(data['levels']),4)
        previous = 100000
        for i, lod in enumerate(data['levels']):
            self.assertIn('exports/Bay-LOD%d.glb' % i, files)
            self.assertLess(lod['triangles'],previous)
            previous=lod['triangles']
            report = json.loads((studio.STUDIOS['bay-horse']/'reports'/('Bay-LOD%d.glb.json'%i)).read_text())
            self.assertEqual(report['info']['totalTriangleCount'], previous)
            self.assertEqual(report['issues']['numErrors']+report['issues']['numWarnings'],0)
        self.assertIn('exports/Bay.fbx',files)
        self.assertFalse(data['release'])

    def test_exclude_traversal_and_duplicate_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder)
            meta=json.loads((studio.STUDIOS['bay-horse']/'studio.json').read_text())
            for name in ('exports/../secret.glb','/exports/file.glb','exports/link.py','exports/'+meta['renders'][0]):
                meta['deliverables']=[name]
                (base/'studio.json').write_text(json.dumps(meta))
                with patch.dict(studio.STUDIOS,{'bay-horse':base}):
                    with self.assertRaisesRegex(ValueError,'Invalid or duplicate'):
                        studio.inputs('bay-horse')

"""Check the local catalog contract without opening a browser or a port."""
import json
import unittest
from unittest.mock import patch
from catalog.server import ASSETS, STUDIOS, routes, byte_range, media_type


class CatalogTests(unittest.TestCase):
    def test_metadata_with_lfs_pointers(self):
        with patch('catalog.server.zipfile.is_zipfile', return_value=False):
            data, files, members = routes()
        self.assertEqual([a['asset'] for a in json.loads(data)], list(ASSETS)+sorted(STUDIOS))
        self.assertTrue(all(not a['available'] for a in json.loads(data)))
        self.assertFalse(members)
        self.assertFalse(any(path.endswith('.zip') for path in files))
        for slug in ASSETS:
            self.assertIn('/'+slug+'.json', files)
            self.assertIn('/'+slug+'.webp', files)

    def test_media_types(self):
        for name, expected in [('index.html','text/html'), ('viewer.js','text/javascript'),
                               ('ASSET-LICENSE.md','text/plain'), ('preview.mp4','video/mp4'),
                               ('asset.glb','model/gltf-binary'), ('unknown','application/octet-stream')]:
            self.assertEqual(media_type(name), expected)

    def test_download_names(self):
        with patch('catalog.server.zipfile.is_zipfile', return_value=True):
            _, files, _ = routes()
        for route, path in files.items():
            if route.endswith('.zip'):
                self.assertEqual(route, '/'+path.name)
                self.assertRegex(path.name, r'^[a-z0-9-]+[.]zip$')

    def test_media_ranges(self):
        self.assertEqual(byte_range('bytes=5-',100),(5,99))
        self.assertEqual(byte_range('bytes=-2',100),(98,99))
        self.assertEqual(byte_range('bytes=20-200',100),(20,99))
        for value in ('bytes=10-9','bytes=100-','bytes=-0'):
            with self.assertRaises(ValueError):
                byte_range(value,100)

    def test_viewer_inventory(self):
        with patch('catalog.server.zipfile.is_zipfile', return_value=True):
            data, files, members = routes()
        self.assertEqual(len(json.loads(data)),len(ASSETS)+len(STUDIOS))
        self.assertIn('/m4-studio/Classic.png',files)
        self.assertIn('/m4-studio.zip',files)
        self.assertEqual({a['asset']:a['category'] for a in json.loads(data)}['ford-bronco-dr'],'Cars')
        self.assertEqual(len([k for k in members if '/LOD' in k]),12)
        self.assertEqual(len([k for k in members if '/parts/' in k]),8)
        for slug in ASSETS:
            self.assertIn('/'+slug+'.zip', files)
            self.assertIn('/'+slug+'/collision.glb', members)
        for url, (path,entry) in members.items():
            if path.stem in ('iris','cobra-alpine','f22-afterrain'):
                slug=path.stem
                stem,film={'iris':('Iris','Drift'),'cobra-alpine':('Cobra-Alpine','Flight'),
                           'f22-afterrain':('Afterrain','Motion')}[slug]
                self.assertIn(entry,{f'exports/{film}.mp4',*[f'exports/{stem}-LOD{n}.glb' for n in range(2)]})
                self.assertEqual(url,'/'+slug+'/'+('previews/animation.mp4' if entry.endswith('.mp4') else entry))
                continue
            if path.stem in ('nova','orbit','vesper','elias-renn'):
                slug = path.stem
                prefix = f'/{slug}/'
                self.assertIn(entry, {'exports/Motion.mp4',
                    *[f'exports/{slug.title()}-LOD{n}.glb' for n in range(2)]})
                self.assertEqual(url,prefix+('previews/animation.mp4' if entry.endswith('.mp4') else entry))
                continue
            if path.stem == 'strider-06':
                self.assertEqual(entry, {
                    '/strider-06/exports/Strider06.glb': 'exports/Strider06.glb',
                    '/strider-06/previews/animation.mp4': 'exports/Motion.mp4',
                }[url])
                continue
            if path.stem=='bay-horse':
                self.assertTrue(url.startswith('/bay-horse/'))
                self.assertIn(entry, {'exports/Actions.mp4',*[f'exports/Bay-LOD{i}.glb' for i in range(4)]})
                continue
            self.assertEqual(url,'/'+entry)
            self.assertEqual(path.stem,entry.split('/')[0])
            self.assertTrue(entry.endswith(('.glb','.mp4','.png')))
        self.assertEqual(members['/bay-horse/previews/animation.mp4'][1],'exports/Actions.mp4')
        self.assertEqual(len([k for k in members if k.startswith('/bay-horse/exports/Bay-LOD')]),4)
        robot = next(a for a in json.loads(data) if a['asset'] == 'strider-06')
        self.assertEqual((robot['category'],len(robot['lods']),len(robot['clips'])),('Robots',1,17))
        self.assertIn('/strider-06/exports/Strider06.glb',members)
        self.assertIn('/strider-06/previews/animation.mp4',members)
        for slug in ('nova','orbit','vesper'):
            actor = next(a for a in json.loads(data) if a['asset']==slug)
            self.assertEqual(actor['category'], 'Robots' if slug=='vesper' else 'Characters')
            self.assertEqual(len(actor['lods']),2)
            self.assertEqual({a['name'] for a in actor['clips']},{'Idle','Walk','Run','Signal'})
            for level in actor['lods']:
                self.assertIn('/'+slug+'/'+level['file'],members)
            self.assertIn('/'+slug+'/previews/animation.mp4',members)
        elias = next(a for a in json.loads(data) if a['asset']=='elias-renn')
        self.assertEqual((elias['category'],len(elias['lods']),len(elias['clips']),elias['joints']),
                         ('Characters',2,11,29))
        self.assertEqual({c['name'] for c in elias['clips'] if not c['loop']}, {'Sit','Stand'})
        self.assertNotIn('/.git/config',files)


class FlightCatalogTests(unittest.TestCase):
    def test_flight_studios(self):
        with patch('catalog.server.zipfile.is_zipfile',return_value=True):
            data,files,members=routes()
        for slug,names in [('iris',['Hover','Drift','Interface']),('cobra-alpine',['In Place','Flight']),
                           ('f22-afterrain',['In Place','Flight'])]:
            actor=next(a for a in json.loads(data) if a['asset']==slug)
            self.assertEqual([a['name'] for a in actor['clips']],names)
            self.assertEqual(len(actor['lods']),2)
            high,low=actor['lods']
            self.assertGreater(high['triangles'],low['triangles'])
            self.assertLess(low['bytes'],high['bytes'])
            for level in actor['lods']:
                url=f"/{slug}/{level['file']}"
                self.assertEqual(members[url][1],level['file'])
            for still in actor['renders']:
                self.assertIn(f'/{slug}/{still}',files)
            self.assertEqual(members[f'/{slug}/previews/animation.mp4'][1],actor['preview'])

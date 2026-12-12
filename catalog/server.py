"""Serve only the private kit catalog and a fixed set of local dependencies."""
import argparse
import json
import re
import shutil
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MODULES = HERE / 'node_modules'
CATEGORIES = {p.parent.name:p.parent.parent.name.replace('-',' ').title()
              for p in ROOT.glob('experiments/*/*/*.json') if p.name in ('studio.json','experiment.json')}
STUDIOS = {p.parent.name:p for p in ROOT.glob('experiments/*/*/studio.json')}
ASSETS = {
    'kestrel': ('Kestrel', CATEGORIES['kestrel'], 'Twin-turbine hover drone with a 19-joint rig and articulated arms.'),
    'ford-bronco-dr': ('Ford Bronco DR', CATEGORIES['ford-bronco-dr'], 'Off-road race truck with animated steering, suspension and drivetrain.'),
    'red-canyon': ('Red Canyon', CATEGORIES['red-canyon'], 'Desert wash with sandstone mesas, native plants and a moving Bronco.'),
}
STATIC = {'/': HERE/'index.html', '/style.css': HERE/'style.css', '/app.js': HERE/'app.js',
          '/viewer.js': HERE/'viewer.js', '/icons.js': MODULES/'lucide/dist/umd/lucide.min.js',
          '/inter.woff2': MODULES/'@fontsource-variable/inter/files/inter-latin-wght-normal.woff2',
          '/terms': ROOT/'ASSET-LICENSE.md'}
for file in ('build/three.module.min.js','build/three.core.min.js',
             'examples/jsm/loaders/GLTFLoader.js','examples/jsm/controls/OrbitControls.js',
             'examples/jsm/environments/RoomEnvironment.js','examples/jsm/utils/BufferGeometryUtils.js'):
    STATIC['/'+file] = MODULES/'three'/file


MEDIA_TYPES = {
    '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript',
    '.woff2': 'font/woff2', '.json': 'application/json', '.md': 'text/plain',
    '.webp': 'image/webp', '.png': 'image/png', '.mp4': 'video/mp4',
    '.glb': 'model/gltf-binary',
}


def media_type(name):
    return MEDIA_TYPES.get(Path(name).suffix.lower(), 'application/octet-stream')


def byte_range(header, size):
    """Return the requested inclusive interval for single-range video seeks."""
    match = re.fullmatch(r'bytes=(\d*)-(\d*)', header)
    if match:
        start, end = match.groups()
        if not start and end and int(end)>0:
            return max(0,size-int(end)),size-1
        if start:
            last = min(size-1,int(end)) if end else size-1
            if int(start)<=last:
                return int(start),last
    raise ValueError('Unsupported range')


def local_kits(root):
    """Resolve only validated local job names and never replace a tracked entry."""
    for marker in sorted((root/'build/registry').glob('*.json')):
        slug = marker.stem
        if slug in ASSETS or slug in STUDIOS or not re.fullmatch('[a-z][a-z0-9-]{0,59}',slug):
            continue
        try:
            job = json.loads(marker.read_bytes())['job']
            if not isinstance(job,str) or not re.fullmatch('lab-[a-z0-9_]+',job):
                continue
            folder = root/'build'/job
            meta = folder/(slug+'.json')
            archive = folder/(slug+'.zip')
            if any(p.resolve()!=p for p in (meta,archive)) or not zipfile.is_zipfile(archive):
                continue
            data = json.loads(meta.read_bytes())
            base = data['template']
            if (data['asset']!=slug or base not in ASSETS or data['release'] is not False
                    or data['review']!='pending'):
                continue
            entries = [*data['parts'],*data['lods'],data['collision']]
            if not all(re.fullmatch(r'(LOD[0-3]|collision|parts/[a-z0-9-]+)\.glb',item['file'])
                       for item in entries):
                continue
            yield slug,base,meta,archive,data
        except (OSError,ValueError,KeyError,TypeError):
            continue


def routes(local=False):
    index, files, members = [], dict(STATIC), {}
    def add(slug, meta, archive, data, title, category, description):
        ready = zipfile.is_zipfile(archive)
        index.append(dict(data, title=title, category=category, description=description,
                          available=ready, size=archive.stat().st_size if ready else 0))
        files[f'/{slug}.json'] = meta
        if ready:
            files[f'/{slug}.zip'] = archive
            for entry in [*data['lods'], *data['parts'], data['collision']]:
                name = slug+'/'+entry['file']
                members['/'+name] = archive, name
            for preview in ('turntable.mp4','animation.mp4','wireframe.png'):
                name = slug+'/previews/'+preview
                members['/'+name] = archive, name

    for slug, details in ASSETS.items():
        meta = ROOT/'packages'/f'{slug}.json'
        add(slug,meta,meta.with_suffix('.zip'),json.loads(meta.read_bytes()),*details)
        files[f'/{slug}.webp'] = ROOT/'gallery'/f'{slug}.webp'
    for slug,meta in sorted(STUDIOS.items()):
        data = json.loads(meta.read_bytes())
        archive = ROOT/'packages'/f'{slug}.zip'
        ready = zipfile.is_zipfile(archive)
        runtime = data.get('levels')
        if runtime:
            data.update(lods=data['levels'],format='skinned',collision=None)
            if ready:
                entries = [level['file'] for level in runtime]
                video = {'iris':'exports/Drift.mp4','cobra-alpine':'exports/Flight.mp4',
                         'bay-horse':'exports/Actions.mp4'}.get(slug,'exports/Motion.mp4')
                if not all(re.fullmatch(r'exports/[A-Za-z0-9_-]+\.glb', entry)
                           and entry in data['deliverables'] for entry in entries):
                    raise ValueError('Invalid studio level for '+slug)
                if video not in data['deliverables']:
                    raise ValueError('Missing preview for '+slug)
                for entry in entries:
                    members[f'/{slug}/{entry}'] = archive, entry
                members[f'/{slug}/previews/animation.mp4'] = archive, video
        index.append(dict(data, category=CATEGORIES[slug], parts=[], clips=data.get('animations', []),
                          available=ready, size=archive.stat().st_size if ready else 0))
        files[f'/{slug}.json'] = meta
        files[f'/{slug}.webp'] = ROOT/'gallery'/f'{slug}.webp'
        if ready:
            files[f'/{slug}.zip'] = archive
            for render in data['renders']:
                if re.fullmatch(r'[\w-]+\.png',render):
                    files[f'/{slug}/{render}'] = meta.parent/'exports'/render
    if local:
        for slug,base,meta,archive,data in local_kits(ROOT):
            title,category,_ = ASSETS[base]
            add(slug,meta,archive,data,slug.replace('-',' ').title(),category,
                'Local build from '+title+'. Private review only.')
            members['/'+slug+'.webp'] = archive,slug+'/previews/cover.webp'
    return json.dumps(index).encode(), files, members


class Handler(BaseHTTPRequestHandler):
    def serve(self, head=False):
        if self.headers.get('Host') not in {f'{h}:{self.server.server_port}' for h in ('localhost','127.0.0.1')}:
            return self.send_error(403)
        path = urlsplit(self.path).path
        if path=='/assets':
            self.server.routes = routes(local=True)
        index, files, members = self.server.routes
        try:
            if path=='/assets':
                self.headers_for('application/json',len(index))
                if not head:
                    self.wfile.write(index)
            elif path in files:
                with files[path].open('rb') as f:
                    if files[path].suffix == '.zip':
                        self.send_response(200)
                        self.send_header('Content-Disposition',f'attachment; filename="{files[path].name}"')
                        self.headers_for('application/zip',files[path].stat().st_size, sent=True)
                    else:
                        kind = media_type(files[path])
                        self.headers_for(kind,files[path].stat().st_size)
                    if not head:
                        shutil.copyfileobj(f,self.wfile)
            elif path in members:
                archive, name = members[path]
                with zipfile.ZipFile(archive) as z, z.open(name) as f:
                    kind = media_type(name)
                    length = z.getinfo(name).file_size
                    if name.endswith('.mp4') and 'Range' in self.headers:
                        try:
                            start,end = byte_range(self.headers['Range'],length)
                        except ValueError:
                            self.send_response(416)
                            self.send_header('Content-Range', f'bytes */{length}')
                            self.end_headers()
                            return
                        self.send_response(206)
                        self.send_header('Content-Range', f'bytes {start}-{end}/{length}')
                        self.headers_for(kind,end-start+1,sent=True)
                        if not head:
                            f.seek(start)
                            self.wfile.write(f.read(end-start+1))
                    else:
                        self.headers_for(kind,length)
                        if not head:
                            shutil.copyfileobj(f,self.wfile)
            else:
                self.send_error(404)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (FileNotFoundError, KeyError, zipfile.BadZipFile):
            self.send_error(404)

    def headers_for(self, kind, size, sent=False):
        if not sent:
            self.send_response(200)
        self.send_header('Content-Type',kind+'; charset=utf-8' if kind=='text/plain' else kind)
        if kind=='video/mp4':
            self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Length',str(size))
        self.send_header('Cache-Control','private, no-store')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()

    def do_GET(self):
        self.serve()

    def do_HEAD(self):
        self.serve(True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=4310)
    args = parser.parse_args()
    if not STATIC['/icons.js'].exists():
        parser.error('Install dependencies with npm ci --prefix catalog --ignore-scripts')
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        server.routes = routes(local=True)
        print(f'http://127.0.0.1:{server.server_port}',flush=True)
        server.serve_forever()

"""Build private, independent asset kits from reviewed Blender and GLB inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

from PIL import Image
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
import glb
from kit_checks import check_zip

FILES = {'kestrel':'Kestrel', 'ford-bronco-dr':'Bronco-DR', 'red-canyon':'Red-Canyon'}
SOURCES = {p.parent.name:p.parent for p in ROOT.glob('experiments/*/*/experiment.json')}
PARTS = {'kestrel':['impeller','nacelle','hull'], 'ford-bronco-dr':['wheel','sprung-body'],
         'red-canyon':['mesa','cactus','yucca']}


def run(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, env=dict(os.environ, PWD=str(cwd)))


def blender(job, script, *args, scene=None):
    run('blender','-b','--factory-startup','--disable-autoexec', *([scene] if scene else []),
        '-t','4','--python-exit-code','1','--python-expr',f'import sys; sys.path.insert(0,{str(ROOT)!r})',
        '-P', script, '--', *args, cwd=job)


def read_model(path, static=False):
    raw = memoryview(path.read_bytes())
    magic, version, total, size, kind = struct.unpack_from('<4sIII4s', raw)
    glb.check((magic,version,total,kind)==(b'glTF',2,len(raw),b'JSON'), path)
    doc = json.loads(bytes(raw[20:20+size]))
    length, tag = struct.unpack_from('<I4s',raw,20+size)
    data = raw[28+size:]
    glb.check(tag==b'BIN\0' and length==len(data), path)
    name = path.name if static else FILES[path.parent.name]+'.glb'
    triangles = glb.inspect(doc, data, name, static=static)
    counts = [sum(doc['accessors'][p['indices']]['count']//3 for p in m['primitives'])
              for m in doc['meshes']]
    placed = sum(counts[n['mesh']] for n in doc['nodes'] if 'mesh' in n)
    glb.check(placed > 0, path)
    stats = dict(file=path.relative_to(path.parent.parent if path.parent.name=='parts'
                                       else path.parent).as_posix(), triangles=triangles,
                 placed_triangles=placed, bytes=len(raw))
    if static:
        return stats
    arrays = list(glb.arrays(doc,data))
    clips = []
    for clip in doc['animations']:
        times = [arrays[s['input']][:,0] for s in clip['samplers']]
        clips.append(dict(name=clip['name'], channels=len(clip['channels']),
                          seconds=round(float(max(t[-1] for t in times)-min(t[0] for t in times)),4)))
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            attrs = p['attributes']
            if 'skins' in doc:
                weights = arrays[attrs['WEIGHTS_0']]
                glb.check(np.allclose(weights.sum(axis=1),1,atol=.001), 'Skin weights')
                glb.check(arrays[attrs['JOINTS_0']].max()<19, 'Skin joints')
            if doc['materials'][p['material']].get('pbrMetallicRoughness',{}).get('baseColorTexture'):
                glb.check('TEXCOORD_0' in attrs, 'Missing UV')
    return stats, clips, doc


def textures(folder):
    native = folder/'textures/native'
    rows = []
    for file in sorted(native.iterdir()):
        with Image.open(file) as im:
            im.load()
            role = {'Etch':'normal', 'Finish':'roughness G, metallic B'}.get(file.stem,
                    'height' if file.stem.endswith('-height') else 'base color')
            row = dict(source=file.name, role=role, color_space='sRGB' if role=='base color' else 'linear',
                       size=im.size, variants=[])
            for k in (1,2,4):
                edge = k*1024
                if max(im.size)<edge:
                    continue
                dest = folder/'textures'/f'{k}K'/(file.stem+'.png')
                dest.parent.mkdir(exist_ok=True)
                copy = im.copy()
                copy.thumbnail((edge,edge), Image.Resampling.LANCZOS)
                copy.save(dest)
                with Image.open(dest) as test:
                    glb.check(max(test.size)==edge, dest)
                    test.verify()
                row['variants'].append(dest.relative_to(folder).as_posix())
            rows.append(row)
    glb.check(rows, 'Missing textures')
    # Blender OBJ may strip directories for previously packed images.
    mtl = next(folder.glob('*.mtl'))
    lines = []
    for line in mtl.read_text().splitlines():
        if line.startswith('map_'):
            field, name = line.rsplit(' ',1)
            image = native / Path(name).name
            glb.check(image.is_file(), image)
            line = field+' '+image.relative_to(folder).as_posix()
        lines.append(line)
    mtl.write_text('\n'.join(lines)+'\n')
    return rows


def metadata(folder):
    asset = folder.name
    bounds = json.loads((folder/'bounds.json').read_text())
    source = json.loads((SOURCES[asset]/'experiment.json').read_text())
    info = dict(asset=asset, release=False, review='pending', units='metres', axes='Z up in Blender, Y up in GLB',
                bounds_blender=bounds, dimensions_m=[round(b-a,5) for a,b in zip(bounds['min'],bounds['max'])],
                dependency=source['dependency'], lods=[], parts=[], textures=textures(folder))
    for i in range(4):
        stats, clips, doc = read_model(folder/f'LOD{i}.glb')
        if i==0:
            info.update(clips=clips,materials=doc['materials'],texture_slots=doc.get('textures',[]),
                        image_names=[a['name'] for a in doc.get('images',[])])
        else:
            glb.check(clips==info['clips'], f'Clip drift at level {i}')
            glb.check(stats['triangles'] < info['lods'][-1]['triangles'], 'LOD order')
        info['lods'].append(stats)
    info['collision'] = read_model(folder/'collision.glb',True)
    glb.check(info['collision']['triangles'] < stats['triangles'], 'Collision complexity')
    for name in PARTS[asset]:
        info['parts'].append(read_model(folder/'parts'/(name+'.glb'),True))
    (folder/'asset.json').write_text(json.dumps(info, indent=2, ensure_ascii=False)+'\n')
    return info


def preview(folder):
    target = folder/'previews'
    common = ['-an','-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart']
    run('ffmpeg','-v','error','-framerate','12','-start_number','1','-i','orbit-%04d.png',
        *common,'turntable.mp4',cwd=target)
    movie, = (SOURCES[folder.name]/'exports').glob('*.mp4')
    run('ffmpeg','-v','error','-i',movie,'-vf','scale=960:-2,fps=30',*common,'animation.mp4',cwd=target)
    for name in ['turntable','animation']:
        frames = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
            '-show_entries','stream=nb_frames','-of','csv=p=0',target/(name+'.mp4')])
        glb.check(int(frames)==48 if name=='turntable' else int(frames)>30, name)
    with Image.open(target/'wireframe.png') as image:
        glb.check(image.convert('L').getextrema()[0]!=image.convert('L').getextrema()[1], 'Blank wireframe')
    shutil.copyfile(ROOT/'gallery'/(folder.name+'.webp'),target/'cover.webp')


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def archive(folder, info):
    asset = folder.name
    for name in ['ASSET-LICENSE.md','CREDITS.md','THIRD_PARTY.md','docs/DejaVu-LICENSE.txt']:
        dst = folder/name
        dst.parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT/name, dst)
    rows = ['| Clip in GLB | Seconds | Channels |','|---|---:|---:|']
    rows.extend(f"| {a['name']} | {a['seconds']} | {a['channels']} |" for a in info['clips'])
    if asset=='kestrel':
        guide = (SOURCES[asset]/'src/README.md').read_text()
        rows.append('\n'+guide.split('## Animation library')[1].split('## ')[0])
    else:
        rows.append('\nPlay once at the authored rate. '+('The camera and vehicle follow the wash.' if asset=='red-canyon'
                     else 'Shakedown runs in place. Apply world translation separately.'))
    (folder/'CLIPS.md').write_text('# Playback\n\n'+'\n'.join(rows)+'\n')
    (folder/'README.md').write_text(f'# {asset} · Private review kit\n\n'+(HERE/'KIT.md').read_text())
    files = sorted(p for p in folder.rglob('*') if p.is_file() and not p.name.startswith('orbit-'))
    checks = folder/'SHA256SUMS'
    checks.write_text(''.join(f'{digest(p)}  {p.relative_to(folder).as_posix()}\n' for p in files))
    out = folder.parent / (asset+'.zip')
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for path in files+[checks]:
            z.write(path,path.relative_to(folder.parent))
    shutil.copyfile(folder/'asset.json',out.with_suffix('.json'))
    check_zip(out)
    print('Verified', out, digest(out), flush=True)


def build(job, asset):
    folder = job/asset
    folder.mkdir()
    source = SOURCES[asset]
    scene = source/'blender'/json.loads((source/'experiment.json').read_text())['scene']
    shutil.copyfile(scene,folder/scene.name)
    if asset=='red-canyon':
        blender(job,source/'src/export.py',scene=scene)
        (job/'Red-Canyon.glb').rename(folder/'LOD0.glb')
    else:
        shutil.copyfile(source/'exports'/(FILES[asset]+'.glb'),folder/'LOD0.glb')
    if asset=='kestrel':
        shutil.copyfile(source/'exports/Kestrel_LOD1.glb',folder/'LOD1.glb')
    run('node',HERE/'lods.mjs',folder,*(['robot'] if asset=='kestrel' else []),cwd=job)
    blender(job,HERE/'derive.py',folder)
    info = metadata(folder)
    run(sys.executable,HERE/"motion.py",folder,cwd=job)
    blender(job,HERE/'check_static.py',folder)
    blender(job,HERE.parent/'check_import.py',*sorted(folder.glob('LOD*.glb')))
    preview(folder)
    archive(folder,info)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset',choices=['all',*FILES])
    args = parser.parse_args()
    (ROOT/'build').mkdir(exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix='kits-',dir=ROOT/'build'))
    print(job,flush=True)
    for asset in FILES if args.asset=='all' else [args.asset]:
        build(job, asset)

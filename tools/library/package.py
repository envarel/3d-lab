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
from kit_checks import check_zip, LICENSE, notice_files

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


def preview(folder, generated=False):
    target = folder/'previews'
    common = ['-an','-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart']
    if generated:
        run('ffmpeg','-v','error','-framerate','12','-start_number','1','-i','orbit-%04d.png',
            *common,'turntable.mp4',cwd=target)
        run('ffmpeg','-v','error','-framerate','15','-pattern_type','glob','-i','motion-*.png',
            *common,'animation.mp4',cwd=target)
    else:
        label = {'ford-bronco-dr':'Bronco','kestrel':'Kestrel','red-canyon':'Canyon'}[folder.name]
        master = ROOT/'build/hq/video'
        movie, = (SOURCES[folder.name]/'exports').glob('*.mp4')
        shutil.copyfile(movie,target/'animation.mp4')
        shutil.copyfile(master/(label+'_Spin.mp4'),target/'turntable.mp4')
        shutil.copyfile(master/(label+'_Spin-wire.png'),target/'wireframe.png')
    for name in ['turntable','animation']:
        data = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
            '-show_entries','stream=nb_frames,width,height,avg_frame_rate','-of','json',target/(name+'.mp4')])
        stream = json.loads(data)['streams'][0]
        if not generated:
            glb.check(stream['avg_frame_rate']=='60/1' and min(stream['width'],stream['height'])>=1080,name)
        frames = int(stream['nb_frames'])
        glb.check(frames==(48 if generated else 240) if name=='turntable' else frames>30, name)
    with Image.open(target/'wireframe.png') as image:
        glb.check(image.convert('L').getextrema()[0]!=image.convert('L').getextrema()[1], 'Blank wireframe')
    if generated:
        with Image.open(target/'orbit-0001.png') as cover:
            cover.save(target/'cover.webp',quality=90)
    else:
        shutil.copyfile(ROOT/'gallery'/(folder.name+'.webp'),target/'cover.webp')


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def archive(folder, info):
    asset = folder.name
    info['license'] = LICENSE
    (folder/'asset.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
    template = info.get('template', asset)
    for name, source in notice_files(template).items():
        dst = folder/name
        dst.parent.mkdir(exist_ok=True)
        shutil.copyfile(source, dst)
    rows = ['| Clip in GLB | Seconds | Channels |','|---|---:|---:|']
    rows.extend(f"| {a['name']} | {a['seconds']} | {a['channels']} |" for a in info['clips'])
    if template=='kestrel':
        guide = (SOURCES[template]/'src/README.md').read_text()
        guide = guide.split('## Animation library')[1].split('## ')[0]
        turns = 2 * info.get('parameters',{}).get('spin_multiplier',1)
        rows.append('\n'+guide.replace('two revolutions',f'{turns} revolutions'))
    else:
        rows.append('\nPlay once at the authored rate. '+('The camera and vehicle follow the wash.' if template=='red-canyon'
                     else 'Shakedown runs in place. Apply world translation separately.'))
    (folder/'CLIPS.md').write_text('# Playback\n\n'+'\n'.join(rows)+'\n')
    notes = (HERE/'KIT.md').read_text()
    if 'template' in info:
        notes = notes.replace('The animation preview comes from the original film and may include effects absent from the GLB.',
                              'The animation preview is a short Workbench sample of this build.')
        notes += f"\nGenerated from {template}. See project.json for input settings.\n"
    (folder/'README.md').write_text(f'# {asset} · Developer kit\n\n'+notes)
    files = sorted(p for p in folder.rglob('*') if p.is_file() and not p.name.startswith(('orbit-','motion-')))
    checks = folder/'SHA256SUMS'
    checks.write_text(''.join(f'{digest(p)}  {p.relative_to(folder).as_posix()}\n' for p in files))
    out = folder.parent / (asset+'.zip')
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for path in files+[checks]:
            z.write(path,path.relative_to(folder.parent))
    shutil.copyfile(folder/'asset.json',out.with_suffix('.json'))
    check_zip(out)
    print('Verified', out, digest(out), flush=True)


def restore_surfaces(path):
    """Restore missing Blender ramp defaults in generated GLBs, keeping binary data intact."""
    colors = {'Lugs':([.033,.034,.035],.64), 'Vulcanised rubber':([.022,.023,.026],.69),
              'Carbon composite':([.026,.029,.035],.32), 'Ballistic textile':([.016,.018,.021],.84)}
    raw = path.read_bytes()
    size = struct.unpack_from('<I',raw,12)[0]
    data = json.loads(raw[20:20+size])
    for mat in data['materials']:
        if mat['name'] in colors:
            color, roughness = colors[mat['name']]
            pbr = mat.setdefault('pbrMetallicRoughness',{})
            if 'baseColorTexture' not in pbr:
                pbr.setdefault('baseColorFactor',color+[1])
                pbr.setdefault('roughnessFactor',roughness)
    header = json.dumps(data,separators=(',',':')).encode()
    header += b' ' * (-len(header)%4)
    with path.open('wb') as stream:
        stream.write(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(header)-size,len(header),b'JSON'))
        stream.write(header)
        stream.write(memoryview(raw)[20+size:])


def build(job, asset, *, scene_input=None, project=None):
    folder = job/asset
    folder.mkdir()
    source = SOURCES[asset]
    scene = scene_input or source/'blender'/json.loads((source/'experiment.json').read_text())['scene']
    shutil.copyfile(scene,folder/scene.name)
    if scene_input:
        shutil.copyfile(scene.parent/(FILES[asset]+'.glb'),folder/'LOD0.glb')
    elif asset=='red-canyon':
        blender(job,source/'src/export.py',scene=scene)
        (job/'Red-Canyon.glb').rename(folder/'LOD0.glb')
    else:
        shutil.copyfile(source/'exports'/(FILES[asset]+'.glb'),folder/'LOD0.glb')
    if asset=='kestrel':
        origin = scene.parent if scene_input else source/'exports'
        shutil.copyfile(origin/'Kestrel_LOD1.glb',folder/'LOD1.glb')
    if project and asset!='kestrel':
        restore_surfaces(folder/'LOD0.glb')
    run('node',HERE/'lods.mjs',folder,*(['robot'] if asset=='kestrel' else []),cwd=job)
    blender(job,HERE/'derive.py',*(['--motion'] if project else []),folder)
    info = metadata(folder)
    run(sys.executable,HERE/"motion.py",folder,cwd=job)
    blender(job,HERE/'check_static.py',folder)
    blender(job,HERE.parent/'check_import.py',*sorted(folder.glob('LOD*.glb')))
    preview(folder, generated=bool(project))
    if project:
        slug = project['id']
        info.update(asset=slug,template=asset,parameters=project['parameters'])
        (folder/'asset.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
        (folder/'project.json').write_text(json.dumps(project,indent=2)+'\n')
        folder = folder.rename(job/slug)
    archive(folder,info)
    return folder.with_suffix('.zip')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset',choices=['all',*FILES])
    args = parser.parse_args()
    (ROOT/'build').mkdir(exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix='kits-',dir=ROOT/'build'))
    print(job,flush=True)
    for asset in FILES if args.asset=='all' else [args.asset]:
        build(job, asset)

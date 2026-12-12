"""Inventory the two actual exports, verify motion and write studio metadata."""
from pathlib import Path
import json
import struct
import sys

import numpy as np
from PIL import Image
from glb import arrays, validate
from kit_checks import LICENSE, ROOT, require

DESCRIPTIONS = {
    'Nova': 'Flight crew member with a swept-back bun, orange shoulder panel and three facial controls. Signal uses the right arm.',
    'Orbit': 'Flight crew member with a high collar, utility belt and three facial controls. Signal uses the left arm.',
    'Vesper': 'Four-armed automaton with 16 articulated digits, graphite panels and a luminous visor. Try Signal to see the upper arms move.',
}


def inspect(file):
    validate(file)
    raw = file.read_bytes()
    size = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20+size])
    data = list(arrays(doc, raw[28+size:]))
    clips = []
    for clip in doc['animations']:
        duration = 0
        for ch in clip['channels']:
            sampler = clip['samplers'][ch['sampler']]
            times = data[sampler['input']][:,0]
            values = data[sampler['output']]
            require(times[0]==0 and np.allclose(values[0], values[-1],atol=1e-4),
                    f"Loop mismatch in {clip['name']}")
            duration = max(duration,round(float(times[-1])*30))
        clips.append(dict(name=clip['name'],seconds=duration/30,frames=duration,loop=True))
    require({c['name'] for c in clips}=={'Idle','Walk','Run','Signal'},'Unexpected action set')
    meshes = doc['meshes']
    parts = [p for m in meshes for p in m['primitives']]
    triangles = sum(len(data[p['indices']])//3 for p in parts)
    positions = np.concatenate([data[p['attributes']['POSITION']] for p in parts])
    dimensions = [round(float(x),4) for x in np.ptp(positions,axis=0)[[0,2,1]]]
    materials = [m['name'] for m in doc['materials']]
    joints = len(doc['skins'][0]['joints'])
    if not file.name.startswith('Vesper'):
        require(joints==52 and len(doc['images'])==2,'Crew skin')
        require(any(m.get('extras',{}).get('targetNames')==['BrowLift','Smile','NarrowEyes']
                    for m in meshes),'Missing facial controls')
    else:
        require(joints==82,'Vesper skin')
    level = dict(file='exports/'+file.name,triangles=triangles,placed_triangles=triangles,bytes=len(raw))
    return level, clips, dimensions, materials, joints


def generate(name):
    folder = ROOT/'experiments'/('robots' if name=='Vesper' else 'characters')/name.lower()
    out = folder/'exports'
    levels = []
    for i in range(2):
        level,clips,dims,materials,joints = inspect(out/f'{name}-LOD{i}.glb')
        if i==0:
            info = dict(animations=clips, dimensions_m=dims,materials=materials,joints=joints)
        else:
            require(level['triangles']<levels[0]['triangles'] and clips==info['animations'],'LOD mismatch')
        levels.append(level)
    robot = name=='Vesper'
    meta = dict(asset=name.lower(),title=name,version='1.0.0',format='studio',
                formats=['BLEND','GLB','MP4'],description=DESCRIPTIONS[name],
                scene=f'blender/{name}.blend',renders=['Hero.png','Detail.png','Side.png','Rear.png'],
                fps=30,frames=291 if robot else 120,units='meters',release=False,
                review='pending',license=LICENSE,sources='THIRD_PARTY.md',defaultAction='Idle',
                levels=levels,**info,deliverables=[l['file'] for l in levels]+['exports/Motion.mp4'])
    (folder/'studio.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
    image = Image.open(out/'Hero.png').convert('RGB')
    image.thumbnail((720,480),Image.Resampling.LANCZOS)
    card = Image.new('RGB',(720,480))
    x = (720-image.width)//2
    card.paste(image,(x,0))
    for start,side in [(0,0),(x+image.width,image.width-1)]:
        card.paste(image.crop((side,0,side+1,480)).resize((x,480)),(start,0))
    card.save(ROOT/'gallery'/(name.lower()+'.webp'),quality=92)


if __name__=='__main__':
    for name in sys.argv[1:]:
        generate(name)

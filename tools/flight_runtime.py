"""Finish the actor GLBs exported by flight_export.py and update the kit manifests."""
import io
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image

from glb import arrays, validate, check

STAGE = Path('build/flight')


def textures(doc, data, iris, level):
    # Seamless microfinish layered over the linear factors from Blender.
    n = 512 >> level
    rng = np.random.default_rng(47 if iris else 1440)
    field = np.zeros((n,n))
    for k,weight in [(8,.45),(32,.30),(128,.15),(n,.10)]:
        tile = rng.standard_normal((k,k)).astype('f')
        large = Image.fromarray(np.tile(tile,(3,3))).resize((3*n,3*n),Image.Resampling.BICUBIC)
        field += np.asarray(large)[n:2*n,n:2*n]*weight
    grain = rng.standard_normal((n,n))
    variation = np.clip(field+.12*grain,-1,1)
    base = np.clip(236+variation*(10 if iris else 18),0,255)
    rough = np.clip(211+variation*27+grain*4,0,255)
    white = np.full_like(base,255)
    doc['images'],doc['textures']=[],[]
    for name,pixels in [('Finish', [base,base,base]), ('RoughnessMetallic',[white,rough,white])]:
        buf=io.BytesIO()
        Image.fromarray(np.stack(pixels,axis=2).astype('uint8')).save(buf,format='PNG')
        data.extend(bytes(-len(data)%4))
        doc['images'].append(dict(name=name,mimeType='image/png',bufferView=len(doc['bufferViews'])))
        doc['textures'].append(dict(source=len(doc['textures'])))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=buf.tell()))
        data.extend(buf.getvalue())
    for mat in doc['materials']:
        pbr=mat.setdefault('pbrMetallicRoughness',{})
        if mat.get('alphaMode')=='BLEND' or 'emissiveFactor' in mat:
            continue
        pbr['baseColorTexture']={'index':0}
        pbr['metallicRoughnessTexture']={'index':1}
        pbr['roughnessFactor']=min(1,pbr.get('roughnessFactor',1)*255/211)
        rgba=pbr.setdefault('baseColorFactor',[1,1,1,1])
        rgba[:3]=[min(1,v*(255/236)**2.2) for v in rgba[:3]]


def motions(doc,iris):
    if iris:
        # Skin transforms already have the identity armature as their reference.
        roots=doc['scenes'][0]['nodes']
        for i in list(roots):
            parent=doc['nodes'][i]
            check(not set(parent).intersection(('matrix','rotation','scale','translation')),parent)
            for j in list(parent.get('children',[])):
                if 'skin' in doc['nodes'][j]:
                    parent['children'].remove(j)
                    roots.append(j)
        clips={a['name']:a for a in doc['animations']}
        doc['animations']=[clips[name] for name in ('Hover','Drift','Interface')]
        return
    takes=[]
    for name in ('In Place','Flight'):
        anim=dict(name=name,channels=[],samplers=[])
        for clip in doc['animations']:
            for channel in clip['channels']:
                target=channel['target']
                # Child translations are constant except for float round-off.
                if target['path']=='translation' and (
                        name=='In Place' or doc['nodes'][target['node']]['name']!='Flight'):
                    continue
                anim['channels'].append(dict(target=target,sampler=len(anim['samplers'])))
                anim['samplers'].append(clip['samplers'][channel['sampler']])
        takes.append(anim)
    doc['animations']=takes


def finish(folder,name,level):
    iris=name=='Iris'
    file=f'{name}-LOD{level}.glb'
    raw=(STAGE/file).read_bytes()
    length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+length])
    data=bytearray(raw[28+length:])
    motions(doc,iris)
    textures(doc,data,iris,level)
    doc['buffers'][0]['byteLength']=len(data)
    data.extend(bytes(-len(data)%4))
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    path=folder/'exports'/file
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),
                                 len(header),b'JSON')+header+struct.pack('<I4s',len(data),b'BIN\0')+data)
    validate(path)
    v=list(arrays(doc,data))
    parts=[p for m in doc['meshes'] for p in m['primitives']]
    tris=sum(len(v[p['indices']])//3 for p in parts)
    points=[]
    for node in doc['nodes']:
        if 'mesh' in node:
            for p in doc['meshes'][node['mesh']]['primitives']:
                attrs=p['attributes']
                check('TEXCOORD_0' in attrs and 'NORMAL' in attrs,'Missing UVs or normals')
                points.append(v[attrs['POSITION']]+node.get('translation',[0,0,0]))
                if iris:
                    check(len(doc['skins'][0]['joints'])==47 and
                          v[attrs['JOINTS_0']].max()<47 and
                          np.allclose(v[attrs['WEIGHTS_0']].sum(1),1,atol=.001),'Skin')
    dims=np.ptp(np.concatenate(points),axis=0)[[0,2,1]].round(3).tolist()
    animations=[]
    tracks={}
    for a in doc['animations']:
        duration=0
        for c in a['channels']:
            sm=a['samplers'][c['sampler']]
            t,x=v[sm['input']],v[sm['output']]
            target=c['target']
            key=(a['name'],doc['nodes'][target['node']]['name'],target['path'])
            tracks[key]=(t,x)
            duration=max(duration,round(float(t[-1,0])*60))
            if iris:
                check(np.allclose(x[0],x[-1],atol=1e-4) or
                      (target['path']=='rotation' and np.allclose(x[0],-x[-1],atol=1e-4)),key)
        if not iris:
            check(len(a['channels'])==(4 if a['name']=='Flight' else 3) and duration==1440,a['name'])
        animations.append(dict(name=a['name'],seconds=duration/60,frames=duration,loop=iris))
    if not iris:
        pathkeys=tracks['Flight','Flight','translation'][1]
        check(len(pathkeys)==1440 and np.linalg.norm(pathkeys[-1]-pathkeys[0])>350,'Flight path')
    return (dict(file='exports/'+file,bytes=path.stat().st_size,triangles=tris,placed_triangles=tris),
            dict(dimensions_m=dims,animations=animations,materials=[m['name'] for m in doc['materials']]),tracks)


if __name__=='__main__':
    for category,name,preview in [('robots','Iris','Drift'),('aircraft','Cobra-Alpine','Flight')]:
        folder=Path('experiments')/category/name.lower()
        manifest=folder/'studio.json'
        meta=json.loads(manifest.read_text())
        high,info,first=finish(folder,name,0)
        low,other,second=finish(folder,name,1)
        check(low['triangles']<high['triangles'] and info['animations']==other['animations'],'LOD mismatch')
        check(first.keys()==second.keys() and all(np.allclose(a,b) for k in first
              for a,b in zip(first[k],second[k])),'Motion changed across levels')
        meta.update(info,levels=[high,low],formats=['BLEND','GLB','MP4'],version='1.1.0',
                    preview=f'exports/{preview}.mp4',defaultAction=info['animations'][0]['name'])
        meta['deliverables']=[f for f in meta['deliverables'] if not f.endswith('.glb')]+[high['file'],low['file']]
        manifest.write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')

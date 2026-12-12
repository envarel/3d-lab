"""Validate the lab's indexed, embedded Blender GLBs."""
import json
from pathlib import Path
import struct
import numpy as np

CLIPS = set('Hover Rotors Startup Shutdown Scan Cruise Reverse Bank_L Bank_R Boost Dodge_L Dodge_R Guard Grasp Sweep Iris_Pulse Stagger Power_Loss'.split())
TYPES = {5120:'i1', 5121:'u1', 5122:'<i2', 5123:'<u2', 5125:'<u4', 5126:'<f4'}
WIDTH = {'SCALAR':1, 'VEC2':2, 'VEC3':3, 'VEC4':4, 'MAT4':16}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def arrays(doc, data):
    length = doc['buffers'][0]['byteLength']
    check(0 <= len(data) - length <= 3, 'Invalid buffer length')
    for view in doc['bufferViews']:
        start = view.get('byteOffset', 0)
        check(view['buffer'] == 0 and 0 <= start < start + view['byteLength'] <= length,
              'Invalid buffer view')
    for a in doc['accessors']:
        check(0 <= a['bufferView'] < len(doc['bufferViews']), 'Missing view')
        v = doc['bufferViews'][a['bufferView']]
        dtype = np.dtype(TYPES[a['componentType']])
        n, width = a['count'], WIDTH[a['type']]
        size = width * dtype.itemsize
        step = v.get('byteStride', size)
        offset = a.get('byteOffset', 0)
        check(n > 0 and step >= size and offset >= 0 and
              offset + (n-1)*step + size <= v['byteLength'], 'Accessor exceeds view')
        values = np.ndarray((n,width), dtype, data, v.get('byteOffset',0)+offset, (step,dtype.itemsize))
        check(np.isfinite(values).all(), 'Non-finite accessor')
        yield values


def inspect(doc, data, name, *, static=False):
    buffers = list(arrays(doc, data))

    def get(i):
        check(0 <= i < len(buffers), 'Invalid accessor index')
        return buffers[i]

    nodes = doc['nodes']
    for node in nodes:
        for field, width in [('rotation', 4), ('scale', 3), ('translation', 3), ('matrix', 16)]:
            if field in node:
                check(len(node[field]) == width and np.isfinite(node[field]).all(), 'Invalid transform')
        if 'mesh' in node:
            check(0 <= node['mesh'] < len(doc['meshes']), 'Invalid mesh reference')
        check(all(0 <= child < len(nodes) for child in node.get('children', [])), 'Invalid child')

    triangles = 0
    for mesh in doc['meshes']:
        for part in mesh['primitives']:
            attrs = part['attributes']
            pos = get(attrs['POSITION'])
            check(pos.shape[1] == 3 and all(len(get(i)) == len(pos) for i in attrs.values()),
                  'Mismatched vertex attributes')
            idx = get(part['indices'])
            check(part.get('mode',4) == 4 and idx.dtype.kind == 'u' and idx.shape[1] == 1
                  and len(idx)%3 == 0 and idx.max() < len(pos), 'Invalid triangle indices')
            triangles += len(idx)//3
    if static:
        check(triangles and not doc.get('animations'), 'Expected static geometry')
        return triangles
    check(triangles and doc['animations'], 'Missing geometry or animation')
    if name.startswith('Kestrel'):
        check(doc.get('skins') and len(doc['animations']) == len(CLIPS) and
              {a['name'] for a in doc['animations']} == CLIPS, 'Kestrel rig or clip mismatch')
        joints = doc['skins'][0]['joints']
        check(len(set(joints)) == len(joints) == 19 and all(0 <= j < len(nodes) for j in joints)
              and any(n.get('skin') == 0 and 'mesh' in n for n in nodes), 'Invalid Kestrel skin')
    for clip in doc['animations']:
        duration = 0
        moving = False
        route = camera = False
        for channel in clip['channels']:
            target = channel['target']
            check(0 <= target['node'] < len(doc['nodes']), 'Invalid target')
            check(0 <= channel['sampler'] < len(clip['samplers']), 'Invalid sampler')
            sample = clip['samplers'][channel['sampler']]
            t, out = get(sample['input']), get(sample['output'])
            check(t.shape[1] == 1 and t[0,0] >= 0 and (np.diff(t[:,0]) > 0).all(), 'Invalid key times')
            cubic = sample.get('interpolation') == 'CUBICSPLINE'
            width = {'translation':3, 'rotation':4, 'scale':3}[target['path']]
            check(out.shape == (len(t)*(3 if cubic else 1), width), 'Invalid key values')
            keys = out[1::3] if cubic else out
            if width == 4:
                check(np.allclose(np.linalg.norm(keys, axis=1), 1, atol=.001), 'Invalid quaternion')
            moving |= bool((np.abs(keys - keys[0]) > 1e-6).any())
            node = doc['nodes'][target['node']]
            if target['path'] == 'translation':
                if node.get('name') == 'Path • metres':
                    route = len(t) == 780 and keys[0,0] - keys[-1,0] > 190
                if 'camera' in node:
                    camera |= bool(np.ptp(keys, axis=0).max() > .1)
            duration = max(duration, float(t[-1,0] - t[0,0]))
        check(moving and duration > 0, f"Static clip {clip.get('name')}")
        expected = {'Stage.glb':13, 'Bronco-DR.glb':8, 'Red-Canyon.glb':13}.get(name)
        if name in ('Stage.glb', 'Red-Canyon.glb'):
            check(route and camera, 'Missing full route or moving camera')
        if expected:
            check(abs(duration - expected) < .035, f'Unexpected duration {duration}')
    return triangles


def validate(path):
    raw = memoryview(path.read_bytes())
    magic, version, total, size, kind = struct.unpack_from('<4sIII4s', raw)
    check((magic,version,total,kind) == (b'glTF',2,len(raw),b'JSON'), 'Invalid GLB header')
    doc = json.loads(bytes(raw[20:20+size]))
    count, kind = struct.unpack_from('<I4s', raw, 20+size)
    check(kind == b'BIN\0' and 28+size+count == total, 'Invalid BIN chunk')
    triangles = inspect(doc, raw[28+size:], path.name)
    print(path.name, triangles, 'triangles,', len(doc['animations']), 'clips')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+')
    for path in parser.parse_args().paths:
        validate(path)

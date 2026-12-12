"""Compare all GLB motion samples by target name, independent of buffer packing."""
import hashlib
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from glb import arrays


def signature(path):
    raw = memoryview(path.read_bytes())
    length = struct.unpack_from('<I',raw,12)[0]
    doc = json.loads(bytes(raw[20:20+length]))
    values = list(arrays(doc,raw[28+length:]))
    channels = {}
    for clip in doc['animations']:
        for channel in clip['channels']:
            target = channel['target']
            key = (clip['name'],doc['nodes'][target['node']]['name'],target['path'])
            sampler = clip['samplers'][channel['sampler']]
            if key in channels:
                raise ValueError(f'Ambiguous motion target {key}')
            digest = hashlib.sha256(sampler.get('interpolation','LINEAR').encode())
            for field in ['input','output']:
                digest.update(values[sampler[field]].tobytes())
            channels[key] = digest.digest()
    if not channels:
        raise ValueError('No animation channels')
    return channels


def compare(folder):
    reference = signature(folder/'LOD0.glb')
    for level in (1,2,3):
        candidate = signature(folder/f'LOD{level}.glb')
        if candidate != reference:
            raise ValueError(f'Motion changed in {folder.name} at LOD{level}')
    print(folder.name, len(reference), 'matching channels across all four levels')


if __name__ == '__main__':
    for folder in sys.argv[1:]:
        compare(Path(folder))

# Align Blender frame 1 with glTF time zero for seamless looping
import json,struct
from pathlib import Path
path=Path('Strider06.glb')
raw=bytearray(path.read_bytes())
size=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+size])
for idx in {k['input'] for clip in doc['animations'] for k in clip['samplers']}:
    a=doc['accessors'][idx]
    if a['min'][0]==0:continue
    view=doc['bufferViews'][a['bufferView']]
    offset=28+size+view.get('byteOffset',0)+a.get('byteOffset',0)
    assert 'byteStride' not in view
    fmt='<%df'%a['count']
    times=[(round(t*30)-1)/30 for t in struct.unpack_from(fmt,raw,offset)]
    assert times[0]==0
    struct.pack_into(fmt,raw,offset,*times)
    a['min']=[0];a['max']=[times[-1]]
js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
path.write_bytes(raw[:8]+struct.pack('<II',len(raw)-size+len(js),len(js))+raw[16:20]+js+raw[20+size:])

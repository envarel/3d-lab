"""Resolve degenerate UV tangents with an orthogonal fallback at collapsed seams."""
import json,struct
from pathlib import Path
import numpy as np
for path in Path('.').glob('Bay-LOD*.glb'):
    data=bytearray(path.read_bytes())
    size=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+size])
    def xyz(index,width):
        acc=doc['accessors'][index]
        view=doc['bufferViews'][acc['bufferView']]
        assert acc['componentType']==5126
        start=28+size+view.get('byteOffset',0)+acc.get('byteOffset',0)
        return np.ndarray((acc['count'],width),'<f4',data,start,(view.get('byteStride',4*width),4))
    count=0
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            a=prim['attributes']
            if 'TANGENT' not in a:continue
            n=xyz(a['NORMAL'],3);t=xyz(a['TANGENT'],4)
            for i in np.where(np.abs(np.linalg.norm(t[:,:3],axis=1)-1)>.0001)[0]:
                direction=np.cross(n[i],np.eye(3)[np.argmin(abs(n[i]))])
                t[i,:3]=direction/np.linalg.norm(direction);count+=1
    if count:path.write_bytes(data)
    print(path,count)

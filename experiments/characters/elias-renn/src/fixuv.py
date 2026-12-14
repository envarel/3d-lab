import struct, json, sys
from pathlib import Path
path = Path('./output/Elias-Renn-LOD' + sys.argv[1] + '.glb')
raw = path.read_bytes()
size = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + size])
for pr in doc['meshes'][0]['primitives']:
    m = doc['materials'][pr['material']]
    att = pr['attributes']
    if any((n in m['name'] for n in ('waxed', 'unbleached'))):
        att['TEXCOORD_0'] = att['TEXCOORD_1']
    for k in list(att):
        if k.startswith('TEXCOORD_') and k != 'TEXCOORD_0':
            del att[k]
chunk = json.dumps(doc, separators=(',', ':')).encode()
chunk += b' ' * (-len(chunk) % 4)
payload = raw[20 + size:]
path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 20 + len(chunk) + len(payload), len(chunk), b'JSON') + chunk + payload)

import bpy as b, numpy as np, sys
from pathlib import Path
from mathutils import Vector
s = b.context.scene
d = b.data
r = d.objects['Elias Renn']
level = int(sys.argv[-1])
out = Path('./output')
source = Path('Elias-Renn.blend')
r.data.pose_position = 'REST'
r.animation_data.action = None
for p in r.pose.bones:
    p.matrix_basis.identity()
b.ops.object.select_all(action='DESELECT')
parts = []
for o in list(s.objects):
    if o.type != 'MESH' or o.parent != r:
        continue
    n = o.name
    if n.startswith(('Yoke', 'Shoe', 'Trouser', 'Sleeve', 'Jacket', 'Pocket', 'Collar', 'Hand')) and (not any((t in n for t in ['main', 'sculpt', 'contoured', 'shaped last', 'midsole', 'tread substrate', 'Canvas', 'Contrast', 'midnight', 'Turnback', 'reinforced lip', 'asymmetrical', 'sock cuff', 'Petrol', 'fly rolled', 'outer lip', 'dorsal shoulder', 'nail ', 'welt seat', 'scuff cap', 'instep', 'elbow shield']))):
        continue
    if 'fold' in n:
        continue
    parts.append(o)
    for m in list(o.modifiers):
        if m.type != 'ARMATURE':
            o.modifiers.remove(m)
    if len(o.data.vertices) > 1000:
        fac = 0.115 if n.startswith('Elias') else 0.042 if 'sculpt' in n else 0.16 if 'main' in n or 'contoured' in n else 0.13
        mod = o.modifiers.new('reduce', 'DECIMATE')
        mod.ratio = fac * (0.4 if level else 1)
        o.modifiers.move(1, 0)
        b.context.view_layer.objects.active = o
        b.ops.object.modifier_apply(modifier=mod.name)
    for slot in o.material_slots:
        m = slot.material
        if not m or 'fixed' in m:
            continue
        m['fixed'] = 1
        tree = m.node_tree
        bs = tree.nodes.get('Principled BSDF')
        if not bs:
            continue
        img = tree.nodes.get('Image Texture')
        if img and img.image and ('BaseColor' in img.image.name or 'unbleached' in m.name or 'waxed weave' in m.name):
            tree.links.new(img.outputs[0], bs.inputs[0])
        else:
            col = (0.6, 0.54, 0.44)
            if 'Hand' in m.name:
                col = (0.39, 0.2, 0.125)
            if n.startswith('Shoe'):
                col = (0.034, 0.03, 0.029)
            if 'petrol' in m.name.lower() or 'teal' in m.name.lower() or 'Pen' in n:
                col = (0.013, 0.051, 0.062)
            for link in list(bs.inputs[0].links):
                tree.links.remove(link)
            bs.inputs[0].default_value = (*col, 1)
        for inp in ('Normal', 'Roughness'):
            for link in list(bs.inputs[inp].links):
                tree.links.remove(link)
        bs.inputs['Roughness'].default_value = 0.58 if not n.startswith('Eye') else 0.13
        tree.links.new(bs.outputs[0], tree.nodes.get('Material Output').inputs[0])
print('decimated', flush=True)
rng = np.random.default_rng(81)
for tone, col in enumerate([(0.046, 0.031, 0.024), (0.124, 0.103, 0.087), (0.28, 0.26, 0.24)]):
    verts = []
    faces = []
    for o in list(s.objects):
        if o.type != 'CURVES' or o.hide_render or o.name.startswith(('Whiskers', 'Lashes')):
            continue
        k = int(o.name[-1]) if 'Tone' in o.name else 1
        if (0 if k < 3 else 1 if k < 5 else 2) != tone:
            continue
        data = o.data
        for j in rng.choice(len(data.curves), min(len(data.curves), int((0.45 if level else 1) * (80 if '01 •' in o.name else 115 if 'Tone' in o.name else 16))), replace=False):
            pts = data.curves[int(j)].points
            if len(pts) < 3:
                continue
            v = [Vector(pts[int(q)].position) for q in np.linspace(0, len(pts) - 1, 5 if level else 8)]
            width = (0.0021 if level else 0.00132) if 'Tone' in o.name else 0.00044
            for a, p in enumerate(v):
                u = (v[min(a + 1, len(v) - 1)] - v[max(0, a - 1)]).cross(p - Vector((0, 0, 1.71))).normalized() * width * (1 - 0.94 * (a / (len(v) - 1)) ** 3)
                idx = len(verts)
                verts.extend([p - u, p + u])
                if a:
                    faces.append((idx - 2, idx - 1, idx + 1, idx))
    if not verts:
        continue
    mesh = d.meshes.new('Groom')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = d.objects.new('Hair ' + str(tone), mesh)
    s.collection.objects.link(o)
    m = d.materials.new('Hair ' + str(tone))
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*col, 1)
    mesh.materials.append(m)
    o.parent = r
    o.vertex_groups.new(name='Head').add(list(range(len(verts))), 1, 'ADD')
    o.modifiers.new('Skin', 'ARMATURE').object = r
    parts.append(o)
for o in parts:
    o.select_set(True)
b.context.view_layer.objects.active = parts[0]
b.ops.object.join()
o = b.context.view_layer.objects.active
o.name = 'Elias • LOD ' + str(level)
for other in list(s.objects):
    if other not in (r, o):
        d.objects.remove(other, do_unlink=True)
r.select_set(True)
r.data.pose_position = 'POSE'
r.animation_data.action = d.actions['Idle']
s.frame_set(0)
print('joined', len(o.data.vertices), flush=True)
b.ops.export_scene.gltf(filepath=str(out / f'{source.stem}-LOD{level}.glb'), use_selection=True, export_animation_mode='ACTIONS', export_anim_single_armature=True, export_frame_range=False, export_force_sampling=False, export_apply=False, export_try_sparse_sk=False, export_skins=True, export_morph=True, export_morph_animation=False, export_image_format='AUTO', export_yup=True)
import json
import struct
path = out / f'{source.stem}-LOD{level}.glb'
raw = path.read_bytes()
size = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + size])
roots = doc['scenes'][0]['nodes']
for i in list(roots):
    parent = doc['nodes'][i]
    assert not {'translation', 'rotation', 'matrix', 'scale'}.intersection(parent)
    for j in list(parent.get('children', [])):
        if 'skin' in doc['nodes'][j]:
            parent['children'].remove(j)
            roots.append(j)
chunk = json.dumps(doc, separators=(',', ':')).encode()
chunk += b' ' * (-len(chunk) % 4)
payload = raw[20 + size:]
path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 20 + len(chunk) + len(payload), len(chunk), b'JSON') + chunk + payload)

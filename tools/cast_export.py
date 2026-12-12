"""Build both GLBs in a disposable Blender process. Never save over the source."""
import bpy as b
from pathlib import Path
import sys

source = Path(b.data.filepath)
out = source.parents[1]/'exports'
robot = source.stem=='Vesper'
s = b.context.scene
rig = next(o for o in s.objects if o.type=='ARMATURE')
parts = [o for o in s.objects if o.type=='MESH' and o.find_armature()==rig]
rig.data.pose_position = 'REST'
rig.animation_data.action = None
for action in list(b.data.actions):
    if action.name not in {'Idle','Walk','Run','Signal'}:
        b.data.actions.remove(action)
for o in s.objects:
    if o != rig:
        o.animation_data_clear()
for bone in rig.pose.bones:
    bone.matrix_basis.identity()
for action in b.data.actions:
    action.id_root = "OBJECT"
rig.animation_data.action = b.data.actions['Idle']
s.frame_set(0)


def select(parts):
    b.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    b.context.view_layer.objects.active = parts[0]


level = int(sys.argv[-1])
body = []
heads = []
for o in parts:
    if o.data.uv_layers.get("Atlas"):
        o.data.uv_layers["Atlas"].name = "Surface"
    select([o])
    if o.data.shape_keys:
        heads.append(o)
    else:
        body.append(o)
    for mod in list(o.modifiers):
        if mod.type == 'SUBSURF':
            if level==0 and not o.data.shape_keys and len(o.data.vertices)>260:
                mod.levels = 1
                o.modifiers.move(o.modifiers.find(mod.name),0)
                b.ops.object.modifier_apply(modifier=mod.name)
            else:
                o.modifiers.remove(mod)
    if not o.data.shape_keys and (robot or level) and len(o.data.vertices)>40:
        dec = o.modifiers.new('Simplify','DECIMATE')
        dec.ratio = (.49 if level==0 else .24) if robot else .70
        o.modifiers.move(o.modifiers.find(dec.name),0)
        b.ops.object.modifier_apply(modifier=dec.name)

select(body)
b.ops.object.join()
mesh = b.context.object
mesh.data.validate()
mesh.name = source.stem+' | suit' if not robot else 'Vesper | chassis'
select([rig,mesh,*heads])
rig.data.pose_position = 'POSE'
# Height images in Blender are not tangent-space normals. Keep base color and roughness.
for material in b.data.materials:
    if material.use_nodes:
        for node in list(material.node_tree.nodes):
            if node.type=="BUMP":
                material.node_tree.nodes.remove(node)
b.ops.export_scene.gltf(filepath=str(out/f'{source.stem}-LOD{level}.glb'),
    use_selection=True, export_animation_mode='ACTIONS', export_anim_single_armature=True,
    export_frame_range=False, export_force_sampling=True, export_apply=False,
    export_try_sparse_sk=False, export_skins=True, export_morph=True, export_morph_animation=False,
    export_image_format='AUTO', export_yup=True)

# Skinning is in skeleton space. Place meshes beside the identity armature node
# so consumers do not attempt to inherit a second transform from that parent.
import json
import struct
path = out/f'{source.stem}-LOD{level}.glb'
raw = path.read_bytes()
size = struct.unpack_from('<I',raw,12)[0]
doc = json.loads(raw[20:20+size])
roots = doc['scenes'][0]['nodes']
for i in list(roots):
    parent = doc['nodes'][i]
    assert not {'translation','rotation','matrix','scale'}.intersection(parent)
    for j in list(parent.get('children', [])):
        if 'skin' in doc['nodes'][j]:
            parent['children'].remove(j)
            roots.append(j)
chunk = json.dumps(doc,separators=(',',':')).encode()
chunk += b' ' * (-len(chunk)%4)
payload = raw[20+size:]
path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(chunk)+len(payload),len(chunk),b'JSON')+chunk+payload)

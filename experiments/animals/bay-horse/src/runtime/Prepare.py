"""Extract resting meshes and bake the coat from the Bay IV study."""
from pathlib import Path
import bpy as b,numpy as np
s=b.context.scene
s.frame_set(1)
parts=[next(o for o in s.objects if o.type in ('MESH','CURVE') and o.name.startswith('%02d   |'%i)) for i in range(1,5)]
body,trim,mane,tail=parts
for obj in list(s.objects):
    if obj not in parts and obj!=body.parent:b.data.objects.remove(obj,do_unlink=True)
root=body.parent
for o in parts:
    o.parent=None
    o.matrix_world.identity()
    o.location=(0,0,0)
    o.modifiers.clear()
    data=o.data.shape_keys
    buf=np.empty(len(data.key_blocks[0].data)*3,'f')
    data.key_blocks[0].data.foreach_get('co',buf)
    o.shape_key_clear()
    if o.type=='MESH':o.data.vertices.foreach_set('co',buf)
    else:
        pts=buf.reshape(-1,3)
        seq=[]
        for sp in o.data.splines:
            n=len(sp.points)
            seq.append((sp.material_index,pts[:n]))
            pts=pts[n:]
        # Raw strand positions, sampled again for each LOD.
        np.savez('mane.npz' if o==mane else 'tail.npz',coords=buf,sizes=[len(x) for m,x in seq],tones=[m for m,x in seq])
        b.data.objects.remove(o,do_unlink=True)
b.data.objects.remove(root,do_unlink=True)
s.timeline_markers.clear()
b.ops.outliner.orphans_purge(do_recursive=True)
def select(o):
    b.ops.object.select_all(action='DESELECT')
    b.context.view_layer.objects.active=o;o.select_set(True)
select(body)
m=body.modifiers.new('Retain curvature','DECIMATE');m.ratio=.192;m.use_collapse_triangulate=True
b.ops.object.modifier_apply(modifier=m.name)
print('Skin',len(body.data.polygons),flush=True)
b.ops.object.mode_set(mode='EDIT')
b.ops.mesh.select_all(action='SELECT')
b.ops.uv.smart_project(angle_limit=1.19,island_margin=.003,margin_method='FRACTION',correct_aspect=True,scale_to_bounds=True)
b.ops.object.mode_set(mode='OBJECT')
print('UVs',len(body.data.uv_layers),flush=True)
s.render.engine='CYCLES';s.cycles.samples=2;s.cycles.use_denoising=False
s.render.bake.margin=10;s.render.bake.margin_type='EXTEND'
mat=body.data.materials[0];tree=mat.node_tree
bs=tree.nodes.get('Principled BSDF')
node=tree.nodes.new('ShaderNodeTexImage')
img=b.data.images.new('Bay coat',2048,2048,alpha=False)
node.image=img;tree.nodes.active=node
em=tree.nodes.new('ShaderNodeEmission')
tree.links.new(bs.inputs[0].links[0].from_socket,em.inputs[0])
tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs[0])
b.ops.object.bake(type='EMIT')
img.filepath_raw=str(Path('Coat.png').resolve());img.file_format='PNG';img.save()
body.data.materials.clear()
for att in list(body.data.attributes):
    if att.name in ['Growth','Poll to nose','Face coat','Velvet','Mahogany']:body.data.attributes.remove(att)
body.name='Body';trim.name='Features'
b.ops.outliner.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(Path('Rest.blend').resolve()))

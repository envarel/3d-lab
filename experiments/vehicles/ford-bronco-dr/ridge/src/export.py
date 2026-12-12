import bpy,os
s=bpy.context.scene
s.frame_set(1)
root=bpy.data.objects['Path • metres']
import numpy as np
for ob in s.objects:
 if ob.type!='MESH' or not ob.name.startswith('Sandstone'):continue
 m=ob.data;uv=m.uv_layers.new();xyz=np.empty(3*len(m.vertices),'f')
 m.vertices.foreach_get('co',xyz);i=np.empty(len(m.loops),'i')
 m.loops.foreach_get('vertex_index',i);uv.data.foreach_set('uv',(xyz.reshape(-1,3)[i,:2]*.22).ravel())
 nt=m.materials[0].node_tree
 for node in nt.nodes:
  if node.type=='TEX_IMAGE':
   for link in list(node.inputs['Vector'].links):nt.links.remove(link)
bpy.ops.object.select_all(action='DESELECT')
fonts=[o for o in s.objects if o.type=='FONT']
if fonts:
 for o in fonts:o.select_set(True)
 bpy.context.view_layer.objects.active=fonts[0]
 bpy.ops.object.convert(target='MESH')
for o in s.objects:o.select_set(o==s.camera or o.type in ('EMPTY','MESH') and o.users_collection[0].name[:2] != "15")
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=os.path.abspath('Stage.glb'),export_format='GLB',export_cameras=True,use_selection=True,export_apply=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_frame_step=1,export_optimize_animation_size=True,export_anim_scene_split_object=False)

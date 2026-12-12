import bpy,os
s=bpy.context.scene
s.frame_set(1)
root=bpy.data.objects['Path • metres']
root.animation_data_clear();root.location=(0,0,0);root.rotation_euler=(0,0,0)
bpy.ops.object.select_all(action='DESELECT')
fonts=[o for o in s.objects if o.type=='FONT']
if fonts:
 for o in fonts:o.select_set(True)
 bpy.context.view_layer.objects.active=fonts[0]
 bpy.ops.object.convert(target='MESH')
for o in s.objects:o.select_set(o.type in ('EMPTY','MESH') and o.users_collection[0].name[:2] not in ('14','15'))
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=os.path.abspath('Bronco-DR.glb'),export_format='GLB',use_selection=True,export_apply=True,export_animations=True,export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,export_frame_step=1,export_optimize_animation_size=True,export_anim_scene_split_object=False)

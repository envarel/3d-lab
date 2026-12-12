"""Run in a disposable Blender 4.3 process with -- 0 or -- 1."""
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix

source = Path(bpy.data.filepath)
level = int(sys.argv[-1])
assert level in (0, 1) and source.stem in ('Iris','Cobra-Alpine')
iris = source.stem == 'Iris'
scene = bpy.context.scene
root = next(o for o in scene.objects if o.type=='ARMATURE') if iris else scene.objects['Flight']
parts = sorted((o for o in root.children if o.type=='MESH'),key=lambda o:o.name)
out = Path('build/flight')/f'{source.stem}-LOD{level}.glb'
out.parent.mkdir(parents=True,exist_ok=True)


def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def bake_motion():
    # Sample the evaluated flight before removing the terrain constraints and set.
    tracks = {obj:[] for obj in [root,*moving]}
    for frame in range(1,1441):
        scene.frame_set(frame)
        for obj,keys in tracks.items():
            matrix = obj.matrix_world.copy()
            if obj != root:
                matrix = root.matrix_world.inverted() @ matrix
            loc, rot, scale = matrix.decompose()
            if keys and rot.dot(keys[-1][1])<0:
                rot.negate()
            keys.append((loc,rot,scale))
    scene.frame_set(1)
    for obj,keys in tracks.items():
        obj.animation_data_clear()
        obj.constraints.clear()
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.rotation_mode = 'QUATERNION'
        for frame,(obj.location,obj.rotation_quaternion,obj.scale) in enumerate(keys,1):
            obj.keyframe_insert('rotation_quaternion',frame=frame)
            if obj==root:
                obj.keyframe_insert('location',frame=frame)
        for curve in obj.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation='LINEAR'
    scene.frame_set(1)


scene.frame_set(1)
moving = [] if iris else [o for o in parts if o.animation_data]
if iris:
    root.animation_data.action = None
    root.data.pose_position='REST'
    for a in list(bpy.data.actions):
        if a.name not in ('Hover','Drift','Interface'):
            bpy.data.actions.remove(a)
        else:
            a.id_root='OBJECT'
    for bone in root.pose.bones:
        bone.matrix_basis.identity()
else:
    assert len(moving)==2
    bake_motion()

scene.camera=None
for obj in list(scene.objects):
    if obj!=root and obj not in parts:
        bpy.data.objects.remove(obj,do_unlink=True)
bpy.context.view_layer.update()


def simplify(obj):
    if not level or len(obj.data.polygons)<90 or obj in moving:
        return
    select([obj])
    mod = obj.modifiers.new('Distance','DECIMATE')
    mod.ratio=.38 if iris else .30
    bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def map_surface(mesh):
    # Dominant-axis projection in bind space keeps the repeating finish on rigid parts.
    uv=mesh.uv_layers.new(name='Finish')
    xyz=np.empty(len(mesh.vertices)*3,'f')
    mesh.vertices.foreach_get('co',xyz)
    loops=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',loops)
    normals=np.empty(len(mesh.polygons)*3,'f')
    mesh.polygons.foreach_get('normal',normals)
    counts=np.empty(len(mesh.polygons),'i')
    mesh.polygons.foreach_get('loop_total',counts)
    axes=np.repeat(abs(normals.reshape(-1,3)).argmax(axis=1),counts)
    points=xyz.reshape(-1,3)[loops]
    coords=points[np.arange(len(loops))[:,None],(axes[:,None]+[1,2])%3]
    uv.data.foreach_set('uv',(coords*(3 if iris else .8)).astype('f').ravel())
    mesh.update()


for obj in parts:
    simplify(obj)
    map_surface(obj.data)

for mat in {mat for obj in parts for mat in obj.data.materials if mat}:
    nodes=mat.node_tree.nodes
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    for n in list(nodes):
        if n not in (bs,output):
            nodes.remove(n)
    mat.node_tree.links.new(bs.outputs[0],output.inputs['Surface'])
    if mat.name=='Glazing':
        bs.inputs['Alpha'].default_value=.32
        bs.inputs['Metallic'].default_value=.4
        mat.surface_render_method='BLENDED'

static=[o for o in parts if o not in moving]
select(static)
bpy.ops.object.join()
body=bpy.context.object
body.name='Iris shell' if iris else 'Airframe'
if iris:
    root.data.pose_position='POSE'
    root.animation_data.action=bpy.data.actions['Hover']
    scene.frame_set(0)
select([root,body,*moving])
bpy.ops.export_scene.gltf(filepath=str(out.resolve()),export_format='GLB',
    use_selection=True,export_animations=True,export_animation_mode='ACTIONS' if iris else 'SCENE',
    export_anim_single_armature=True,export_frame_range=False,export_force_sampling=True,
    export_frame_step=1,export_optimize_animation_size=True,export_yup=True,
    export_texcoords=True,export_all_influences=False,export_extras=False,
    export_cameras=False,export_lights=False)

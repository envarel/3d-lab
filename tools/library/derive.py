"""Headless Blender worker. Run only through package.py."""
import sys
import struct
from pathlib import Path
from math import tau, sin, cos
import bpy
import bmesh
from mathutils import Vector

folder = Path(sys.argv[-1]).resolve()
asset = folder.name
robot = asset == 'kestrel'
canyon = asset == 'red-canyon'
level = 2 if canyon else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 60
bpy.ops.import_scene.gltf(filepath=str(folder / f'LOD{level}.glb'))
scene.frame_set(0)
objects = list(scene.objects)
meshes = [o for o in objects if o.type == 'MESH']
if robot:
    for ob in meshes:
        if not ob.vertex_groups:
            ob.hide_render = True  # Blender's bone display geometry
    meshes = [ob for ob in meshes if ob.vertex_groups]
parts = folder / 'parts'
previews = folder / 'previews'
for path in (parts, previews):
    path.mkdir(exist_ok=True)


def bounds(items):
    points = [o.matrix_world @ Vector(v) for o in items for v in o.bound_box]
    return [Vector(fn(p[i] for p in points) for i in range(3)) for fn in (min, max)]


def select(items):
    bpy.ops.object.select_all(action='DESELECT')
    for o in items:
        o.select_set(True)
    bpy.context.view_layer.objects.active = items[0]


def export(items, path):
    select(items)
    if 'FINISHED' not in bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True,
            export_format='GLB', export_animations=False, export_apply=True, export_skins=False):
        raise RuntimeError(path)


def copy_part(name, items, group=None, pivot=None):
    copies = []
    for original in items:
        ob = bpy.data.objects.new(name, original.data.copy())
        scene.collection.objects.link(ob)
        ob.matrix_world = original.matrix_world
        if group:
            index = original.vertex_groups[group].index
            keep = {v.index for v in original.data.vertices if any(
                g.group == index and g.weight > .5 for g in v.groups)}
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS')
            bm.to_mesh(ob.data)
            bm.free()
        copies.append(ob)
    bpy.context.view_layer.update()
    if pivot is None:
        lo, hi = bounds(copies)
        pivot = (lo+hi)/2
    for ob in copies:
        ob.location -= pivot
    export(copies, parts / (name+'.glb'))
    for ob in copies:
        bpy.data.objects.remove(ob, do_unlink=True)


def box(name, items):
    lo, hi = bounds(items)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(lo+hi)/2)
    ob = bpy.context.object
    ob.name = 'COL_' + name
    ob.dimensions = hi-lo
    return ob


lo, hi = bounds(meshes)
import json
(folder / 'bounds.json').write_text(json.dumps(dict(level=level, min=list(lo), max=list(hi))))
if robot:
    for label, group in [('impeller','Impeller.L'), ('nacelle','Nacelle.L'), ('hull','Hull')]:
        copy_part(label, meshes, group)
    proxies = [box('hover', meshes)]
elif canyon:
    for label, prefix in [('mesa','Butte'), ('cactus','Saguaro'), ('yucca','Yucca')]:
        copy_part(label, [next(o for o in meshes if o.name.startswith(prefix))])
    terrain = next(o for o in meshes if o.name.startswith('Wash'))
    proxy = bpy.data.objects.new('COL_terrain', terrain.data.copy())
    scene.collection.objects.link(proxy)
    proxy.matrix_world = terrain.matrix_world
    proxy.data.materials.clear()
    proxy.modifiers.new('Ground','DECIMATE').ratio = .12
    proxies = [proxy]
else:
    wheels = [o for o in objects if o.name.startswith('Rolling •')]
    copy_part('wheel', list(wheels[0].children), pivot=wheels[0].matrix_world.translation)
    chassis = scene.objects['Sprung chassis']
    copy_part('sprung-body', [o for o in chassis.children if o.type=='MESH'],
              pivot=chassis.matrix_world.translation)
    proxies = [box('body', [o for o in chassis.children if o.type=='MESH'])]
    proxies += [box(o.name, list(o.children)) for o in wheels]
export(proxies, folder / 'collision.glb')
for ob in proxies:
    bpy.data.objects.remove(ob, do_unlink=True)

if robot or '--motion' in sys.argv:
    with (folder / f'LOD{level}.glb').open('rb') as f:
        size = struct.unpack_from('<I', f.read(20), 12)[0]
        materials = json.loads(f.read(size))['materials']
    for entry in materials:
        mat = bpy.data.materials.get(entry['name'])
        if mat is None:
            continue
        pbr = entry.get('pbrMetallicRoughness',{})
        mat.diffuse_color = pbr.get('baseColorFactor',(1,1,1,1))
        if mat.use_nodes:
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE' and node.image and 'height' not in node.image.name:
                    mat.node_tree.nodes.active = node
                    break

if '--motion' in sys.argv:
    # Capture the live rig before the interop snapshot freezes its deformation.
    if not canyon:
        cam = bpy.data.objects.new('Preview', bpy.data.cameras.new('Preview'))
        scene.collection.objects.link(cam)
        scene.camera = cam
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = (hi-lo).length*1.12
        aim = (lo+hi)/2
        cam.location = aim+Vector((3 if robot else -5,-7,2))
        cam.rotation_euler = (aim-cam.location).to_track_quat('-Z','Y').to_euler()
    else:
        scene.camera = next(o for o in objects if o.type=='CAMERA')
    scene.world = bpy.data.worlds.new('Preview')
    scene.world.color = (.045,.056,.08)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.render_aa = 'FXAA'
    scene.display.shading.color_type = 'MATERIAL' if robot else 'TEXTURE'
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(previews/'motion-')
    scene.frame_start = 300 if canyon else 0
    scene.frame_end = scene.frame_start + 176
    scene.frame_step = 4
    bpy.ops.render.render(animation=True)
    scene.frame_step = 1
    scene.frame_set(0)

# Static interop snapshots. Freeze deformation at frame zero before writing either format.
for ob in meshes:
    if ob.modifiers:
        deps = bpy.context.evaluated_depsgraph_get()
        frozen = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), depsgraph=deps)
        ob.modifiers.clear()
        ob.data = frozen
select(meshes)
# Imported GLB image datablocks otherwise have empty paths. Give each a
# unique portable name so the FBX writer embeds every distinct bitmap.
native = folder / 'textures/native'
native.mkdir(parents=True, exist_ok=True)
for image in bpy.data.images:
    if image.packed_file:
        suffix = '.png' if image.packed_file.data.startswith(b'\x89PNG') else '.jpg'
        filename = native / (Path(image.name).stem + suffix)
        filename.write_bytes(image.packed_file.data)
        image.filepath_raw = str(filename)
# Static writers cannot follow the GLB multiply nodes. Keep the tint in
# their supported base color input. The PBR maps remain available separately.
if robot:
    for entry in materials:
        mat = bpy.data.materials[entry['name']]
        shader = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        pbr = entry['pbrMetallicRoughness']
        for slot, field in [('Base Color','baseColorFactor'), ('Metallic','metallicFactor'),
                            ('Roughness','roughnessFactor')]:
            socket = shader.inputs[slot]
            for link in list(socket.links):
                mat.node_tree.links.remove(link)
            socket.default_value = pbr.get(field, (1,1,1,1) if slot=='Base Color' else 1)
stem = folder / f'static-LOD{level}'
bpy.ops.export_scene.fbx(filepath=str(stem)+'.fbx', use_selection=True, object_types={'MESH'},
                         bake_anim=False, path_mode='COPY', embed_textures=True)
bpy.ops.wm.obj_export(filepath=str(stem)+'.obj', export_selected_objects=True, path_mode='RELATIVE')

# FBX also stores an absolute fallback. Preserve record sizes and offsets
# while converting the prefix to a relative path with redundant separators.
fbx = stem.with_suffix('.fbx')
prefix = str(folder).encode()
fbx.write_bytes(fbx.read_bytes().replace(prefix, b'.' + b'/'*(len(prefix)-1)))

# Workbench orbit and edge study, independent of external HDRIs.
camera = bpy.data.objects.new('Orbit', bpy.data.cameras.new('Orbit'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = 'ORTHO'
camera.data.clip_end = 2500
target = Vector((-108,0,10)) if canyon else (lo+hi)/2
span = 120 if canyon else (hi-lo).length * 1.09
camera.data.ortho_scale = span
r = scene.render
r.engine = 'BLENDER_WORKBENCH'
r.resolution_x, r.resolution_y, r.resolution_percentage = 640, 640, 100
r.image_settings.file_format = 'PNG'
scene.display.render_aa = 'FXAA'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL' if robot else 'TEXTURE'
sh.show_cavity = True
sh.cavity_type = 'WORLD'
scene.world = bpy.data.worlds.new('Slate')
scene.world.color = (.045,.056,.08)
for m in bpy.data.materials:
    if m.use_nodes:
        for node in m.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image and 'height' not in node.image.name:
                m.node_tree.nodes.active = node
                break
        bs = next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if bs:
            m.diffuse_color = bs.inputs['Base Color'].default_value
for i in range(48):
    angle = tau*i/48 + (-.85 if not robot else .45)
    camera.location = target + span*Vector((sin(angle),-cos(angle),.67 if canyon else .38))
    camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.keyframe_insert('location',frame=i+1)
    camera.keyframe_insert('rotation_euler',frame=i+1)
r.filepath = str(previews / 'orbit-')
scene.frame_start, scene.frame_end = 1, 48
bpy.ops.render.render(animation=True)
scene.frame_set(1)
sh.light = 'FLAT'
sh.color_type = 'SINGLE'
sh.single_color = (.39,.77,.95)
sh.show_cavity = False
for ob in meshes:
    if canyon and ob != terrain:
        ob.hide_render = True
        continue
    wire = ob.modifiers.new('Topology','WIREFRAME')
    wire.use_even_offset = False
    wire.thickness = span*.00075
r.filepath = str(previews/'wireframe.png')
bpy.ops.render.render(write_still=True)

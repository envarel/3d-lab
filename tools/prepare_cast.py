"""Convert the supplied artist scenes once, without executing embedded code."""
import sys
from pathlib import Path
from math import exp
import bpy as b
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flight_motion

scene = b.context.scene
name = sys.argv[-1]
if '--' not in sys.argv or name not in ('Vesper','Nova','Orbit'):
    raise ValueError('Specify the original scene and -- followed by the asset name')
nova = name == 'Nova'
robot = name == 'Vesper'
base = Path(__file__).resolve().parents[1] / 'experiments' / ('robots' if robot else 'characters') / name.lower()
if Path(b.data.filepath).resolve().is_relative_to(base.resolve()):
    raise ValueError('Only migrate a private original outside the asset directory')
rig = next(o for o in scene.objects if o.type == 'ARMATURE')
scene.render.fps = 30
scene.cycles.use_denoising = False
scene.cycles.samples = 256
b.context.preferences.filepaths.save_version = 0


def select(objects):
    b.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    b.context.view_layer.objects.active = objects[0]


def surface(label, color, rough=.48, metal=0):
    m = b.data.materials.new(label)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = m.diffuse_color
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    return m


def pad_hair(image):
    # Replace neutral backdrop samples with nearby pigmented texels at the hairline.
    w, h = image.size
    rgba = np.empty(w*h*4, np.float32)
    image.pixels.foreach_get(rgba)
    rgb = rgba.reshape(h, w, 4)[:, :, :3]
    zone = rgb[int(h*.69):]
    mask = (np.ptp(zone, axis=2) < .095) & (zone.mean(axis=2) > .38)
    for _ in range(65):
        for axis, step in ((0, 1), (1, -1), (1, 1)):
            dst = mask & ~np.roll(mask, step, axis=axis)
            zone[dst] = np.roll(zone, step, axis=axis)[dst]
            mask[dst] = False
    image.pixels.foreach_set(rgba)
    image.update()
    image.pack()


def bake_portrait():
    # Collapse all three viewing projections to an ordinary single sRGB UV atlas.
    parts = [o for o in scene.objects if o.type=='MESH' and o.active_material
             and o.active_material.name.startswith('Portrait')]
    select(parts)
    mat = parts[0].active_material
    nodes = mat.node_tree.nodes
    if not nova:
        pad_hair(next(i for i in b.data.images if i.size[0] == 1536))
    rig.data.pose_position = 'REST'
    for o in parts:
        uv = o.data.uv_layers.new(name='Atlas')
        o.data.uv_layers.active = uv
        uv.active_render = True
    b.ops.object.mode_set(mode='EDIT')
    b.ops.mesh.select_all(action='SELECT')
    b.ops.uv.smart_project(angle_limit=1.28, island_margin=.009, scale_to_bounds=True)
    b.ops.object.mode_set(mode='OBJECT')
    atlas = b.data.images.new(name+' portrait', 2048, 2048, alpha=False)
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = atlas
    nodes.active = tex
    scene.cycles.samples = 1
    b.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=8, use_clear=True)
    atlas.pack()
    shader = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bump = next(n for n in nodes if n.type=='BUMP')
    mat.node_tree.links.new(tex.outputs[0], shader.inputs['Base Color'])
    mat.node_tree.links.new(tex.outputs[0], bump.inputs['Height'])
    for n in list(nodes):
        if n.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL','BUMP') and n != tex:
            nodes.remove(n)
    mat.name = name+' | complexion'
    shader.inputs['Subsurface Weight'].default_value = .073
    shader.inputs['Subsurface Scale'].default_value = .002
    shader.inputs['Roughness'].default_value = .52
    bump.inputs['Strength'].default_value = .12
    bump.inputs['Distance'].default_value = .0007
    for o in parts:
        for uv in list(o.data.uv_layers)[::-1]:
            if uv.name != 'Atlas':
                o.data.uv_layers.remove(uv)
        for attr in ('Back','Profile'):
            if o.data.attributes.get(attr):
                o.data.attributes.remove(o.data.attributes[attr])
    rig.data.pose_position = 'POSE'
    scene.cycles.samples = 256


def tailor():
    collar = next(o for o in scene.objects if o.name.startswith('Collar'))
    collar.data.materials[0] = surface('Storm collar', (.023,.074,.089))
    head = next(o for o in scene.objects if 'sculpt' in o.name)
    if not nova:
        from cast_finish import hairline
        hairline(head)
    # Soft facial controls on the actual head surface. Preserve the UVs during expressions.
    eye, mouth = (1.657,1.595) if nova else (1.736,1.675)
    head.shape_key_add(name='Basis')
    for label,z,dz,dx,width in [('BrowLift',eye+.016,.006,0,.011),
                                ('Smile',mouth,.005,.003,.012),
                                ('NarrowEyes',eye,-.002,0,.007)]:
        key = head.shape_key_add(name=label)
        for v in key.data:
            x,y,h = v.co
            if y > -.052:
                continue
            u = abs(x) - (.022 if label=='Smile' else .032)
            weight = exp(-(u/.017)**2 - ((h-z)/width)**2)
            v.co.z += weight * dz * (1 if label!='NarrowEyes' or h>z else -1)
            v.co.x += weight * dx * (1 if x>0 else -1)
    # Local specular layer and the slight forward curve of the cornea.
    for v in head.data.vertices:
        x,y,z = v.co
        if y < -.058:
            v.co.y -= .0025 * exp(-((abs(x)-.032)/.011)**2 - ((z-eye)/.006)**2)
    for key in head.data.shape_keys.key_blocks:
        if key.name!='Basis':
            for v, ref, vert in zip(key.data,head.data.shape_keys.key_blocks[0].data,head.data.vertices):
                v.co.y += vert.co.y - ref.co.y
    for v, vert in zip(head.data.shape_keys.key_blocks[0].data, head.data.vertices):
        v.co = vert.co
    eye_mat = head.active_material.copy()
    eye_mat.name = 'Corneal sheen'
    p = next(n for n in eye_mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Roughness'].default_value = .205
    p.inputs['Coat Weight'].default_value = .31
    head.data.materials.append(eye_mat)
    for f in head.data.polygons:
        x,y,z = f.center
        if y < -.062 and ((abs(x)-.032)/.014)**2+((z-eye)/.006)**2 < 1:
            f.material_index = 1


if not robot:
    flight_motion.rebuild(rig, nova)
    bake_portrait()
    tailor()
    for t in list(b.data.texts):
        b.data.texts.remove(t)
    b.data.texts.new('Flight guide').write(
        'Envarel 3D Lab / '+name+'\nChoose Idle, Walk, Run or Signal in the Action Editor. '
        'Clips begin at 0 and repeat the first pose at the end. All motion is in place. '
        'The head has Smile, BrowLift and NarrowEyes controls.\n')
    for image in list(b.data.images):
        if not image.users:
            b.data.images.remove(image)
        else:
            image.name = name + ('-Suit' if image.size[0]==1122 else '-Head')
            image.filepath_raw = '//'+image.name+'.png'
            for packed in image.packed_files:
                packed.filepath = image.filepath_raw
else:
    from vesper_finish import finish
    finish(scene, surface)
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = .02
scene.cycles.adaptive_min_samples = 16
scene.render.resolution_percentage = 100
scene.render.resolution_x, scene.render.resolution_y = 3200, 3840
select([rig])
scene.frame_set(scene.frame_start)
b.ops.wm.save_as_mainfile(filepath=str(base/'blender'/(name+'.blend')),compress=True,relative_remap=False)

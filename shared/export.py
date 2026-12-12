"""Run only in a disposable Blender process. Export adapters edit in-memory data."""
from pathlib import Path
import bpy
import numpy as np


def write_glb(filename, mode, **options):
    path = Path(filename).resolve()
    status = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', use_selection=True,
        export_animations=True, export_animation_mode=mode,
        export_force_sampling=True, export_optimize_animation_size=True, **options)
    if 'FINISHED' not in status or not path.is_file():
        raise RuntimeError(f'Export failed for {path}')


def terrain_uv(mesh, scale, box_projection):
    """Approximate box projection per face for portable image sampling."""
    xyz = np.empty((len(mesh.vertices), 3), 'f')
    mesh.vertices.foreach_get('co', xyz.ravel())
    indices = np.empty(len(mesh.loops), 'i')
    mesh.loops.foreach_get('vertex_index', indices)
    coords = xyz[indices] * np.asarray(scale, dtype='f')
    uv = coords[:, :2].copy()
    if box_projection:
        normals = np.empty((len(mesh.polygons), 3), 'f')
        counts = np.empty(len(mesh.polygons), 'i')
        mesh.polygons.foreach_get('normal', normals.ravel())
        mesh.polygons.foreach_get('loop_total', counts)
        axis = np.repeat(np.abs(normals).argmax(axis=1), counts)
        for i in (0, 1):
            uv[axis == i, i] = coords[axis == i, 2]
    mesh.uv_layers.new().data.foreach_set('uv', uv.ravel())


def vehicle(filename, *, stage=False, canyon=False):
    scene = bpy.context.scene
    scene.frame_set(1)
    root = scene.objects['Path • metres']
    if not stage:
        root.animation_data_clear()
        root.location = root.rotation_euler = (0, 0, 0)
    bpy.ops.object.select_all(action='DESELECT')
    fonts = [o for o in scene.objects if o.type == 'FONT']
    if fonts:
        for obj in fonts:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = fonts[0]
        bpy.ops.object.convert(target='MESH')
    scales = {'Ochre gravel': (.23,.23,.23), 'Iron oxide • eroded faces': (.24,.24,.34),
              'Sun split talus': (.66,.66,.66)}
    seen = set()
    for obj in bpy.context.view_layer.objects:
        group = obj.users_collection[0].name[:2]
        selected = obj.type in ('EMPTY','MESH') and group not in ('15','16') and (stage or group != '14')
        obj.select_set(selected or (stage and obj == scene.camera))
        if not selected or obj.type != 'MESH' or obj.data in seen or not obj.data.materials:
            continue
        mesh = obj.data
        seen.add(mesh)
        mat = mesh.materials[0]
        scale = (.22,)*3 if obj.name.startswith('Sandstone') else scales.get(mat.name)
        if scale:
            terrain_uv(mesh, scale, box_projection=canyon)
            tree = mat.node_tree
            for node in tree.nodes:
                if node.type == 'TEX_IMAGE':
                    for link in list(node.inputs['Vector'].links):
                        tree.links.remove(link)
                    node.projection = 'FLAT'
                    if canyon and node.image and 'height' not in node.image.name:
                        shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
                        tree.links.new(node.outputs[0], shader.inputs['Base Color'])
                        tree.links.new(shader.outputs[0], tree.nodes['Material Output'].inputs[0])
    bpy.context.view_layer.objects.active = root
    # Avoid baking a transform channel for every static rock and shrub.
    write_glb(filename, 'ACTIVE_ACTIONS' if canyon else 'SCENE', export_cameras=stage,
              export_apply=True, export_frame_range=True, export_frame_step=1,
              export_anim_scene_split_object=False)

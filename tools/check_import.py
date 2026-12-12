"""Run in headless Blender with GLB paths after --. Discards the current scene."""
from pathlib import Path
import sys

import bpy


def check_import(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    status = bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    scene = bpy.context.scene
    if 'FINISHED' not in status or not bpy.data.actions or not bpy.data.meshes:
        raise RuntimeError(f'Incomplete import of {path}')
    if path.name.startswith('Kestrel') or path.parent.name == 'kestrel':
        if len(bpy.data.actions) != 18 or len(bpy.data.armatures) != 1:
            raise ValueError(f'Missing actions or rig in {path}')
    if path.name in ('Red-Canyon.glb', 'Stage.glb') or path.parent.name == 'red-canyon':
        root = scene.objects['Path • metres']
        scene.frame_set(0)
        start = root.matrix_world.translation.copy()
        scene.frame_set(round(13 * scene.render.fps / scene.render.fps_base))
        if (start-root.matrix_world.translation).length < 190 or not bpy.data.cameras:
            raise ValueError(f'Missing travel or camera in {path}')
    print('Imported', path.name, len(scene.objects), 'objects', len(bpy.data.actions), 'actions')


if not bpy.app.background:
    raise RuntimeError('Run in a fresh background process')
paths = sys.argv[sys.argv.index('--')+1:]
if not paths:
    raise ValueError('Expected at least one GLB path')
for filename in paths:
    check_import(Path(filename))

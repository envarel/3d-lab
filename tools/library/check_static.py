"""Reopen both interchange snapshots in disposable scenes."""
from pathlib import Path
import sys
import bpy

folder = Path(sys.argv[-1])
for ext in ('fbx','obj'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = next(folder.glob(f'static-*.{ext}'))
    if ext == 'fbx':
        bpy.ops.import_scene.fbx(filepath=str(path))
    else:
        bpy.ops.wm.obj_import(filepath=str(path))
    meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
    faces = sum(len(o.data.polygons) for o in meshes)
    if not meshes or not faces or not bpy.data.materials:
        raise ValueError(f'Incomplete {ext} import')
    if not bpy.data.images or any(min(image.size)==0 for image in bpy.data.images):
        raise ValueError(f'Missing or unreadable {ext} textures')
    print('CHECK', ext, len(meshes), faces, [(i.name,tuple(i.size)) for i in bpy.data.images][:10])
    if ext == 'fbx':
        expected = faces
    elif faces != expected:
        raise ValueError('FBX and OBJ polygon counts differ')

"""Read-only Blender smoke test."""
import bpy
import numpy as np
from pathlib import Path

import sys
for scene in (bpy.data.scenes if "--final" in sys.argv else ()):
    render = scene.render
    if (render.engine != 'CYCLES' or max(render.resolution_x,render.resolution_y) < 3840
            or render.resolution_percentage != 100 or scene.cycles.samples < 256
            or not scene.cycles.use_denoising
            or (scene.cycles.use_adaptive_sampling and scene.cycles.adaptive_threshold > .021)):
        raise ValueError(f'Check final render settings in {scene.name}')

s = bpy.context.scene
if Path(bpy.data.filepath).stem in ('Iris','Cobra-Alpine','Afterrain') and (
        bpy.data.sounds or any(scene.sequence_editor and
        any(strip.type=='SOUND' for strip in scene.sequence_editor.sequences_all)
        for scene in bpy.data.scenes)):
    raise RuntimeError('Unexpected sound in a silent studio scene')
if s.camera is None or not any(o.type == 'MESH' for o in s.objects):
    raise RuntimeError('Missing camera or meshes')
missing = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file
           and not Path(bpy.path.abspath(i.filepath)).is_file()]
if missing:
    raise RuntimeError(missing)
if s.name == '01   Canyon run' and (len(bpy.data.scenes), s.frame_end, s.render.fps) != (6,780,60):
    raise RuntimeError('Unexpected canyon scene or animation settings')
for frame in (s.frame_start, (s.frame_start+s.frame_end)//2, s.frame_end):
    s.frame_set(frame)
    for obj in s.objects:
        if obj.animation_data and not np.isfinite(np.asarray(obj.matrix_world)).all():
            raise ValueError(f'Invalid transform in {obj.name} at frame {frame}')
print(s.name, len(s.objects), s.frame_end, s.render.fps)

for mesh in bpy.data.meshes:
    if not mesh.users:
        continue
    coords = np.empty(len(mesh.vertices)*3, dtype='f')
    mesh.vertices.foreach_get('co', coords)
    if not np.isfinite(coords).all():
        raise ValueError(f'Invalid vertices in {mesh.name}')
    indices = np.empty(len(mesh.loops), dtype='i')
    mesh.loops.foreach_get('vertex_index', indices)
    if len(indices) and (indices.min() < 0 or indices.max() >= len(mesh.vertices)):
        raise ValueError(f'Invalid face in {mesh.name}')

if not bpy.data.actions:
    raise ValueError('No animations')
for action in bpy.data.actions:
    for curve in action.fcurves:
        keys = np.empty((len(curve.keyframe_points), 2), dtype='f')
        curve.keyframe_points.foreach_get('co', keys.ravel())
        if not np.isfinite(keys).all() or (np.diff(keys[:,0]) <= 0).any():
            raise ValueError(f'Invalid keyframes in {action.name} {curve.data_path}')

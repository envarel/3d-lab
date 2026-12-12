"""Read-only Blender smoke test."""
import bpy
from pathlib import Path

s = bpy.context.scene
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
print(s.name, len(s.objects), s.frame_end, s.render.fps)

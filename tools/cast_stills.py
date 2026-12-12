"""Studio renders in the color pipeline of each Blender source."""
import bpy as b
from math import radians, sin, cos
from pathlib import Path
from mathutils import Vector
import sys

source = Path(b.data.filepath)
out = source.parents[1]/'exports'
s = b.context.scene
cam = s.camera
cam.animation_data_clear()
cam.data.type = 'ORTHO'
rig = next(o for o in s.objects if o.type=='ARMATURE')
rig.animation_data.action = b.data.actions['Idle']
s.frame_set(0)
s.cycles.samples = int(sys.argv[-1])
s.cycles.use_denoising = False
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.render.use_file_extension = True
s.render.use_persistent_data = True
h = max((o.matrix_world @ Vector(c)).z for o in s.objects if o.type=='MESH' and o.find_armature() for c in o.bound_box)
for label,angle in [('Detail',35),('Hero',-18),('Side',90),('Rear',158)]:
    detail = label=='Detail'
    robot = source.stem=='Vesper'
    s.render.resolution_x,s.render.resolution_y = (720,720) if detail else (800,960)
    center = Vector((0,0,h*(.882 if robot else .9) if detail else h*.495))
    cam.data.ortho_scale = h*((.4 if robot else .28) if detail else 1.11)
    a = radians(angle)
    offset = Vector((sin(a),-cos(a),.025))
    cam.location = center+offset*5
    cam.rotation_euler = (-offset).to_track_quat('-Z','Y').to_euler()
    s.render.filepath = str(out/(label+'.png'))
    b.ops.render.render(write_still=True)

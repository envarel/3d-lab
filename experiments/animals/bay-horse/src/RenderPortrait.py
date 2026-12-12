import bpy as b
from math import radians,sin,cos
from mathutils import Vector
s=b.context.scene;s.frame_set(8)
cam=s.camera=next(o for o in s.objects if o.name.endswith('|   Portrait'))
focus=Vector((1.421,0,1.727));t=radians(-63)
cam.location=focus+Vector((4.74*cos(t),4.74*sin(t),.04))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=99
cam.data.dof.focus_distance=4.64
cam.data.dof.aperture_fstop=4.5
s.render.resolution_x=1920;s.render.resolution_y=1280;s.cycles.samples=30;s.cycles.max_bounces=3
s.render.filepath='//Hero-raw.png'
b.ops.render.render(write_still=True)

import bpy,os
from math import *
from mathutils import Vector as V
s=bpy.context.scene
for f in ['description.txt','/usr/share/doc/fonts-dejavu-core/copyright']:
 t=bpy.data.texts.new('00 • Red Canyon' if f[0]!='/' else 'DejaVu License');t.write(open(f).read());t.cursor_set(0)
s.frame_set(1)
c=s.camera
poses=[]
for i in range(1,782,4):
 s.frame_set(i)
 p=c.location.copy()
 k=exp(-((i-58)/20)**2)
 p.z+=1.44*k
 target=V((-.76,0,2.05-.4*min(1,max(0,(i/60-6)))**2*(3-2*min(1,max(0,(i/60-6))))))
 poses.append((i,p,(target-p).to_track_quat('-Z','Y').to_euler()))
for i,p,angle in poses:
 c.location=p;c.rotation_euler=angle;c.keyframe_insert('location',frame=i);c.keyframe_insert('rotation_euler',frame=i)
s.frame_set(1)
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  v=ar.spaces.active;v.camera=c;v.region_3d.view_perspective='CAMERA';v.clip_end=800
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Bronco-Red-Canyon.blend'),compress=True)

import bpy,os
from math import *
from mathutils import Vector
s=bpy.context.scene
def step(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*t*(10-15*t+6*t*t)
def centre(x):return 1.52*step(0,29,x)-2.8*step(61,94,x)+2.7*step(134,174,x)
def ramp(x,w):
 if x<-w:return 0
 if x>w:return x
 return .25/w*(x+w)**2
def crest(x,start,peak,end,h):
 return h*((ramp(x-start,6)-ramp(x-peak,1.65))/(peak-start)-(ramp(x-peak,1.65)-ramp(x-end,7))/(end-peak))
for o in s.objects:
 if o.type!='MESH' or o.users_collection[0].name[:2]!='14':continue
 for v in o.data.vertices:
  x,y,z=v.co;x=-x;a=y-centre(x)
  if a< -2.25:
   v.co.z-=step(2.25,5.5,-a)*(.62+.27*sin(x*.9+y)+.49*sin(x*.36-.8*y)+.33*sin(y*2.46+1.255*x))
 o.data.update()
cam=s.camera
poses=[]
for i in range(781):
 s.frame_set(i+1)
 t=i/60; jump=step(2.3,3,t)*(1-step(3.85,4.65,t))+step(6,6.65,t)*(1-step(7.66,8.42,t))
 loc=cam.location.copy();loc.z+=step(8,9.4,t)*(1-step(11.2,12.5,t))*1.37
 poses.append((loc,(Vector((-.22,0,1.01-.29*jump))-loc).to_track_quat("-Z","Y").to_euler()))
for i,(loc,rot) in enumerate(poses):
 cam.location=loc;cam.rotation_euler=rot;cam.keyframe_insert('location',frame=i+1);cam.keyframe_insert('rotation_euler',frame=i+1)
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Ridge.blend'),compress=True)

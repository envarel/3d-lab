import bpy,os
from mathutils import Vector as V
from mathutils import Vector as V
j=bpy.data.objects['Shakedown'];j.parent=bpy.data.objects['Sprung chassis'];j.location=V((-3.64,-.47,.51));j.rotation_euler=(V((-1.473,-.327,.671))-j.location).to_track_quat('-Z','Y').to_euler();j.data.lens=27
s=bpy.context.scene
s.name='01   Shakedown'
s.sync_mode='FRAME_DROP'
import random,math,csv,numpy as np
from math import *
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.325
s.cycles.samples=48
s.cycles.max_bounces=5
s.cycles.volume_bounces=0
s.cycles.use_denoising=False
s.render.filepath='//Frames/Ridge-'
s.frame_set(1)
# vehicle positions and measured load estimate at render time
data=np.fromfile('film/loads',dtype='f').reshape((-1,12))
mats=np.fromfile('film/frames',dtype='f').reshape((780,-1,4,4))
layers=bpy.data.collections.new('16  |  Gravel plumes • Cycles')
s.collection.children.link(layers)
smoke=bpy.data.materials.new('Sunlit dust')
smoke.use_nodes=True
nt=smoke.node_tree;nt.nodes.clear()
def node(n,x,y):
 a=nt.nodes.new('ShaderNode'+n);a.location=(x,y);return a
def connect(a,b):nt.links.new(a,b)
out=node('OutputMaterial',1040,0)
vol=node('VolumeScatter',830,0)
vol.inputs['Color'].default_value=(.71,.445,.216,1);vol.inputs['Anisotropy'].default_value=.15
connect(vol.outputs[0],out.inputs['Volume'])
uv=node('TexCoord',-580,0)
distance=node('VectorMath',-340,20);distance.operation='DISTANCE';distance.inputs[1].default_value=(.5,.5,.5)
connect(uv.outputs['Generated'],distance.inputs[0])
fall=node('MapRange',-120,50)
for i,v in enumerate([.024,.495,1.,0.],1):fall.inputs[i].default_value=v
connect(distance.outputs['Value'],fall.inputs[0])
noise=node('TexNoise',-110,-230);noise.inputs['Scale'].default_value=4.5;noise.inputs['Detail'].default_value=3.1
connect(uv.outputs['Generated'],noise.inputs[0])
mul=node('Math',143,0);mul.operation='MULTIPLY';connect(fall.outputs[0],mul.inputs[0]);connect(noise.outputs[0],mul.inputs[1])
tint=node('ObjectInfo',137,-220)
amp=node('Math',375,0);amp.operation='MULTIPLY';connect(tint.outputs['Alpha'],amp.inputs[0]);connect(mul.outputs[0],amp.inputs[1])
gain=node('Math',600,0);gain.operation='MULTIPLY';gain.inputs[1].default_value=2.9
connect(amp.outputs[0],gain.inputs[0]);connect(gain.outputs[0],vol.inputs['Density'])
import bmesh
me=bpy.data.meshes.new('Expanding dust');bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.to_mesh(me);bm.free();me.materials.append(smoke)
rng=random.Random(1816)
for i in range(0,770,3):
 for k in (2,3):
  row=data[i];speed=row[3];load=row[5+2*k]
  if load<580 or speed<2.1:continue
  g=k%2*2-1
  w=mats[i,0]@np.array([1.539,.936*g,0,1])
  a=V((w[0],w[1],row[4+2*k]+.033))
  o=bpy.data.objects.new('Slipstream',me);layers.objects.link(o)
  o.display_type='WIRE';o.hide_select=True;o.visible_shadow=False
  o.rotation_euler.z=rng.random()*.88
  vel=V((rng.uniform(.37,2.15),g*rng.uniform(.32,1.12),rng.uniform(.54,1.65)))
  f=min(1,speed/12)*min(1.3,load/6700)
  for j,size,alpha in [(-1,.0001,0),(1,.224,.87),(9,.424,.64),(23,.649,.29),(48,.926,.062),(69,1.19,0),(70,.0001,0)]:
   o.location=a+vel*(j/60)
   o.scale=(1.53*size,size,.87*size);o.color=(.7,.47,.24,min(1,alpha*f))
   for p in ('location','scale','color'):o.keyframe_insert(p,frame=i+j+1)
layers.hide_viewport=True
# Separate, stabilised side travelling camera
d=bpy.data.cameras.new('Ridge profile');cam=bpy.data.objects.new('Ridge profile',d)
bpy.data.collections['15  |  Studio'].objects.link(cam);d.lens=50
for i in range(780):
 r=data[i]
 h=sum(data[min(779,max(0,i+j)),2]*(66-abs(j)) for j in range(-65,66))/4356
 cam.location=(-r[0]-1.55,-16.45+r[1],h+2.21)
 cam.rotation_euler=(V((-r[0]-.63,r[1],h+.915))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert('location',frame=i+1);cam.keyframe_insert('rotation_euler',frame=i+1)
s.frame_set(1)
s.frame_set(1)
for k in ['README.txt','Drive.csv']:
 t=bpy.data.texts.new(k);t.write(open(k).read());t.cursor_set(0)
c=bpy.data.objects['Cockpit'];c.location=V((.185,-.973,1.641));c.rotation_euler=(V((-.101,0,1.131))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=16
for n,cam,h in [('02   Rolling chassis','Hero',['01','02']),('03   Front travel','Shakedown',['01','02']),('04   Cockpit','Cockpit',['01']),('05   Ridge profile','Ridge profile',[])]:
 sc=s.copy();sc.use_fake_user=True;sc.name=n;sc.camera=bpy.data.objects[cam]
 for l in sc.view_layers[0].layer_collection.children:
  if l.name[:2] in h:l.exclude=True
 sc.frame_set(1)
for sc in bpy.data.scenes:
 print(sc.name,sc.camera.name,[l.name for l in sc.view_layers[0].layer_collection.children if l.exclude])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Bronco-Ridge.blend'),compress=True)

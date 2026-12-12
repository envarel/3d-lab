import bpy,os
from mathutils import Vector as V
from mathutils import Vector as V
j=bpy.data.objects['Shakedown'];j.location=V((-3.64,-.47,.51));j.rotation_euler=(V((-1.473,-.327,.671))-j.location).to_track_quat('-Z','Y').to_euler();j.data.lens=27
s=bpy.context.scene
s.name='01   Shakedown'
s.sync_mode='FRAME_DROP'
s.frame_set(1)
for k in ['README.txt','Drive.csv']:
 t=bpy.data.texts.new(k);t.write(open(k).read());t.cursor_set(0)
c=bpy.data.objects['Cockpit'];c.location=V((.185,-.973,1.641));c.rotation_euler=(V((-.101,0,1.131))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=16
for n,cam,h in [('02   Rolling chassis','Hero',['01','02']),('03   Front travel','Shakedown',['01','02']),('04   Cockpit','Cockpit',['01'])]:
 sc=s.copy();sc.use_fake_user=True;sc.name=n;sc.camera=bpy.data.objects[cam]
 for l in sc.view_layers[0].layer_collection.children:
  if l.name[:2] in h:l.exclude=True
 sc.frame_set(1)
for sc in bpy.data.scenes:
 print(sc.name,sc.camera.name,[l.name for l in sc.view_layers[0].layer_collection.children if l.exclude])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Final.blend'),compress=True)

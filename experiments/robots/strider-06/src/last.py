import bpy as b,sys,os,math
from mathutils import Vector as V
s=b.context.scene;cam=s.camera
def point(ob,p):ob.rotation_euler=(V(p)-ob.location).to_track_quat('-Z','Y').to_euler()
b.data.objects['STRIDER'].data.pose_position='REST'
def view(name):
    a,e,h,size={'Front':(0,.057,1.42,5.12),'Side':(90,.057,1.42,5.12),'Rear':(180,.057,1.42,5.12),'Hero':(33,.15,1.42,5.66),'Optics':(-24,.083,2.687,1.40),'Drive':(26,.23,.85,3.18)}[name]
    cam.location=(12*math.sin(math.radians(a)),-12*math.cos(math.radians(a)),h+12*e);point(cam,(0,0,h));cam.data.ortho_scale=size
view('Hero')
if '--' in sys.argv:
    s.cycles.samples=int(os.getenv('SPP','6'));s.render.resolution_percentage=int(os.getenv('PCT','72'))
    for name in sys.argv[sys.argv.index('--')+1:]:
        view(name);s.render.filepath=os.path.abspath(name+'.png');b.ops.render.render(write_still=True)

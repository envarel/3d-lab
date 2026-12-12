import bpy as b,sys,os,math
from mathutils import Vector as V
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.max_bounces=4;s.cycles.use_denoising=False
s.render.resolution_percentage=100;s.render.resolution_x=1536;s.render.resolution_y=1024
s.world=b.data.worlds.new('Studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[1].default_value=.72
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
b.ops.mesh.primitive_plane_add(size=240)
floor=b.context.object;floor.name='Cyclorama'
m=b.data.materials.new('Paper');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.47,.47,.49,1)
floor.data.materials.append(m)
tr=m.node_tree;mix=tr.nodes.new('ShaderNodeMixShader');em=tr.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1.34,1.34,1.38,1);span=tr.nodes.new('ShaderNodeMapRange');span.inputs[1].default_value=1.8;span.inputs[2].default_value=5;tr.links.new(tr.nodes.new('ShaderNodeVectorMath').outputs[1],span.inputs[0]);vec=span.inputs[0].links[0].from_node;vec.operation='LENGTH';tr.links.new(tr.nodes.new('ShaderNodeNewGeometry').outputs[0],vec.inputs[0]);tr.links.new(span.outputs[0],mix.inputs[0]);tr.links.new(em.outputs[0],mix.inputs[2]);tr.links.new(m.node_tree.nodes['Principled BSDF'].outputs[0],mix.inputs[1]);tr.links.new(mix.outputs[0],tr.nodes['Material Output'].inputs[0])
def point(ob,p=(0,0,1.42)):
    ob.rotation_euler=(V(p)-ob.location).to_track_quat('-Z','Y').to_euler()
for pos,power,sz,col in [((-3,-4,6),448,4,(1,.96,.89)),((4,-3,4),218,3,(.88,.93,1)),((1,3,5),530,3,(1,1,1)),((-4,2,3),182,2,(.88,.91,1))]:
    b.ops.object.light_add(type='AREA',location=pos)
    light=b.context.object;light.data.energy=power;light.data.size=sz;light.data.color=col;point(light)
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.type='ORTHO'
def view(name):
    a,e,h,size={'Front':(0,.057,1.42,5.12),'Side':(90,.057,1.42,5.12),'Rear':(180,.057,1.42,5.12),'Hero':(33,.15,1.42,5.66),'Optics':(-24,.083,2.687,1.40),'Drive':(26,.23,.85,3.18)}[name]
    cam.location=(12*math.sin(math.radians(a)),-12*math.cos(math.radians(a)),h+12*e);point(cam,(0,0,h));cam.data.ortho_scale=size
view('Hero')
if '--' in sys.argv:
    s.cycles.samples=int(os.getenv('SPP','6'));s.render.resolution_percentage=int(os.getenv('PCT','72'))
    for name in sys.argv[sys.argv.index('--')+1:]:
        view(name);s.render.filepath=os.path.abspath(name+'.png');b.ops.render.render(write_still=True)

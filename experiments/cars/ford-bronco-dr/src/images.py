import bpy,os
from mathutils import Vector as V
s=bpy.context.scene;s.frame_set(1)
s.render.resolution_percentage=76;s.cycles.samples=21;s.cycles.adaptive_threshold=.056
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear();a=nt.nodes.new
rl=a('CompositorNodeRLayers');bb=a('CompositorNodeBilateralblur');bb.sigma_color=.165;bb.sigma_space=1.4;bb.iterations=1;co=a('CompositorNodeComposite');nt.links.new(rl.outputs[0],bb.inputs[0]);nt.links.new(rl.outputs[0],bb.inputs[1]);nt.links.new(bb.outputs[0],co.inputs[0])
def hide(*nums):
 for c in s.collection.children:c.hide_render=c.name[:2] in nums
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,-.004));o=bpy.context.object
m=bpy.data.materials.new('Studio floor');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.37,.393,.42,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.54;o.data.materials.append(m)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.558,.594,.646,1)
for l in bpy.data.lights:
 if l.energy>420:l.energy*=.68
def shot(n,name,*layers):
 hide('14',*layers);s.camera=bpy.data.objects[n]
 s.render.filepath=os.path.abspath(name+'.png');bpy.ops.render.render(write_still=True)
shot('Hero','DR-22')
shot('Tail','Spare')
shot('Hero','Running-gear','01','02')
shot('V8','Engine','01','02')
bpy.ops.object.light_add(type='AREA',location=(0,-.28,1.792));bpy.context.object.data.energy=18;bpy.context.object.data.size=.684
c=bpy.data.objects['Cockpit'];c.location=V((.185,-.973,1.641));c.rotation_euler=(V((-.101,0,1.131))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=16
shot('Cockpit','Cabin','01')

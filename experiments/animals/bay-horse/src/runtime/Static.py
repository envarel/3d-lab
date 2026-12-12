"""Write a static interchange snapshot and separate coarse collision geometry."""
import bpy as b, math,json
from pathlib import Path
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.fps=30
b.ops.import_scene.gltf(filepath=str(Path('Bay-LOD1.glb').resolve()),disable_bone_shape=True)
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.animation_data.action=next(a for a in b.data.actions if 'Idle' in a.name)
s.frame_set(1)
for img in b.data.images:
    if img.name in ['BaseColor','ORM','Normal']:
        img.filepath=str(Path('textures/1024',img.name+'.png').resolve())
b.ops.wm.obj_export(filepath=str(Path('Bay.obj').resolve()),export_materials=True,export_animation=False,path_mode='RELATIVE',forward_axis='NEGATIVE_Y',up_axis='Z')
# The OBJ uses a standard diffuse reference. Normal maps and ORM are optional in MTL readers.
path=Path('Bay.mtl')
lines=[]
for line in path.read_text().splitlines():
    if line.startswith('# Blender'):continue
    if line.startswith('map_Kd '):line='map_Kd textures/1024/BaseColor.png'
    if line.startswith(('map_Bump ','map_bump ','bump ')):line='map_Bump textures/1024/Normal.png'
    lines.append(line)
path.write_text('\n'.join(lines)+'\n')
b.ops.wm.read_factory_settings(use_empty=True)
shapes=[]
def hull(name,joint,start,end,radius):
    delta=Vector(end)-Vector(start)
    b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=radius)
    o=b.context.object;o.name=name
    for v in o.data.vertices:
        v.co.z+=delta.length*.5*(1 if v.co.z>=0 else -1)
    o.location=(Vector(start)+Vector(end))*.5;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
    shapes.append(dict(name=name,joint=joint,a=start,b=end,radius=radius))
hull('Torso','Spine',[-.675,0,1.23],[.64,0,1.22],.31)
hull('Neck','Neck',[.76,0,1.5],[1.15,0,1.99],.14)
hull('Face','Head',[1.25,0,1.96],[1.51,0,1.65],.104)
for x,slot in [(.67,'Front'),(-.76,'Hind')]:
    for y,side in [(-.174,'R'),(.174,'L')]:
        hull(slot+side,'Cannon.'+slot+'.'+side,[x,y,.141],[x,y,.525],.053)
b.ops.wm.obj_export(filepath=str(Path('Collision.obj').resolve()),export_materials=False,forward_axis='NEGATIVE_Y',up_axis='Z')
Path('Collision.json').write_text(json.dumps(dict(units='meters',coordinates='Blender bind space, X forward Z up. Transform endpoints by inverse bind before attaching.',capsules=shapes),indent=2)+'\n')
for filename in ['Collision.obj','Bay.obj']:
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.wm.obj_import(filepath=str(Path(filename).resolve()),forward_axis='NEGATIVE_Y',up_axis='Z')
    assert len(b.context.scene.objects)==(7 if filename.startswith('Collision') else 4)

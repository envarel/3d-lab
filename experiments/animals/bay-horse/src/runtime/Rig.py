"""Build one skinned level from an extracted rest scene. Coordinates are metres."""
import bpy as b, numpy as np,sys,os,math
from math import sin,cos,pi,tau,atan2,sqrt
from mathutils import Matrix as M,Vector as V
from pathlib import Path
level=int(sys.argv[-1])
s=b.context.scene
s.render.fps=30
body=b.data.objects['Body'];trim=b.data.objects['Features']
def select(*obs):
    b.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    b.context.view_layer.objects.active=obs[0]
def reduce(o,r):
    select(o)
    if r<1:
        m=o.modifiers.new('Collapse','DECIMATE');m.ratio=r;m.use_collapse_triangulate=True
        b.ops.object.modifier_apply(modifier=m.name)
    for f in o.data.polygons:f.use_smooth=True
reduce(body,[1,.53,.24,.099][level])
# Keep the small hoof shells separate during simplification so global
# error metrics cannot collapse them into single triangles.
import bmesh
hooves=trim.copy();hooves.data=trim.data.copy();s.collection.objects.link(hooves)
for o in (hooves,trim):
    bm=bmesh.new();bm.from_mesh(o.data)
    cut=[v for v in bm.verts if (v.co.z>.3)==(o==hooves)]
    bmesh.ops.delete(bm,geom=cut,context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
reduce(hooves,[.86,.69,.55,.45][level])
reduce(trim,[.60,.29,.128,.061][level])
select(trim,hooves);b.ops.object.join()
def mat(name,color,rough):
    m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs[0].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough
    return m
coat=mat('Bay coat',(.118,.029,.011),.47)
body.data.materials.append(coat)
n=coat.node_tree.nodes;l=coat.node_tree.links.new;p=n.get('Principled BSDF')
def image(name,y):
    i=n.new('ShaderNodeTexImage');i.location=(-800,y)
    i.image=b.data.images.load(str(Path('textures',str(2048>>level),name+'.png').resolve()))
    if name!='BaseColor':i.image.colorspace_settings.name='Non-Color'
    i.image.pack()
    return i.outputs[0]
l(image('BaseColor',340),p.inputs[0])
sep=n.new('ShaderNodeSeparateColor');sep.location=(-415,10)
l(image('ORM',10),sep.inputs[0]);l(sep.outputs[1],p.inputs['Roughness']);l(sep.outputs[2],p.inputs['Metallic'])
bump=n.new('ShaderNodeNormalMap');bump.location=(-410,-320);l(image('Normal',-310),bump.inputs['Color']);l(bump.outputs[0],p.inputs['Normal'])
# Rebuild locks as tapered triangular bundles. Source tone affects the bundle thickness.
hairmat=mat('Espresso',(.009,.005,.003),.48)
def locks(name,step,skip,radius):
    a=np.load(name+'.npz')
    pts=np.split(a['coords'].reshape(-1,3),np.cumsum(a['sizes'])[:-1])
    verts=[];faces=[]
    for i in range(0,len(pts),step):
        path=pts[i]
        path=np.vstack((path[:-1:skip],path[-1]))
        tangent=np.gradient(path,axis=0)
        u=np.cross(tangent,[0,1,0]);u/=np.maximum(1.e-7,np.linalg.norm(u,axis=1)[:,None])
        v=np.cross(tangent,u);v/=np.maximum(1.e-7,np.linalg.norm(v,axis=1)[:,None])
        for j,pt in enumerate(path):
            r=radius*(.9+.07*a['tones'][i])*(1-.959*(j/(len(path)-1))**2)
            if name=='mane' and a['sizes'][i]>16:r*=.64
            start=len(verts)
            for k in range(3):
                ang=k*tau/3+i
                verts.append(pt+r*(u[j]*cos(ang)+v[j]*sin(ang)))
                if j:
                    h=start+k;w=start+(k+1)%3
                    faces.append((h-3,w-3,w,h))
    mesh=b.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=b.data.objects.new(name.title(),mesh);s.collection.objects.link(obj);mesh.materials.append(hairmat)
    for f in mesh.polygons:f.use_smooth=True
    return obj
mane=locks('mane',[8,16,32,62][level],[2,3,4,5][level],[.0084,.012,.017,.024][level])
tail=locks('tail',[10,20,37,63][level],[2,3,4,5][level],[.014,.018,.026,.034][level])
for material in trim.data.materials:
    if material is None:continue
    sh=material.node_tree.nodes.get('Principled BSDF')
    if sh:
        for edge in list(sh.inputs['Normal'].links):material.node_tree.links.remove(edge)
    if material.name=='Horn':material.diffuse_color=(.055,.042,.032,1)
# Rest hierarchies and binding landmarks.
arm=b.data.armatures.new('Equine');rig=b.data.objects.new('Bay',arm);s.collection.objects.link(rig)
select(rig);b.ops.object.mode_set(mode='EDIT')
bones={};parents={}
def bone(name,h,t,parent=None):
    q=arm.edit_bones.new(name);q.head=h;q.tail=t
    if parent:q.parent=arm.edit_bones[parent]
    bones[name]=(V(h),V(t));parents[name]=parent
bone('Root',(0,0,0),(0,0,.28))
bone('Spine',(-.46,0,1.26),(.32,0,1.31),'Root')
bone('Pelvis',(-.46,0,1.26),(-.90,0,1.41),'Spine')
bone('Chest',(.32,0,1.31),(.644,0,1.415),'Spine')
bone('Neck',(.644,0,1.415),(.958,0,1.816),'Chest')
bone('Crest',(.958,0,1.816),(1.224,0,2.115),'Neck')
bone('Head',(1.224,0,2.115),(1.55,0,1.635),'Crest')
bone('Jaw',(1.225,0,1.907),(1.47,0,1.59),'Head')
for i,(h,t) in enumerate(zip([(-.884,0,1.44),(-1.062,0,1.14),(-1.11,0,.781)], [(-1.062,0,1.14),(-1.11,0,.781),(-1.21,0,.21)])):
    bone('Tail'+str(i),h,t,'Pelvis' if i==0 else 'Tail'+str(i-1))
legs=[]
for sign,side in [(-1,'R'),(1,'L')]:
    bone('Ear.'+side,(1.21,sign*.08,2.154),(1.22,sign*.11,2.35),'Head')
    for front in (True,False):
        y=sign*(.174 if front else .181)
        suffix=('.Front.' if front else '.Hind.')+side
        joints=([(.529,1.39),(.61,.938),(.67,.529),(.659,.17),(.718,.06),(.815,.018)] if front else
                [(-.714,1.388),(-.58,.908),(-.799,.51),(-.74,.172),(-.688,.06),(-.59,.018)])
        names=[part+suffix for part in ['Shoulder' if front else 'Thigh','Forearm' if front else 'Gaskin','Cannon','Pastern','Hoof']]
        parent='Chest' if front else 'Pelvis'
        for k,name in enumerate(names):
            bone(name,*[(xx,y,zz) for xx,zz in joints[k:k+2]],parent)
            parent=name
        muscle=('Pectoral.' if front else 'Haunch.')+side
        bone(muscle,(.66 if front else -.72,y,1.235),(.72 if front else -.76,y,1.08),names[0])
        legs.append((front,sign,names))
b.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=False;arm.display_type='STICK'
def fade(v):
    a=np.clip(v,0,1);return a*a*(3-2*a)
def bind(o):
    buf=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',buf)
    x,y,z=buf.reshape(-1,3).T
    weights={name:np.zeros_like(x) for name in bones}
    def overlay(name,mask):
        for key in weights:weights[key]*=1-mask
        weights[name]+=mask
    weights['Spine'][:]=1
    if o==tail:
        overlay('Tail0',1.)
        overlay('Tail1',fade((1.32-z)/.34))
        overlay('Tail2',fade((.99-z)/.40))
    else:
        overlay('Pelvis',fade((-.14-x)/.52))
        overlay('Chest',fade((x-.05)/.5))
        path=.57*(x-.644)+.82*(z-1.415)
        overlay('Neck',fade((path+.085)/.35)*fade((x-.42)/.32))
        overlay('Crest',fade((path-.27)/.43))
        overlay('Head',fade((x-1.04-.16*(z-1.93))/.185)*fade((x-1.016)/.153)*fade((z-1.415)/.195))
        if o==trim:overlay('Head',(z>1.38).astype('f'))
        overlay('Jaw',fade((1.725-z)/.10)*fade((x-1.27)/.154)*fade((1.548-x)/.061))
        for side,sign in [('R',-1),('L',1)]:
            if o!=mane:overlay('Ear.'+side,fade((z-2.153)/.068)*(y*sign>0))
        for front,side,chain in legs:
            flag=(y*side>0)&((x>0) if front else (x<0))
            leg=flag*fade((1.455-z)/.45)*np.maximum(fade((abs(x)-.315)/.30)*fade((abs(y)-.045)/.113),fade((.977-z)/.19)*fade((abs(x)-.32)/.17))
            overlay(chain[0],leg)
            muscle=('Pectoral.' if front else 'Haunch.')+('L' if side>0 else 'R')
            mass=np.exp(-((x-(.66 if front else -.72))/.173)**2-((z-1.238)/.187)**2)
            overlay(muscle,.79*flag*mass*fade((abs(y)-.12)/.126))
            for name,top,span in zip(chain[1:],[1.065,.625,.228,.128],[.236,.19,.112,.042]):
                overlay(name,leg*fade((top-z)/span))
            if o==trim:overlay(chain[-1],flag*(z<.12))
    W=np.array(list(weights.values())).T
    if o==body:
        edges=np.empty(len(o.data.edges)*2,'i');o.data.edges.foreach_get('vertices',edges)
        a,c=edges.reshape(-1,2).T
        degree=np.maximum(1,np.bincount(np.r_[a,c],minlength=len(W)))
        for rep in range([5,3,2,1][level]):
            total=np.zeros_like(W)
            np.add.at(total,a,W[c]);np.add.at(total,c,W[a])
            mix=.48*fade((z-.12)/.13)*fade((1.97-z)/.32)
            W+=(total/degree[:,None]-W)*mix[:,None]
    W[W<.0008]=0
    ix=np.argsort(-W,axis=1)[:,4:];np.put_along_axis(W,ix,0,axis=1)
    W/=W.sum(axis=1)[:,None]
    for name,w in zip(weights,W.T):
        g=o.vertex_groups.new(name=name)
        for idx in np.flatnonzero(w):g.add([int(idx)],float(w[idx]),'REPLACE')
    mod=o.modifiers.new('Equine','ARMATURE');mod.object=rig;o.parent=rig
for o in (body,trim,mane,tail):bind(o)
print('Bound',level,flush=True)
# A pose is expressed first as world-space deformation matrices. Convert to
# parent-local keys for portable FK editing and standard linear skinning.
def tr(v):return M.Translation(v)
def ry(a):return M.Rotation(a,4,'Y')
def rx(a):return M.Rotation(a,4,'X')
def rz(a):return M.Rotation(a,4,'Z')
def around(h,r):return tr(h)@r@tr(-h)
def pivot(name):return bones[name][0]
def lerp(x):return max(0,min(x,1))
def ease(x):
    h=lerp(x);return h*h*(3-2*h)
def align(name,point,end):
    h,t=bones[name]
    a=t-h;c=end-point
    return tr(point)@a.rotation_difference(c).to_matrix().to_4x4()@tr(-h)
# duration in samples, advance per cycle, grounded fraction, peak lift
clips={'Idle':(90,0,1,0),'Walk':(40,1.24,.64,.138),'Trot':(26,2.12,.416,.221),
       'Canter':(23,2.84,.323,.295),'Gallop':(20,3.60,.25,.375),'Jump':(42,0,1,0),'Graze':(135,0,1,0)}
def solve(clip,j):
    frames,length,stance,clear=clips[clip]
    u=(j%frames)/frames;g=tau*u
    graze=(ease(u/.265)*ease((1-u)/.275)) if clip=='Graze' else 0
    jump=clip=='Jump'
    flight=max(0,1-((u-.5)/.319)**2) if jump else 0
    tuck=(ease((u-.16)/.24)*ease((.84-u)/.25)) if jump else 0
    squat=.134*(math.exp(-((u-.145)/.065)**2)+math.exp(-((u-.855)/.065)**2)) if jump else 0
    if clip in ['Gallop','Canter']:
        bob=.009+.057*cos(g+.48);pitch=.055*sin(g-.5)
    elif length:
        bob=(.021 if clip=='Walk' else .042)*cos(2*g+.2);pitch=.017*sin(2*g)
    else:
        bob=.005*sin(2*g)-.12*graze+.584*flight-squat;pitch=.018*sin(g)-.141*graze+.20*tuck*sin(g)
    D={'Root':M.Identity(4)}
    spine=tr((0,.012*sin(g),bob))@around(pivot('Spine'),ry(-pitch*.58))
    D['Spine']=spine
    D['Pelvis']=spine@around(pivot('Pelvis'),rx(.024*sin(g))@ry(.022*sin(g*2)))
    D['Chest']=spine@around(pivot('Chest'),ry(-pitch*.42)@rx(.023*sin(g+.13)))
    wave=.032*sin((2 if clip in ('Walk','Trot') else 1)*g)
    lean=.105 if clip in ['Gallop','Canter'] else .022
    D['Neck']=D['Chest']@around(pivot('Neck'),ry(.052+lean+wave+graze*1.19)@rz(.029*sin(g)))
    D['Crest']=D['Neck']@around(pivot('Crest'),ry(.041+.024*cos(2*g)+.27*graze))
    nod=.046*sin(g+.32) if length else .037*cos(g)
    D['Head']=D['Crest']@around(pivot('Head'),ry(-.315-lean+nod-1.04*graze)@rz(.044*sin(g)))
    D['Jaw']=D['Head']@around(pivot('Jaw'),ry(.046*graze*(.5+.5*sin(9*g))))
    for k,side in enumerate(['L','R']):
        name='Ear.'+side
        D[name]=D['Head']@around(pivot(name),rx(.115*sin(g+2*k))@ry(-.11+.181*cos(2*g+k)))
    for k in range(3):
        name='Tail'+str(k)
        D[name]=(D['Pelvis'] if not k else D['Tail'+str(k-1)])@around(pivot(name),rx(.165*sin(g-.78*k))@ry(length*(.107 if k==0 else .042)+.065*cos(2*g-.8*k)+.094*tuck))
    for front,side,chain in legs:
        hip,upper,lower,pastern,foot=chain
        if clip=='Walk':phase=.25*front+.5*(side>0)
        elif clip=='Trot':phase=.5*((side>0)!=front)
        elif clip=='Canter':phase=.28*front+.28*(side>0)
        else:phase=.4*front+.15*(side>0)
        phase_t=(u-phase)%1
        h=lerp((phase_t-stance)/(1-stance)) if length else 0
        lift=sin(pi*h)**2
        dx=length*(stance*.5-phase_t+ease(h))
        if clip in ('Canter','Gallop'):dx+=.046*side
        dz=clear*lift*(1 if front else .88)
        heel=(.7 if clip=="Walk" else 1)*lift*(.97*cos(pi*h)+(.47 if front else .33))
        if jump:
            dx=tuck*(-.14 if front else -.295)+.11*tuck*sin(g+pi)
            dz=.584*flight+tuck*(.355 if front else .211)
            heel=tuck*(1.06 if front else .53)
        foot_shift=V((dx,side*.021*lift,dz))
        D[foot]=tr(foot_shift)@around(pivot(foot),ry(heel))
        D[pastern]=D[foot]
        ankle=D[foot]@pivot(pastern)
        parent=D[parents[hip]]
        top=parent@pivot(hip)
        elbow=parent@pivot(upper)
        elbow.x+=dx*.37+(.015 if front else .085)*lift
        elbow.z+=.052*lift+.113*tuck
        if front:
            elbow.z+=.201*graze
            elbow.x-=.10*graze
        else:
            elbow.z+=.064*graze
        # Two-segment IK in the sagittal plane. Keep the hoof target fixed.
        line=ankle-elbow
        a=(pivot(lower)-pivot(upper)).length
        c=(pivot(pastern)-pivot(lower)).length
        dist=line.length
        if dist>a+c-.002:
            elbow+=line.normalized()*(dist-a-c+.002)
            line=ankle-elbow;dist=line.length
        alpha=(dist*dist+a*a-c*c)/(2*dist)
        lateral=V((-line.z,0,line.x)).normalized()*(1 if front else -1)
        knee=elbow+line.normalized()*alpha+lateral*sqrt(max(0,a*a-alpha*alpha))
        D[hip]=align(hip,top,elbow)
        muscle=('Pectoral.' if front else 'Haunch.')+('L' if side>0 else 'R')
        tension=.021*sin(tau*phase_t)*min(length,1)+.019*tuck+.004*sin(2*g)
        D[muscle]=tr((0,side*tension,.34*tension))@D[hip]
        D[upper]=align(upper,elbow,knee)
        D[lower]=align(lower,knee,ankle)
    return D
rig.animation_data_create()
rest={k:arm.bones[k].matrix_local.copy() for k in bones}
for clip,(frames,*_) in clips.items():
    action=b.data.actions.new(clip);action.use_fake_user=True
    rig.animation_data.action=action
    keys={name:[] for name in bones}
    for j in range(frames+1):
        poses=solve(clip,j)
        for name in bones:
            parent=parents[name]
            local=rest[name].inverted()@(poses[parent].inverted() if parent else M.Identity(4))@poses[name]@rest[name]
            loc,q,_=local.decompose()
            if keys[name] and q.dot(keys[name][-1][1])<0:q.negate()
            keys[name].append((loc,q))
    for name in bones:
        for channel,(prop,width) in enumerate([('location',3),('rotation_quaternion',4)]):
            for idx in range(width):
                curve=action.fcurves.new('pose.bones["%s"].%s'%(name,prop),index=idx,action_group=name)
                curve.keyframe_points.add(frames+1)
                curve.keyframe_points.foreach_set('co',np.array([(j+1,row[channel][idx]) for j,row in enumerate(keys[name])],'f').ravel())
                for point in curve.keyframe_points:point.interpolation='LINEAR'
                curve.update()
    print('Baked',clip,flush=True)
rig.animation_data.action=b.data.actions['Gallop']
s.frame_start=1;s.frame_end=20;s.frame_set(8)
for o in (body,trim,mane,tail):
    for slot in o.material_slots:
        if slot.material:slot.material.use_backface_culling=False
select(rig,body,trim,mane,tail)
# Preserve source HDR only in the editable master.
b.ops.outliner.orphans_purge(do_recursive=True)
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.region_3d.view_perspective='ORTHO';v.region_3d.view_location=(.13,0,1.12);v.region_3d.view_distance=4
        v.region_3d.view_rotation=V((-.45,1,-.12)).to_track_quat('-Z','Y')
        v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
if level==0:
    d=b.data.cameras.new('Review');cam=b.data.objects.new('Review',d);s.collection.objects.link(cam)
    cam.location=(3,-8,1.61);cam.rotation_euler=(V((.18,0,1.08))-cam.location).to_track_quat('-Z','Y').to_euler()
    d.lens=68;s.camera=cam
    b.data.texts.new('START HERE').write('Bay V | Envarel 3D Lab | original assets CC BY 4.0\nSelect Bay and use the Action Editor to choose clips. Set the playback range to 1 through the end key minus one. Locomotion is in place. See Readme.txt for speed and jump timing.\n')
    b.ops.wm.save_as_mainfile(filepath=str(Path('Bay-V.blend').resolve()),compress=True)
b.ops.export_scene.gltf(filepath=str(Path('Bay-LOD%d.glb'%level).resolve()),use_selection=True,export_format='GLB',export_tangents=True,export_vertex_color='NONE',export_animations=True,export_frame_range=False,export_animation_mode='ACTIONS',export_force_sampling=True,export_optimize_animation_size=True,export_skins=True,export_all_influences=False,export_yup=True)
if level==0:
    texture_dir=Path('textures/2048').resolve()
    for i in b.data.images:
        if i.name in ('BaseColor.png','Normal.png','ORM.png'):i.filepath=str(texture_dir/i.name)
    # FBX supports a single grayscale roughness image, separate from GLB's packed G channel.
    l(image('Roughness',-640),p.inputs['Roughness'])
    b.ops.export_scene.fbx(filepath=str(Path('Bay.fbx').resolve()),use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,path_mode='COPY',embed_textures=True)

# glTF expects skinned mesh nodes at scene level. Only lift through the
# unanimated identity armature container. Joint transforms remain untouched.
import json,struct
path=Path('Bay-LOD%d.glb'%level)
raw=path.read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
doc=json.loads(raw[20:20+size])
scene=doc['scenes'][0]
idx=scene['nodes'][0]
parent=doc['nodes'][idx]
assert set(parent)=={'name','children'} and parent['name']=='Bay'
assert not any(c['target']['node']==idx for a in doc['animations'] for c in a['channels'])
for child in list(parent['children']):
    if 'skin' in doc['nodes'][child]:
        parent['children'].remove(child)
        scene['nodes'].append(child)
doc['asset']['copyright']='Envarel 3D Lab | CC BY 4.0 | https://github.com/envarel/3d-lab'
js=json.dumps(doc,separators=(',',':')).encode()
js+=b' '*(-len(js)%4)
binary=raw[20+size:]
path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(js)+len(binary),len(js),b'JSON')+js+binary)

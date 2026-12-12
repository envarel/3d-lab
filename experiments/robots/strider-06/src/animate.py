exec(compile(open('build.py').read(),'build.py','exec'))
exec(compile(open('studio.py').read(),'studio.py','exec'))
tr=M.Translation
clips={'Showcase':360,'Idle':150,'Survey':132,'Walk':36,'Hustle':23,'Reverse':42,'Strafe.L':42,'Strafe.R':42,'Turn.L':45,'Turn.R':45,'Compress':96,'Wave':114,'Reach.L':102,'Reach.R':102,'Grasp':78,'Standby':135,'Walk.Travel':144}
rig.animation_data_create()
rest={k:data.bones[k].matrix_local.copy() for k in parents}
peak=[];preview=[]
def ease(x):
    x=max(0,min(x,1));return x*x*(3-2*x)
def pulse(t,a,c,d,e):return ease((t-a)/(c-a))*ease((e-t)/(e-d))
def solve(clip,j,n):
    u=j/n;g=tau*u;t=j/30
    yaw=.13*sin(g);pitch=.054*sin(2*g);swing=.036*sin(g);squat=wave=reach=grasp=off=0
    move=0;dx=dy=spin=0;phase=u;rise=54;side=1;travel=0
    if clip=='Showcase':
        move=pulse(t,2,2.6,5.7,6.25);phase=(t-2)/1.05;dy=-175
        squat=pulse(t,5.95,6.59,6.85,7.42)
        reach=pulse(t,7.1,7.93,8.82,9.51)
        grasp=pulse(t,7.9,8.32,8.59,9)
        wave=pulse(t,9.22,10.04,11.14,12)
        yaw=.66*pulse(t,0,.67,.89,1.76)-.53*pulse(t,1.01,1.79,1.9,2.63)+.49*reach+.19*wave
        pitch=.21*reach+.16*squat-.105*wave
        swing=.32*sin(g*3)*pulse(t,0,.7,1.79,2.45)+.18*reach
    elif clip=='Survey':
        yaw=.82*sin(g);swing=.39*sin(g-.26);pitch=.18*sin(2*g)
    elif clip=='Compress':squat=pulse(u,0,.36,.57,1)
    elif clip=='Standby':off=squat=pulse(u,0,.32,.7,1)
    elif clip=='Wave':wave=pulse(u,0,.28,.73,1);yaw=.26*wave
    elif clip.startswith('Reach') or clip=='Grasp':
        reach=pulse(u,0,.29,.72,1);grasp=pulse(u,.3,.43,.59,.75)
        side=0 if clip=='Grasp' else (1 if clip.endswith('L') else -1)
        yaw=side*.48*reach;pitch=.23*reach
    elif clip!='Idle':
        move=1
        if clip=='Walk.Travel':phase=4*u;travel=-170*phase
        if clip.startswith('Walk'):dy=-170
        elif clip=='Hustle':dy=-223;rise=69
        elif clip=='Reverse':dy=146
        elif clip.startswith('Strafe'):dx=143 if clip.endswith('L') else -143
        else:spin=.39 if clip.endswith('L') else -.39
    f=phase*tau
    D={'Travel':T(0,travel,0)}
    D['Chassis']=D['Travel']@T(move*7*sin(f),0,-78*squat+move*(6*sin(2*f)-5))
    def apply(key,m):D[key]=D[parents[key]]@about(orig[key],m)
    apply(waist,rot(swing*(1-move)+move*(.08*sin(f)+.58*spin)))
    apply(body,X(.03*(1-cos(2*g))+.18*off+.09*squat+move*(.082+.028*sin(2*f)))@Y(.027*move*sin(f)))
    apply(head,rot(yaw*(1-move)+move*(.035*sin(f)+.77*spin))@X(pitch*(1-move)+.31*off-.06*move)@Y(-.07*sin(2*g)))
    for k,arm,fore,hand,fingers in arms:
        w=wave if k==1 else 0;d=reach if side in (k,0) else 0
        apply(arm,Y(-k*(.17*w+.13*squat+.055*move))@X(-.97*w-.59*d-.14*squat+.24*k*move*sin(f)+.029*sin(g)))
        apply(fore,X(-1.69*w-.72*d-.39*squat-.24*move-.13*k*move*cos(f)-.056*(1-cos(2*g)))@Y(k*(.17*d+.25*w)))
        apply(hand,Y(k*(.34*w*sin(12*t)+.09*move*cos(f)))@rot(k*(.62*w-.26*d))@X(.13*d))
        for i,chain in enumerate(fingers):
            for a,key in enumerate(chain):
                curl=(.78,.945,.62)[a]*(grasp*d+.39*off+.23*move+.08*(1-cos(2*g+i*.32)))-(.14,.27,.3)[a]*(d+w)
                if i==4:curl*=-.48
                apply(key,rot(.73*k)@Y(k*curl)@X(.049*(i-1.5)*w if not a and i<4 else 0)@rot(-.73*k))
    for i,(L,p,q,r,t0,names,jack,shoe) in enumerate(legs):
        hip,link,shin,foot,pump,rod=names
        a=(phase+.5*(i%2))%1;stance=.59;h=max(0,(a-stance)/(1-stance))
        step=move*(stance*.5-a+ease(h))
        P=D['Chassis']@(L@p)
        U=D['Travel']@(rot(spin*step)@(L@t0))+V((dx*step,dy*step,rise*move*sin(pi*h)**2))
        axis=U-P;axis.z=0;axis.normalize();cross=V((-axis.y,axis.x,0))
        theta=atan2(q.z-p.z,q.x-p.x)+squat*.39+.17*move*sin(pi*h)**2
        Q=P+(q-p).length*(axis*cos(theta)+V(Z)*sin(theta))
        line=U-Q;dist=line.length;b1=(r-q).length;b2=(t0-r).length
        assert abs(b1-b2)<dist<b1+b2,(clip,i,j,dist)
        along=(dist**2+b1*b1-b2*b2)/(2*dist)
        K=Q+line.normalized()*along+line.cross(cross).normalized()*sqrt(b1**2-along**2)
        for key,v0,v1,n0,n1 in [(hip,p,q,P,Q),(link,q,r,Q,K),(shin,r,t0,K,U)]:
            D[key]=frame(n0,n1,cross)@(L@frame(v0,v1)).inverted()
        D[foot]=tr(U)@rot(spin*step)@tr(-(L@t0))
        ja=D[link]@(L@jack);sh=D[foot]@(L@shoe)
        peak.append((sh-ja).length)
        R=(L.to_3x3()@(shoe-jack)).rotation_difference(sh-ja).to_matrix().to_4x4()
        D[pump]=tr(ja)@R@tr(-(L@jack));D[rod]=tr(sh)@R@tr(-(L@shoe))
    for mat in D.values():mat.translation*=S
    return D
for clip,n in clips.items():
    action=b.data.actions.new(clip);action.use_fake_user=True
    rig.animation_data.action=action;keys={key:[] for key in parents}
    for j in range(n+1):
        poses=solve(clip,j,n)
        if clip=='Showcase':preview.append([tuple(poses[key]) for key in parents])
        for key,parent in parents.items():
            local=rest[key].inverted()@(poses[parent].inverted() if parent else I)@poses[key]@rest[key]
            loc,q,_=local.decompose()
            if keys[key] and q.dot(keys[key][-1][1])<0:q.negate()
            keys[key].append((loc,q))
    for key in parents:
        for ch,(prop,width) in enumerate([('location',3),('rotation_quaternion',4)]):
            for idx in range(width):
                vals=np.array([row[ch][idx] for row in keys[key]],'f')
                if np.ptp(vals)<.00001:vals=np.array([round(float(vals[0]),5)],'f')
                curve=action.fcurves.new('pose.bones["%s"].%s'%(key,prop),index=idx,action_group=key)
                curve.keyframe_points.add(len(vals))
                curve.keyframe_points.foreach_set('co',np.column_stack((np.arange(1,len(vals)+1),vals)).astype('f').ravel())
                for point in curve.keyframe_points:point.interpolation='LINEAR'
                curve.update()
    print(clip,n,flush=True)
print('Cylinder range',min(peak),max(peak),flush=True)
s.render.fps=30;s.frame_start=1;s.frame_end=360
rig.animation_data.action=b.data.actions['Showcase'];s.frame_set(1)
cam.data.ortho_scale=6.1;cam.location.z+=.14
for idx,title in [(1,'Observe'),(61,'Tripod'),(182,'Compress'),(215,'Manipulate'),(282,'Salute')]:s.timeline_markers.new(title,frame=idx)
b.ops.object.select_all(action='DESELECT');rig.select_set(True);model.select_set(True);b.context.view_layer.objects.active=rig
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.shading.show_cavity=True
s.render.filepath='//frames/06_'
b.ops.wm.save_as_mainfile(filepath=str(dest/'Strider06.blend'),compress=True)
mesh=model.data;mesh.calc_loop_triangles()
indices=np.empty(len(mesh.loop_triangles)*3,'i');mesh.loop_triangles.foreach_get('loops',indices)
nm=np.empty(len(mesh.loops)*3,'f');mesh.corner_normals.foreach_get('vector',nm)
ids=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',ids)
vs=np.array([(*v.co,list(parents).index(model.vertex_groups[v.groups[0].group].name)) for v in mesh.vertices],'f')
mi=np.empty(len(mesh.loop_triangles),'i');mesh.loop_triangles.foreach_get('material_index',mi)
np.savez('finalmotion.npz',indices=indices,nm=nm,ids=ids,vs=vs,mi=mi,mats=np.array([(*m.diffuse_color[:3],m.metallic,m.roughness) for m in mats],'f'),poses=np.array(preview,'f'))
for m in mats:
    tree=m.node_tree
    for pin in tree.nodes['Principled BSDF'].inputs:
        for lk in list(pin.links):tree.links.remove(lk)
    m.use_backface_culling=True
b.ops.export_scene.gltf(filepath=str(dest/'Strider06.glb'),use_selection=True,export_animation_mode='ACTIONS',export_frame_range=False,export_skins=True,export_force_sampling=True,export_optimize_animation_size=True,export_all_influences=False)
# Keep the skinned mesh at scene root for glTF clients.
import json,struct
path=dest/'Strider06.glb'
raw=path.read_bytes()
size=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+size])
for idx,node in enumerate(doc['nodes']):
    if 'skin' not in node:continue
    for par in doc['nodes']:
        if idx in par.get('children',[]):
            assert not any(a in par for a in ('translation','rotation','scale','matrix'))
            par['children'].remove(idx)
            doc['scenes'][0]['nodes'].append(idx)
doc['animations'].sort(key=lambda a:a['name']!='Showcase')
js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
path.write_bytes(raw[:8]+struct.pack('<II',len(raw)-size+len(js),len(js))+raw[16:20]+js+raw[20+size:])

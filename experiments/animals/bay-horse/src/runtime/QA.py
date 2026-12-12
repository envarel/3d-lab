"""Blender round-trip and contact checks, run with the export folder as CWD."""
import bpy as b, numpy as np, json
from pathlib import Path
durations=dict(Idle=90,Walk=40,Trot=26,Canter=23,Gallop=20,Jump=42,Graze=135)
motion={'Walk':(1.24,.64),'Trot':(2.12,.416),'Canter':(2.84,.323),'Gallop':(3.6,.25)}
summary={}
for name in ['Bay-V.blend','Bay.fbx']+['Bay-LOD%d.glb'%i for i in range(4)]:
    path=str(Path(name).resolve())
    b.ops.wm.read_factory_settings(use_empty=True)
    b.context.scene.render.fps=30
    if name.endswith('.glb'):b.ops.import_scene.gltf(filepath=path,disable_bone_shape=True)
    elif name.endswith('.fbx'):b.ops.import_scene.fbx(filepath=path)
    else:b.ops.wm.open_mainfile(filepath=path)
    s=b.context.scene
    rig,=[o for o in s.objects if o.type=='ARMATURE']
    assert len(rig.data.bones)==37
    assert len(b.data.actions)==7
    assert sum(i.size[0]>0 for i in b.data.images if i.source=='FILE')>=3
    assert all(any(i.name.startswith(t) and i.size[0]>0 for i in b.data.images) for t in ['BaseColor','Normal','Roughness' if name.endswith('.fbx') else 'ORM'])
    for o in s.objects:
        if o.type!='MESH':continue
        assert any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)
        assert all(1<=len(v.groups)<=4 and abs(sum(w.weight for w in v.groups)-1)<.0002 for v in o.data.vertices),o.name
    if not rig.animation_data:rig.animation_data_create()
    report={}
    for clip,N in durations.items():
        action,=[a for a in b.data.actions if clip in a.name]
        rig.animation_data.action=action
        start,end=action.frame_range
        assert abs(end-start-N)<.01,(name,clip,start,end)
        feet=[];states=[]
        for j in range(N+1):
            s.frame_set(round(start)+j)
            states.append(np.array([p.matrix[:] for p in rig.pose.bones]))
            feet.append(np.array([(rig.matrix_world@p.matrix).translation[:] for p in rig.pose.bones if p.name.startswith('Hoof.')]))
        assert np.isfinite(states).all() and len(feet[0])==4
        seam=float(np.max(np.abs(states[0]-states[-1])))
        assert seam<.0002,(name,clip,seam)
        assert np.max(np.abs(np.array(states)-states[0]))>.001
        slip=0.
        if clip in motion:
            distance,stance=motion[clip]
            for k,bone in enumerate([p for p in rig.pose.bones if p.name.startswith('Hoof.')]):
                front='Front' in bone.name;left=bone.name.endswith('.L')
                phase={'Walk':.25*front+.5*left,'Trot':.5*(front!=left),'Canter':.28*front+.28*left,'Gallop':.4*front+.15*left}[clip]
                t=(np.arange(N+1)/N-phase)%1
                planted=(t[1:]<=stance+1e-7)&(t[1:]>t[:-1])
                drift=np.diff(np.array(feet)[:,k],axis=0)+[distance/N,0,0]
                slip=max(slip,float(np.max(np.linalg.norm(drift[planted],axis=1))))
            assert slip<.0002,(name,clip,slip)
        report[clip]={'frames':N,'seam':seam,'maxStanceErrorM':slip if clip in motion else None}
    summary[name]=report
    print('VERIFIED',name,flush=True)
Path('Checks.json').write_text(json.dumps(summary,indent=2)+'\n')

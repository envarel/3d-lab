"""Validate evaluated hoof positions, clip boundaries and suspension in Bay IV."""
import bpy
import numpy as np
s=bpy.context.scene
assert (s.frame_start,s.frame_end,s.render.fps)==(1,180,30)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
parts=[next(o for o in s.objects if o.name.startswith('%02d   |'%i) and o.type in ('MESH','CURVE')) for i in range(1,5)]
ob=parts[1]
def coords(d):
    a=np.empty(len(d)*3,'f')
    d.foreach_get('co',a)
    return a.reshape(-1,3)
rest=coords(ob.data.shape_keys.key_blocks[0].data)
feet={}
for side in (-1,1):
    for front in (0,1):
        idx=(rest[:,2]<.002)&(rest[:,1]*side>0)&((rest[:,0]>0)==front)
        assert idx.sum()>=16
        feet[side,front]=(idx,[])
for f in [1,120,*range(121,182)]:
    s.frame_set(f)
    obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    loc=np.asarray(obj.matrix_world.translation)
    expected=(f-1)*.031 if f<=120 else -4.2+(f-121)*.18
    assert abs(loc[0]-expected)<1e-4
    if f<=120:continue
    p=coords(obj.data.vertices)+loc
    assert np.isfinite(p).all()
    for (side,front),(idx,track) in feet.items():
        phase=(f-121-8*front-3*(side>0))%20
        track.append([phase,*p[idx].mean(axis=0),p[idx,2].min()])
    for part in parts:
        weights=np.array([k.value for k in part.data.shape_keys.key_blocks[1:]])
        assert abs(weights.sum()-1)<1e-4
        assert weights[40+(f-121)%20]>.999
suspension=np.ones(60,dtype=bool)
for key,(idx,track) in feet.items():
    t=np.array(track)
    planted=(t[1:,0]<=5)&(t[1:,0]>0)
    slip=np.abs(np.diff(t[:,1:4],axis=0)[planted]).max()
    print(key,'drift',slip,'min',t[:,4].min(),'peak',t[:,4].max())
    assert slip<1e-4 and t[:,4].min()>-.001 and t[:,4].max()>.20
    suspension &= t[:-1,4]>.002
print('Airborne frames',np.where(suspension)[0]+121)
assert suspension.sum()>=6

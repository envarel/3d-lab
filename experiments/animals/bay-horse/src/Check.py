import bpy as b, numpy as np
s=b.context.scene
ob=next(o for o in s.objects if o.type=='MESH' and o.name.startswith('02 '))
assert len([o for o in s.objects if o.type=='CAMERA'])==13
assert all(i.packed_file for i in b.data.images if i.source=='FILE')
assert (s.frame_start,s.frame_end,s.render.fps)==(1,120,30)
s.frame_set(1)
start=s.camera.location.copy()
origin=ob.matrix_world.translation.copy()
baseline=np.array([v.co[:] for v in ob.data.vertices])
feet={}
for side in (-1,1):
 for front in (0,1):
  ids=np.where((baseline[:,2]<.002)&(baseline[:,1]*side>0)&((baseline[:,0]>0)==front))[0]
  feet[side,front]=(ids,[])
for f in range(1,122):
 s.frame_set(f); obj=ob.evaluated_get(b.context.evaluated_depsgraph_get());pos=np.array([v.co[:] for v in obj.data.vertices])+np.array(obj.matrix_world.translation)
 for (side,front),(idx,track) in feet.items():
  phase=round(((f-1)/40-.25*front-.5*(side>0))%1,5)
  track.append([phase,*pos[idx].mean(0),min(pos[idx,2])])
for key,(ids,track) in feet.items():
 t=np.array(track);valid=(t[1:,0]<=.64)&(t[1:,0]>t[:-1,0])
 print('ground',key,len(ids),'max drift',abs(np.diff(t[:,1:4],axis=0)[valid]).max(),'min z',min(t[:,4]),'peak',max(t[:,4]))
 assert abs(np.diff(t[:,1:4],axis=0)[valid]).max()<1e-4
 assert abs(min(t[:,4]))<.002
assert (s.camera.location-start).length<.0001
print('Travel',ob.matrix_world.translation-origin)
assert abs((ob.matrix_world.translation-origin).x-3.72)<.001
print('Checks passed')
import bpy as b,numpy as np
skin=next(o for o in b.context.scene.objects if o.name.startswith('01   |') and o.type=='MESH')
data=skin.data
coords=np.empty(len(data.vertices)*3,'f')
edges=np.empty(len(data.edges)*2,'i')
data.edges.foreach_get('vertices',edges);edges=edges.reshape(-1,2)
def read(key):
 key.data.foreach_get('co',coords)
 return coords.reshape(-1,3).copy()
basis=read(data.shape_keys.key_blocks[0])
mask=(basis[:,0]>1.17)&(basis[:,2]<1.69)
assert basis[mask,2].min()>1.52
print(basis[mask].min(axis=0));assert basis[mask,0].min()>1.28
facial=edges[mask[edges].all(axis=1)]
def lengths(v):
 return np.linalg.norm(v[facial[:,0]]-v[facial[:,1]],axis=1)
rest=lengths(basis)
ratios=np.array([lengths(read(k))/np.maximum(rest,1.e-8) for k in data.shape_keys.key_blocks[1:]])
print('Muzzle edge length scale',ratios.min(),ratios.max())
assert ratios.max()<1.35 and ratios.min()>.65

import bpy,numpy as np,struct
s=bpy.context.scene;s.frame_set(1)
f=open('film/land','wb')
unique={}
for o in s.objects:
 if o.type!='MESH' or o.users_collection[0].name[:2] not in ['20','21','22','23']:continue
 me=o.data
 if me not in unique:
  unique[me]=len(unique)
  me.calc_loop_triangles()
  nv=len(me.vertices);nt=len(me.loop_triangles)
  v=np.empty((nv,3),'f');me.vertices.foreach_get('co',v.ravel())
  n=np.empty_like(v);me.vertices.foreach_get('normal',n.ravel())
  t=np.empty((nt,3),'i');me.loop_triangles.foreach_get('vertices',t.ravel())
  mi=np.empty(nt,'i');me.loop_triangles.foreach_get('material_index',mi)
  a=np.zeros(nv,'f')
  for k in ('beds','rut'):
   if k in me.attributes:me.attributes[k].data.foreach_get('value',a)
  f.write(struct.pack('4i',-1,nv,nt,len(me.materials)))
  for m in me.materials:f.write(struct.pack('i3f',{'Ochre gravel':1,'Iron oxide':2,'Sun split talus':3}.get(m.name.split(' •')[0],0),*m.diffuse_color[:3]))
  np.column_stack([v,n,a]).astype('f').tofile(f);np.column_stack([t,mi]).astype('i').tofile(f)
 f.write(struct.pack('i',unique[me]));np.asarray(o.matrix_world,dtype='f').tofile(f)
f.close()
print(len(unique),s.camera.name,s.camera.data.lens,flush=True)
with open('film/cams','wb') as f:
 for i in range(1,781):
  s.frame_set(i)
  np.asarray(s.camera.matrix_world,dtype='f').tofile(f)

import bpy,numpy as np,struct,os
s=bpy.context.scene;s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
objects=[]
file=open('film/model','wb');file.write(bytes(4));uv=open('film/uv','wb')
for o in sorted(s.objects,key=lambda x:x.name):
 if o.type not in ['MESH','FONT']:continue
 e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles()
 if not len(me.loop_triangles):continue
 m=me.materials[0];v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
 l=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',l)
 normals=np.empty((len(l),3),'f');me.corner_normals.foreach_get('vector',normals.ravel())
 t=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',t.ravel())
 u=np.zeros((len(l),2),'f')
 if m.name.startswith('No22'):me.uv_layers.active.data.foreach_get('uv',u.ravel())
 name=m.name.split(' •')[0]
 if name in ['Sandstone','Shale','Sage']:
  n=np.empty_like(v);me.vertices.foreach_get("normal",n.ravel())
  t=l[t];data=np.column_stack([v,n]);u=np.zeros((len(v),2),'f')
 else:
  data=np.column_stack([v[l],normals,u]);idx,ix=np.unique(data.view('V32').ravel(),return_index=True,return_inverse=True)[1:];data=data[idx,:6];t=ix.ravel()[t];u=u[idx]
 if len(name)>30:name=name[:28]
 file.write(struct.pack('32sII3f',name.encode(),len(data),len(t),*m.diffuse_color[:3]))
 data.astype('f').tofile(file);t.astype('i').tofile(file);u.astype('f').tofile(uv)
 objects.append(o);e.to_mesh_clear()
file.seek(0);file.write(struct.pack('i',len(objects)));file.close();uv.close()
print('objects',len(objects))
root=bpy.data.objects['Path • metres'];f=open('film/frames','wb')
for j in range(780):
 s.frame_set(j+1)
 for ob in [root,s.camera]+objects:f.write(np.asarray(ob.matrix_world,dtype='f').tobytes())
f.close()

from math import *
import csv
L=1.47447;ft=.93599;rt=.93091;R0=.4699
def step(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*t*(10-15*t+6*t*t)
def centre(x):return 1.52*step(0,29,x)-2.8*step(61,94,x)+2.7*step(134,174,x)
def ramp(x,w):
 if x<-w:return 0
 if x>w:return x
 return .25/w*(x+w)**2
def crest(x,start,peak,end,h):
 return h*((ramp(x-start,6)-ramp(x-peak,1.65))/(peak-start)-(ramp(x-peak,1.65)-ramp(x-end,7))/(end-peak))
def road(x,y):
 a=y-centre(x)
 z=4.7*step(1,32,x)+crest(x,32,46,70,2.24)+3.45*step(65,95,x)+crest(x,95,112,144,3.15)-5.6*step(150,191,x)
 z+=.013*sin(1.6*x+.88*y)+.005*sin(x*3.4-.8*y)
 z*=1 if x>8 else step(1,8,x)
 z+=.13*sin(.89*x+1.38*a)*step(5,10,x)*(1-step(20,27,x))
 z+=.075*sin(1.02*x-1.4*a)*step(66,70,x)*(1-step(82,90,x))
 z+=.083*sin(.91*x+.83*a)*step(140,147,x)*(1-step(163,171,x))
 z+=step(2.25,6,abs(a))*(.65+.33*sin(x*.9+y)+.52*sin(x*.36-.8*y)+.36*sin(y*2.46+1.255*x))
 return z
import bpy,os,random as rng,numpy as np,bmesh
from mathutils import Vector as V,noise
from functools import lru_cache
rng.seed(33);R=rng.uniform;pick=rng.choice
s=bpy.context.scene
def group(n):
 global col
 col=bpy.data.collections.new(n)
 for sc in bpy.data.scenes:sc.collection.children.link(col)
def obj(n,d):
 o=bpy.data.objects.new(n,d);col.objects.link(o);return o
def geom(n,v,f,material,smooth=False):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update();d.materials.append(material)
 if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 return obj(n,d)
def grid(n,xyz,m,wrap=False):
 rows,cols,_=xyz.shape
 a=np.arange(rows*cols,dtype='i').reshape(rows,cols)[:-1]
 b=np.roll(a,-1,axis=1)
 if not wrap:a,b=a[:,:-1],b[:,:-1]
 faces=np.stack([a,b,b+cols,a+cols],axis=-1).astype('i').reshape(-1,4)
 d=bpy.data.meshes.new(n);d.vertices.add(rows*cols);d.vertices.foreach_set('co',xyz.astype('f').ravel())
 d.loops.add(faces.size);d.loops.foreach_set('vertex_index',faces.ravel())
 d.polygons.add(len(faces));d.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype='i'))
 d.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));d.update(calc_edges=True);d.materials.append(m)
 return obj(n,d)
@lru_cache(None)
def image(n):
 im=bpy.data.images.load(os.path.abspath(n));im.pack()
 if 'height' in n:im.colorspace_settings.name='Non-Color'
 return im
def node(k,x=0,y=0):
 a=nt.nodes.new('ShaderNode'+k);a.location=(x,y);return a
def link(x,y):nt.links.new(x,y)
def base(n,c,r=.84):
 global nt
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;nt=m.node_tree
 b=nt.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.location=(490,0);nt.nodes['Material Output'].location=(1190,0);return m,b
def haze(b):
 camera=node('CameraData',450,420);a=node('MapRange',685,420)
 link(camera.outputs['View Distance'],a.inputs[0]);a.inputs[1].default_value=10;a.inputs[2].default_value=197;a.inputs[4].default_value=.87
 mix=node('MixShader',940,100);e=node('Emission',660.155);e.inputs[0].default_value=(.435,.48,.56,1)
 link(a.outputs[0],mix.inputs[0]);link(b.outputs[0],mix.inputs[1]);link(e.outputs[0],mix.inputs[2]);link(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
def soil(n,tex,scale,tint,depth,kind):
 m,b=base(n,[p*.28 for p in tint])
 p=node('NewGeometry',-1250,10);scalev=node('VectorMath',-1020,10);scalev.operation='MULTIPLY';scalev.inputs[1].default_value=scale;link(p.outputs[0],scalev.inputs[0])
 def bitmap(f,y):
  t=node('TexImage',-790,y);t.image=image(f+'.jpg');t.projection='BOX';t.projection_blend=.33;link(scalev.outputs[0],t.inputs[0]);return t.outputs[0]
 color=bitmap(tex,200);h=bitmap(tex+'-height',-230)
 mult=node('MixRGB',-431,180);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=(*tint,1);link(color,mult.inputs[1])
 col=mult.outputs[0]
 if kind:
  mark=node('Attribute',-465,540);mark.attribute_name=kind
  tint2=node('MixRGB',-43,250);tint2.blend_type='MULTIPLY';tint2.inputs[2].default_value=(.53,.413,.35,1) if kind=='beds' else (.57,.61,.69,1)
  link(mark.outputs['Fac'],tint2.inputs[0]);link(col,tint2.inputs[1]);col=tint2.outputs[0]
 bump=node('Bump',50,-190);bump.inputs[0].default_value=.65;bump.inputs[1].default_value=depth;link(h,bump.inputs['Height']);link(bump.outputs[0],b.inputs['Normal']);link(col,b.inputs[0]);haze(b);m.cycles.emission_sampling="NONE";return m
def attr(o,name,a):
 d=o.data.attributes.new(name,'FLOAT','POINT');d.data.foreach_set('value',np.asarray(a,dtype='f').ravel())
for o in list(bpy.data.collections['14  |  Test track'].objects):
 if o.name.startswith(('Sandstone','Sage','Shale')):bpy.data.objects.remove(o,do_unlink=True)
group('20  |  Dry wash and double track')
ground=soil('Ochre gravel','rocky_trail_02',(.23,.23,.23),(1.18,1.07,.94),.036,'rut')
rock=soil('Iron oxide • eroded faces','rock_face_03',(.24,.24,.34),(1.29,.86,.61),.25,'beds')
peb=soil('Sun split talus','rock_boulder_dry',(.66,.66,.66),(.68,.54,.435),.044,None)
def height(x,y):
 a=y-centre(x);u=abs(a)
 z=road(x,y)
 k=step(2.1,6,u)
 z-=k*(.65+.33*sin(x*.9+y)+.52*sin(x*.36-.8*y)+.36*sin(y*2.46+1.255*x))
 z+=step(2,4.9,u)*(.095+.125*sin(.53*x+y)+.064*sin(x*1.01-2.11*y)+.075*noise.noise((2*x,2*y,1)))
 z+=step(3,12,a)*(1.3+.89*sin(x*.24+y*.35)+.35*sin(x*.88-y*.59)+.72*noise.fractal((.25*x,.31*y,6),.89,2,4))
 z+=step(9,49,u)*(sin(x*.061+y*.11)*4+noise.fractal((x*.054,y*.048,9),.82,2,5)*4.6+1.7)
 z+=step(26,93,u)*(1+5*sin(y*.071+x*.073))
 z-=step(2.22,15,-a)*3.8*(1-step(15,33,-a))
 return z
xs=np.r_[np.linspace(-240,-14,93),np.arange(-13,212,.126),np.linspace(212,427,94)]
ys=np.r_[np.linspace(-214,-27,59),np.linspace(-26,-6,27),np.arange(-5.75,5.76,.127),np.linspace(6,26,48),np.linspace(27,214,59)]
# road points
vs=[];rub=[]
for x in xs.tolist():
 c=centre(x);row=[];r=[]
 for a in ys.tolist():
  y=a+c
  z=height(x,y)
  u=abs(abs(a+.038*sin(.9*x))-.93)
  w=(1-step(.125,.29,u))*(.86+.14*sin(6*x+4*y))
  row.append((-x,y,z-.004));r.append(.69*w+.23*(1-step(1.42,2.22,abs(a))))
 vs.append(row);rub.append(r)
o=grid('Wash • 193 m timed section',np.array(vs),ground);attr(o,'rut',rub)
del vs,rub
print('TRACK',flush=True)
group('21  |  Entrada sandstone')
def mesa(x,y,width,r,h,res,n):
 z=height(x,y);a=np.arange(res)*tau/res;f=R(0,20)
 # joints and vertical fluting
 q=2/R(2.8,5.3)
 xx=np.sign(np.cos(a))*abs(np.cos(a))**q; yy=np.sign(np.sin(a))*abs(np.sin(a))**q
 cr=np.array([noise.fractal((3*u,3*v,f),.78,2.17,5) for u,v in zip(xx,yy)])
 cr=.31*cr+.06*np.sin(17*a+f)-.064*abs(np.sin(13*a+f))**22
 rings=[];w=[]
 for t in np.r_[-2.9,-.12,np.linspace(0,1,n),1.006,1.014]:
  b=max(0,t);k=(.74*(1-b)**5+.98-.28*b-.1*step(.94,1,b))
  if t>1:k=.55 if t<1.01 else .013
  band=.015*sin(54*b+f)+.023*sin(15*b+.4)+.009*sin(155*b+f)-.037*abs(sin(12*b+f))**16
  rr=k*(1+cr+band+.023*np.sin(12*a+17*b+f)+.016*np.sin(32*a+49*b+f)+.014*np.sin(43*a+21*b))
  rings.append(np.column_stack([-x+xx*width*rr,y+yy*r*rr,z+h*(t+.017*np.sin(a*5+f)+.036*cr+.071*xx)]))
  w.append([.26+.21*sin(31*b+f)+.46*abs(sin(12*b+f))**10]*res)
 o=grid('Butte',np.array(rings),rock,True);attr(o,'beds',w)
for j in range(31):
 a=tau*j/31
 x=95+R(208,240)*cos(a);y=R(132,176)*sin(a)
 mesa(x,y,R(14,47),R(17,37),R(10,28),62,36)
for i in range(20):
 x=R(-70,254);y=R(56,108)
 mesa(x,y,R(10,26),R(10,19),R(6,16),82,56)
for x,y,w,r,h in [(-6,28,14,7,9),(23,45,9,9,23),(43,28,7,5,11),(76,31,12,9,16),(93,27,6,5,8),(132,38,10,6,15),(155,31,6,8,13),(189,28,16,7,13),(213,41,14,9,18),(228,-24,12,9,14),(6,-41,18,7,12)]:
 h*=.58;mesa(x,y,w,r,h,108,76)
 for j in range(5):
  mesa(x+R(-1,1)*w,y-R(.3,1.4)*r,w*R(.15,.44),r*.53,h*R(.36,1.08),51,35)
print('MESAS',flush=True)
group('22  |  Scree and outcrops')
def stone(sub):
 d=bpy.data.meshes.new('Broken shale');bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
 f=R(1,100)
 for v in bm.verts:
  x,y,z=v.co
  k=1+.26*noise.fractal((x*2+f,y*2,z*2),.8,2,4)
  v.co=(x*k,y*k,max(-.73,min(.77,z*k))+.12*x+.068*y+.09*(k-1))
 bm.to_mesh(d);bm.free();d.materials.append(peb)
 return d
rocks=[[stone(n) for a in range(8)] for n in (1,2,3,4)]
def scatter(x,y,size,grade):
 o=obj('Talus',pick(rocks[grade]));o.location=(-x,y,height(x,y)-size*.09)
 o.scale=(size*R(.71,1.5),size*R(.62,1),size*R(.57,1.02));o.rotation_euler=(R(-.46,.46),R(-.42,.42),R(0,tau))
for j in range(107):
 x=R(-16,228);y=R(6.7,36)
 if j%4==1:y=R(-39,-22)
 for k in range(9):
  scatter(x+R(-3,3),y+R(-1.6,1.6),R(.56,1.97) if k<3 else R(.24,.93),3 if k<3 else 2)
for j in range(850):
 x=R(-5,205);y=centre(x)+pick([-1,1,1,1])*R(2.38,7.48)
 scatter(x,y,R(.042,.19 if y<centre(x) else .38),1 if j%4 else 2)
# small stones in merged clusters
v=[];fs=[]
for j in range(23000):
 x=R(-3,201);y=centre(x)+pick([-1,1])*R(1.56,4.85)
 if j%8==0:y=centre(x)+R(-.61,.61)
 u=R(.011,.102 if abs(y-centre(x))>1.79 else .031)
 z=height(x,y)-.005;start=len(v)
 for k in range(5):
  a=tau*k/5+j;v.append((-x+u*cos(a),y+u*.8*sin(a),z+u*R(-.3,.26)))
 v.append((-x+.2*u,y+.11*u,z+u*R(.22,.92)))
 for k in range(5):fs.append((start+k,start+(k+1)%5,start+5))
geom('Loose gravel',v,fs,peb)
del v,fs
print('SCREE',flush=True)
group('23  |  Sonoran scrub')
leaves=[base(n,c)[0] for n,c in [('Dried oats',(.52,.306,.099)),('Straw',(.76,.54,.23)),('Agave',(.075,.143,.069)),('Sage',(.181,.222,.095)),('Old wood',(.093,.049,.024)),('Silver tips',(.335,.349,.169)),('Cactus',(.119,.195,.055)),('Bleached spines',(.345,.322,.096))]]
def plant(label):
 d=bpy.data.meshes.new(label);d.from_pydata(pv,[],pf)
 for m in leaves:d.materials.append(m)
 d.polygons.foreach_set('material_index',np.array(pc,dtype='i'));d.update()
 pv.clear();pf.clear();pc.clear();return d
pv=[];pf=[];pc=[]
def patch(pts,k):
 pf.append(tuple(range(len(pv),len(pv)+len(pts))));pv.extend(pts);pc.append(k)
Z=V((0,0,1))
def tuft(dry):
 for i in range(82 if dry else 46):
  a=i*2.4+R(-.23,.23);u=V((cos(a),sin(a),0));v=Z.cross(u)
  l=R(.46,1.06);w=R(.005,.016) if dry else R(.038,.079);t=R(.13,1.43)
  o=u*R(0,.13);mid=o+(u*sin(t*.64)+Z*cos(t*.64))*l*.53
  end=mid+(u*sin(t*1.38)+Z*cos(t*1.38))*l*.51
  k=pick([0,1,0]) if dry else pick([2,2,3,3,5,0])
  patch([o-w*v,mid-w*v,mid+w*v,o+w*v],k)
  patch([mid-w*v,end,mid+w*v],k)
 return plant('Needle grass' if dry else 'Yucca')
def twig(a,b,w):
 u=V((w,0,0));v=V((0,w,0))
 for i in [u,v]:patch([a-i,a+i,b+.5*i,b-.5*i],4)
def bush():
 for i in range(32):
  a=R(0,tau);u=V((cos(a),sin(a),0));p=u*R(.17,.69)+Z*R(.23,.62)
  twig(V(),p,.014)
  for j in range(6):
   q=p+V((R(-.18,.18),R(-.18,.18),R(.065,.3)));twig(p,q,.006)
   for h in range(5):
    b=q.lerp(p,h*.14);g=R(0,tau);v=V((cos(g),sin(g),0));t=Z.cross(v)*.023
    patch([b,b+v*.078-t+Z*.035,b+v*.12+Z*.085,b+v*.078+t+Z*.035],pick([2,3,5,5,3]))
 return plant('Saltbush')
grass=[tuft(True) for i in range(4)];yucca=[tuft(False) for i in range(5)];brush=[bush() for i in range(4)]
def cactus():
 def stem(path,r):
  old=None
  for i,(p,radius) in enumerate(path):
   z=(path[min(len(path)-1,i+1)][0]-path[max(i-1,0)][0]).normalized()
   u=V((0,1,0));v=z.cross(u)
   points=[p+(cos(j*tau/36)*u+sin(j*tau/36)*v)*radius*r*(.86 if j%2 else 1) for j in range(36)]
   if old:
    for j in range(36):patch([old[j-1],old[j],points[j],points[j-1]],6 if j%2 else 7)
   old=points
 def crown(p,r):return [(p,1),(p+Z*r*.67,.79),(p+Z*r*.95,.43),(p+Z*r,0)]
 stem([(Z*-.18,.68),(Z*.92,.89),(Z*1.9,1.07)]+crown(Z*3.2,.161),.161)
 for side in [-1,1]:
  basez=R(1.12,2.03);r=R(.315,.49)
  if R(0,1)<.22:continue
  pts=[(V((side*r*sin(a*pi/12),0,basez+r*(1-cos(a*pi/12)))),.89) for a in range(7)]
  stem(pts+crown(V((side*r,0,basez+r+R(.31,.92))),.117),.117)
 return plant('Saguaro')
cacti=[cactus() for i in range(7)]
def grow(x,y,sets,k):
 d=pick(sets);o=obj(d.name,d);o.location=(-x,y,height(x,y)-.029)
 o.scale=(k,k,k*R(.74,1.11));o.rotation_euler=(R(-.11,.11),R(-.08,.08),R(0,tau))
for i in range(352):
 x=R(-19,217);a=R(2.6,23) if i<252 else -R(2.89,7.21);y=centre(x)+a
 for j in range(5):
  grow(x+R(-.95,.95),y+R(-.35,.35),grass,R(.14,.49) if a>0 else R(.14,.32))
 if a>0:
  grow(x,y,pick([brush,brush,yucca]),R(.34,1.16))
  if i%7==0 and a>6:grow(x-.75,y+.42,cacti,R(.6,1.19))
for i in range(98):
 x=R(-13,208);y=centre(x)+R(2.58,5.94)
 grow(x,y,pick([brush,yucca]),R(.26,.61))
print('SCRUB',flush=True)
# broken bands of smaller grass, stones and low ground cover
rng.seed(27)
for j in range(286):
 x=R(-6,211);a=pick([R(2.32,5.1),R(4.6,13.9),-R(2.69,4.35)])
 y=centre(x)+a
 for k in range(7):
  xx=x+R(-1,1);yy=y+R(-.38,.38)
  grow(xx,yy,grass,R(.09,.33))
 if a>0:
  grow(x-.12,y,pick([brush,yucca]),R(.18,.45))
  for k in range(4):
   scatter(x+R(-.42,.42),y+R(-.22,.24),R(.058,.291),2)
for j in range(320):
 x=R(-13,217);y=centre(x)+R(5.8,23)
 grow(x,y,brush,R(.29,.98))
for light in bpy.data.lights:
 if light.type=='AREA':light.energy*=.14
sun=bpy.data.objects['Late light'];sun.rotation_euler=V((.84,.31,-.58)).to_track_quat('-Z','Y').to_euler();sun.data.energy=4.5;sun.data.angle=.028;sun.data.color=(1,.829,.654)
nt=s.world.node_tree;nt.nodes.clear()
tex=node('TexEnvironment',-450,0);tex.image=image('sky.hdr');bg=node('Background',-120,0);bg.inputs[1].default_value=.87;link(tex.outputs[0],bg.inputs[0])
coord=node('TexCoord',-1010,0);rot=node('Mapping',-787,0);rot.inputs[2].default_value.z=2.46
link(coord.outputs['Generated'],rot.inputs[0]);link(rot.outputs[0],tex.inputs[0]);link(bg.outputs[0],node('OutputWorld',120,0).inputs[0])
group('24  |  Canyon photography')
d=bpy.data.cameras.new('Overlook');d.lens=43;d.clip_end=680
cam=obj('Overlook',d);cam.parent=bpy.data.objects['Path • metres']
for i in range(1,782,4):
 t=i/60
 a=-2.25+.53*step(0,3,t)+.53*step(4,6,t)-.53*step(6,7,t)+.65*step(8,11,t)-.52*step(11,13,t)
 rad=13.1+1.42*sin(t*1.4)
 cam.location=V((rad*cos(a),rad*sin(a),1.86+.65*sin(t*1.14)**2+1.6*step(8,10,t)))
 aim=V((-.76,0,2.05-.4*step(6,7,t)))
 cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert('location',frame=i);cam.keyframe_insert('rotation_euler',frame=i)
sc=s.copy();sc.name='06   Canyon wide';sc.use_fake_user=True;sc.camera=s.camera
s.camera=cam;s.name='01   Canyon run';sc.name='06   Chase'
for sc in bpy.data.scenes:
 sc.render.resolution_percentage=100;sc.cycles.samples=48;sc.cycles.max_bounces=4;sc.cycles.sample_clamp_indirect=3;sc.view_settings.exposure=-.22
 sc.frame_set(1);sc.render.filepath='//Render/Canyon-'
s.frame_set(1)
if os.getenv('SAVE'):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Red-Canyon.blend'),compress=True)

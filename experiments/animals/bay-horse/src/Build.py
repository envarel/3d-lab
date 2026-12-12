import bpy as b, numpy as np, random, os, sys
from math import *
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
import tempfile
assets=os.path.join(os.path.dirname(os.path.abspath(__file__)), '')
root=tempfile.mkdtemp(prefix='Bay-III-',dir=os.getcwd())+os.sep
random.seed(57)
rng=random.uniform
def mat(name,c,m=.45):
 a=b.data.materials.new(name);a.diffuse_color=(*c,1);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=(*c,1);p.inputs['Roughness'].default_value=m
 return a
bay=mat('Burnished bay',(.235,.059,.017),.44)
dark=mat('Soft charcoal',(.014,.009,.008),.68)
black=mat('Lash',(.0008,.0004,.00025),.99)
black.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.045
eye=mat('Obsidian',(.0015,.0009,.00045),.094)
iris=mat('Amber',(.023,.009,.003),.132)
wet=mat('Tear margin',(.044,.022,.018),.24)
lidmat=mat('Eyelid',(.024,.016,.013),.54)
fold=mat('Nasal cartilage',(.026,.018,.014),.64)
shade=mat('Inner lining',(.002,.0008,.0005),.79)
shade.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.035
horn=mat('Horn',(.066,.052,.041),.64)
cream=mat('Flax',(.68,.56,.425),.55)
hairs=[mat('Sable %02d'%i,(.008*k,.0046*k,.0035*k),.39) for i,k in enumerate([.5,.9,1.2,2,3.7])]
def grain(a,sc,d,st):
 t=a.node_tree;n=t.nodes;l=t.links.new;p=n.get('Principled BSDF')
 q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=2
 v=n.new('ShaderNodeTexCoord');l(v.outputs[0],q.inputs[0])
 u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=d;l(q.outputs[0],u.inputs['Height']);l(u.outputs[0],p.inputs['Normal'])
grain(bay,570,.001,.24);grain(horn,90,.001,.32)
def mesh(name,v,f,m):
 d=b.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 o=b.data.objects.new(name,d);s.collection.objects.link(o);d.materials.append(m)
 for p in d.polygons:p.use_smooth=True
 return o
def ell(x,y,z,a,c,d,ang=0,m=bay):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=(x,y,z));o=b.context.object;o.scale=a,c,d;o.rotation_euler.y=radians(ang);o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def loft(seq,axis=2,m=bay,N=32):
 v=[];f=[]
 for j,(x,y,z,a,c) in enumerate(seq):
  for i in range(N):
   t=tau*i/N;u=a*cos(t)
   v.append((x+u*(axis==2),y+c*sin(t),z+u*(axis==0)))
   if j:
    h=j*N+i;k=j*N+(i+1)%N
    f.append((h-N,k-N,k,h))
 f.extend([list(range(N))[::-1],list(range(len(v)-N,len(v)))])
 if axis==0 or seq[-1][2]<seq[0][2]:f=[list(reversed(g)) for g in f]
 return mesh('Contour',v,f,m)
def body(rows):loft([(x,0,(a+c)/2,(c-a)/2,w) for x,a,c,w in rows],0)
def join(objs,name):
 b.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 b.context.view_layer.objects.active=objs[0];b.ops.object.join();o=b.context.object
 b.ops.object.transform_apply(location=True,rotation=True,scale=True);o.name=name;return o
body([(-.985,1.23,1.39,.085),(-.94,1.1,1.48,.16),(-.8,1.02,1.565,.25),(-.65,.966,1.61,.283),(-.49,.951,1.597,.258),(-.37,.935,1.578,.236),(-.23,.87,1.559,.267),(-.07,.823,1.548,.302),(.15,.811,1.552,.323),(.32,.81,1.59,.308),(.495,.826,1.655,.277),(.59,.836,1.653,.262),(.747,.866,1.50,.242),(.866,.952,1.39,.202),(.93,1.061,1.29,.142),(.95,1.12,1.21,.074)])
loft([( .651,0,1.13,.275,.21),(.703,0,1.35,.297,.229),(.784,0,1.55,.285,.206),(.851,0,1.71,.258,.164),(.957,0,1.85,.22,.14),(1.064,0,1.994,.177,.117),(1.135,0,2.084,.135,.099),(1.21,0,2.135,.08,.071)])
# Cross sections normal to the facial axis, in photo landmarks
def tr(x,z):
 return ((x+z-730)*.70710678,(x-z-100)*.70710678)
def xz(t,r):
 return (1.35+.00128*(.5367*t+.84384*r),1.995+.00128*(-.84384*t+.5367*r))
def skull():
 sections=[(-211,-101,-44,22),(-201,-112,5,52),(-179,-146,45,76),(-140,-175,74,86),(-110,-194,78,94),(-67,-211,77,99),(-35,-221,74,104),(0,-227,72,107),(34,-219,70,105),(69,-203,68,97),(103,-183,65,89),(132,-159,62,80),(163,-146,61,72),(208,-126,61,65),(246,-112,61,65),(274,-98,57,71),(295,-96,52,79),(322,-87,36,79),(342,-75,14,64),(355,-60,-2,47),(366,-45,-19,26),(368,-38,-26,9)]
 v=[];f=[];N=64
 for j,(t,lo,hi,w) in enumerate(sections):
  for i in range(N):
   a=i*tau/N;r=(hi+lo)*.5+.5*(hi-lo)*cos(a)
   u,h=xz(t,r)
   ww=w*(1-.18*exp(-((r+100)/31)**2-((t-95)/140)**2)-.14*exp(-((r+54)/22)**2-((t-212)/69)**2))
   v.append((u,.00128*ww*sin(a),h))
   if j:
    k=N*j+i;l=N*j+(i+1)%N;f.append((k-N,l-N,l,k))
 f+=[list(range(N))[::-1],list(range(len(v)-N,len(v)))]
 o=mesh('Facial planes',v,f,bay)
 import bmesh
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
skull()
ell(1.472,0,1.604,.071,.066,.054,12)
for side in (-1,1):
 def e(x,y,z,a,c,d,ang=0):ell(x,side*y,z,a,c,d,ang)
 e(-.713,.146,1.26,.255,.17,.333,14)
 e(-.791,.157,1.201,.151,.13,.298,-18)
 e(-.586,.206,1.118,.144,.104,.287,-15)
 e(.603,.177,1.262,.163,.124,.328,-19)
 e(.693,.18,1.118,.142,.108,.244,19)
 e(.791,.104,1.097,.137,.118,.202,32)
 e(.852,.13,1.532,.079,.066,.317,32)
 e(1.215,.066,1.922,.127,.069,.14,-4)
 e(1.319,.064,2.019,.089,.059,.067,-20)
 e(1.546,.049,1.652,.061,.045,.058,5)
 loft([(1.219,.069*side,2.119,.066,.041),(1.218,.082*side,2.195,.05,.044),(1.215,.098*side,2.259,.055,.038),(1.218,.108*side,2.311,.023,.019),(1.228,.11*side,2.335,.004,.004)])
 for front in (0,1):
  y=side*(.174 if front else .181)
  rows=[(.67,1.13,.139,.108),(.633,1.01,.137,.107),(.605,.919,.114,.089),(.604,.85,.096,.08),(.641,.742,.072,.068),(.668,.612,.047,.043),(.679,.55,.052,.045),(.67,.527,.056,.049),(.674,.48,.044,.041),(.673,.412,.035,.032),(.666,.24,.034,.029),(.659,.19,.052,.043),(.663,.161,.05,.042),(.689,.131,.04,.037),(.714,.092,.052,.05),(.722,.071,.055,.051)] if front else [(-.695,1.346,.2,.105),(-.67,1.14,.22,.125),(-.631,.971,.214,.117),(-.60,.884,.174,.106),(-.616,.811,.137,.113),(-.681,.723,.108,.084),(-.762,.601,.071,.055),(-.798,.536,.068,.05),(-.8,.493,.06,.051),(-.786,.441,.047,.042),(-.767,.353,.036,.034),(-.743,.218,.034,.031),(-.74,.172,.05,.046),(-.724,.142,.042,.04),(-.695,.09,.052,.048),(-.685,.068,.05,.049)]
  loft([(x,y,z,a,c) for x,z,a,c in rows])
skin=join(list(s.objects),'01   |   Bay • continuous skin')
skin.data.remesh_voxel_size=.0054
b.ops.object.voxel_remesh()
def mod(typ,**kw):
 q=skin.modifiers.new(typ,typ)
 for k,v in kw.items():setattr(q,k,v)
 b.ops.object.modifier_apply(modifier=q.name)
mod('SMOOTH',factor=.81,iterations=15);mod('DECIMATE',ratio=.39)
for p in skin.data.polygons:p.use_smooth=True
print('skin',len(skin.data.vertices),flush=True)
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def arr(o):
 a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
x,y,z=arr(skin).T
def blob(a,c,w,h):return np.exp(-((x-a)/w)**2-((z-c)/h)**2)
# relief along the scapula, triceps, flank, ribs, jaw and gaskin
def ridge(cx,cz,theta,w,h):
 u=x-cx;v=z-cz
 return np.exp(-((u*cos(theta)+v*sin(theta))/w)**2-((v*cos(theta)-u*sin(theta))/h)**2)
relief= .027*ridge(.62,1.32,.59,.069,.3)-.017*ridge(.498,1.25,.42,.039,.22)+.013*ridge(.551,1.07,-.61,.076,.18)
relief-=.012*ridge(.741,1.24,.65,.03,.17)+.012*ridge(.665,1.032,-.76,.035,.164)
relief+=.011*ridge(.905,1.591,-.59,.05,.231)-.014*ridge(.952,1.6,-.55,.035,.306)
relief+=.021*ridge(-.742,1.29,-.53,.13,.233)-.022*ridge(-.68,1.175,-.41,.043,.195)
relief-=.023*ridge(-.416,1.245,.18,.052,.125)+.013*ridge(-.52,.985,.49,.049,.147)
relief+=.013*ridge(-.658,.834,-.64,.061,.197)+.01*ridge(-.49,1.39,-.62,.05,.1)
relief+=.011*ridge(1.237,1.918,-.3,.082,.08)-.01*ridge(1.29,2.027,.12,.035,.056)
relief+=.007*ridge(1.387,1.93,-.77,.015,.105)-.007*ridge(1.372,1.892,-.72,.026,.07)
for rib in range(7):
 relief+=.006*ridge(-.245+.079*rib,1.17,.37-.04*rib,.026,.149)
relief+=.0016*np.sin(87*x+3*np.sin(z*21))*np.exp(-((z-1.4)/.49)**2)*np.cos(76*z+x*13)
# eye socket, tear trough, orbital rim, facial crest and soft nasal wing
tt=(.5367*(x-1.35)-.84384*(z-1.995))/.00128
rr=(.84384*(x-1.35)+.5367*(z-1.995))/.00128
fx=(tt+rr)*.7071+415;fy=(tt-rr)*.7071+315
def oval(u,h,w,d):
 return ((fx-u)/w)**2+((fy-h)/d)**2
def spot(*args):return np.exp(-oval(*args))
socket=oval(414,315,28,16)
nose=((fx-639+.34*(fy-532))/(16+.15*np.clip(fy-530,-18,19)))**2+((fy-532)/24)**2
dist=(rr+46+.158*tt)
extra=.003*np.exp(-((np.sqrt(socket)-1.14)/.37)**2)-.004*np.exp(-socket*.84)+.003*spot(404,289,37,9)-.006*spot(448,339,22,9)
extra+=.008*np.exp(-(dist/9)**2-((tt-63)/74)**2)-.007*np.exp(-((dist+16)/17)**2-((tt-116)/78)**2)
extra+=.009*np.exp(-((np.sqrt(nose)-1.21)/.51)**2)-.016*np.exp(-nose*.99)+.008*spot(648,541,19,9)
extra+=.005*spot(602,508,16,49)-.006*spot(558,529,11,40)
extra-=.006*np.exp(-((fy-fx+3)/6)**2-((fx-572)/44)**2)
extra-=.019*blob(1.235,2.251,.021,.052)
# Tendon grooves, joints and muscular planes
relief+=extra*1.64
relief+=.018*ridge(-.773,1.304,-.16,.081,.232)-.013*ridge(-.704,1.186,-.37,.039,.173)
relief+=.015*ridge(.59,1.188,-.34,.098,.17)-.013*ridge(.69,1.12,-.43,.034,.16)
relief+=.009*ridge(1.01,1.784,-.82,.055,.23)-.009*ridge(1.03,1.737,-.82,.023,.205)
relief+=.014*spot(367,363,49,44)-.007*spot(413,396,14,53)
relief+=.005*spot(397,298,37,9)-.006*spot(421,295,35,4)
relief+=.007*spot(432,332,22,6)-.005*spot(420,336,21,4)
relief+=.014*spot(597,527,17,27)-.014*spot(615,534,10,25)
relief+=.014*spot(630,507,24,12)-.017*spot(637,532,16,18)
relief-=.011*np.exp(-((fy-fx+4+3*np.sin((fx-556)*.115))/5)**2-((fx-578)/33)**4)
relief+=.008*spot(581,565,19,9)+.01*spot(569,578,28,12)
for cx,cz,slope in [(.669,.35,.045),(-.757,.31,-.19)]:
 a=x-cx-slope*(z-cz)
 relief+=(.005*np.exp(-((a+.024)/.01)**2)-.007*np.exp(-((a+.009)/.006)**2)+.004*np.exp(-((a-.012)/.017)**2))*np.exp(-((z-cz)/.135)**4)
# ear hollows and rolled edges
ear=((abs(y)-.098)/.026)**2+((z-2.249)/.068)**2
x-=.034*np.exp(-ear)*smooth((x-1.215)/.026)
x+=.006*np.exp(-((np.sqrt(ear)-1.19)/.34)**2)*smooth((x-1.225)/.024)
z+=smooth((z-2.238)/.096)*.024

y+=np.sign(y)*.71*relief*smooth((abs(y)-.044)/.09)
skin.data.vertices.foreach_set('co',np.stack((x,y,z),axis=1).astype('f').ravel())
skin.data.update()

tone=.74+.065*np.sin(9*x+z*4)+.061*np.cos(12*z-2*x)+.07*np.sin(21*x+14*z)*np.cos(z*11)
color=tone[:,None]*np.array([.118,.036,.012])
def paint(q,c):
 global color
 color=color*(1-q[:,None])+np.array(c)*q[:,None]
paint(.45*blob(-.34,1.04,.2,.175)+.45*blob(.65,.9,.19,.165),(.16,.052,.015))
paint(smooth((.89-z-.034*np.sin(x*4+y*6))/.26),(.004,.0024,.0019))
paint(smooth((1.81-z)/.17)*smooth((x-1.22)/.18)+.69*blob(1.35,1.99,.068,.049),(.015,.011,.01))
paint(.82*blob(1.22,1.836,.145,.075),(.082,.029,.009))
paint(.68*blob(1.32,2.015,.089,.061),(.02,.009,.004))
paint(.77*smooth((.982-z)/.22)*smooth((abs(x)-.393)/.236),(.009,.004,.002))
paint(smooth((.181-z+np.sin(x*95+y*41)*.013)/.012)*(x<0)*(y<0),(.61,.538,.412))
paint(smooth((z-2.203)/.123),(.017,.009,.006))
paint(smooth((tt-230)/108)*smooth((x-1.26)/.16),(.024,.017,.016))
paint(.53*spot(538,495,92,46),(.161,.058,.024))
paint(.94*spot(414,315,55,31),(.022,.012,.01))
paint(.63*spot(401,295,33,8),(.112,.056,.025))
paint(np.exp(-nose*.75),(.002,.0014,.001))
paint(.64*blob(1.237,2.249,.023,.056),(.019,.009,.005))
paint(smooth((rr-40)/18)*smooth((tt+151)/47)*smooth((230-tt)/66)*smooth((.012+.026*np.exp(-((tt+64)/40)**2)+.004*np.sin(tt*.033)-abs(y-.002*np.sin(32*z))+.0018*np.sin(tt*.19))/.007),(.44,.392,.31))
paint(.66*spot(346,257,25,44),(.036,.016,.008))
paint(.73*spot(440,339,20,13),(.024,.012,.007))
paint(.8*spot(455,362,6,3),(.027,.014,.007))
paint(.47*spot(411,337,27,4),(.174,.065,.027))
paint(.53*spot(446,394,20,41),(.185,.072,.037))
paint(.74*spot(597,569,40,29),(.075,.047,.039))
paint(.76*spot(628,502,37,11),(.113,.049,.021))
paint(.53*spot(613,540,9,16),(.152,.068,.039))
paint(.66*spot(643,521,12,17),(.008,.005,.004))
paint(.63*spot(372,387,18,60),(.078,.018,.007))
paint(.51*np.exp(-((dist+16)/9)**2-((tt-83)/74)**2),(.032,.014,.006))
paint(.64*np.exp(-((dist-5)/8)**2-((tt-100)/76)**2),(.143,.057,.026))
paint(.61*spot(415,289,31,4),(.049,.014,.007))
paint(.53*spot(423,286,27,3),(.137,.063,.032))
paint(.72*spot(377,307,13,8),(.023,.011,.007))
paint(.86*spot(555,551,15,7),(.024,.016,.009))
paint(.66*spot(438,335,4,3),(.025,.01,.006))
paint(.79*spot(624,554,7,18),(.085,.045,.031))
paint(.8*np.exp(-ear)*smooth((x-1.21)/.02),(.018,.008,.004))
paint(.67*spot(390,292,17,11),(.175,.071,.034))
paint(.57*spot(416,333,35,5),(.173,.075,.029))
paint(.8*spot(414,315,33,14),(.011,.006,.004))
paint(.62*spot(492,449,54,19),(.175,.065,.018))
paint(.56*spot(610,507,41,9),(.171,.076,.032))
paint(.77*spot(615,538,12,26),(.021,.014,.013))
paint(.9*spot(639,532,22,23),(.013,.007,.006))
paint(.84*spot(559,558,11,12),(.015,.009,.006))
paint(.49*spot(565,586,32,13),(.091,.062,.052))
paint(.44*blob(1.12,1.828,.025,.15),(.044,.014,.006))
paint(.42*ridge(.627,1.335,.64,.045,.226),(.155,.054,.019))
paint(.39*ridge(-.8,1.31,-.2,.08,.18),(.145,.046,.016))
attr=skin.data.color_attributes.new(name='Mahogany',type='FLOAT_COLOR',domain='POINT')
attr.data.foreach_set('color',np.column_stack((color,np.ones(len(x)))).astype('f').ravel())
t=bay.node_tree;p=t.nodes.get('Principled BSDF');v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='Mahogany';t.links.new(v.outputs[0],p.inputs[0]);p.inputs['Sheen Weight'].default_value=.018;p.inputs['Specular IOR Level'].default_value= .16
# fine directional fibres and subtle dappling locked to the rest surface
ns=t.nodes;link=t.links.new
vec=ns.new('ShaderNodeTexCoord')
mul=ns.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(175,440,620);link(vec.outputs[0],mul.inputs[0])
def noise(sock,scale):
 q=ns.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=2.5;link(sock,q.inputs[0]);return q.outputs[0]
def tint(base,mask,lo,hi):
 f=ns.new('ShaderNodeMapRange');f.inputs[3].default_value=lo;f.inputs[4].default_value=hi;link(mask,f.inputs[0])
 mix=ns.new('ShaderNodeVectorMath');mix.operation='SCALE';link(base,mix.inputs[0]);link(f.outputs[0],mix.inputs['Scale']);return mix.outputs[0]
# Rest space fur, aligned with the facial axis and changing along the neck
ang=-.18+.91*smooth((x-.54)/.49)-1.82*smooth((x-1.12)/.23)+.17*np.sin(19*x+8*z)
ang+=1.6*smooth((.99-z)/.39)
flow=skin.data.attributes.new('Growth', 'FLOAT_VECTOR','POINT')
flow.data.foreach_set('vector',np.stack((np.cos(ang),np.zeros_like(x),np.sin(ang)),axis=1).astype('f').ravel())

def vecop(op,a,b):
 d=ns.new('ShaderNodeVectorMath');d.operation=op;link(a,d.inputs[0])
 if isinstance(b,tuple):d.inputs[1].default_value=b
 else:link(b,d.inputs[1])
 return d.outputs[0]
att=ns.new('ShaderNodeAttribute');att.attribute_name='Growth'
direction=att.outputs['Vector']
pos=vecop('MULTIPLY',vec.outputs[0],(2.64,.69,2.4))
# Slightly wavy directional noise
base=noise(pos,37)
# Stretch noise along the interpolated hair tangent via a local vector transform
hair=noise(vecop('MULTIPLY',pos,(77,335,482)),1)
bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.39;bump.inputs['Distance'].default_value=.00094
link(hair,bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
link(direction,p.inputs['Tangent']);p.inputs['Anisotropic'].default_value=.37
dapple=tint(v.outputs[0],noise(pos,10),.24,1.74)
link(tint(tint(dapple,base,.48,1.53),hair,.04,2.03),p.inputs[0])
rough=ns.new('ShaderNodeMapRange');rough.inputs[3].default_value= .372;rough.inputs[4].default_value=.645;link(noise(vec.outputs[0],37),rough.inputs[0]);link(rough.outputs[0],p.inputs['Roughness'])
def lock(pts,r,m,name='Filament',N=5):
 v=[];f=[];pts=[Vector(a) for a in pts];u=Vector((0,1,0))
 for j,p in enumerate(pts):
  d=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
  a=d.cross(u).normalized();u=a.cross(d).normalized()
  for i in range(N):
   t=tau*i/N
   v.append(p+(cos(t)*a+sin(t)*u)*r[j])
   if j:
    h=j*N+i;k=j*N+(i+1)%N
    f.append((h-N,k-N,k,h))
 return mesh(name,v,f,m)
for side in [-1,1]:
 for x0,y0 in [(.716,.174),(-.69,.181)]:
  loft([(x0+.025,side*y0,.000,.081,.063),(x0+.026,side*y0,.01,.082,.065),(x0+.019,side*y0,.032,.078,.061),(x0,side*y0,.081,.06,.056),(x0,side*y0,.092,.052,.05)],m=horn)
  loft([(x0+.024,side*y0,.002,.082,.064),(x0+.024,side*y0,.009,.082,.065)],m=dark)
 from mathutils.bvhtree import BVHTree
 if side<0:tree=BVHTree.FromObject(skin,b.context.evaluated_depsgraph_get())
 def surface(u,h,off=.0005):
  xx,zz=xz(*tr(u,h))
  v=tree.ray_cast(Vector((xx,side*.5,zz)),Vector((0,-side,0)))[0]
  if v is None:return (xx,side*.024,zz)
  return (xx,v.y+side*off,zz)
 def detail(pts,r,m):
  lock([surface(*args) for args in pts],r,m,N=7)
 def patch(name,border,center,height,m):
  v=[surface(*center,height)];f=[];N=len(border)
  for j in range(1,8):
   q=j/7
   for i,(u,h) in enumerate(border):
    v.append(surface(center[0]*(1-q)+u*q,center[1]*(1-q)+h*q,.00072+height*(1-q*q)))
    k=1+N*(j-1)+i;l=1+N*(j-1)+(i+1)%N
    f.append((0,k,l) if j==1 else (k-N,k,l,l-N))
  if side==-1:f=[a[::-1] for a in f]
  mesh(name,v,f,m)
 def lid(t):
  c=cos(t);q=sin(t)
  return (414+24*c,315+2.7*c+(12 if q>0 else 13.9)*q*(1-.53*c*c)+1.6*c*c)
 outline=[lid(t) for t in np.linspace(0,tau,64,endpoint=False)]
 # Dark limbus, brown radial iris and horizontal pupil on a convex cap
 v=[];f=[];mi=[]
 for j in range(19):
  q=j/18
  for i,(u,h) in enumerate(outline):
   U=414+q*(u-414);V=315+q*(h-315)
   v.append(surface(U,V,.001+.011*(1-q*q)))
   if j:
    k=64*j+i;l=64*j+(i+1)%64
    face=(k-64,k,l,l-64)
    f.append(face if side>0 else face[::-1])
    mi.append(1 if ((U-414)/14)**2+((V-315)/4.7)**2>1 and ((U-414)/17)**2+((V-315)/15)**2<1 and q<.89 and V>311 else 0)
 cornea=mesh('Iris',v,f,eye);cornea.data.materials.append(iris)
 cornea.data.polygons.foreach_set('material_index',np.array(mi,'i'))
 for h in [-1,1]:
  ts=np.linspace(.01,pi-.01,36)
  detail([(*lid(h*t),.001) for t in ts],[.0006+(.0038 if h<0 else .002)*sin(t)**.64 for t in ts],lidmat)
  detail([(u,v+h*5,.0002) for u,v in map(lid,h*ts)],[.00015+.0016*sin(t) for t in ts],fold)
  if h==1:detail([(u,v-.9,.0028) for u,v in map(lid,h*ts)],[.00012+.00057*sin(t) for t in ts],wet)
 for j in range(51):
  u,v=lid(-rng(.53,2.94));q=Vector(surface(u,v,.002))
  end=q+Vector((rng(-.009,.001),side*rng(.008,.016),rng(-.005,.004)))
  lock([q,(q+end)*.5+Vector((0,0,.002)),end],[.00046,.00034,.00004],black,N=4)
 def nosept(t):
  a=cos(t);d=sin(t)
  return (639+(15+4*d)*a-7*d-3.3*cos(2*t),533+18*d+3*a-3*cos(2*t))
 patch('Nasal recess',[nosept(t) for t in np.linspace(0,tau,64,endpoint=False)],(639,532),.0004,shade)
 ts=np.linspace(.4,5.3,42)
 detail([(639+(15+4*sin(t))*cos(t)-7*sin(t)-3.3*cos(2*t),533+21*sin(t)+3*cos(t)-3*cos(2*t),.0002) for t in ts],[.0003+.0035*abs(sin(i*pi/41))**1.4 for i in range(42)],fold)
 detail([(648-6*sin(t),536+9*cos(t),.0008) for t in np.linspace(-.35,2.85,27)],[.00025+.0033*sin(i*pi/26) for i in range(27)],shade)
 for offset,r,m in [(0,.00165,shade),(3.7,.0029,fold)]:
  detail([(552+i*2,548+i*2-3*sin(i*.23)+offset,.00066) for i in range(27)],[.00017+r*abs(sin(pi*i/26))**.61 for i in range(27)],m)

 for j in range(42):
  u=rng(555,630);v=rng(541,578);q=Vector(surface(u,v))
  if abs(q.y)<.04:continue
  lock([q,q+Vector((.004,.009*side,-.005)),q+Vector((rng(.004,.017),rng(.011,.025)*side,rng(-.03,-.006)))],[.00037,.00021,.00002],black,N=3)
 for j in range(46):
  w=rng(-.018,.018)
  lock([(1.212+w,side*.093,2.18+rng(-.01,.01)),(1.221+w,side*.127,2.223+rng(-.026,.018)),(1.233+w,side*.129,2.261+rng(-.023,.014))],[.00038,.00037,.00005],dark,N=3)
details=join([o for o in s.objects if o!=skin],'02   |   Eyes • face • hooves')
def grooming(title,locks):
 data=b.data.curves.new(title,'CURVE');data.dimensions='3D';data.bevel_depth=.001;data.bevel_resolution=0;data.resolution_u=1;data.twist_mode='MINIMUM'
 for m in hairs:data.materials.append(m)
 obj=b.data.objects.new(title,data);s.collection.objects.link(obj)
 coords=[]
 for pts,r,m in locks:
  sp=data.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=m
  for j,pt in enumerate(pts):
   p=sp.points[j];p.co=(*pt,1);p.radius=r*(1-.98*(j/(len(pts)-1))**2.15);coords.append(pt)
 return obj,np.array(coords,dtype='f')
batch=[]
for i in range(2100):
 a=rng(0,1);x=.46+.746*a
 z=np.interp(x,[.46,.519,.625,.74,.852,.95,1.063,1.18,1.21],[1.643,1.656,1.673,1.787,1.878,1.981,2.098,2.16,2.16])
 k=rng(.64,1.19)*(.88+.15*sin(a*21)+.1*cos(a*53));side=-1 if i%10 else 1
 sway=rng(-.018,.018);swing=rng(-.025,.025);loose=random.random()<.095
 pts=[]
 for t in np.linspace(0,1,14):
  pts.append((x-(.105*k+.035)*t+.017*sin(5*t+a*19)*t+swing*t,side*(.002+(.32-.135*a)*sin(t*1.85)+sway+.015*t*sin(a*45+t*6)+loose*.065*t),z-.011+(.069+sway+loose*.032)*sin(t*4.4)-(.231*k+.032)*t**1.6+sway*.55))
 batch.append((pts,rng(.22,.625),random.choice([0,1,1,2,2,3,4])))
for i in range(930):
 a=rng(-.061,.046);k=rng(.55,1.07);curl=rng(-.022,.024);dx=rng(-.025,.012)
 pts=[]
 for t in np.linspace(0,1,25):
  u=t*k
  pts.append((1.176+.365*u-.048*u**2+dx+.008*sin(8*u+31*a),a-.121*u+.022*sin(4.4*u+a*45)+curl*u,2.154+.092*sin(4.28*u)-.133*u**2+.24*a+curl+.009*sin(7*u+a*100)))
 batch.append((pts,rng(.12,.385),random.randrange(5)))
mane,mane_co=grooming('03   |   Windblown mane',batch)
batch=[]
for i in range(1950):
 k=rng(.735,1.045);a=rng(0,tau);r=rng(.003,.095);fluff=rng(-.024,.024)
 pts=[]
 for t in np.linspace(0,1,19):
  pts.append((-.853-.224*(1-exp(-t*11))-.136*t+.032*sin(t*8)+r*cos(a+.48*sin(8*t))*t**.36+fluff*sin(14*t+a)*t,
    r*sin(a+.6*t)*(.61+.85*t**.51)+.012*sin(14*t+a)*t+fluff*sin(8*t)*t,1.464-1.29*k*t**1.36+.026*sin(t*7+a)+.022*cos(a*3)))
 batch.append((pts,rng(.23,.72),random.choice([0,0,1,1,1,2,3,4])))
tail,tail_co=grooming('04   |   Tail • individual strands',batch)
# Per-frame deformation, coordinates in metres
T=40;stride=1.24;stance=.64
def animate(o):
 a=arr(o) if o.type=="MESH" else (mane_co if o==mane else tail_co);x,y,z=a.T
 o.shape_key_add(name='Rest');keys=[]
 for j in range(T):
  u=j/T;g=tau*u;bob=.018*cos(g*2-.8)
  X=x.copy();Y=y.copy();Z=z.copy()+bob
  Y+=.018*np.sin(g+x*1.9)
  Z+=.014*x*sin(g*2+.3)
  neck=smooth((x-.37+(.8*(z-1.38)))/.95)
  X+=neck*.031*sin(2*g+.15)
  Z+=neck*(-.033*cos(g*2-.56)-.024*(x-1.05)*sin(g*2))
  if o==tail:
   w=smooth((1.49-z)/1.48)
   Y+=.2*w*np.sin(g*1.-w*2.4)
   X+=.046*w*np.sin(g*2-w*3)
  if o==mane:
   X+=.013*np.sin(g*2+x*6)
   Y+=.009*np.cos(g*2+x*4)
  if o in [skin,details]:
   for side in [-1,1]:
    for front in [False,True]:
     flag=(x>0 if front else x<0)&(y*side>0)&(z<1.51)
     t=(u-(.25 if front else 0)-(.5 if side>0 else 0))%1
     h=max(0,(t-stance)/(1-stance));lift=sin(pi*h)**2
     # Hermite swing joins ground velocity continuously
     dx=stride*(stance/2-t+h*h*(3-2*h))
     reach=.716 if front else -.69
     heel=lift*(.63*cos(pi*h)+.28)
     vx=x-reach;vz=z-.064
     dx0=dx+vx*(cos(heel)-1)+vz*sin(heel)
     dz0=lift*(.129 if front else .113)-vx*sin(heel)+vz*(cos(heel)-1)
     lower=smooth((z-.105)/.445)
     fore= .53*dx+.127*lift if front else .56*dx+.046*lift
     upper=smooth((z-.517)/.432)
     elbow=.35*dx+(-.023 if front else .095)*lift
     fx=(1-lower)*dx0+lower*((1-upper)*fore+upper*elbow)
     fz=(1-lower)*dz0+lower*((1-upper)*(.042*lift+.019*(dx/.4)**2)+upper*bob)
     mask=flag*smooth((1.5-z)/.6)*np.maximum(smooth((abs(x)-.27)/.27),smooth((.93-z)/.2))
     mask*=np.maximum(smooth((abs(y)-.015)/.15),smooth((.98-z)/.28))
     mask*=1-smooth((abs(x)-.83)/.21)
     X+=fx*mask
     Z+=(z+fz-Z)*mask
     Y+=(y+side*.026*lift-Y)*mask
  if o==skin:
   sidephase=np.sign(y)*sin(g+.24)
   Y+=.014*sidephase*np.exp(-((x-.64)/.17)**2-((z-1.205)/.21)**2)
   Y-=.013*sidephase*np.exp(-((x+.656)/.15)**2-((z-1.28)/.22)**2)
   X+=.014*np.sin(g+3*y)*smooth((z-2.16)/.17)
  if o==details:
   blink=smooth((.042-abs(u-.725))/.04)
   Z-=blink*.78*(z-1.997)*((x>1.29)&(x<1.406)&(z>1.96)&(z<2.04))
  # relaxed neck carriage and heavier face
  flex=smooth((x-.44+(z-1.39)*.58)/1.086)
  X+=flex*(.141+.063*(x-1.27)+.105*(z-1.99))
  Z-=flex*(.201+.066*(x-1.27)-.057*(z-1.98))
  Y*=1+.07*flex
  # Rotate skull forward about the poll
  head=smooth((x-1.054+.29*(z-1.91))/.203)
  X+=head*(-.18*(z-1.995)-.022*(x-1.35))
  Z+=head*(.18*(x-1.35)-.018*(z-1.995))
  if o!=mane:X+=smooth((z-2.145)/.18)*np.tanh(y*20)*.024
  Y+=smooth((z-2.145)/.18)*np.sign(y)*.027
  key=o.shape_key_add(name='Walk %02d'%(j+1),from_mix=False)
  key.data.foreach_set('co',np.stack((X,Y,Z),axis=1).astype('f').ravel())
  for f in [j+1,j+1+T,j+1+2*T]+([121] if j==0 else []):
   for k,v in [(-1,0),(0,1),(1,0)]:
    key.value=v;key.keyframe_insert('value',frame=f+k)
  key.value=0
 for c in o.data.shape_keys.animation_data.action.fcurves:
  for p in c.keyframe_points:p.interpolation='LINEAR'
 print(o.name,len(x),flush=True)
b.ops.object.empty_add(type='PLAIN_AXES');travel=b.context.object;travel.name='Walk   •   root motion'
for o in [skin,details,mane,tail]:
 animate(o);o.parent=travel
for f in (1,121):
 travel.location.x=(f-1)/T*stride;travel.keyframe_insert('location',frame=f)
for c in travel.animation_data.action.fcurves:
 for p in c.keyframe_points:p.interpolation='LINEAR'
s.frame_start=1;s.frame_end=120;s.render.fps=30
s.frame_set(7)
s.world=b.data.worlds.new('Open pasture');s.world.use_nodes=True
def tex(t,kind,path):
 img=b.data.images.load(assets+path,check_existing=True)
 n=t.nodes.new(kind);n.image=img;return n
t=s.world.node_tree;ns=t.nodes;link=t.links.new
bg=ns.get('Background');bg.inputs[1].default_value=.52
env=tex(t,'ShaderNodeTexEnvironment','meadow_2.hdr')
mapping=ns.new('ShaderNodeMapping');mapping.inputs[2].default_value[2]=1.39
link(ns.new('ShaderNodeTexCoord').outputs[0],mapping.inputs[0]);link(mapping.outputs[0],env.inputs[0]);link(env.outputs[0],bg.inputs[0])
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def ground():
 m=mat('Bridle track',(.13,.085,.05),.91);t=m.node_tree;n=t.nodes;l=t.links.new;p=n.get('Principled BSDF')
 coord=n.new('ShaderNodeTexCoord').outputs['Object']
 a=n.new('ShaderNodeVectorMath');a.operation='SCALE';a.inputs['Scale'].default_value=.32;l(coord,a.inputs[0])
 soil=tex(t,'ShaderNodeTexImage','rocky_trail_02_diff_2k.jpg');field=tex(t,'ShaderNodeTexImage','aerial_grass_rock_diff_2k.jpg')
 for h in [soil,field]:l(a.outputs[0],h.inputs[0])
 sep=n.new('ShaderNodeSeparateXYZ');l(coord,sep.inputs[0])
 def mathop(k,a,b):
  i=n.new('ShaderNodeMath');i.operation=k;l(a,i.inputs[0])
  if type(b) in (int,float):i.inputs[1].default_value=b
  else:l(b,i.inputs[1])
  return i.outputs[0]
 mask=mathop('ABSOLUTE',sep.outputs[1],0)
 q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=2.7;l(coord,q.inputs[0])
 c=mathop('ADD',mask,mathop('MULTIPLY',q.outputs[0],1.8))
 mix=n.new('ShaderNodeMixRGB');l(mathop('MULTIPLY',mathop('SUBTRACT',c,1.45),3.4),mix.inputs[0]);l(soil.outputs[0],mix.inputs[1]);l(field.outputs[0],mix.inputs[2]);l(mix.outputs[0],p.inputs[0])
 bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.025;bump.inputs['Strength'].default_value=.8;l(mix.outputs[0],bump.inputs['Height']);l(bump.outputs[0],p.inputs['Normal'])
 b.ops.mesh.primitive_plane_add(size=29);o=b.context.object;o.data.materials.append(m)
ground()
# verge and seed heads
import random
random.seed(876)
def turf():
 colors=[(.07,.077,.015),(.144,.16,.03),(.22,.225,.046),(.365,.255,.089),(.11,.122,.033),(.05,.092,.023),(.246,.193,.041),(.42,.341,.153)]
 mats=[mat('Pasture %d'%i,v,.8) for i,v in enumerate(colors)]
 for band in range(2):
  vert=[];faces=[];indices=[]
  for j in range(11000 if not band else 5000):
   x=rng(-6,8.8) if not band else rng(-2.2,6)
   y=rng(1,11) if not band else -rng(.94,2.8)
   den=.48+.25*sin(4*x+y)*sin(y*2+x*.38)+.17*sin(11*x-3*y)
   k=min(1,max(0,(abs(y)-.89-.19*sin(x*3))/.82))
   h=(.014+.143*den)*k*(1 if not band else .6)
   if h<.006:continue
   for p in range(11):
    a=rng(0,tau);c=cos(a);u=sin(a);b0=len(vert);r=rng(.002,.053);w=rng(.0014,.004)
    xx=x+r*c;yy=y+r*u;zz=h*rng(.42,1.41);lean=zz*rng(.19,.9)
    vert.extend([(xx+w*u,yy-w*c,-.003),(xx-w*u,yy+w*c,-.003),(xx+.39*c*lean-w*u*.64,yy+.39*u*lean+w*c*.64,zz*.63),(xx+.39*c*lean+w*u*.64,yy+.39*u*lean-w*c*.64,zz*.63),(xx+c*lean,yy+u*lean,zz)])
    faces.extend([(b0,b0+1,b0+2,b0+3),(b0+3,b0+2,b0+4)])
    indices.extend([random.choice([0,1,2,3,4,5,6,7 if den>.46 else 2])]*2)
  o=mesh('Meadow • verge',vert,faces,mats[0])
  for m in mats[1:]:o.data.materials.append(m)
  o.data.polygons.foreach_set('material_index',np.array(indices,dtype='i'))
  o.data.polygons.foreach_set('use_smooth',np.zeros(len(faces),dtype='?'))
turf()
# old oak boundary
oak=mat('Oak',(.047,.032,.018),.89)
n=oak.node_tree.nodes;l=oak.node_tree.links.new
noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=12
coord=n.new('ShaderNodeTexCoord');l(coord.outputs['Object'],noise.inputs[0])
mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.012,.008,.003,1);mix.inputs[2].default_value=(.12,.082,.046,1)
l(noise.outputs[0],mix.inputs[0]);l(mix.outputs[0],n.get('Principled BSDF').inputs[0])
for i in range(-10,11):
 x=i*2.63+1.47;y=5.6+x*.19
 for j in range(3):
  b.ops.mesh.primitive_cube_add(size=1,location=(x+1.31 if j else x,y+.139 if j else y,[.63,.52,1.07][j]+rng(-.009,.009)))
  o=b.context.object;o.name='Weathered timber';o.data.materials.append(oak)
  o.scale=(2.682,.075,.12) if j else (.147,.14,1.36+rng(-.03,.03));o.rotation_euler.z=.158;o.rotation_euler.y=rng(-.009,.009)

# Short velvet nap, oriented along the surface with individual variation
def fibres(skin):
 mat0=mat('Bay | fine guard hairs',(.074,.016,.005),.78)
 n=mat0.node_tree.nodes;l=mat0.node_tree.links.new
 attr=n.new('ShaderNodeAttribute');attr.attribute_name='Mahogany'
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.67,.59,.55,1)
 l(attr.outputs[0],mix.inputs[1]);l(mix.outputs[0],n.get('Principled BSDF').inputs[0])
 mod=skin.modifiers.new('Fine summer coat','NODES')
 tree=b.data.node_groups.new('Summer coat • surface growth','GeometryNodeTree');mod.node_group=tree
 tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 l=tree.links.new
 def node(kind,x,y):
  n=tree.nodes.new(kind);n.location=(x,y);return n
 src=node('NodeGroupInput',-860,180)
 end=node('NodeGroupOutput',1100,180)
 join=node('GeometryNodeJoinGeometry',870,180);l(join.outputs[0],end.inputs[0]);l(src.outputs[0],join.inputs[0])
 d=node('GeometryNodeDistributePointsOnFaces',-610,20);l(src.outputs[0],d.inputs[0]);d.inputs['Density'].default_value=61000
 tri=node('GeometryNodeMeshCircle',-650,-330);tri.fill_type='NGON';tri.inputs['Vertices'].default_value=3
 stretch=node('GeometryNodeTransform',-400,-340);stretch.inputs['Scale'].default_value=(.0058,.00031,1);stretch.inputs['Rotation'].default_value=(0,-.384,0);stretch.inputs['Translation'].default_value=(.0025,0,.00122)
 l(tri.outputs[0],stretch.inputs[0])
 orient=node('FunctionNodeAlignEulerToVector',-360,0);orient.axis='X';orient.pivot_axis='Z';orient.inputs['Vector'].default_value=(-.95,.015,-.59)
 direction=node('GeometryNodeInputNamedAttribute',-610,-160);direction.data_type='FLOAT_VECTOR';direction.inputs[0].default_value='Growth'
 reverse=node('ShaderNodeVectorMath',-480,-150);reverse.operation='SCALE';reverse.inputs['Scale'].default_value=-1;l(direction.outputs[0],reverse.inputs[0]);l(reverse.outputs[0],orient.inputs['Vector'])
 l(d.outputs['Rotation'],orient.inputs['Rotation'])
 inst=node('GeometryNodeInstanceOnPoints',-120,20);l(d.outputs[0],inst.inputs['Points']);l(orient.outputs[0],inst.inputs['Rotation']);l(stretch.outputs[0],inst.inputs['Instance'])
 r=node('FunctionNodeRandomValue',-350,-590);r.data_type='FLOAT';r.inputs[2].default_value=.39;r.inputs[3].default_value=1.19;l(r.outputs[1],inst.inputs['Scale'])
 real=node('GeometryNodeRealizeInstances',120,0);l(inst.outputs[0],real.inputs[0])
 m=node('GeometryNodeSetMaterial',400,0);m.inputs['Material'].default_value=mat0;l(real.outputs[0],m.inputs[0]);l(m.outputs[0],join.inputs[0])
 mod.show_viewport=False
fibres(skin)

d=b.data.lights.new('Skylight fill','AREA');d.energy=79;d.color=(.77,.89,1);d.size=4
o=b.data.objects.new('Skylight',d);s.collection.objects.link(o);o.location=(3.3,-2.7,3);aim(o,(.3,0,1.3));o.parent=travel
for pos,power,sz in [((2,3,3.1),270,4),((-2,3,3.8),190,4)]:
 d=b.data.lights.new('Reflected sky','AREA');d.energy=power;d.size=sz;d.color=(.91,.93,1)
 o=b.data.objects.new('Bounce',d);s.collection.objects.link(o);o.location=pos;aim(o,(.1,0,1.19));o.parent=travel
d=b.data.lights.new('Sky strip','AREA');d.shape='RECTANGLE';d.size=2.6;d.size_y=.59;d.energy=90
o=b.data.objects.new('Sky strip',d);s.collection.objects.link(o);o.location=(3,-3,3.45);aim(o,(1.5,0,1.76));o.parent=travel
d=b.data.lights.new('Late sun','SUN');d.energy=1.66;d.angle=.128;d.color=(1,.85,.69)
o=b.data.objects.new('Late sun',d);s.collection.objects.link(o);o.location=(3,-4.2,4.9);aim(o,(0,0,0))
b.ops.file.pack_all()
d=b.data.cameras.new('Tracking');cam=b.data.objects.new('Tracking',d);s.collection.objects.link(cam);cam.parent=travel;s.camera=cam;d.clip_end=600;d.lens=65
def view(pt):cam.location=pt;aim(cam,(.14,0,1.12))
view((2.96,-8.33,1.47));cam.rotation_euler=(Vector((.18,0,1.02))-cam.location).to_track_quat('-Z','Y').to_euler()
d.lens=71;d.dof.use_dof=True;d.dof.focus_distance=8.77;d.dof.aperture_fstop=1.48
s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=False;s.cycles.max_bounces=2;s.cycles.use_light_tree=True;s.cycles.sample_clamp_indirect=2;s.view_settings.exposure=-.07
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.view_settings.look='AgX - Medium High Contrast'
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
# Reference cameras follow root motion. Angles measured from the nose.
def camera_at(cam,angle,focus,radius,height,lens,stop):
 d=cam.data;t=radians(angle)
 cam.location=(focus[0]+radius*cos(t),focus[1]+radius*sin(t),height)
 cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
 d.lens=lens;d.clip_start=radius*.59;d.dof.use_dof=True;d.dof.focus_distance=(Vector(focus)-cam.location).length-.11;d.dof.aperture_fstop=stop
focus=(.185,0,1.03)
facefocus=(1.522,0,1.748)
s.camera.name='00   |   Orbit'
s.camera.data.lens=66;s.camera.data.clip_start=5.14
for i in range(121):
 t=radians(-69+3*i)
 s.camera.location=(.185+8.6*cos(t),8.6*sin(t),1.4+.21*sin(2*t+.5))
 s.camera.rotation_euler=(atan2(8.6,s.camera.location[2]-1.03),0,t+pi/2)
 for key in ['location','rotation_euler']:s.camera.keyframe_insert(key,frame=i+1)
for c in s.camera.animation_data.action.fcurves:
 for key in c.keyframe_points:key.interpolation='LINEAR'
s.camera.data.dof.focus_distance=8.5;s.camera.data.dof.aperture_fstop=3.2
for j,(title,angle) in enumerate([('Left',-90),('Near',-49),('Front',0),('Far',43),('Right',90),('Quarter',146),('Rear',180),('Back',-134),('Profile',-85),('Portrait',-39),('Blaze',5),('Cheek',65)]):
 data=b.data.cameras.new(title);o=b.data.objects.new('%02d   |   '%(j+1)+title,data)
 s.collection.objects.link(o);o.parent=travel
 if j>=8:camera_at(o,angle,facefocus,4.74,1.83,109,6.4)
 else:camera_at(o,angle,focus,8.6,1.44,69 if j not in (2,6) else 79,3.1)

s.render.filepath='//frames/'
s.render.use_persistent_data=True
for f in [1,11,21,31,41,51,61,71,81,91,101,111]:
 s.timeline_markers.new(['Near hind','Near fore','Far hind','Far fore'][((f-1)//10)%4],frame=f)
b.data.texts.new('About the walk').write('BAY    /    3 forward strides in 4 seconds at 30 fps.\nCamera tracks root motion. Shape keys hold the skin, face, mane and tail poses. Playback range 1–120. Frame 121 is the next stride boundary.\nAn original procedural study, with no motion capture.\n')

# Close-range material and hair pass
import bpy as b,numpy as np
s=b.context.scene
skin=next(o for o in s.objects if o.type=='MESH' and o.name.startswith('01   |'))
v=np.empty(3*len(skin.data.vertices),'f')
skin.data.shape_keys.key_blocks[0].data.foreach_get('co',v)
x,y,z=v.reshape(-1,3).T
def smooth(q):
 a=np.clip(q,0,1);return a*a*(3-2*a)
a=smooth((x-1.03)/.16)*smooth((z-1.557)/.15)
eye=np.exp(-((x-1.35)/.048)**2-((z-1.995)/.026)**2)
muzzle=smooth((x-1.34)/.15)*smooth((1.81-z)/.123)
density=57000+ a*185000*(1-smooth(eye*2))*(1-.85*muzzle)
def attr(name,values):
 att=skin.data.attributes.new(name,'FLOAT','POINT')
 att.data.foreach_set('value',values.astype('f'))
attr('Face coat',density)
attr('Poll to nose',a)
attr('Velvet',muzzle)
tree=skin.modifiers[0].node_group
n=tree.nodes;l=tree.links.new
field=n.new('GeometryNodeInputNamedAttribute');field.data_type='FLOAT';field.inputs[0].default_value='Face coat';field.location=(-880,-90)
l(field.outputs['Attribute'],next(o for o in n if o.type=='DISTRIBUTE_POINTS_ON_FACES').inputs['Density'])
# comb short tapered fibres toward the muzzle
direction=skin.data.attributes['Growth'];a=np.clip(a*1.8,0,1)
g=np.empty_like(v);direction.data.foreach_get('vector',g);g=g.reshape(-1,3)
theta=-.89+.24*np.sin(16*z-6*x)+.34*np.cos(18*y+9*x)
g[:,0]=g[:,0]*(1-a)-np.cos(theta)*a
g[:,1]=np.sin(y*17)*a*.17
g[:,2]=g[:,2]*(1-a)-np.sin(theta)*a
direction.data.foreach_set('vector',g.ravel())
transform=next(o for o in n if o.type=='TRANSFORM_GEOMETRY')
transform.inputs['Scale'].default_value=(.0048,.000232,1)
transform.inputs['Translation'].default_value=(.0022,0,.00089)
transform.inputs['Rotation'].default_value=(0,-.24,0)
# Textured coat and skin
mat=skin.data.materials[0]
t=mat.node_tree;n=t.nodes;l=t.links.new;p=n.get('Principled BSDF')
def subnode(tag):
 q=n.new('ShaderNodeAttribute');q.attribute_name=tag
 return q.outputs['Fac']
def vec(op,i,j):
 q=n.new('ShaderNodeVectorMath');q.operation=op;l(i,q.inputs[0]);q.inputs[1].default_value=j;return q.outputs[0]
def tex(i,k):
 q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=k;q.inputs['Detail'].default_value=2.2;q.inputs['Roughness'].default_value=.59;l(i,q.inputs[0]);return q.outputs[0]
def mix(a,b,f):
 q=n.new('ShaderNodeMixRGB');l(a,q.inputs[1]);l(b,q.inputs[2]);l(f,q.inputs[0]);return q.outputs[0]
def stretch(a,lo,hi):
 q=n.new('ShaderNodeMapRange');l(a,q.inputs[0]);q.inputs[1].default_value=.19;q.inputs[2].default_value=.81;q.inputs[3].default_value=lo;q.inputs[4].default_value=hi;return q.outputs[0]
c=vec('MULTIPLY',n.new('ShaderNodeTexCoord').outputs[0],(2.64,.62,2.38))
r=n.new('ShaderNodeVectorRotate');r.rotation_type='Y_AXIS';r.inputs['Angle'].default_value=-.97;l(c,r.inputs[0])
face=tex(vec('MULTIPLY',r.outputs[0],(54,378,480)),1)
body=tex(vec('MULTIPLY',c,(62,510,550)),1)
f=mix(mix(body,face,subnode('Poll to nose')),tex(c,648),subnode('Velvet'))
clr=p.inputs[0].links[0].from_socket
m=n.new('ShaderNodeVectorMath');m.operation='SCALE';l(clr,m.inputs[0]);l(stretch(f,.046,1.95),m.inputs['Scale']);l(m.outputs[0],p.inputs[0])
q=n.new('ShaderNodeBump');q.inputs['Distance'].default_value=.00125;q.inputs['Strength'].default_value=.45;l(f,q.inputs['Height']);l(q.outputs[0],p.inputs['Normal'])
l(stretch(f,.24,.715),p.inputs['Roughness'])
# damp specular in dark mucosa
for name in ['Nasal cartilage','Eyelid']:
 p=b.data.materials[name].node_tree.nodes.get('Principled BSDF');p.inputs['Specular IOR Level'].default_value=.21
# Vary pigmentation across the guard hairs, following the underlying skin.
t=b.data.materials['Bay | fine guard hairs'].node_tree;n=t.nodes;l=t.links.new
p=n.get('Principled BSDF')
p.inputs['Roughness'].default_value=.61
coords=n.new('ShaderNodeTexCoord').outputs['Generated']
var=tex(vec('MULTIPLY',coords,(1.7,1,2.7)),125)
m=n.new('ShaderNodeVectorMath');m.operation='SCALE'
l(p.inputs[0].links[0].from_socket,m.inputs[0]);l(stretch(var,.14,2.21),m.inputs['Scale']);l(m.outputs[0],p.inputs[0])

b.ops.wm.save_as_mainfile(filepath=root+'Bay-III.blend',compress=True)

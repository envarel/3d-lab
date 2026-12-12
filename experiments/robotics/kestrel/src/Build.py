import bpy,bmesh,os,sys,math,random
from math import *
from mathutils import Vector as V,Matrix as M,Quaternion
from collections import defaultdict
from mathutils.geometry import tessellate_polygon
random.seed(56)
S=.002
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
def p(x,v,d=0):return V((x,d,1200-v))
def R(v,a):return M.Rotation(a,3,v)
def unit(v):return V(v).normalized()
def basis(d):
 d=unit(d);u=unit((Z if abs(d.z)<.95 else Y).cross(d));return u,d.cross(u),d
def polar(a,u,v):return u*cos(a)+v*sin(a)
def coord(o,x,y,z,a,b,c):return o+x*a+y*b+z*c
imgs=[]
for f in ['Wear','Finish','Etch']:
 im=bpy.data.images.load(os.path.abspath(f+'.png'));im.pack();imgs.append(im)
 if f!='Wear':im.colorspace_settings.name='Non-Color'
mats=[]
def material(n,col,metal=0,r=.4,emit=0):
 m=bpy.data.materials.new(n);mats.append(m);m.diffuse_color=(*col,1);m.use_nodes=True
 nt=m.node_tree;add=nt.nodes.new;link=nt.links.new;b=nt.nodes['Principled BSDF']
 b.inputs[0].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=r
 if emit:
  b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
 elif r>.19:
  def tex(i):
   a=add('ShaderNodeTexImage');a.image=imgs[i];a.location=(-1080,480-i*420);return a.outputs[0]
  mix=add('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*col,1);mix.location=(-520,480);link(tex(0),mix.inputs[1]);link(mix.outputs[0],b.inputs[0])
  sep=add('ShaderNodeSeparateColor');sep.location=(-710,80);link(tex(1),sep.inputs[0])
  for i,k,f in [(1,'Roughness',r*1.22),(2,'Metallic',metal)]:
   a=add('ShaderNodeMath');a.operation='MULTIPLY';a.location=(-460,280-i*155);a.inputs[1].default_value=f;link(sep.outputs[i],a.inputs[0]);link(a.outputs[0],b.inputs[k])
  a=add('ShaderNodeNormalMap');a.location=(-465,-290);a.inputs['Strength'].default_value=.56;link(tex(2),a.inputs[1]);link(a.outputs[0],b.inputs['Normal'])
 return len(mats)-1
iv=material('Porcelain | flight ceramic',(.68,.56,.44),.29,.34)
acc=material('Rescue orange',(.98,.205,.013),.34,.32)
gun=material('Black titanium',(.105,.092,.087),.79,.33)
steel=material('Brushed nickel',(.42,.38,.327),.88,.29)
dark=material('Carbon',(.022,.021,.024),.48,.43)
liner=material('Rubber',(.007,.006,.008),.12,.55)
bronze=material('Anodized copper',(.49,.204,.058),.79,.3)
glass=material('Optical black',(.013,.009,.01),.5,.15)
gold=material('Amber', (1,.265,.001),.18,.21,4)
hot=material('Filament',(1,.42,.003),0,.2,6)
ice=material('Ion',(.002,.64,1),.15,.22,5)
cold=material('Arc',(.15,.96,1),.15,.2,7)
teal=material('Oxide',(.006,.125,.185),.64,.28)
parts=defaultdict(lambda:[[],[],[],[]])
bones={}
def bone(name,at,parent=None):
 global cur
 cur=name;bones[name]=(at,parent);return name
def select(n):
 global cur
 cur=n
def mesh(v,f,m,b=0,smooth=False):
 vs,fs,ms,sm=parts[cur, b]
 i=len(vs);vs.extend(v)
 for face in f:
  fs.append(tuple(i+j for j in face));ms.append(m);sm.append(smooth)
def grid(rows,m,loop=False,smooth=True,b=0):
 n=len(rows[0]);f=[]
 for i in range(len(rows)-1):
  for j in range(n if loop else n-1):
   a=i*n+j;d=i*n+(j+1)%n;f.append((a,d,d+n,a+n))
 mesh(sum(rows,[]),f,m,b,smooth)
def lathe(c,d,profile,m,n=32,start=0,end=tau):
 u,v,d=basis(d);full=abs(end-start-tau)<.0001
 dirs=[polar(start+(end-start)*j/n,u,v) for j in range(n if full else n+1)]
 rows=[[c+d*h+a*r for a in dirs] for h,r in profile]
 grid(rows,m,full,True)
 if not full:
  for j in [0,-1]:mesh([r[j] for r in rows],[range(len(rows)-1)],m)
def tube(c,d,r,l,m,n=16,be=0):
 u,v,d=basis(d);h=l*.5;t=min(be,h*.68,r*.46)
 prof=[(-h,r-t),(-h+t,r),(h-t,r),(h,r-t)] if t else [(-h,r),(h,r)]
 lathe(c,d,prof,m,n)
 for g in [-1,1]:
  mesh([c+d*(g*h)+polar(j*tau/n,u,v)*(r-t) for j in range(n)],[range(n)],m)
def rod(a,b,r,m,n=12,be=0):tube((a+b)*.5,b-a,r,(b-a).length,m,n,be)
def ring(c,d,r,w,l,m,n=36,start=0,end=tau,be=1):
 a=l*.5;t=min(w*.36,a*.52,be)
 q=[(-a,r-t),(-a+t,r),(a-t,r),(a,r-t),(a,r-w+t),(a-t,r-w),(-a+t,r-w),(-a,r-w+t)] if t else [(-a,r),(a,r),(a,r-w),(-a,r-w)]
 lathe(c,d,q+[q[0]],m,n,start,end)
def plate(q,extrude,m,b=1.8):
 q=[V(t) for t in q];n=len(q)
 f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 mesh(q+[v+extrude for v in q],f,m,b)
def box(o,u,v,d,a,b,h,m,bev=1.8):
 u=unit(u)*a*.5;v=unit(v)*b*.5;d=unit(d)*h*.5
 plate([o-d+u+v,o-d-u+v,o-d-u-v,o-d+u-v],2*d,m,bev)
def rail(a,b,w,h,m,d=Y,bev=1.8):
 x=unit(b-a);y=unit(d.cross(x));box((a+b)/2,x,y,x.cross(y),(b-a).length,w,h,m,bev)
def hose(points,r,m,n=10):
 rows=[]
 for i,c in enumerate(points):
  d=unit(points[min(len(points)-1,i+1)]-points[max(0,i-1)])
  if i==0:u,v,d=basis(d)
  else:v=unit(d.cross(u));u=v.cross(d)
  rows.append([c+r*polar(j*tau/n,u,v) for j in range(n)])
 grid(rows,m,True)
def bolt(c,d,r=3):
 d=unit(d);tube(c,d,r,1.85,dark,8);tube(c+d*1.1,d,r*.66,1,steel,6);tube(c+d*1.7,d,r*.36,.6,liner,6)
def arc(c,d,r,a,b,w,m,n=10):
 u,v,d=basis(d);hose([c+r*polar(a+(b-a)*i/n,u,v) for i in range(n+1)],w,m,6)
def outline(q,depth,d,m=iv,b=2.6,fast=True):
 plate(q,-d*depth,m,b)
 if fast:
  center=sum(q,O.copy())/len(q)
  for a in q:
   if (a-center).length>29:bolt(a+unit(center-a)*10+d*.6,d,2.65)
def shell(stations,m,n=20):
 rows=[]
 for z,w,fr,ba in stations:
  rows.append([p(w*cos(tau*j/n),z,(ba-fr)/2+(ba+fr)*sin(tau*j/n)/2) for j in range(n)])
 grid(rows,m,True,False)
bone('Hover',p(0,550))
bone('Hull',p(0,478),'Hover')
shell([(186,18,20,20),(216,87,87,82),(295,188,162,138),(410,189,181,150),(520,157,140,130),(620,115,91,98),(703,71,68,69)],dark,24)
shell([(177,9,15,14),(205,86,84,79),(241,137,113,99),(295,184,153,125),(321,181,182,132)],iv,32)
# face and recessed visor
def face(g,pts,m=iv,b=2.6,fast=True,side=-1,th=12):
 q=[p(g*x,v,side*d) for x,v,d in pts];outline(q,th,Y*side,m,b,fast)
def mirror(q):return [(-x,z,d) for x,z,d in q[:0:-1]]+q
for g in [-1,1]:
 face(g,[(0,331,215),(137,309,146),(160,319,145),(102,378,174),(0,423,223)],glass,3,False,th=29)
 face(g,[(0,175,12),(49,184,46),(58,226,124),(42,267,185),(0,268,198)],iv,2)
 face(g,[(0,268,199),(42,267,185),(18,335,243),(0,337,246)],iv,2,False)
 face(g,[(49,184,46),(106,204,66),(152,257,103),(148,306,164),(18,335,242),(42,267,185),(58,226,124)],iv,3)
 face(g,[(106,204,66),(167,245,56),(211,294,76),(162,322,135),(148,305,161),(152,257,103)],iv,3)
 face(g,[(0,427,238),(14,425,236),(26,393,230),(128,352,175),(165,314,140),(198,320,97),(182,382,104),(127,418,150),(94,483,176),(62,544,184),(40,568,184),(14,636,197),(0,637,200)],iv,3.4,False,th=22)
 face(g,[(0,436,242),(18,430,238),(56,405,219),(78,454,204),(49,544,200),(11,627,207),(0,629,210)],iv,1.6,False)
 face(g,[(138,354,172),(166,316,139),(204,298,86),(188,365,110),(142,392,160)],iv,1.8,False)
 face(g,[(147,358,170),(164,344,152),(190,328,123),(184,343,133),(150,371,172)],dark,1,False)
 face(g,[(104,490,170),(207,437,93),(190,528,104),(133,552,145),(96,603,157),(54,621,176)],iv,3)
 face(g,[(106,502,173),(155,477,144),(119,554,160),(93,603,164),(62,615,177)],iv,1.8,False)
 face(g,[(89,570,175),(76,580,181),(71,594,182),(91,583,176)],gold,0,False,th=2)
 for x,v,d in [(36,404,228),(118,371,185),(79,464,205),(42,551,205),(10,620,211),(139,405,149),(159,334,153),(65,285,192)]:bolt(p(g*x,v,-d),-Y)
 for i in range(3):
  a=p(g*(123+i*18),462-9*i,-153+i*14);b=a+V((g*13,0,47))
  rail(a,b,14,12,gun);rail(a-Y*7,b-Y*7,3,2,gold,bev=0)
 for i in range(2):
  a=p(g*(65+i*22),653,-62);b=p(g*(88+i*23),580,-82)
  rod(a,b,12,gun);rod(a-Y*12,b-Y*12,2,gold)
# painted stripe following helmet
face(1,mirror([(0,343,225),(61,335,204),(52,363,211),(0,373,230)]),glass,2,False)
for g in [-1,1]:
 a=p(0,358,-237);b=p(52*g,347,-217)
 rail(a,b,7,5,gold,bev=0);rail(a-Y*3,b-Y*3,2,1,hot,bev=0)
# rear plates
for g in [-1,1]:
 face(g,[(0,176,15),(55,186,47),(48,293,169),(0,300,178)],iv,2,True,1)
 face(g,[(55,186,47),(124,216,72),(206,296,85),(145,325,145),(64,362,169),(39,315,179),(48,293,169)],iv,2.6,True,1)
 face(g,[(60,373,170),(142,325,149),(193,346,110),(175,398,120),(108,455,155),(72,556,134),(40,586,129),(46,465,172)],iv,3,True,1)
 face(g,[(106,501,147),(205,438,93),(168,538,115),(84,603,136)],iv,2.6,True,1)
 face(g,[(105,366,166),(152,343,148),(175,355,134),(169,371,140),(116,399,165)],dark,1,False,1)
 for i in range(6):rod(p(g*(113+i*9),367-i*4,169-i*4),p(g*(119+i*9),391-i*4,167-i*4),1.65,steel,6)
 for i in range(3):rail(p(g*(123+16*i),467-i*9,137-i*12),p(g*(135+16*i),418-i*8,141-i*12),4,5,gold,bev=0)

for i in range(6):
 v=345+38*i;d=169-i*5
 for g in [-1,1]:
  a=p(0,v+6,d);b=p(g*36,v,d-5)
  rail(a,b,26,22,gun);rail(a+Y*12,b+Y*12,4,3,gold,bev=0)
# hover drive
for v,r,h,m in [(638,114,46,gun),(669,94,38,dark),(700,104,32,gun),(715,120,24,gun),(740,108,19,dark),(762,86,32,gun),(786,68,18,liner),(796,57,9,gold),(804,51,9,bronze),(810,41,6,hot)]:
 tube(p(0,v),Z,r,h,m,14,4)
for i in range(12):
 a=tau*i/12
 ring(p(0,713),Z,123,22,42,gun,3,a+.014,a+tau/12-.014,4)
 ring(p(0,765),Z,88,14,25,gun,2,a+.02,a+tau/12-.02,3)
rail(p(-26,719,-123),p(26,719,-123),4,3,gold,bev=0)
for g,tag in [(-1,'L'),(1,'R')]:
 center=p(g*425,230,15)
 axis=unit(V((-g*.705,-.704,.096)))
 u,v,axis=basis(axis)
 def radial(a):return polar(a,u,v)
 def T(a,r,z):return center+radial(a)*r+axis*z
 pod=bone('Nacelle.'+tag,center,'Hull')
 ring(center,axis,214,40,112,dark,72,be=7)
 ring(center+axis*52,axis,196,16,15,gun,72,be=3)
 ring(center-axis*53,axis,195,14,15,gun,72,be=3)
 ring(center,axis,179,4,95,liner,72)
 tube(center-axis*33,axis,177,3,liner,56)
 for j in range(4):
  a=j*pi/2+.16
  arc(center+axis*62,axis,184,a,a+.44,3.4,gold,12)
  arc(center-axis*58,axis,182,a,a+.4,2.8,gold,12)
  for k in range(5):
   q=T(a+.48+k*.044,187,62);bolt(q,axis,2)

 for j in range(12):
  a=tau*j/12;b=a+tau/12
  ring(center+axis*9,axis,222,32,91,iv,6,a+.005,b-.005,7)
  ring(center-axis*43,axis,219,26,13,iv,6,a+.007,b-.007,2)
  ring(center-axis*59,axis,213,22,17,gun,6,a+.009,b-.009,3)
  for h in [a+.04,b-.04]:
   bolt(T(h,204,55),axis,3.4);bolt(T(h,223,32),radial(h),3)
  if j%3==1:
   ring(center+axis*9,axis,224,9,30,dark,4,a+.134,b-.134,1)
   for k in range(6):
    t=a+.154+k*.043
    rod(T(t,224,-4),T(t,224,22),1.7,bronze,6)
  if j%3==0:
   ring(center+axis*10,axis,224,6,14,gun,5,a+.13,b-.13,1)
   ring(center+axis*10,axis,226,4,6,gold,5,a+.15,b-.15,0)
   for k in [-1,1]:
    arc(center+axis*(k*46),axis,178,a+.038,b-.038,2.6,gold)
    arc(center+axis*(k*46),axis,177,a+.06,b-.06,.97,hot)
  rail(T(a,53,-48),T(a,185,-46),8,13,gun,axis)
  rail(T(a,92,-55),T(a,170,-53),3,3,steel,axis,0)
 for h,r,l,m in [(-42,92,37,gun),(-64,77,12,dark),(-74,61,14,gun),(-82,49,6,steel),(-88,37,12,dark),(-95,28,5,gun),(16,52,113,gun),(55,56,18,dark),(68,46,15,gun),(76,35,7,steel),(81,29,6,dark),(85,21,4,gun)]:
  tube(center+axis*h,axis,r,l,m,36,3)
 for k in [-1,1]:
  for j in range(3):
   a=j*tau/3
   arc(center+axis*(78 if k==1 else -87),axis,39,a+.1,a+1.95,2.8,gold)
  for j in range(24):
   a=tau*j/24
   ring(center+axis*k*55,axis,59,7,14,gun,2,a,a+.21,1)
 for a in [1,4.4]:
  hose([T(a,72,-57),T(a,91,-76),T(a,149,-77),T(a,176,-58)],8,dark)
  rod(T(a,100,-77),T(a,119,-77),10,steel)
 bone('Impeller.'+tag,center,pod)
 for j in range(9):
  rows=[]
  for i in range(11):
   t=i/10;r=48+124*t;row=[]
   for k in range(6):
    f=k/5;angle=j*tau/9+g*(.42*t*t+.15*t+(f-.5)*(.64-.34*t+.09*sin(t*pi)))
    row.append(T(angle,r,4+(f-.45)*(37+15*t)+sin(f*pi)*9-6*t))
   rows.append(row)
  grid(rows,gun)
  grid([[q-axis*3 for q in row[::-1]] for row in rows],gun)
  for edge in [rows[0],rows[-1],[row[0] for row in rows],[row[-1] for row in rows]]:
   grid([edge,[q-axis*3 for q in edge]],gun)
 select('Hull')
 a=p(161*g,411);b=p(317*g,410)
 rod(a,b,75,dark,20,4)
 for x,r,w,m in [(186,91,19,gun),(204,76,11,steel),(216,82,14,gun),(232,70,18,liner),(248,64,20,gun)]:
  tube(p(g*x,408),X,r,w,m,24,3)
 for h in [-1,1]:
  q=[p(g*213,345,h*39),p(g*247,289,h*65),p(g*301,305,h*72),p(g*351,417,h*34),p(g*386,433,h*29)]
  hose(q,17,gun)
  for i in range(1,4):tube(q[i],q[i+1]-q[i-1],22,20,steel,12,2)
  face(g,[(203,375,64),(215,291,72),(245,247,72),(291,236,66),(315,253,54),(332,330,75),(299,349,96),(257,348,103)],iv,4,True,h,44)
  face(g,[(222,362,93),(242,281,91),(264,247,80),(286,249,74),(275,309,102),(300,338,106),(259,344,110)],iv,2,True,h,14)
 # arms
 shoulder=p(g*276,407,0);elbow=p(g*386,574,-36)
 upper=bone('Shoulder.'+tag,shoulder,'Hull')
 d=unit(elbow-shoulder);x=unit(d.cross(Y));y=unit(d.cross(x))
 def A(t,a=0,b=0):return shoulder+d*t+x*a+y*b
 rod(shoulder,elbow,46,dark,14,3)
 for h,r,l,m in [(15,61,64,gun),(49,58,16,dark),(83,45,46,gun),(109,43,13,steel),(138,39,58,liner),(169,46,17,gun)]:
  tube(A(h),d,r,l,m,12,3)
 for j in range(6):
  t=tau*j/6
  ring(A(42),d,68,16,82,gun,2,t+.023,t+1.014,3)
 for k in [-1,1]:
  rod(A(63,0,49*k),A(166,0,49*k),19,dark)
  for t,r,l,m in [(79,18,27,gun),(98,16,6,bronze),(123,13,45,steel),(148,16,8,bronze),(163,18,17,gun)]:tube(A(t,0,54*k),d,r,l,m,14,1.3)
  rail(A(30,0,69*k),A(70,0,69*k),45,9,gun,y)
  bolt(A(40,0,74*k),y*k,4)
  rail(A(68,41*k),A(151,41*k),26,16,gun,x)
 q=[A(52,-42*g,6),A(78,-65*g,8),A(130,-77*g,9),A(172,-37*g,6)]
 hose(q,8,liner)
 for i in range(10):tube(q[1].lerp(q[2],i/10),q[2]-q[1],9,3,gun,10)
 for k in [-1,1]:
  for a,r,l,m in [(35,58,33,gun),(55,52,13,dark),(66,45,11,steel),(73,38,7,gun),(78,24,8,bronze),(83,16,5,liner)]:
   tube(elbow+x*(k*a),x,r,l,m,20,2)
  ring(elbow+x*k*84,x,18,3,4,gold,24)
 lower=bone('Forearm.'+tag,elbow,upper)
 d=unit(V((g*.31,-.61 if g>0 else -.28,-.84)))
 x=unit(d.cross(Y));y=d.cross(x)
 def B(t,a=0,b=0):return elbow+d*t+x*a+y*b
 def sleeve(t,r,w,m,n=20):tube(B(t),d,r,w,m,n,min(4,w*.2))
 def cuff(t,r,w,dep,num,m,skip=[]):
  for j in range(num):
   if j in skip:continue
   a=tau*j/num;ring(B(t),d,r,dep,w,m,4,a+.015,a+tau/num-.015,3)
 for t,r,l,m in [(6,46,61,gun),(32,53,17,dark),(51,48,37,steel),(67,61,16,gun)]:sleeve(t,r,l,m)
 if g==1:
  for t,r,l,m in [(91,91,41,gun),(118,104,39,dark),(208,93,178,gun),(283,117,65,dark),(326,100,35,steel),(350,99,22,gun),(369,84,25,dark),(383,72,9,teal)]:
   sleeve(t,r,l,m,32)
  cuff(132,115,67,22,8,iv);cuff(294,123,71,19,8,iv)
  cuff(210,116,111,19,8,iv,[1,2,5,6]);cuff(339,111,31,19,10,gun)
  for k in [-1,1]:
   for j in [-1,1]:
    rod(B(147,j*21,k*96),B(272,j*21,k*96),8,teal)
    rod(B(167,j*21,k*96),B(253,j*21,k*96),11,ice)
    rod(B(168,j*21,k*107),B(252,j*21,k*107),3,cold,8)
    for t in [164,256]:tube(B(t,j*21,k*96),d,16,16,steel,14,2)
    hose([B(239,j*83,k*71),B(265,j*91,k*96),B(325,j*91,k*96),B(349,j*79,k*74)],9,steel)
    tube(B(287,j*91,k*96),d,12,16,gun)
    for t in [125,288,315]:bolt(B(t,35*j,119*k if t>200 else 111*k),y*k,3.8)
   rail(B(82,k*66,50),B(121,k*88,53),29,15,gun,x)
  bone('Iris',B(350),lower)
  for j in range(10):
   a=j*tau/10
   ring(B(364),d,102,21,44,gun,3,a+.027,a+.6,3)
   ring(B(387),d,97,13,8,steel,3,a+.027,a+.6,1.5)
   arc(B(392),d,87,a+.04,a+.59,3,ice,6)
   ring(B(380),d,69,13,13,teal,3,a,a+.59,1)
  for t,r,w,l,m in [(388,69,6,7,ice),(390,61,6,5,cold),(389,52,10,6,dark),(389,40,4,6,teal),(391,26,4,4,ice)]:ring(B(t),d,r,w,l,m,40)
  sleeve(389,22,5,teal)
 else:
  sleeve(128,66,141,dark);cuff(117,86,104,22,7,gun)
  for j in range(7):
   a=tau*j/7;q=polar(a,x,y)
   rod(B(120)+q*59,B(203)+q*59,9,steel)
   tube(B(177)+q*59,d,12,14,gun,10)
   tube(B(188)+q*59,d,10,4,bronze,10)
   bolt(B(108)+q*85,q,3)
  rail(B(85,-45,69),B(134,-45,69),14,13,steel,y)
  rail(B(90,-45,77),B(130,-45,77),4,4,gold,y,0)
  sleeve(202,57,24,steel)
  hand=bone('Wrist',B(212),lower)
  sleeve(228,67,40,liner)
  box(B(275),x,y,d,211,153,130,dark,8)
  for j in [-1,0,1]:
   box(B(273,j*62,63),x,y,d,60,39,121,gun,6)
   box(B(289,j*62,-64),x,y,d,60,29,74,gun,5)
   for k in [-1,1]:bolt(B(315,j*62+19*k,83),y,3)
  box(B(260,0,78),x,y,d,178,33,82,gun,6)
  box(B(265,-47,98),x,y,d,22,8,39,bronze,3)
  box(B(265,-47,103),x,y,d,11,3,26,gold,1.8)
  for j in [-1,0,1]:
   base=B(339,j*65)
   digit=bone('Digit.'+str(j+1),base,hand)
   tube(base,x,34,56,gun,12,3)
   tube(base,d,20,83,steel)
   tube(base+d*29,d,27,37,dark,10,3)
   box(base+d*23+y*20,x,y,d,47,30,53,gun,5)
   tube(base+d*48,d,21,9,bronze)
   tube(base+d*54,d,16,7,gold)
   bone('Talon.'+str(j+1),base+d*49,digit)
   rows=[]
   for i in range(13):
    t=i/12;pos=base+d*(53+165*t-22*t*t)+x*(98*t*t-18*j*t*t)-y*(45*t*t)
    rows.append([pos+polar(k*tau/10,x,y)*max(.25,17*(1-t**1.5)) for k in range(10)])
   grid(rows,gold,True)
   hose([row[2] for row in rows[:-2]],1.35,hot,6)
  thumb=bone('Thumb',B(244,94),hand)
  for a,b in [(B(244,85),B(278,130)),(B(278,130),B(334,115)),(B(334,115),B(351,87))]:
   tube(a,y,24,68,gun,12,3);tube(a+y*35,y,15,6,steel);bolt(a+y*39,y,6);rail(a,b,41,57,gun,y,4)
  select('Wrist')
  for i in range(3):
   x0=(i-1)*62
   box(B(276,x0,101),x,y,d,56,10,65,gun,3)
   for t in [254,298]:bolt(B(t,x0+17,108),y,3.5)
  for i in [-1,1]:
   rail(B(239,i*88,84),B(311,i*92,85),16,14,gun,y)
  rail(B(256,-42,108),B(282,-42,108),10,4,gold,y,0)
select('Hull')
for g in [-1,1]:
 for a in range(4):
  x1=g*(71+10*a)
  rod(p(x1,598,-89),p(x1*.81,677,-69),4,steel)
  rod(p(x1,598,89),p(x1*.81,677,69),4,steel)
 for k in [-1,1]:
  rail(p(34*g,702,k*116),p(54*g,738,k*114),8,9,steel,bev=0)
# rigid skin
ad=bpy.data.armatures.new('KESTREL | mechanical skeleton');rig=bpy.data.objects.new('Kestrel',ad)
scene.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for name,(at,par) in bones.items():
 eb=ad.edit_bones.new(name);eb.head=at*S;eb.tail=at*S+Z*.095
 if par:eb.parent=ad.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT');ad.display_type='STICK';rig.show_in_front=False
allv=[];allf=[];allm=[];alls=[];groups=defaultdict(list)
for (name,b),(verts,faces,mm,ss) in parts.items():
 if not verts:continue
 if b:
  tmp=bpy.data.meshes.new('temp');tmp.from_pydata(verts,[],faces)
  for mt in mats:tmp.materials.append(mt)
  for f,m in zip(tmp.polygons,mm):f.material_index=m
  bm=bmesh.new();bm.from_mesh(tmp);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bmesh.ops.bevel(bm,geom=list(bm.edges),offset=b,segments=2 if b>=2.5 else 1,affect='EDGES',clamp_overlap=True,material=mm[0] if len(set(mm))==1 else -1)
  bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
  bm.to_mesh(tmp);bm.free()
  verts=[v.co.copy() for v in tmp.vertices];faces=[tuple(f.vertices) for f in tmp.polygons];mm=[f.material_index for f in tmp.polygons];ss=[False]*len(mm);bpy.data.meshes.remove(tmp)
 o=len(allv);allv.extend([q*S for q in verts]);groups[name].extend(range(o,len(allv)))
 allf.extend([tuple(i+o for i in f) for f in faces]);allm.extend(mm);alls.extend(ss)
select('Hull')
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromPolygons([q/S for q in allv],[f for f,m in zip(allf,allm) if m==iv])
parts.clear()
def proj(x,v,k=-1):
 h=tree.ray_cast(p(x,v,k*400),-k*Y)[0]
 if h!=None and h.y*k>0:return h+k*Y*1.7
def stripe(fn,k=-1):
 rows=[]
 for i in range(66):
  x,v,w=fn(i/65)
  row=[proj(x+w*(j/6-.5),v,k) for j in range(7)]
  if all(t!=None for t in row):rows.append(row)
 grid(rows,acc);print("Stripe rows",len(rows))
stripe(lambda u:(67+6*sin(pi*u),194+125*u,23))
stripe(lambda u:(76-36*u**1.45,383+113*u,20*(1-u**3)+.3))
stripe(lambda u:(67+19*u,195+145*u,26),1)
for k in [-1,1]:
 for g in [-1,1]:
  for a,b in [((45,198),(46,270)),((0,267),(43,270)),((107,222),(148,301)),((116,245),(178,291)),((76,432),(52,557)),((100,499),(139,536)),((142,480),(170,526)),((130,379),(147,398))]:
   line=[]
   for j in range(23):
    t=j/22;q=proj(g*(a[0]+(b[0]-a[0])*t),a[1]+(b[1]-a[1])*t,k)
    if q!=None and (not line or (q-line[-1]).length<14):line.append(q)
   if len(line)>5:hose(line,.91,gun,5)
  for x,v in [(37,258),(38,205),(56,241),(137,295),(120,261),(64,449),(65,473),(119,506),(99,549),(164,469),(120,383),(155,381),(111,373),(74,291),(24,590),(186,300),(50,541)]:
   q=proj(g*x,v,k)
   if q!=None:bolt(q,k*Y,3.1)

for (name,b),(verts,faces,mm,ss) in parts.items():
 o=len(allv);allv.extend([q*S for q in verts]);groups[name].extend(range(o,len(allv)))
 allf.extend([tuple(i+o for i in f) for f in faces]);allm.extend(mm);alls.extend(ss)
data=bpy.data.meshes.new('Kestrel | segmented exoskeleton');data.from_pydata(allv,[],allf)
for m in mats:data.materials.append(m)
data.polygons.foreach_set('material_index',allm);data.polygons.foreach_set('use_smooth',alls);data.update()
bm=bmesh.new();bm.from_mesh(data);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(data);bm.free();data.update()
uv=data.uv_layers.new(name='Surface UV');coords=[]
for poly in data.polygons:
 a=max(range(3),key=lambda i:abs(poly.normal[i]));b=(a+1)%3;c=(a+2)%3
 for k in poly.vertices:
  pos=allv[k];coords.extend([pos[b]*2.45+.5,pos[c]*2.45+.5])
uv.data.foreach_set('uv',coords)
bot=bpy.data.objects.new('KESTREL • chassis',data);scene.collection.objects.link(bot);bot.parent=rig
for name,idx in groups.items():bot.vertex_groups.new(name=name).add(idx,1,'REPLACE')
bot.modifiers.new('Rigid bind','ARMATURE').object=rig
print('STATS',len(data.vertices),len(data.loop_triangles),len(bones),[m.name for i,m in enumerate(mats) if i not in set(allm)],flush=True)
from mathutils import Euler
scene.render.fps=60
rig.animation_data_create()
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def motion(n,t):
 def step(a,b):return smooth((t-a)/(b-a))
 def pulse(a,b,c,d):return step(a,b)-step(c,d)
 loop=n in ('Hover','Cruise','Bank_L','Bank_R','Reverse','Boost','Guard','Rotors')
 w=t*tau;wave=sin(w);idle=sin(w*2);ease=1 if loop else pulse(0,.16,.78,1)
 tilt=roll=yaw=0;lift=.057*wave*ease;side=.023*idle*ease;reach=close=spread=pod=twist=curl=lean=0
 shoulder=[0,0];elbow=[0,0];flick=0;flare=0
 rot=t;iris=0
 if n=='Rotors':return {},O,t,0
 if n=='Cruise':tilt=11;pod=-17;lean=10;lift*=.55
 if n=='Reverse':tilt=-9;pod=14;lean=-10
 if n.startswith('Bank'):
  g=1 if n.endswith('R') else -1;roll=13*g;yaw=5*g;twist=-10*g;spread=6
 if n=='Boost':tilt=19;lean=21;pod=-23;spread=5;lift*=.32;flare=1
 if n=='Guard':elbow=[-40,-37];shoulder=[-11,-8];curl=.72;twist=14;spread=-7
 if n in ['Startup','Shutdown']:
  u=t if n=='Startup' else 1-t
  rest=1-smooth((u-.14)/.62)
  rot=u*u if n=='Startup' else 1-u*u
  lift=-.135*rest+.055*sin(pi*smooth((u-.4)/.6));side=0;tilt=8*rest;pod=19*rest;curl=rest;spread=-6*rest;elbow=[-12*rest,-14*rest];flare=1-rest
 if n=='Scan':
  yaw=26*step(.04,.3)-51*step(.36,.69)+25*step(.75,1)
  tilt=5*sin(2*w)*ease;pod=7*wave;twist=-yaw*.55;elbow=[-8*ease,-17*ease];iris=sin(pi*t)**2*.5
 if n=='Grasp':
  reach=pulse(0,.28,.71,1);shoulder[0]=-19*reach;elbow[0]=-36*reach
  curl=pulse(.26,.48,.62,.9)*1.1;flick=-16*reach;twist=18*reach;spread=-5*reach
 if n=='Sweep':
  prep=pulse(0,.22,.26,.5);swing=pulse(.24,.47,.57,.96)
  shoulder[0]=14*prep-48*swing;elbow[0]=-42*prep-25*swing
  yaw=-20*prep+25*swing;spread=12*prep-8*swing;twist=-26*swing;roll=-6*swing
  shoulder[1]=14*swing;curl=.36*prep;flick=36*swing;lift+=.09*swing
 if n=='Iris_Pulse':
  reach=pulse(0,.27,.7,1);flare=pulse(.21,.42,.45,.67)
  shock=pulse(.42,.5,.51,.7)
  shoulder[1]=-18*reach+14*shock;elbow[1]=-38*reach+8*shock;tilt=-8*shock;yaw=-11*reach;spread=-4*reach
  iris=2*step(.17,.79);lift+=.076*shock
 if n=='Stagger':
  hit=pulse(0,.17,.2,.67)-.3*pulse(.33,.61,.63,.99)
  tilt=-15*hit;roll=-9*hit;yaw=13*hit;lift=-.09*hit;spread=12*hit;elbow=[-18*hit,-26*hit];pod=21*hit
 if n=='Dodge_L' or n=='Dodge_R':
  g=1 if n.endswith('R') else -1
  dash=pulse(.01,.24,.27,.57)-.65*pulse(.3,.57,.61,.96)
  side=g*.34*sin(pi*t)**2;roll=g*19*dash;yaw=g*10*dash;tilt=8*ease;spread=7*ease;pod=-14*ease;lift+=.17*sin(pi*t)**2
 if n=='Power_Loss':
  droop=step(.21,.89);lift=.1*sin(5*w)*(1-t)*sin(pi*t)-.18*droop
  tilt=12*droop;roll=9*sin(w*3)*ease;yaw=18*ease;pod=25*droop;spread=-6*droop;curl=droop;rot=1-(1-t)**2;elbow=[-28*droop,-17*droop]
 angles={'Hull':(tilt+1.4*idle*ease,roll+1.6*wave*ease,yaw+1.5*wave*ease)}
 for i,(g,tag) in enumerate([(-1,'L'),(1,'R')]):
  angles['Nacelle.'+tag]=(pod+2.5*wave*ease,2*g*idle*ease,g*3*wave*ease)
  angles['Shoulder.'+tag]=(lean+shoulder[i]+2*g*wave*ease,-g*spread+twist*.25+g*1.8*idle*ease,g*twist*.34)
  angles['Forearm.'+tag]=(elbow[i]+3*idle*ease,twist*.35,-g*reach*8)
 angles['Wrist']=(flick,-twist,twist+wave*3*ease)
 for i in range(3):
  angles['Digit.'+str(i)]=(curl*24,(1-i)*(9*reach-6*curl),0)
  angles['Talon.'+str(i)]=(curl*36+2*wave*ease,-16*curl,0)
 angles['Thumb']=(28*curl,22*curl-8*reach,0)
 return angles,V((side,0,lift)),rot,iris
clips=[('Hover',180,5),('Rotors',60,2),('Startup',120,2),('Shutdown',120,2),('Scan',180,5),('Cruise',120,5),('Reverse',120,4),('Bank_L',120,4),('Bank_R',120,4),('Boost',90,5),('Dodge_L',60,3),('Dodge_R',60,3),('Guard',120,4),('Grasp',120,3),('Sweep',72,3),('Iris_Pulse',90,3),('Stagger',60,2),('Power_Loss',120,2)]
for name,duration,turns in clips:
 act=bpy.data.actions.new(name);act.use_fake_user=True;rig.animation_data.action=act
 last={}
 for i in range(0,duration+1,2):
  angles,location,spin,iris=motion(name,i/duration)
  for bn,pb in rig.pose.bones.items():
   if name=='Rotors' and not bn.startswith('Impeller'):continue
   basisq=pb.bone.matrix_local.to_quaternion()
   if bn=='Hover':
    pb.location=basisq.inverted()@location;pb.keyframe_insert('location',frame=i+1,group=bn)
    continue
   if bn.startswith('Impeller'):
    g=-1 if bn.endswith('L') else 1
    q=Quaternion(unit(V((-g*.705,-.704,.096))),g*turns*tau*spin)
   elif bn=='Iris':
    q=Quaternion(unit(V((.31,-.61,-.84))),tau*iris)
   else:q=Euler(tuple(radians(a) for a in angles.get(bn,(0,0,0)))).to_quaternion()
   q=basisq.inverted()@q@basisq
   if bn in last and q.dot(last[bn])<0:q.negate()
   last[bn]=q;pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=i+1,group=bn)
 for fc in act.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
rig.animation_data.action=bpy.data.actions['Hover']
scene.frame_start=1;scene.frame_end=180;scene.frame_set(1)
s=scene
s.world=bpy.data.worlds.new('Hangar');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.22,.207,1)
def aim(o):o.rotation_euler=(V((0,0,1.24))-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,pos,w,l,h,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=w;d.shape='RECTANGLE';d.size=l;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);o.location=pos;aim(o)
light('Key',(-3,-4,5),300,3,3,(1,.84,.7));light('Panel',(3,-2,3.7),190,1.2,3,(.82,.9,1));light('Rim',(1,2,4),370,3,.8,(1,.87,.74));light('Kicker',(-3,2,1.6),135,2,2,(.78,.86,1))
bpy.ops.mesh.primitive_plane_add(size=2000);floor=bpy.context.object;floor.name='Studio';floor.data.materials.append(mats[material('Backdrop',(.205,.17,.15),0,.18)])
floor.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.81
vs=[];fs=[]
for i in range(129):
 for j in range(19):
  a=i*tau/128;t=min(1,j/16)*pi/2
  r=7+3*sin(t)
  vs.append((r*cos(a),r*sin(a),3*(1-cos(t))+max(0,j-16)*7-.003))
  if i*j:
   k=len(vs)-1;fs.append((k,k-1,k-20,k-19))
me=bpy.data.meshes.new('Sweep');me.from_pydata(vs,[],fs)
for f in me.polygons:f.use_smooth=True
o=bpy.data.objects.new('Cove',me);scene.collection.objects.link(o);me.materials.append(floor.data.materials[0])
bg=me.materials[0].node_tree.nodes['Principled BSDF'];bg.inputs['Emission Color'].default_value=(.48,.403,.346,1);bg.inputs['Emission Strength'].default_value=.32
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.lens=68
cam.location=(0,-5.38,1.31);aim(cam)
s.view_settings.exposure=-.58;s.render.engine='CYCLES';s.cycles.use_denoising=False;s.cycles.samples=48;s.cycles.max_bounces=4;s.cycles.sample_clamp_indirect=2.5
s.render.resolution_x=1400;s.render.resolution_y=1400;s.render.resolution_percentage=100
s.view_settings.look='AgX - Medium High Contrast'
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear()
rl=nt.nodes.new('CompositorNodeRLayers');gl=nt.nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.8;gl.size=7;gl.location=(270,0)
co=nt.nodes.new('CompositorNodeComposite');co.location=(500,0);nt.links.new(rl.outputs[0],gl.inputs[0]);nt.links.new(gl.outputs[0],co.inputs[0])
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL';a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
s.render.filepath='//Kestrel.png'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Kestrel.blend'))
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);bot.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=os.path.abspath("Kestrel.glb"),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_frame_step=2,export_tangents=True,export_optimize_animation_size=True)
# Normalize clip times and preserve the linear tints of multiplied base textures.
import struct,json
from pathlib import Path
path=Path('Kestrel.glb');raw=path.read_bytes()
size=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+size]);binary=bytearray(raw[20+size:])
for mat in doc['materials']:
 src=bpy.data.materials[mat['name']]
 mat['pbrMetallicRoughness']['baseColorFactor']=list(src.diffuse_color)
doc['animations'].sort(key=lambda a:[k[0] for k in clips].index(a['name']))
times=set()
for anim in doc['animations']:
 cc=[];ss=[]
 for chan in anim['channels']:
  node=doc['nodes'][chan['target']['node']]['name']
  key=chan['target']['path']
  if anim['name']=='Rotors' and not node.startswith('Impeller'):continue
  if key=='scale' or (key=='translation' and node!='Hover') or (key=='rotation' and node=='Hover'):continue
  sampler=anim['samplers'][chan['sampler']];times.add(sampler['input'])
  chan['sampler']=len(ss);ss.append(sampler);cc.append(chan)
 anim['channels']=cc;anim['samplers']=ss
for idx in times:
 ac=doc['accessors'][idx];off=8+doc['bufferViews'][ac['bufferView']].get('byteOffset',0)+ac.get('byteOffset',0)
 n=ac['count'];tt=struct.unpack_from('<%df'%n,binary,off);tt=[round((t-tt[0])*60)/60 for t in tt]
 struct.pack_into('<%df'%n,binary,off,*tt);ac['min']=[0];ac['max']=[tt[-1]]
# A collapsed UV edge can yield a zero-length tangent even on emissive details.
for prim in doc['meshes'][0]['primitives']:
 attrs=prim['attributes']
 if 'TANGENT' not in attrs:continue
 def attr_offset(k):
  a=doc['accessors'][attrs[k]]
  return 8+doc['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
 to=attr_offset('TANGENT');no=attr_offset('NORMAL')
 for i in range(doc['accessors'][attrs['TANGENT']]['count']):
  x,y,z,w=struct.unpack_from('<4f',binary,to+16*i)
  if x*x+y*y+z*z<.99:
   normal=V(struct.unpack_from('<3f',binary,no+12*i))
   tx=normal.cross(X if abs(normal.x)<.9 else Y).normalized()
   struct.pack_into('<4f',binary,to+16*i,*tx,1 if w>=0 else -1)
raw=json.dumps(doc,separators=(',',':')).encode();raw+=b' '*(-len(raw)%4)
path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(raw)+len(binary),len(raw),b'JSON')+raw+binary)

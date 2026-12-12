import bpy,os,math,random as R
from math import *
from mathutils import Vector as V, Matrix, Euler
from collections import defaultdict
R.seed(561)
rr=R.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
X,Y,Z=[V(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def group(n):
 global col
 col=bpy.data.collections.new(n);s.collection.children.link(col)
def obj(n,data):
 ob=bpy.data.objects.new(n,data);col.objects.link(ob);return ob
def light(pos,power,color,r=.1,tgt=None):
 l=bpy.data.lights.new('Glow','AREA' if tgt is not None else 'POINT');l.energy=power;l.color=color;o=obj('Practical',l);o.location=pos
 if tgt is None:l.shadow_soft_size=r
 else:l.shape='DISK';l.size=r;o.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler()
warm=(1,.335,.053);ice=(.001,.87,1);blue=(.28,.55,1)
s.world=bpy.data.worlds.new('Storm');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.105,.145,.21,1)
def mat(n,c,metal=0,r=.45,power=0,tex=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);nt=m.node_tree;add=nt.nodes.new;link=nt.links.new
 b=nt.nodes.get('Principled BSDF');b.inputs[0].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=r
 if power:
  e=add('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=power;link(e.outputs[0],nt.nodes.get('Material Output').inputs[0]);m.cycles.emission_sampling='NONE'
 if tex:
  pos=add('ShaderNodeNewGeometry').outputs[0]
  def noise(scale,d=5):
   q=add('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=d;q.inputs['Roughness'].default_value=.65;link(pos,q.inputs[0]);return q.outputs[0]
  def ramp(v,k,a,j,b):
   q=add('ShaderNodeValToRGB');u,w=q.color_ramp.elements;u.position=k;w.position=j;u.color=(*a,1);w.color=(*b,1);link(v,q.inputs[0]);return q.outputs[0]
  broad=noise(1.9);grain=noise(28,4)
  link(ramp(grain,.31,[v*.35 for v in c],.67,[v*1.65 for v in c]),b.inputs[0])
  link(ramp(broad,.41,[r*.48]*3,.56,[r*1.6]*3),b.inputs['Roughness'])
  q=add('ShaderNodeBump');q.inputs[0].default_value=.54;q.inputs[1].default_value=tex;link(grain,q.inputs['Height']);link(q.outputs[0],b.inputs['Normal'])
 return m
iron=mat('Gunmetal',(.075,.081,.091),.77,.32)
mix=defaultdict(lambda:[[],[],[]])
def mesh(m,vs,fs,b=0,sm=False):
 v,f,l=mix[m,b];n=len(v);v.extend(vs)
 for face in fs:f.append(tuple(n+i for i in face));l.append(sm)
def flush(parent):
 for (m,b),(v,f,l) in mix.items():
  if not v:continue
  d=bpy.data.meshes.new(m.name);d.from_pydata(v,[],f);d.materials.append(m);d.polygons.foreach_set('use_smooth',l);d.update();o=obj(m.name,d)
  if b:
   mod=o.modifiers.new('Edge break','BEVEL');mod.width=b;mod.segments=2;mod.harden_normals=True;mod.use_clamp_overlap=False
  o.parent=parent
 mix.clear()
def box(o,a,b,c,m=iron,e=0,u=X,v=Y,w=Z):
 x=u*a*.5;y=v*b*.5;z=w*c*.5
 mesh(m,[o+i*x+j*y+k*z for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],e)
def basis(d):
 d=d.normalized();u=(Z if abs(d.z)<.93 else X).cross(d).normalized();return u,d.cross(u),d
def beam(a,b,w,h,m=iron,e=0):
 x,y,z=basis(b-a);box((a+b)/2,w,h,(b-a).length,m,e,x,y,z)
def rod(a,b,r,m=iron,n=10,r2=None):
 x,y,d=basis(b-a);dirs=[cos(i*tau/n)*x+sin(i*tau/n)*y for i in range(n)]
 mesh(m,[a+t*r for t in dirs]+[b+t*(r if r2==None else r2) for t in dirs],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],0,n>7)
 mesh(m,[a+t*r for t in dirs]+[b+t*(r if r2==None else r2) for t in dirs],[range(n-1,-1,-1),range(n,2*n)])
def path(ps,w,m,n=8):
 for a,b in zip(ps,ps[1:]):rod(a,b,w,m,n)
def ring(o,x,y,r,w,m,n=32):
 path([o+r*(x*cos(i*tau/n)+y*sin(i*tau/n)) for i in range(n+1)],w,m)
def ball(p,rx,ry,rz,m,x=X,y=Y,z=Z,n=12):
 vs=[]
 for j in range(9):
  a=j*pi/8
  for i in range(n):vs.append(p+sin(a)*(x*rx*cos(i*tau/n)+y*ry*sin(i*tau/n))+z*rz*cos(a))
 mesh(m,vs,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(8) for i in range(n)],0,True)
def face(ps,m):mesh(m,ps,[range(len(ps))])
O=V();P=lambda x,y,z:V((x,y,z))
def node(name,p=O,parent=None):
 o=obj(name,None);o.location=p;o.parent=parent;o.empty_display_size=.086;return o
def grid(rows,m,sm=True,loop=False):
 n=len(rows[0]);mesh(m,sum(rows,[]),[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(rows)-1) for i in range(n if loop else n-1)],0,sm)
def plate(vs,d,m,b=.0):
 n=len(vs);mesh(m,vs+[q+d for q in vs],[range(n-1,-1,-1),range(n,n*2)]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],b)
def cyl(o,d,r,l,m,n=20):rod(o-d*l*.5,o+d*l*.5,r,m,n)
def profile(o,u,v,d,rings,m,n=48):
 grid([[o+d*w+r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)] for w,r in rings],m,True,True)
def hoop(o,u,v,r,w,m,n=48):
 d=u.cross(v);profile(o,u,v,d,[(sin(i*pi/5)*w,r+w*cos(i*pi/5)) for i in range(11)],m,n)
black=mat('Graphite',(.012,.014,.019),.35,.34)
tire=mat('Vulcanised rubber',(.022,.023,.026),.01,.69,tex=.00066)
tread=mat('Lugs',(.033,.034,.035),.015,.64,tex=.00061)
jet=mat('Shadow',(.003,.004,.005),.02,.58)
carbon=mat('Carbon composite',(.026,.029,.035),.47,.32,tex=.00071)
steel=mat('Steel',(.35,.36,.389),.8,.256)
alu=mat('Brushed Al',(.596,.575,.548),.72,.27)
blue=mat('Velocity blue',(.011,.132,.66),.456,.225)
red=mat('Signal vermilion',(.93,.058,.009),.275,.24)
gold=mat('DSSV anodised',(.86,.419,.058),.71,.285)
white=mat('Ice white',(.932,.935,.945),.21,.25)
glass=mat('Smoked polycarbonate',(.021,.028,.033),.52,.124)
led=mat('Running light',(.79,.88,1),power=2.7)
tail=mat('Tail lamp',(.921,.019,.002),power=1.47)
cyan=mat('Instruments',(.02,.64,.96),power=1.8)
fabric=mat('Ballistic textile',(.016,.018,.021),0,.84,tex=.00031)
logo=mat('Tyre script',(.112,.109,.112),.16,.58)
font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf');font.pack()
def label(st,p,u,v,sz,m,parent,wide=1):
 d=bpy.data.curves.new(st,'FONT');d.body=st;d.size=sz;d.align_x='CENTER';d.align_y='CENTER';d.materials.append(m);d.font=font;d.extrude=.00075
 o=obj(st,d);o.parent=parent;o.location=p;o.rotation_euler=Matrix([u,v,u.cross(v)]).transposed().to_euler();o.scale.x=wide
group('00  |  DR • dynamics')
root=node('Path • metres');body=node('Sprung chassis',O,root)
L=1.47447;ft=.93599;rt=.93091;R0=.4699
group('01  |  Composite shell')
scale=2*L/467
def xx(x):return (x-433)*scale
def zz(y):return (512-y)*scale
def pt(x,y,h):return P(xx(x),y,zz(h))
def interp(x,ps):
 for (a,b),(c,d) in zip(ps,ps[1:]):
  if a<=x<=c:return b+(d-b)*(x-a)/(c-a)
 return ps[-1][1] if x>ps[-1][0] else ps[0][1]
lo=[(108,373),(119,374),(127,356),(139,337),(151,329),(166,326),(216,325),(234,327),(248,333),(264,348),(276,366),(286,411),(570,411),(582,403),(592,371),(604,343),(617,331),(631,326),(649,323),(704,322),(716,325),(730,338),(745,385),(759,388),(767,379)]
hi=[(108,314),(126,296),(142,292),(212,288),(272,289),(283,294),(456,294),(478,286),(759,282),(767,305)]
def width(x):
 return interp(x,[(108,.946),(119,1.033),(150,1.102),(218,1.115),(250,1.096),(273,1.037),(298,.915),(488,.919),(557,.994),(605,1.086),(693,1.104),(733,1.079),(760,.997),(767,.954)])
for g in [-1,1]:
 paint=mat('No22 • Wrap '+str(g),(.8,.07,.016),.235,.264)
 nt=paint.node_tree;im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(os.path.abspath('DR.png'),check_existing=True);im.image.pack();im.location=(-442,286);nt.links.new(im.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
 rows=[]
 for x in sorted(set(list(range(108,768,3))+[q[0] for q in lo+hi])):
  top=interp(x,hi);bot=interp(x,lo);a=width(x);inside=interp(x,[(108,.854),(278,.877),(380,.858),(756,.818)])
  h=bot-top
  rows.append([pt(x,g*y,z) for y,z in [(inside,top),(inside+(a-inside)*.56,top+.98),(a-.034,top+5),(a-.009,top+9),(a,top+h*.319),(a-.005,bot-6),(a-.017,bot-1),(a-.031,bot),(a-.035,bot-2)]])
 grid(rows,paint);flush(body)
 o=list(col.objects)[-1];data=o.data;uv=data.uv_layers.new(name='Factory livery')
 for loop in data.loops:
  v=data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((v.x/scale+433)/900,1-(512-v.z/scale-240)/210)
 for a,b in [(118,283),(580,749)]:
  path([pt(x,g*(width(x)-.02),interp(x,lo)-1) for x in range(a,b,3)],.009,black)
  grid([[pt(x,g*(width(x)-.035),interp(x,lo)),pt(x,g*.695,interp(x,lo)+2)] for x in range(a,b,2)],jet)
 for x,z in [(305,383),(392,399),(510,299),(226,295),(146,299),(315,302),(590,300),(743,300)]:
  cyl(pt(x,g*(width(x)+.001),z),Y,.009,.004,steel,8)
 # A pillar, roof side, intake and number board
 def side(q,y,d,m,e=.008):plate([pt(x,y*g,z) for x,z in q],Y*d*g,m,e)
 side([(304,294),(316,294),(374,215),(363,213)],.804,.056,black)
 side([(351,231),(365,212),(636,212),(650,221),(620,229),(365,229)],.764,.052,carbon)
 side([(453,292),(462,225),(451,217),(619,216),(648,272),(648,282),(492,285)],.781,.067,black,.014)
 side([(475,282),(493,268),(494,229),(617,224),(646,276),(547,277)],.848,.021,carbon)
 side([(537,224),(623,225),(648,270),(643,278),(581,279)],.87,.032,jet)
 side([(548,231),(609,230),(633,268),(586,270)],.903,.009,carbon)
 if g<0:
  for x,y in [(574,244),(589,259)]:
   cyl(pt(x,-.92,y),Y,.046,.02,steel);cyl(pt(x,-.933,y),Y,.033,.016,jet)
 side([(671,224),(775,224),(798,251),(740,276),(724,276)],.714,.026,black)
 label('22',pt(740,g*.745,246),-X*g,Z,.208,white,body,1.37)
 # side turn in, vents and mirror detail
 side([(281,310),(311,325),(303,333),(290,327)],.945,.046,black)
 for i in range(3):beam(pt(293+4*i,g*.996,318+i*2),pt(297+4*i,g*.996,323+i*2),.008,.009,iron)
 box(pt(203,.792*g,289),.259,.038,.026,black,.006)
 path([pt(116,.803*g,304),pt(132,.805*g,288),pt(159,.805*g,288)],.013,black)
 box(pt(144,.806*g,288),.137,.051,.019,iron,.006)
 box(pt(420,.816*g,299),1.54,.079,.051,black,.015)
flush(body)
# hood and roof crown
for a,b,m in [(108,312,carbon),(364,651,carbon)]:
 rows=[]
 for i in range(44):
  x=a+(b-a)*i/43;roof=a>320;h=interp(x,[(108,311),(129,293),(232,288),(261,278),(289,275),(312,274)]) if not roof else 210+5*((x-481)/156)**2
  w=.806 if roof else .854
  rows.append([pt(x,w*t,h+(4 if roof else 6)*t*t+ (6 if not roof and x>240 else 0)*abs(t)**7) for t in [-1,-.985,-.93,-.82,-.7,-.52,-.3,0,.3,.52,.7,.82,.93,.985,1]])
 grid(rows,m)
 box(pt((a+b)/2,0,221 if roof else 302),scale*(b-a)-.045,1.583 if roof else 1.676,.082,black,.026)
box(pt(536,0,212),1.32,.857,.074,black,.039)
plate([pt(x,-.43,z) for x,z in [(442,211),(449,196),(506,196),(590,214)]],Y*.86,carbon,.014)
box(pt(448,0,203),.022,.822,.071,jet,.008)
for g in [-1,1]:
 beam(pt(139,g*.408,294),pt(278,g*.408,284),.031,.024,black,.006)
 beam(pt(312,.827*g,289),pt(364,.777*g,217),.067,.076,black,.015)
box(pt(360,0,222),.11,1.588,.098,black,.022)
label('FORD',pt(353,-.294,219),-Y,Z,.076,white,body,1.04)
label('PERFORMANCE',pt(353,.131,219),-Y,Z,.069,red,body,1.04)
flush(body)
group('02  |  Grille • lighting • bumpers')
xf=xx(108);z0=1.094
F=lambda y,z,x=0:P(xf+x,y,z)
box(F(0,1.098,.049),.168,1.822,.37,black,.054)
box(F(0,1.091,-.018),.056,1.754,.308,jet,.023)
box(F(0,.9,.047),.14,2.022,.052,red,.014)
box(F(0,1.307,.09),.19,1.707,.093,carbon,.032)
for i in range(-4,5):
 box(F(0,z0+i*.0308,-.049),.019,1.696,.009,iron,.002)
 for j in range(-8,9):
  box(F(j*.093+.021*(i%2),z0+i*.0308,-.05),.013,.008,.031,black)
box(F(0,z0,-.065),.033,1.257,.09,black,.006)
for i,t in enumerate('BRONCO'):
 label(t,F((2.5-i)*.151,z0,-.089),-Y,Z,.099,red if i==1 else white,body,1.57)
for g in [-1,1]:
 c=F(g*.711,z0,-.059)
 for x,r,m in [(0,.157,iron),(-.012,.146,steel),(-.02,.135,glass),(-.026,.102,black)]:
  cyl(c+X*x,X,r,.013,m,40)
 hoop(c-X*.031,Y,Z,.116,.0063,led,48)
 box(c-Y*g*.057-X*.04,.03,.267,.044,iron,.007)
 box(c-Y*g*.056-X*.058,.013,.246,.017,led,.003)
 for k in [-1,1]:box(c+Z*k*.056-X*.036,.009,.073,.025,glass,.003)
 for q in [-1,1]:cyl(F(.872*g,z0+q*.133,-.036),X,.009,.014,steel,8)
 pts=[F(0,.819,-.116),F(.508*g,.819,-.116),F(.988*g,.842,-.048),F(1.026*g,.855,.013)]
 path(pts,.022,blue,12);path([pts[2],F(.94*g,.68,-.03),F(.528*g,.536,.027),F(.391*g,.525,.07)],.018,blue,12)
 plate([F(g*y,z,-.04) for y,z in [(.454,.786),(.931,.817),(.888,.678),(.463,.538)]],X*.082,carbon,.01)
 box(F(g*.336,.667,-.038),.216,.279,.253,iron,.018)
 box(F(.331*g,.666,-.151),.023,.084,.153,red,.007)
 box(F(.331*g,.665,-.166),.009,.038,.08,cargo if False else gold,.002)
 for h in [.687,.757]:cyl(F(.332*g,h,-.17),X,.007,.012,steel,8)
box(F(0,.786,-.035),.193,.943,.051,iron,.009)
box(F(0,.556,-.035),.193,.942,.062,iron,.009)
box(F(0,.667,.068),.042,.52,.211,jet,.004)
plate([F(y,z,x) for y,z,x in [(-.53,.553,-.108),(.53,.553,-.108),(.399,.334,.348),(-.399,.334,.348)]],-Z*.039,carbon,.008)
for g in [-1,1]:
 for i in range(3):
  q=F(.221*g,.481-i*.052,.004+i*.108)
  beam(q-Y*.137,q+Y*.137,.054,.018,iron)
 # tail light capsules
 o=pt(766,g*.846,344)
 box(o,.126,.264,.394,black,.032)
 box(o+X*.072,.042,.159,.322,glass,.011)
 for j in [-1,1]:
  box(o+X*.099+Y*.063*j,.019,.017,.288,tail,.004)
  box(o+X*.099+Z*.14*j,.019,.138,.016,tail,.004)
 for i in range(-2,3):box(o+X*.098+Z*.046*i,.014,.086,.022,red if i!=0 else white,.003)
 box(o-Z*.255,.154,.372,.107,iron,.017)
 label('FORD',pt(766,g*.842,385)+X*.089,Y,Z,.039,white,body)
flush(body)
group('03  |  Tubular cage')
def cage(points,r=.026,m=blue):
 path(points,r,m,12)
 for p in points[1:-1]:ball(p,r,r,r,m,n=10)
for g in [-1,1]:
 def c(x,y,z):return pt(x,g*y,z)
 cage([c(111,.799,366),c(144,.773,334),c(204,.652,309),c(296,.657,308),c(355,.73,321),c(366,.758,394)])
 cage([c(292,.784,402),c(307,.799,305),c(370,.731,223),c(471,.724,221),c(644,.694,224),c(664,.699,231),c(739,.71,298),c(741,.68,391)])
 cage([c(470,.771,402),c(467,.751,260),c(468,.713,223)])
 cage([c(291,.789,403),c(462,.79,401),c(584,.757,382),c(651,.704,361),c(746,.663,368)])
 cage([c(319,.772,353),c(461,.753,354),c(551,.753,284),c(733,.728,289)])
 for x in [334,382,429]:cage([c(x,.768,356),c(x,.771,401)],.018)
 cage([c(475,.76,399),c(619,.706,229)],.023)
 cage([c(359,.741,241),c(468,.72,220)],.019)
 cage([c(527,.763,401),c(650,.623,285),c(748,.687,288)],.022)
 cage([c(667,.704,226),c(741,.641,302),c(748,.623,381),c(794,.607,386),c(805,.576,409),c(755,.601,415),c(731,.641,406)],.021)
 cage([c(725,.678,300),c(694,0,223)],.022)
 cage([c(477,.747,233),c(481,0,344),c(477,.738,398)],.02)
 cage([c(675,.628,230),c(613,.679,307)],.019)
 for i in range(4):cyl(c(683+i*7,.707,252+i*6),P(.7,0,-.714),.032,.012,alu,12)
for x,y,z in [(377,.723,225),(471,.726,224),(651,.698,227),(728,.685,289),(479,.769,384),(742,.68,397),(795,.596,388),(778,.599,414),(285,.665,309),(306,.81,325)]:
 cage([pt(x,-y,z),pt(x,y,z)])
for g in [-1,1]:
 cage([pt(373,g*.67,225),pt(466,-g*.661,227)],.019)
 cage([pt(778,.58*g,414),pt(791,-.58*g,389)],.016)
flush(body)
group('04  |  Frame and driveline')
for g in [-1,1]:
 a=[P(x,y*g,z) for x,y,z in [(-2.01,.444,.659),(-1.738,.421,.614),(-1.296,.407,.623),(-.934,.469,.524),(-.674,.542,.488),(.869,.542,.488),(1.239,.461,.684),(1.681,.46,.703),(2.011,.49,.596)]]
 for u,v in zip(a,a[1:]):beam(u,v,.118,.155,iron,.012)
 for x in [-.836,-.568,.544,.842]:
  beam(P(x,.507*g,.495),P(x,.816*g,.612),.077,.082,black,.008)
 for i in range(18):cyl(P(-.78+i*.091,.604*g,.487),Y,.012,.016,steel,6)
 box(P(-.012,.77*g,.596),1.753,.142,.094,iron,.011)
for x,z in [(-1.832,.622),(-1.31,.604),(-.648,.49),(-.273,.49),(.644,.494),(1.133,.606),(1.827,.642)]:
 box(P(x,0,z),.101,.943,.104,iron,.009)
box(P(.013,0,.631),1.727,1.527,.065,carbon,.018)
box(P(.03,0,.586),1.571,.968,.02,alu,.006)
box(P(1.29,0,.881),1.069,1.232,.344,black,.034)
for x in [.869,1.289,1.713]:box(P(x,0,.89),.047,1.25,.367,steel,.009)
for g in [-1,1]:
 path([P(-1.04,g*.294,.72),P(-.771,g*.36,.484),P(-.062,g*.369,.417),P(.783,g*.363,.434),P(1.21,g*.33,.672),P(1.768,g*.341,.678),P(2.058,g*.423,.499)],.035,steel,14)
 cyl(P(.448,g*.362,.429),X,.071,.596,iron)
for x,r,l,m in [(-.996,.235,.136,alu),(-.819,.188,.237,steel),(-.535,.149,.327,alu),(-.266,.133,.259,iron),(-.112,.156,.176,black)]:
 cyl(P(x,0,.628),X,r,l,m)
for i in range(13):cyl(P(-.955+.046*i,0,.626),X,.18 if i<6 else .158,.01,iron)
rod(P(-.144,-.109,.552),P(-1.445,0,.481),.05,iron)
ball(P(-L,0,.473),.155,.17,.159,iron)
cyl(P(-L,0,.473),Y,.087,.658,iron)
flush(body)
group('05  |  5.0 V8 • induction • cooling')
box(P(-1.427,0,.828),.711,.467,.462,iron,.054)
box(P(-1.44,0,.622),.534,.435,.134,black,.026)
for g in [-1,1]:
 u=Y*.834-Z*.552*g;v=X.cross(u)
 box(P(-1.412,.221*g,.956),.721,.294,.228,alu,.029,X,u,v)
 box(P(-1.423,.269*g,1.043),.668,.235,.121,black,.025,X,u,v)
 label('POWERED BY FORD',P(-1.389,.307*g,1.117),-g*X,-g*u,.033,alu,body)
 for i in range(4):
  x=-1.671+i*.169
  cyl(P(x,.294*g,1.09),v,.036,.08,iron)
  path([P(x,.354*g,.919),P(x,.421*g,.866),P(-1.227+i*.049,.412*g,.711),P(-1.05,.293*g,.683)],.024,steel)
  path([P(x,.31*g,1.111),P(x,.359*g,1.165),P(-1.082,.362*g,1.159)],.009,jet)
 cyl(P(-1.438,.206*g,1.149),X,.019,.695,steel)
 for i in range(12):cyl(P(-1.756+i*.058,.203*g,1.149),X,.023,.006,gold)
 box(P(-1.151,.535*g,1.032),.277,.199,.262,black,.019)
 for i in range(3):box(P(-1.141,.54*g,1.167+i*.009),.24,.165,.004,iron)
 cage([P(-1.867,.53*g,.712),P(-1.748,.472*g,1.117),P(-1.094,.494*g,1.215),P(-.835,.749*g,1.222)],.023)
box(P(-1.423,0,1.145),.55,.322,.139,black,.048)
for i in range(8):
 x=-1.718+i*.079
 profile(P(x,0,1.177),Y,Z,X,[(-.038,.108),(-.03,.133),(.029,.133),(.038,.108)],iron,24)
for y,z,r in [(0,.791,.109),(-.164,.883,.076),(.174,.945,.079),(-.047,1,.055)]:
 cyl(P(-1.819,y,z),X,r,.055,steel)
 hoop(P(-1.844,y,z),Y,Z,r*.891,.011,jet)
 cyl(P(-1.859,y,z),X,.02,.019,iron,6)
path([P(-1.677,0,1.19),P(-1.804,0,1.191),P(-1.903,-.1,1.168),P(-1.9,-.399,1.097),P(-1.797,-.518,1.042)],.068,black,20)
for i in range(13):cyl(P(-1.9,-.131-i*.019,1.162-.0045*i),Y,.073,.009,iron)
# radiator
box(P(1.456,0,1.444),.117,1.298,.728,black,.043)
for i in range(52):box(P(1.519,0,1.104+i*.013),.01,1.249,.005,iron)
for g in [-1,1]:
 q=P(1.556,.309*g,1.474)
 hoop(q,Y,Z,.283,.019,iron)
 cyl(q,X,.083,.134,alu)
 for i in range(8):
  a=i*pi/4;d=Y*cos(a)+Z*sin(a)
  rod(q+X*.056,q+d*.297+X*.056,.008,black)
 p=node('Cooling fan '+str(g),q,body)
 for j in range(9):
  rows=[]
  for i in range(7):
   t=i/6;r=.057+.211*t
   rows.append([(Y*cos(a)+Z*sin(a))*r+X*((f-.5)*.043) for f in [0,.33,.66,1] for a in [tau*j/9+.47*t*t+f*.438]])
  grid(rows,iron)
 flush(p) if False else None
 # isolate only fan blades from accumulated parts
 data=mix[iron,0]
 # blades are last 252 vertices, 162 faces
 fanv,fanfaces,fanflags=data;cut=len(fanv)-252
 fd=bpy.data.meshes.new('Swept fan');fd.from_pydata(fanv[cut:],[],[tuple(v-cut for v in f) for f in fanfaces[-162:]]);fd.materials.append(iron);obj('Rotor',fd).parent=p
 del fanv[cut:];del fanfaces[-162:];del fanflags[-162:]
 for i in [1,781]:
  p.rotation_euler.x=(i-1)*.426*g;p.keyframe_insert('rotation_euler',frame=i)
 for fc in p.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 path([q+Y*g*.327,q+Y*g*.34-Z*.305,P(.89,.622*g,.695),P(-.81,.614*g,.676),P(-1.276,.518*g,.897)],.024,black)
flush(body)
group('06  |  Two-seat cockpit')
box(P(-.725,0,.981),.048,1.59,.728,black,.014)
box(P(-.566,0,1.198),.344,1.619,.253,black,.055)
box(P(-.387,0,1.176),.048,1.489,.144,iron,.009)
box(P(-.529,-.397,1.309),.31,.549,.139,carbon,.03)
box(P(-.331,-.397,1.303),.039,.312,.167,jet,.012)
box(P(-.308,-.397,1.303),.009,.26,.14,glass,.003)
label('4    083',P(-.3,-.419,1.305),Y,Z,.069,cyan,body)
for i in range(17):box(P(-.298,-.504+i*.013,1.356),.009,.008,.009,red if i>12 else cyan)
label('MOTEC',P(-.301,-.401,1.235),Y,Z,.021,white,body)
label('B R O N C O',P(-.352,.406,1.201),Y,Z,.044,steel,body)
for g in [-1,1]:
 for y in [.225,.661]:
  box(P(-.362,y*g,1.165),.06,.086,.119,black,.005)
  for k in range(5):box(P(-.326,y*g,1.128+k*.017),.013,.076,.006,steel)
 path([P(-.368,.327*g,1.099),P(-.299,.328*g,1.051),P(-.299,.546*g,1.051),P(-.368,.558*g,1.099)],.018,blue)
 for j in range(2):beam(P(-.576,g*.41+j*.124,.751),P(-.666,g*.41+j*.124,1.046),.034,.026,iron)
 # contoured bucket
 y=g*.403
 box(P(.114,y,.724),.51,.414,.105,iron,.021)
 box(P(.103,y,.794),.536,.397,.108,fabric,.039)
 u=P(.194,0,.981).normalized()
 box(P(.331,y,1.151),.115,.415,.894,carbon,.046,Y.cross(u),Y,u)
 box(P(.279,y,1.157),.084,.369,.826,fabric,.034,Y.cross(u),Y,u)
 for j in [-1,1]:
  a=y+j*.196
  plate([P(x,a,z) for x,z in [(-.168,.754),(-.131,.923),(.042,.888),(.214,1.245),(.336,1.398),(.314,.764)]],Y*j*.038,black,.012)
  box(P(.217,a,1.5),.272,.085,.175,fabric,.035)
  box(P(.307,y+.096*j,1.369),.078,.087,.056,jet,.009)
  belt=[P(.406,y+.093*j,1.236),P(.229,y+.093*j,1.371),P(.178,y+.091*j,1.318),P(.112,y+.078*j,.908),P(.026,y,.862)]
  for a1,b1 in zip(belt,belt[1:]):beam(a1,b1,.053,.013,red,.004)
  box(P(.153,y+.087*j,1.155),.025,.059,.073,steel,.005)
  beam(P(.067,y+j*.191,.859),P(.026,y,.862),.055,.029,red)
 cyl(P(.015,y,.882),Z,.036,.022,alu)
 label('sparco',P(.268,y,1.505),-Y,Z,.042,white,body)
box(P(-.086,0,.819),.693,.273,.271,carbon,.036)
box(P(-.285,0,1.062),.215,.267,.194,iron,.011)
for i in range(3):
 for j in range(5):
  cyl(P(-.173,(j-2)*.041,1.014+i*.043),X,.015,.023,[red,blue,white,gold,jet][j])
rod(P(.023,0,.945),P(-.017,0,1.145),.011,alu);ball(P(-.017,0,1.14),.034,.034,.038,black)
for i in range(3):
 box(P(-.528,-.508+i*.109,.742),.038,.077,.135,steel,.007)
rod(P(-.398,-.399,1.164),P(-.107,-.399,1.147),.031,iron)
flush(body)
steer=node('Driver • steering',P(-.119,-.399,1.164),body)
hoop(O,Y,Z,.167,.016,fabric,52)
for a in [0,pi,pi*1.5]:beam(O,Y*.16*cos(a)+Z*.16*sin(a),.037,.014,iron,.004)
cyl(O,X,.047,.059,black)
for g in [-1,1]:cyl(P(.014,.089*g,0),X,.014,.012,red if g>0 else cyan)
box(Z*.166,.038,.021,.036,haz if False else gold,.003)
flush(steer)
group('07  |  Wheels • 37 x 12.50 R17')
def wheel(h,g):
 d=Y*g
 contour=[(-.121,.213),(-.147,.24),(-.158,.306),(-.156,.374),(-.144,.417),(-.121,.444),(-.096,.451),(.096,.451),(.121,.444),(.144,.417),(.156,.374),(.158,.306),(.147,.24),(.121,.213),(-.121,.213)]
 profile(O,X,Z,d,contour,tire,64)
 for y,r,b in [(.143,.246,.009),(.159,.296,.002),(.159,.361,.002),(.154,.388,.005),(-.152,.389,.004)]:hoop(d*y,X,Z,r,b,tread,56)
 for i in range(48):
  a=i*pi/24;u=X*cos(a)+Z*sin(a);v=-X*sin(a)+Z*cos(a)
  for k in [-1,1]:
   for j in range(2):
    b=a+(.031*k if j else .024*(-1)**i);u=X*cos(b)+Z*sin(b);v=-X*sin(b)+Z*cos(b)
    c=u*(.444 if j else .448)+Y*k*(.094 if j else .033)
    l=.022 if i%2 else .025
    data=[(-l,-.03),(.009,-.034),(.022,-.021),(.019,.012),(.011,.034),(-.022,.028),(-.016,.002)]
    plate([c+v*(s+k*t*(.27 if j else -.32))+Y*t*k for s,t in data],u*(.024 if j else .0219),tread,.002)
   box(u*.421+Y*k*.135,.036,.026,.071 if i%2 else .089,tread,.004,v,Y*k,u)
 # barrel and beadlock
 profile(O,X,Z,d,[(-.147,.221),(-.146,.204),(.136,.202),(.148,.229),(-.147,.221)],black,48)
 profile(O,X,Z,d,[(.134,.196),(.142,.186),(.151,.19),(.151,.231),(.14,.237),(.132,.23),(.134,.196)],red,56)
 for j in range(24):
  a=j*tau/24;u=X*cos(a)+Z*sin(a)
  cyl(u*.214+d*.153,d,.0095,.009,iron,6)
 for j in range(8):
  a=j*tau/8;u=X*cos(a)+Z*sin(a);v=-X*sin(a)+Z*cos(a)
  for k in [-1,1]:
   beam(u*.073+d*.102,u*.199+v*.043*k+d*.122,.031,.039,black,.005)
  cyl(u*.062+d*.131,d,.015,.032,alu,6)
 cyl(d*.091,d,.096,.074,black);cyl(d*.131,d,.041,.069,iron)
 cyl(d*.168,d,.031,.016,black)
 for st,ang in [('BFGoodrich',pi/2),('MUD-TERRAIN  T/A',-pi/2)]:
  for i,ch in enumerate(st):
   a=ang+g*(i-(len(st)-1)/2)*.105;u=X*cos(a)+Z*sin(a);v=-X*sin(a)+Z*cos(a)
   if ch!=' ':label(ch,u*.326+d*.159,g*v,u,.071,logo,h)
 flush(h)
spare=node('Spare • angled cradle',P(2.021,0,.915),body)
spare.rotation_euler=Y.rotation_difference(P(.623,0,.782).normalized()).to_euler()
wheel(spare,1)
for k in [-1,1]:
 cage([P(1.942,k*.374,.566),P(2.29,k*.35,.53),P(2.378,k*.392,.674),P(2.351,k*.617,.736),P(2.031,k*.631,.85)],.019)
 box(P(1.999,.767*k,1.147),.216,.228,.271,carbon,.027)
 box(P(1.824,k*.792,1.214),.519,.186,.114,black,.034)
flush(body)
hubs={};rims={}
for i in [-1,1]:
 for g in [-1,1]:
  tag=('Front ' if i<0 else 'Rear ')+('L' if g<0 else 'R')
  h=hubs[i,g]=node('Knuckle • '+tag,P(i*L,g*(ft if i<0 else rt),R0),root)
  w=rims[i,g]=node('Rolling • '+tag,O,h);wheel(w,g)
  cyl(Y*(-.016*g),Y,.168,.029,steel,36);cyl(O,Y,.093,.097,iron)
  hoop(-Y*g*.031,X,Z,.131,.004,black)
  box(P(.126*g,-g*.012,.053),.074,.087,.159,iron,.014)
  box(P(0,-.176*g,0),.099,.063,.31,iron,.012)
  cyl(-Y*.131*g,Y,.079,.192,black)
  flush(h)
group('08  |  Long travel suspension')
axle=node('Live axle • rear',P(L,0,R0),root)
cyl(O,Y,.065,1.677,iron);ball(O,.161,.202,.153,iron)
cyl(X*.118,X,.137,.057,black);cyl(-X*.133,X,.086,.134,iron)
for j in range(12):cyl(P(.149,.113*cos(tau*j/12),.113*sin(tau*j/12)),X,.011,.019,steel,6)
for g in [-1,1]:
 for y in [.483,.581,.735]:
  cyl(Y*y*g,Y,.085,.041,black)
  box(P(-.037,y*g,-.038),.124,.049,.136,iron,.009)
flush(axle)
connections=[]
sleeves=[]
def joint(name,a,aa,b,bb,r,m,kind=''):
 if mix:flush(body)
 link=node(name,O,root);link.rotation_mode='QUATERNION'
 if kind in ['strut','piston']:
  barrel=node(name+' • sleeve',O,root);barrel.rotation_mode='QUATERNION';sleeves.append((barrel,link))
  cyl(-Z*.196,Z,.04,.385,blue if kind=='strut' else gold)
  for j in range(10):cyl(-Z*(.126+.021*j),Z,.044,.007,iron)
  cyl(-Z*.38,Z,.047,.024,black);cyl(-Z*.046,Z,.053,.034,gold)
  flush(barrel)
  cyl(Z*.294,Z,.017,.574,alu)
  if kind=='strut':
   for j in [.07,.92]:cyl(Z*j,Z,.068,.025,black)
   path([P(.061*cos(t),.061*sin(t),.074+.844*t/(14*tau)) for j in range(14*12+1) for t in [j*tau/12]],.0085,blue,7)
 elif kind=='arm':
  box(Z*.5,r*2.2,r*1.5,.973,m,.008)
  box(X*r*1.125+Z*.46,.008,r*.63,.622,black,.002)
 elif kind=='cv':
  cyl(Z*.5,Z,r,.99,steel)
  for j in range(8):
   for t in [.064+j*.026,.936-j*.026]:cyl(Z*t,Z,.051,.02,jet,12)
 else:cyl(Z*.5,Z,r,1,m,12)
 for z in [0,1]:ball(Z*z,r*1.2,r*1.2,r*1.18,iron,n=8)
 flush(link);connections.append((link,a,aa,b,bb))
joint('Prop shaft',body,P(-.15,0,.583),axle,-X*.17,.047,black)
for g in [-1,1]:
 h=hubs[-1,g]
 for j in [-1,1]:
  mount=P(-L+j*.228,.347*g,.491)
  joint('Lower wishbone',body,mount,h,P(.013,-.192*g,-.132),.055,alu,'arm')
  joint('Upper wishbone',body,P(-L+j*.185,g*.417,.776),h,P(.016,-.182*g,.143),.03,iron)
  box(mount,.105,.109,.116,iron,.016)
 joint('Half shaft',body,P(-L,.257*g,.478),h,P(0,-.1*g,0),.03,steel,'cv')
 joint('Tie rod',body,P(-L-.146,.279*g,.523),h,P(-.121,-.176*g,.021),.019,steel)
 joint('Trailing link',body,P(.597,.544*g,.42),axle,P(0,.612*g,-.071),.052,iron,'arm')
 joint('Upper rear link',body,P(.791,.338*g,.556),axle,P(-.026,.416*g,.076),.033,black)
 for i in [-1,1]:
  top=P(i*L,.584*g,1.158)
  beam(top,P(i*L+.21,.466*g,.59),.071,.069,iron,.006)
  beam(top,P(i*L-.21,.466*g,.59),.071,.069,iron,.006)
  box(top,.31,.132,.074,blue,.01)
  cyl(top+X*.137-Z*.161,Z,.042,.292,gold)
  for j in [-1,1]:
   low=P(.065*j,-.255*g,-.079) if i<0 else P(.085*j,.701*g,.005)
   joint(('Front ' if i<0 else 'Rear ')+('coilover' if j<0 else 'damper'),h if i<0 else axle,low,body,top+X*j*.068,.04,blue,'strut' if j<0 else 'piston')
joint('Panhard',body,P(1.597,-.536,.673),axle,P(.116,.667,.063),.021,iron)
flush(body)
def solve(o,pa,a,pb,b):
 a=pa.matrix_basis@a;b=pb.matrix_basis@b;d=b-a
 o.location=a;o.rotation_quaternion=d.to_track_quat('Z','Y');o.scale=(1,1,d.length)
for link in connections:solve(*link)
s.render.fps=60;s.frame_end=780;s.frame_start=1
def setkey(o,*fields):
 for k in fields:o.keyframe_insert(k,frame=frame)
dustdata=[]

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
def pathdata(x):
 a=centre(x-.14);b=centre(x+.14);c=centre(x)
 return c,-atan((b-a)/.28),-(b+a-2*c)/.0196
M=2812.27;ms=M-4*79;dt=1/480;wheel=[(-1,-1),(-1,1),(1,-1),(1,1)]
dist=z=roll=pitch=vz=vr=vp=0
speed=10.5
omega={k:0 for k in wheel};wheelZ=omega.copy();wheelV=omega.copy();trvl=omega.copy()
gear=0;gears=[4.696,2.985,2.146,1.769,1.52,1.275,1,.854,.689,.636];lastshift=-1
logs=[];prev=omega.copy();contact=1;vis={};clearance={};loads={}
def torque(r):
 a=[(0,337),(1500,407),(3100,471),(4400,515),(5500,496),(6200,466),(6950,392),(10000,0)]
 for (x,y),(xx,yy) in zip(a,a[1:]):
  if r<=xx:return y+(yy-y)*(r-x)/(xx-x)
 return 0
for num in range(13*480+1):
 t=num*dt;rpm=max(1050,speed/R0*gears[gear]*4.7*60/tau)
 if rpm>5850 and gear<9:gear+=1;lastshift=t
 if rpm<1830 and gear and t-lastshift>.42:gear-=1;lastshift=t
 throttle=min(.99,max(0,(18.9-speed)*.48))*(1-step(139,150,dist))
 drive=torque(rpm)*throttle*gears[gear]*4.7*.83/R0
 drive*=1-.67*(1-step(.02,.183,t-lastshift))
 brake=step(144,157,dist)
 slope=(road(dist+1.1,centre(dist))-road(dist-1.1,centre(dist)))/2.2
 accel=(min(M*6.8,drive)-M*5.95*brake-M*.29)*contact/M-.5*1.19*1.71*speed**2/M
 speed=max(0,speed+(accel-9.81*slope*contact)*dt)
 y,yaw,curve=pathdata(dist);dist+=speed*dt*cos(yaw)
 ay=curve*speed*speed
 F=0;Tx=-ms*.477*ay;Ty=ms*.43*accel
 for i,g in wheel:
  k=(i,g);wx=i*L;wy=g*(ft if i<0 else rt)
  dx=wx*cos(pitch)-.36*sin(pitch)
  xxw=dist-dx*cos(yaw)+wy*sin(yaw);yyw=y+dx*sin(yaw)+wy*cos(yaw)
  track=max(road(xxw+h,yyw)-h*h/(2*R0) for h in [-.23,-.12,0,.12,.23])
  sprung=z-sin(pitch)*wx+sin(roll)*wy+.36*(1-cos(pitch))
  gap=wheelZ[k]-sprung
  vel=wheelV[k]-vz+vp*wx-vr*wy
  cap=.20066 if i<0 else .22098
  force=(62700 if i<0 else 58600)*gap+vel*(4910 if vel>0 else 6240)+copysign(260000*max(0,abs(gap)-cap*.71)+820000*max(0,abs(gap)-cap*.93),gap)
  tyre=max(-M*9.81*.25,536000*(track-wheelZ[k])-1680*(wheelV[k]-(track-prev[k])/dt));prev[k]=track
  loads[k]=tyre+M*9.81*.25
  wheelV[k]+=(tyre-force)*dt/79;wheelZ[k]+=wheelV[k]*dt
  trvl[k]=max(-cap,min(cap,wheelZ[k]-sprung))
  vis[k]=max(sprung+trvl[k],track-.018)
  clearance[k]=vis[k]-track
  F+=force;Tx+=wy*force;Ty-=wx*force
  omega[k]-=speed*(1+wy*curve)*dt/R0
 contact=min(1,sum(loads.values())/(M*9.81))
 vz+=F/ms*dt;vr+=(Tx-21500*roll-3610*vr)/1420*dt;vp+=Ty/6210*dt
 z+=vz*dt;roll+=vr*dt;pitch+=vp*dt
 if num%8:continue
 frame=num//8+1
 logs.append([frame,t,dist,speed*3.6,accel,gear+1,rpm,z,degrees(pitch),degrees(roll)]+[1000*trvl[k] for k in wheel]+[min(clearance.values()),sum(loads.values())/(M*9.81),road(dist,y),vz])
 root.location=P(-dist,y,z);root.rotation_euler.z=yaw
 body.rotation_euler=(roll,pitch,0);body.location=Z*.83-body.rotation_euler.to_matrix()@(Z*.83)
 setkey(root,'location','rotation_euler');setkey(body,'location','rotation_euler')
 rw={g:vis[1,g]-z for g in [-1,1]}
 axle.location=P(L*cos(pitch)-.36*sin(pitch)-.09*(rw[1]+rw[-1])*.5,0,R0+(rw[1]+rw[-1])*.5)
 axle.rotation_euler.x=atan2(rw[1]-rw[-1],2*rt)
 setkey(axle,'location','rotation_euler')
 for i,g in wheel:
  u=trvl[i,g];h=hubs[i,g];r=rims[i,g]
  if i<0:
   h.location=P(-L*cos(pitch)-.36*sin(pitch),g*(ft-.81*u*u),R0+vis[i,g]-z)
   h.rotation_euler=(g*u*.161,0,atan2(2*L*curve,1+ft*g*curve))
  else:
   h.location=axle.matrix_basis@(Y*g*rt);h.rotation_euler.x=axle.rotation_euler.x
  r.rotation_euler.y=omega[i,g];setkey(h,'location','rotation_euler');setkey(r,'rotation_euler')
 steer.rotation_euler.x=-atan(2*L*curve)*13.4;setkey(steer,'rotation_euler')
 for link in connections:
  solve(*link);setkey(link[0],'location','rotation_quaternion','scale')
 for barrel,link in sleeves:
  barrel.location=link.matrix_basis@Z;barrel.rotation_quaternion=link.rotation_quaternion;setkey(barrel,"location","rotation_quaternion")

 dustdata.append([dist,y,z,speed]+[f for k in wheel for f in [vis[k],loads[k]]])
import numpy as np
np.array(dustdata,dtype='f').tofile('film/loads')
for a in bpy.data.actions:
 for f in a.fcurves:
  for k in f.keyframe_points:k.interpolation='LINEAR'
with open('Drive.csv','w') as f:
 w=csv.writer(f);w.writerow(['frame','time_s','distance_axis_m','km_h','accel_mss','gear','rpm','heave_m','pitch_deg','roll_deg','FL_mm','FR_mm','RL_mm','RR_mm','min_clearance_m','total_load_g','road_m','vertical_velocity_ms']);w.writerows(logs)
print('RANGES',[(round(min(a),3),round(max(a),3)) for a in zip(*logs)])
s.frame_set(1)
group('14  |  Test track')
dust=mat('Sandstone • hard pack',(.369,.219,.108),.025,.83,tex=.019)
rows=[]
for i in range(-100,1740):
 x=i*.126
 rows.append([P(-x,y,road(x,y)-.003) for y in [-60,-24,-13,-9,-7]+[j*.14 for j in range(-42,43)]+[7,9,13,24,60]])
grid(rows,dust);flush(None)
# sand shoulders and roadside markers
stone=mat('Shale',(.236,.156,.103),.08,.814,tex=.014)
sage=mat('Sage',(.149,.133,.052),.01,.794)
for i in range(3100):
 x=rr(-9,209);g=R.choice([-1,1]);y=centre(x)+g*rr(2.16,9.3);a=P(-x,y,road(x,y)-.022)
 r=rr(.045,.25)*min(1,(abs(y-centre(x))-1.9)*.44)
 grid([[a+P(cos(j*tau/6)*r*t,sin(j*tau/6)*r*t*.726,r*rr(.86,1.28)*h) for j in range(6)] for h,t in [(-.72,.965),(.347,1),(.673,.548),(.78,.015)]],stone,False,True)
 if i%6==0:
  for j in range(11):
   w=P(rr(-.157,.157),rr(-.162,.162),rr(.142,.431))
   face([a-X*.035,a+w,a+X*.036],sage)
for i in range(28):
 x=i*7+1.4
 for g in [-1,1]:
  y=centre(x)+g*3.17;q=P(-x,y,road(x,y))
  cyl(q+Z*.272,Z,.024,.648,white,8);cyl(q+Z*.499,Z,.026,.116,red,8)
flush(None)

nt=dust.node_tree
im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(os.path.abspath('trail.jpg'));im.image.pack()
p=nt.nodes.new('ShaderNodeNewGeometry');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs[3].default_value=.22
nt.links.new(p.outputs[0],scale.inputs[0]);nt.links.new(scale.outputs[0],im.inputs[0]);nt.links.new(im.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
group('15  |  Studio')
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.293,.321,.38,1)
for p,w,c,r in [((-3,-4,6),735,(1,.89,.786),5),((1,4,4),451,(.81,.911,1),4),((5,-1,5),527,(1,.94,.89),3),((-5,1,2),187,(1,.95,.86),3)]:
 light(P(*p),w,c,r,Z);list(col.objects)[-1].parent=root
def camera(name,loc,look,lens=52,parent=root):
 d=bpy.data.cameras.new(name);o=obj(name,d);o.parent=parent;o.location=P(*loc);o.rotation_euler=(P(*look)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=400;return o
s.camera=camera('Hero',(-6.33,-7.3,3.12),(0,0,.956),56)
rear=camera('Tail',(6.32,-6.361,3.48),(.17,0,1.003),52)
side=camera('Elevation',(0,-10,1.087),(0,0,1.087),61)
cab=camera('Cockpit',(.123,-.995,1.654),(-.21,.032,1.18),21,body)
motor=camera("V8",(-2.521,-1.082,2.322),(-1.42,0,1.002),42,body)
under=camera("Shakedown",(-2.119,-2.571,.487),(-1.161,0,.636),29)
track=camera("Chase",(-5,-8,2.16),(0,0,.921),53)

nt=s.world.node_tree
sky=nt.nodes.new('ShaderNodeTexEnvironment');sky.image=bpy.data.images.load(os.path.abspath('ridge.hdr'));sky.image.pack()
nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.48
sun=bpy.data.lights.new('Late light','SUN');sun.energy=3.4;sun.color=(1,.81,.59);sun.angle=.065
sunob=obj('Late light',sun);sunob.rotation_euler=P(.44,.55,-.78).to_track_quat('-Z','Y').to_euler()
for name,f in [('Rock steps',48),('First lip',189),('Landing I',226),('Cross ruts',271),('Summit',408),('Landing II',455),('Descent',549),('Runout',704)]:s.timeline_markers.new(name,frame=f)
for i,r in enumerate(logs):
 t=i/60
 a=-2.36+.86*step(0,3.5,t)+.53*step(3.5,5.2,t)-.68*step(5.3,7.15,t)+.87*step(7.3,10.5,t)-.42*step(11,13,t)
 jump=step(2.3,3,t)*(1-step(3.85,4.65,t))+step(6,6.65,t)*(1-step(7.66,8.42,t))
 radius=10.4+1.7*jump+.7*cos(1.3*t)
 zcam=3.38+.63*sin(t*2.4)-1.66*jump
 track.location=P(radius*cos(a),radius*sin(a),zcam)
 aim=P(-.22,0,.93-.46*jump)
 track.rotation_euler=(aim-track.location).to_track_quat("-Z","Y").to_euler()
 track.keyframe_insert("location",frame=i+1);track.keyframe_insert("rotation_euler",frame=i+1)
s.camera=track
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP',4));s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.sample_clamp_indirect=2
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=int(os.getenv('SIZE',50));s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.29
s.frame_set(1)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.region_3d.view_camera_zoom=7;v.region_3d.view_distance=6;v.region_3d.view_location=Z
s.render.filepath='//Bronco.png'
if os.getenv('SAVE'):bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Bronco-DR.blend'),compress=True)
for name in os.getenv('SHOTS','Hero').split(','):
 if name:
  s.camera=bpy.data.objects[name];s.render.filepath=os.path.abspath(name+'.png');bpy.ops.render.render(write_still=True)

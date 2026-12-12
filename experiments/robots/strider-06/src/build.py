"""STRIDER 06 | original mechanical character study based on three supplied views.
Run through tools/build.py strider-06 with Blender 4.3.2.
"""
import bpy as b,bmesh,os,sys,random,math,time
from math import pi,tau,cos,sin,atan2,acos,sqrt,radians
from mathutils import Vector as V,Matrix as M
from pathlib import Path
from collections import defaultdict
import numpy as np
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
dest=Path.cwd()
S=.004
I=M.Identity(4)
T=lambda x,y=0,z=0:M.Translation((x,y,z))
def rot(a,axis='Z'):return M.Rotation(a,4,axis)
def Y(a):return rot(a,'Y')
def X(a):return rot(a,'X')
def mirror(k):return M.Diagonal((k,1,1,1))
def about(v,m):return M.Translation(v)@m@M.Translation(-V(v))
def frame(a,end,ref=(0,1,0)):
    z=(V(end)-V(a)).normalized();y=V(ref)
    if abs(y.dot(z))>.995:y=V((1,0,0))
    x=y.cross(z).normalized();y=z.cross(x)
    return M.Translation(V(a))@M((x,y,z)).transposed().to_4x4()
random.seed(16)
mats=[]
def material(name,c,metal,rough,wear=0,light=0):
    m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    m.metallic=metal;m.roughness=rough
    tr=m.node_tree;n=tr.nodes;link=tr.links.new;p=n.get('Principled BSDF')
    p.inputs[0].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if wear:
        coord=n.new('ShaderNodeTexCoord')
        def noise(sc,k):
            q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=k
            link(coord.outputs['Generated'],q.inputs[0]);return q.outputs[0]
        a=noise(24,5);f=noise(510,2)
        mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(*(v*.39 for v in c),1);mix.inputs[2].default_value=(*(v*1.52 for v in c),1);link(a,mix.inputs[0])
        chips=n.new('ShaderNodeValToRGB');r=chips.color_ramp
        r.elements[0].position= .641 if wear==1 else .522;r.elements[1].position=r.elements[0].position+.036
        link(noise(285,3),chips.inputs[0])
        u=n.new('ShaderNodeMixRGB');link(chips.outputs[0],u.inputs[0]);link(mix.outputs[0],u.inputs[1]);u.inputs[2].default_value=(.066,.057,.045,1) if wear==1 else (.36,.32,.234,1)
        link(u.outputs[0],p.inputs[0])
        bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00052;bump.inputs['Strength'].default_value=.31
        link(f,bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
        span=n.new('ShaderNodeMapRange');span.inputs[3].default_value=rough-.19;span.inputs[4].default_value=rough+.18
        link(a,span.inputs[0]);link(span.outputs[0],p.inputs['Roughness'])
    if light:
        p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=light
    mats.append(m);return len(mats)-1
OD=material('01 | field olive',(.114,.121,.064),.48,.46,1)
SAGE=material('02 | faded enamel',(.152,.165,.088),.43,.448,1)
SHADE=material('03 | deep lichen',(.086,.095,.051),.46,.51,1)
IRON=material('04 | parkerized steel',(.058,.055,.049),.82,.328,1)
NICKEL=material('05 | turned titanium',(.255,.245,.215),.87,.31,1)
BLACK=material('06 | elastomer',(.013,.012,.011),.12,.61)
ROD=material('07 | polished rods',(.424,.413,.38),.95,.213)
YEL=material('08 | cadmium yellow',(.795,.435,.013),.21,.46,1)
WHITE=material('09 | bone stencil',(.86,.855,.745),.19,.43,1)
EDGE=material('10 | abraded edges',(.17,.165,.114),.76,.385,2)
GLASS=material('11 | coated optics',(.0023,.0018,.006),.85,.088)
VOID=material('12 | recess',(.003,.003,.004),.08,.78)
AMBER=material('13 | status amber',(.92,.21,.006),.19,.33,0,1.8)
BLUE=material('14 | iris',(.045,.029,.082),.78,.176)
RIM=material('15 | lens reflection',(.22,.24,.31),.53,.11,0,.12)
CABLE=material('16 | braided lines',(.024,.021,.019),.57,.48,1)
mats[VOID].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.09
parents={};orig={};buckets={}
def joint(name,parent,pos):
    parents[name]=parent;orig[name]=V(pos);return name
def use(name,orientation=I):
    global group,F
    group=name;F=T(0,-11,0)@orientation if name=="Head" else orientation
def geo(v,f,m,bevel=0,smooth=False):
    vert,faces,slots,sh=buckets.setdefault((group,bevel),([],[],[],[]))
    c=len(vert)
    vert.extend([tuple((F@V(q))*S) for q in v])
    faces.extend([tuple(idx+c for idx in poly) for poly in f])
    slots.extend([m]*len(f));sh.extend([smooth]*len(f))
def rings(r,m,bevel=0,sm=False):
    v=[];f=[];N=len(r[0])
    for j,row in enumerate(r):
        v+=row
        if j:
            for i in range(N):
                k=j*N+i;l=j*N+(i+1)%N;f.append((k-N,l-N,l,k))
    f+=[list(reversed(range(N))),list(range(len(v)-N,len(v)))]
    geo(v,f,m,bevel,sm)
def octo(w,d,c):
    x=w/2;y=d/2;c=min(c,x*.91,y*.91)
    return [(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c),(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c)]
def box(pos,dims,m=OD,c=0,bev=1):
    x,y,z=pos;w,d,h=dims
    p=octo(w,d,c) if c else [(w/2,d/2),(-w/2,d/2),(-w/2,-d/2),(w/2,-d/2)]
    rings([[(x+a,y+t,z+h*k) for a,t in p] for k in [-.5,.5]],m,bev)
def shell(rows,m=OD,bev=1):
    rings([[(x+a,y+t,z) for a,t in octo(w,d,c)] for z,x,y,w,d,c in rows],m,bev)
def plate(poly,y,d,m=OD,bev=1,taper=1):
    cx=sum(q[0] for q in poly)/len(poly);cz=sum(q[1] for q in poly)/len(poly)
    rings([[(cx+(x-cx)*k,Y,cz+(z-cz)*k) for x,z in poly] for k,Y in [(taper,y-d*.5),(1,y+d*.5)]],m,bev)
def panel(x,y,z,w,d,h,c,m,bev=1):
    plate([(x+a,z+t) for a,t in octo(w,h,c)],y,d,m,bev)
def cyl(a,end,r,m=IRON,n=20,t=None,lip=0):
    a=V(a);end=V(end);h=(end-a).length
    if h<.0001:return
    if t is None:t=r
    mat=frame(a,end)
    u=min(lip,h*.37,r*.3,t*.3)
    prof=[(0,r-u),(u,r),(h-u,t),(h,t-u)] if u else [(0,r),(h,t)]
    rings([[mat@V((R*cos(i*tau/n),R*sin(i*tau/n),z)) for i in range(n)] for z,R in prof],m)
def disk(p,axis,r,d,m=IRON,n=24,lip=.7):
    v=V(axis)*(.5*d);cyl(V(p)-v,V(p)+v,r,m,n,lip=lip)
A=(1,0,0);B=(0,1,0);Z=(0,0,1)
def bolt(p,axis=(0,-1,0),r=2.3):
    p=V(p);u=V(axis)
    disk(p,u,r*1.32,.72,VOID,10,0)
    disk(p+u*.64,u,r,1.45,NICKEL,6,.32)
    if r>1.6:disk(p+u*1.415,u,.53*r,.18,IRON,6,0)
def bolts(ps,y,r=2.3):
    for x,z in ps:bolt((x,y,z),r=r)
def rail(a,end,w,d,m=IRON,c=0,bev=1):
    global F
    old=F;F=old@frame(a,end);h=(V(end)-V(a)).length
    box((0,0,h/2),(w,d,h),m,c,bev);F=old
def pivot(pos,axis,r,L):
    v=V(axis);p=V(pos)
    disk(p,v,r,L,IRON,28,1.25)
    for u in [-1,1]:
        for k,rad,d,m in [(.31,1.045,3,NICKEL),(.44,1.06,4,BLACK),(.5,.91,5,NICKEL),(.535,.71,4,IRON),(.57,.61,3,OD)]:
            disk(p+v*(u*k*L),v,rad*r,d,m,24,.78)
        bolt(p+v*(u*(L*.57+1.5)),v*u,r*.265)
def hose(points,r,m=CABLE,ribs=True):
    pts=list(map(V,points));path=[];N=max(12,round(sum((a-c).length for a,c in zip(pts,pts[1:]))/4))
    for j in range(N+1):
        t=j/N;q=pts[:]
        while len(q)>1:q=[a.lerp(c,t) for a,c in zip(q,q[1:])]
        path.append(q[0])
    rows=[];u=V((0,1,0))
    for j,p in enumerate(path):
        v=(path[min(N,j+1)]-path[max(j-1,0)]).normalized()
        if abs(v.dot(u))>.98:u=V((1,0,0))
        a=v.cross(u).normalized();u=a.cross(v)
        rows.append([p+r*(cos(i*tau/10)*a+sin(i*tau/10)*u) for i in range(10)])
        if ribs and j%2==1:disk(p,v,r*1.087,1.45,IRON,10,0)
    rings(rows,m)
    for p,v in [(pts[0],pts[1]-pts[0]),(pts[-1],pts[-1]-pts[-2])]:
        disk(p,v.normalized(),r*1.38,r*1.92,NICKEL,12,.8)
def grip(x,y,z,w,h,axis=0):
    for k in [-1,1]:
        cyl((x+k*w*.5,y,z),(x+k*w*.5,y,z+h),2.3,NICKEL,10)
        box((x+k*w*.5,y,z),(9,9,5),IRON,1.6,0)
    cyl((x-w*.5-1.5,y,z+h),(x+w*.5+1.5,y,z+h),2.4,NICKEL,10)
def stripes(x,y,z,count=3,sz=1,m=YEL):
    for i in range(count):
        a=x+(i-(count-1)/2)*13*sz
        plate([(a+u*sz,z+v*sz) for u,v in [(-7,-5),(-.5,-5),(7,5),(.5,5)]],y,.62,m,0)
def vent(x,y,z,w,h):
    panel(x,y,z,w+6,6,h+6,4,IRON)
    panel(x,y-3,z,w,1.4,h,3,VOID,0)
    for i in range(int(h/4)):
        box((x,y-4,z-h*.5+3+i*4),(w-3,2.1,1.5),NICKEL if i%4==0 else IRON,0,0)
    for k in [-1,1]:box((x+w*.26*k,y-4.7,z),(1.6,2,h-1),IRON,0,0)
def stencil():
    # Broken stencil centre cuts.
    for x,seg in [(0,'abcdef'),(30,'acdefg')]:
        for k,z in zip('agd',(17,0,-17)):
            if k in seg:
                for j in [-1,1]:box((x+5*j,0,z),(8.9,.7,6.8),WHITE,0,0)
        for k,i,j in [('b',1,1),('c',1,-1),('e',-1,-1),('f',-1,1)]:
            if k in seg:
                panel(x+i*9.2,0,j*9,7.2,.8,17.9,1.4,WHITE,0)
        if x:box((x+9,0,14),(7,.8,5),WHITE,0,0)
joint('Travel',None,(0,0,0))
joint('Chassis','Travel',(0,0,259))
use('Chassis')
for z,r,h,m,n in [(193,115,14,IRON,12),(206,149,21,SHADE,12),(223,167,21,IRON,24),(254,172,61,SHADE,12),(289,163,18,OD,12),(301,149,9,IRON,32),(307,120,8,BLACK,48),(317,132,19,NICKEL,64),(329,128,5,BLACK,64),(335,126,6,IRON,64)]:
    disk((0,0,z),Z,r,h,m,n,1.5)
for j in range(36):
    use('Chassis',rot(tau*j/36))
    bolt((0,-132,317),r=2.52)
    box((0,-121,330),(4,9,4),IRON,0,0)
    if j%9 in (8,0,1):stripes(0,-132.7,318,2,.83)
    if j%3==0:disk((0,-107,309),Z,4,6,NICKEL,8)
for j in range(6):
    for k in [-1,1]:
        use('Chassis',rot(j*pi/3)@mirror(k))
        plate([(3,211),(43,212),(58,240),(57,276),(38,289),(3,290)],-162,54,OD,2,.91)
        box((29,-165,292),(36,53,7),SAGE,5)
        panel(22,-189,257,34,3,35,4,SHADE)
        bolt((38,-191,267))
    use('Chassis',rot(j*pi/3))
    grip(0,-159,291,48,11)
    vent(0,-192,250,51,22)
    for k in [-1,1]:
        cyl((k*30,-196,218),(k*30,-196,252),4,IRON)
        box((k*30,-193,218),(14,16,17),NICKEL,3)
    disk((0,-200,214),A,5,67,IRON)
    panel(0,-185,210,79,19,19,6,IRON)
    for k in [-1,1]:bolt((k*33,-196,210))
legs=[]
for i,ang in enumerate([0,49,131,180,237,303]):
    tag=['RM','RB','LB','LM','LF','RF'][i]
    L=rot(radians(ang))
    p,q,r,t=[V(p) for p in [(165,0,256),(274,0,169),(371,0,243),(475,0,49)]]
    hip,link,shin,foot,pump,rod=['%s.%s'%(key,tag) for key in ['Coxa','Femur','Tibia','Pad','Jack','Ram']]
    joint(hip,'Chassis',L@p);joint(link,hip,L@q);joint(shin,link,L@r);joint(foot,shin,L@t)
    jack=V((365,0,203));shoe=V((436,0,102))
    joint(pump,link,L@jack);joint(rod,foot,L@shoe)
    legs.append((L,p,q,r,t,(hip,link,shin,foot,pump,rod),jack,shoe))
    use('Chassis',L)
    disk((152,0,259),A,53,75,IRON,24,2)
    for k in [-1,1]:
        box((170,k*51,252),(69,23,70),OD,8,2)
        box((176,k*51,284),(59,29,17),SAGE,6)
        grip(168,k*50,292,25,8)
        for x in [148,191]:disk((x,k*51,293),Z,4,4,NICKEL,8)
    use(hip,L)
    pivot(p,B,32,100)
    rail(p,q,43,48,BLACK,7)
    for k in [-1,1]:
        rail((174,30*k,247),(270,30*k,169),38,13,SHADE,3,2)
        rail((172,38*k,245),(272,38*k,169),18,5,IRON,1)
        rail((187,41*k,236),(261,41*k,177),8,3,NICKEL,0,0)
        hose([(161,k*44,232),(186,k*55,175),(235,k*38,141),(262,k*23,169)],5.6)
    cyl((172,0,278),(245,0,222),15,IRON,16,lip=2)
    cyl((205,0,254),(276,0,198),9,ROD,16)
    cyl((234,0,230),(247,0,220),16,NICKEL,16)
    use(link,L)
    pivot(q,B,28,93)
    rail(q,r,35,39,IRON,7,2)
    for k in [-1,1]:
        plate([(259,179),(279,153),(311,166),(381,220),(374,250),(353,261),(275,201)],k*31,17,OD,1.9,.94)
        rail((295,41*k,184),(348,41*k,226),17,3,BLACK,0,0)
        rail((301,43*k,188),(343,43*k,222),8,3,IRON,0,0)
        rail((288,43*k,201),(337,43*k,242),3,3,SAGE,0,0)
        for x,z in [(292,173),(346,238),(308,209)]:bolt((x,k*40,z),(0,k,0))
    cyl((257,0,194),(363,0,276),7,ROD,16)
    cyl((256,0,193),(305,0,231),12,IRON,16,lip=2)
    cyl((290,0,219),(308,0,233),12.4,NICKEL,16)
    pivot((358,0,267),B,10,50)
    disk((374,0,215),B,13,64,IRON,16)
    rail((374,0,219),jack,17,26,OD,4)
    use(shin,L)
    pivot(r,B,25.5,91)
    # Open clevis, laminated cheek guards and outboard shin shell
    for k in [-1,1]:
        rail((375,26*k,237),(450,26*k,141),26,14,IRON,3,1)
        plate([(369,218),(383,248),(403,246),(469,189),(483,159),(496,106),(486,82),(461,91),(449,128),(437,143),(393,170)],k*26,17,OD,2,.965)
        plate([(389,227),(402,237),(461,182),(452,153),(432,164)],k*35,3,SHADE,.8)
        for a,z in [(389,222),(406,224),(452,173),(475,101),(484,113),(436,164)]:bolt((a,k*35.3,z),(0,k,0),2.05)
        for a in range(3):
            x=413+a*5.5;z=200-a*6.2
            plate([(x-5,z-3),(x+2,z-3),(x+7,z+2),(x,z+2)],k*36.9,1,YEL,0)
    rail((373,0,245),(480,0,130),29,28,IRON,5)
    cyl((381,0,258),(433,0,206),10,NICKEL,16)
    cyl((389,0,249),(423,0,215),12,IRON,16,lip=2)
    shell([(84,479,0,32,49,5),(105,480,0,38,67,9),(156,469,0,41,69,9),(184,453,0,47,67,11),(207,432,0,38,59,7)],SAGE,1.7)
    shell([(106,493,0,16,44,4),(156,482,0,21,45,6),(180,467,0,23,41,6)],OD,1.2)
    for k in [-1,1]:
        rail((494,26*k,116),(487,26*k,152),4,4,SHADE,0,.5)
        rail((486,26*k,155),(457,26*k,187),4,4,SHADE,0,.5)
        for x,z in [(475,162),(490,124)]:bolt((x,k*34,z),(0,k,0),1.9)
    disk((476,0,101),B,9,39,NICKEL,14)
    box((495,0,109),(11,32,16),IRON,2)
    for k in [-1,1]:
        rail((479,k*17,123),(475,k*17,50),22,13,IRON,2)
        rail((479,k*24,99),(475,k*24,51),14,4,NICKEL,0,.7)
    rail((436,0,102),(474,0,49),18,22,NICKEL,3)
    hose([(370,-10,227),(388,-8,154),(476,-9,188),(474,-8,74)],4.6)
    use(foot,L)
    pivot(t,B,18.5,59)
    rail((432,0,104),(460,0,44),23,20,IRON,4)
    pivot(shoe,B,10,27)
    box((475,0,6.8),(83,76,13.6),BLACK,15,1)
    box((475,0,14),(78,71,7),IRON,13)
    shell([(17,475,0,62,57,9),(30,475,0,54,53,7),(47,475,0,32,43,7)],OD,1.35)
    for k in [-1,1]:
        for a in [-1,0,1]:
            box((475+a*20,k*36,7.4),(16,7,11),IRON,2,.65)
            box((475+k*39,a*18,7.4),(8,14,11),IRON,2,.65)
        disk((475+k*29,0,18),Z,4.5,2.3,NICKEL,8)
    direction=(shoe-jack).normalized()
    use(pump,L);pivot(jack,B,10,35)
    cyl(jack,jack+direction*79,10.5,IRON,16,lip=1)
    cyl(jack+direction*12,jack+direction*65,11.3,NICKEL,16,lip=1.3)
    for a in [7,69,75]:disk(jack+direction*a,direction,12.3,4,IRON,16)
    use(rod,L);cyl(shoe,shoe-direction*100,6.7,ROD,16)
    cyl(shoe,shoe-direction*15,9,IRON,16,lip=1)
waist=joint('Azimuth','Chassis',(0,0,337))
body=joint('Thorax',waist,(0,0,408))
use(waist)
disk((0,0,341),Z,122,8,SHADE,48)
disk((0,0,352),Z,53,18,IRON,32)
disk((0,0,399),Z,31,116,ROD)
for z in range(357,455,12):disk((0,0,z),Z,33,8,IRON)
for j in range(8):
    use(waist,rot(j*pi/4))
    grip(0,-107,345,27,11)
    disk((0,-72,349),Z,14,11,NICKEL,12)
    hose([(0,-72,350),(4,-70,394),(13,-111,414),(0,-82,490)],7.8,NICKEL if j%2 else CABLE)
    hose([(23,-61,347),(51,-63,408),(23,-52,444),(22,-36,483)],6)
for k in [-1,1]:
    use(waist,mirror(k))
    for j in [-1,1]:
        hose([(72,j*28,348),(68,j*36,390),(122,j*49,376),(100,j*55,461)],7)
use(body)
shell([(413,0,0,85,105,18),(473,0,-1,215,163,38),(536,0,0,267,189,44),(581,0,0,249,167,37),(610,0,0,159,124,27)],IRON,2)
shell([(430,0,-64,61,60,17),(511,0,-70,119,85,21),(603,0,-36,97,96,14)],SHADE,2)
plate([(-26,430),(-46,504),(-31,533),(31,533),(46,504),(26,430)],-108,34,OD,2,.91)
panel(0,-126,480,59,6,83,11,SHADE)
panel(0,-130,476,27,6,57,5,IRON)
panel(0,-134,482,21,5,54,4,OD)
grip(0,-135,496,43,13)
panel(0,-104,533,86,33,32,9,SAGE,2)
panel(0,-96,574,102,22,48,11,OD)
plate([(-35,555),(-47,601),(47,601),(35,555)],-111,14,OD,1.4)
bolts([(-24,560),(24,560)],-119)
box((0,-119,579),(23,2,2),SHADE,0,0)
grip(0,-75,608,45,13)
for j in range(8):
    z=372+j*31;y=min(93,38+j*12)
    box((0,y,z),(43,43,28),IRON,7)
    panel(0,y+22,z,38,9,23,3,NICKEL)
    panel(0,y+27,z,18,3,13,2,IRON)
    disk((0,y,z),A,10,61,NICKEL,12)
for k in [-1,1]:
    H=mirror(k)
    use(body,H)
    # Sternum latches, chin guard mounts and rib lines
    plate([(23,428),(44,494),(51,502),(45,464),(32,432)],-112,14,SAGE,1.4)
    bolts([(23,444),(23,512)],-129,1.8)
    panel(23,-122,551,8,10,21,2,IRON)
    disk((23,-127,552),A,3.8,10,NICKEL,12)
    panel(20,-132,479,3,4,53,1,OD,.4)
    for jj in range(5):
        box((53,-67,402+jj*12),(11,19,7),IRON,2)
    hose([(20,19,639),(21,69,633),(34,86,612),(49,108,570)],6.6,NICKEL)
    hose([(14,19,640),(17,48,627),(24,99,609),(25,109,568)],5.4)
    hose([(86,83,520),(32,98,502),(74,126,470),(50,91,413)],6.8,NICKEL)
    pivot((156,0,578),A,45,63)
    disk((151,0,578),A,47,8,BLACK,36)
    for angle in range(12):
        use(body,H@T(158,0,578)@X(tau*angle/12))
        box((0,0,43),(16,8,8),IRON,1)
    use(body,H)
    shell([(476,103,0,57,125,21),(522,94,0,113,191,33),(598,84,0,103,158,29),(620,85,0,72,98,11)],SHADE,2)
    for back in [0,1]:
        mat=rot(pi*back)@H
        use(body,mat)
        plate([(30,555),(49,505),(113,489),(139,514),(130,591),(54,596)],-78,50,SHADE,2,.93)
        plate([(32,551),(49,606),(77,616),(125,599),(130,548),(113,537),(50,540)],-97,33,IRON,2)
        use(body,mat@T(82,-111,573)@rot(.22)@X(-.24))
        plate([(-49,-22),(-38,29),(-11,39),(39,30),(49,-18),(38,-32),(-37,-34)],0,28,OD,2,.949)
        plate([(-40,-25),(-35,25),(32,27),(42,-12),(33,-26),(-29,-29)],-15,3,OD,.95)
        bolts([(-35,-20),(-35,20),(35,19),(35,-20)],-17,1.8)
        if k==1:
            use(body,F@T(-14,-17.2,0)@M.Scale(.98,4));stencil()
        elif back:vent(0,-19,-1,37,29)
        else:
            bolt((-13,-17,8),r=1.3)
        use(body,mat@T(93,-110,519)@rot(.23)@Y(-.25))
        vent(0,-4,0,34,16);stripes(-13,-2,-17,3,.68)
        use(body,mat)
        for i in range(2):
            use(body,mat@T(85+35*i,-87+29*i,449-i*5)@rot(.35+.45*i)@Y(.14))
            panel(0,0,0,41,40,69,8,SHADE,3)
            panel(0,-19,0,37,13,63,6,OD,2)
            panel(0,-27,18,35,7,32,5,SAGE,2)
            box((0,-31,-3),(10,5,27),SHADE,1,1)
            panel(0,-34,-3,13,3,8,2,NICKEL)
            panel(0,-36,-4,8,1,4,1,IRON,.3)
            bolt((0,-34,-12),r=1.25)
            for u in [-1,1]:
                box((u*15,-26,-8),(1.5,2,30),SAGE,0,.3)
    use(body,H)
    hose([(32,110,460),(63,126,461),(59,121,519),(79,112,524)],8,NICKEL)
    hose([(39,52,432),(76,120,453),(39,117,509),(34,94,567)],7)
    panel(101,-34,619,49,25,20,4,SAGE)
    plate([(76,610),(82,646),(116,642),(124,611)],-46,9,OD,1)
    bolts([(82,614),(118,614)],-51)
    vent(101,-51,629,22,10)
    box((97,0,619),(48,69,25),OD,7,2)
    use(body,H@T(100,0,628)@Y(.104))
    panel(0,7,4,30,49,46,5,OD)
    panel(0,-18,12,23,10,24,3,SAGE)
    vent(0,-24,3,19,8)
    bolt((0,-24,18))
    disk((0,7,32),Z,6,23,IRON,14)
    cyl((0,7,38),(0,7,109),3.4,IRON,12,1.6)
    disk((0,7,107),Z,2.3,6,NICKEL,10)
    use(body,H@rot(pi/2))
    vent(10,-145,536,38,38)
    panel(90,-117,565,46,25,74,9,OD)
    vent(90,-131,567,30,49)
    bolts([(75,595),(105,595)],-131)
use(body)
for z,r,d,m in [(607,51,9,SHADE),(617,42,11,IRON),(633,26,29,NICKEL),(649,30,15,IRON)]:disk((0,0,z),Z,r,d,m)
for k in [-1,1]:
    use(body,mirror(k))
    for i in [-1,1]:
        hose([(52,i*34,607),(63,i*43,641),(26,i*28,624),(18,i*13,659)],5.6)
head=joint('Head',body,(0,-9,646))
use(head)
shell([(648,0,-5,56,79,14),(675,0,-6,102,121,22),(713,0,-3,110,127,28),(739,0,0,89,95,18),(754,0,0,54,51,11)],IRON,1.7)
plate([(-49,700),(-39,711),(39,711),(49,700),(42,676),(22,657),(-22,657),(-42,676)],-62,28,VOID,1.4)
plate([(-48,705),(-34,714),(34,714),(48,705),(39,704),(30,708),(-30,708),(-39,704)],-78,8,SHADE,.7)
def optic_ring(x,y,z,profile,m):
    N=40
    q=[(x+rad*cos(i*tau/N),y+d,z+rad*sin(i*tau/N)) for rad,d in profile for i in range(N)]
    faces=[]
    for j in range(len(profile)):
        for i in range(N):
            a=j*N+i;c=j*N+(i+1)%N
            faces.append((a,c,(c+N)%len(q),(a+N)%len(q)))
    geo(q,faces,m)

panel(0,49,702,95,36,64,17,OD,2)
panel(0,69,705,56,7,47,9,SAGE)
plate([(-5,698),(5,698),(0,708)],73,.8,YEL,0)
shell([(637,0,-58,25,35,5),(653,0,-57,37,53,9),(678,0,-45,52,63,12)],SHADE,1.5)
vent(0,-85,650,15,15)
plate([(-12,676),(12,676),(9,659),(-9,659)],-81,13,OD,1.3,.89)
for k in [-1,1]:
    use(head,mirror(k))
    pivot((58,0,693),A,25,29)
    disk((74,0,693),A,15,4,NICKEL)
    disk((77,0,693),A,11,3,IRON)
    plate([(14,643),(32,660),(45,680),(32,674),(16,669)],-66,23,IRON,1)
    plate([(14,642),(50,671),(51,690),(41,682),(14,663)],-54,40,OD,1.2)
    bolts([(24,654),(41,674)],-74,1.8)
    use(head,mirror(k)@rot(pi/2))
    plate([(-76,646),(-53,683),(23,685),(23,664),(-55,637)],-22,13,OD,1.25)
    bolts([(-56,653),(-33,667)],-28.5)
    # Nested, segmented cranial plates in the sagittal plane
    def arc(lo,hi,radius,inside,x,width,m):
        count=max(4,round((hi-lo)/6))
        ang=[radians(lo+(hi-lo)*i/count) for i in range(count+1)]
        strip=[(rad*sin(a),692+rad*cos(a)) for rad,angles in [(radius,ang),(inside,ang[::-1])] for a in angles]
        plate(strip,-x,width,m,.74)
    arc(-69,109,65,28,31,33,SHADE)
    arc(-68,108,61,36,48,7,IRON)
    for start,end in [(-68,-31),(-30,9),(10,56),(57,108)]:
        arc(start,end,69,58,29,29,OD)
        arc(start,end,62,51,45,8,SAGE)
        arc(start,end,47,34,51,6,OD)
        for a in [radians(start+6),radians(end-6)]:
            bolt((56*sin(a),-49,692+56*cos(a)),r=1.35)
    for angle in range(-60,105,10):
        a=radians(angle)
        rail((48*sin(a),-51,692+48*cos(a)),(51*sin(a),-51,692+51*cos(a)),1.3,2,NICKEL,0,0)
    for rr,xx,depth,mat in [(27,64,4,IRON),(24,68,3,SHADE),(22,71,3,NICKEL),(19,74,3,IRON),(16,77,3,OD),(13,79,3,NICKEL),(10,81,2,IRON)]:
        disk((0,-xx,693),B,rr,depth,mat,36)
    for n in range(8):
        bolt((21*cos(n*pi/4),-73,693+21*sin(n*pi/4)),r=1.35)
    panel(-39,-32,663,25,9,13,4,IRON)
    vent(-39,-37,663,17,7)
    use(head,mirror(k))
    plate([(7,710),(15,753),(33,749),(55,720),(44,702),(32,710)],-51,48,OD,1.3,.98)
    bolts([(22,721),(39,716)],-75,1.45)
    plate([(10,663),(17,660),(19,641),(14,638)],-76,11,SAGE,.7)
    rail((20,-77,651),(45,-77,675),6,5,SHADE,1,.7)
    plate([(11,711),(15,751),(33,745),(43,718),(34,711)],-76,3,SAGE,.7)
    bolts([(23,721),(30,739)],-78,1.48)
    plate([(11,710),(36,711),(46,702),(43,700),(32,707),(11,707)],-85,21,SHADE,.6)
    for y,r,d,m in [(-67,18,20,BLACK),(-77,16.4,6,IRON),(-86,14.9,17,IRON),(-82,15.3,1.1,NICKEL),(-91,15.2,1.6,BLACK),(-95,14.9,4,IRON),(-97,13.8,1,VOID)]:
        disk((21,y,691),B,r,d,m,40,.4)
    for a in range(24):
        use(head,mirror(k)@T(21,-87,691)@Y(tau*a/24))
        box((0,0,14.84),(1.32,6,.81),BLACK,0,0)
    use(head,mirror(k))
    for prof,mat in [([(14.9,4),(15.15,.3),(14.3,-.5),(12.8,-.5),(12.3,.2),(12,4)],IRON),([(13.8,0),(13.7,-.93),(13.1,-.93),(13,0)],NICKEL),([(12.8,.3),(12.5,-.4),(10.7,-.3),(9,1.9)],BLACK),([(9.7,.78),(9.35,.14),(8.85,.14),(8.7,.8)],BLUE),([(8.3,1.2),(8.1,.95),(7.6,.95),(7.6,1.2)],IRON)]:
        optic_ring(21,-101,691,prof,mat)
    rings([[(21+r*cos(tau*i/40),y,691+r*sin(tau*i/40)) for i in range(40)] for r,y in [(9,-97),(8.6,-99.5),(6,-100.2),(3,-100.7),(.6,-100.86)]],GLASS)
    optic_ring(21,-101,691,[(7.9,.5),(7.75,-.15),(7.33,-.15),(7.2,.55)],BLUE)
    optic_ring(21,-101,691,[(6.2,.2),(6,-.19),(5.55,-.19),(5.4,.3)],IRON)
    disk((21,-101,691),B,4.95,.3,VOID,32)
    for j in range(9):
        a=3.92+j*.14
        disk((21+7.64*cos(a),-101.32,691+7.64*sin(a)),B,.29,.16,RIM,8,0)
    disk((18.8,-101.35,693.7),B,.88,.28,RIM,12)
    disk((24.6,-101.2,688.4),B,.43,.28,BLUE,10)
use(head,rot(pi/2))
arc(-65,96,69,40,0,33,OD)
for start,end in [(-63,-40),(-39,15),(16,65),(66,97)]:
    arc(start,end,72,66,0,22,SAGE)
use(head)
panel(0,-76,725,23,9,20,3,IRON)
disk((0,-82,725),B,7,4,VOID)
disk((0,-85,725),B,4,2,GLASS)
panel(0,-56,743,22,12,13,3,SHADE)
vent(0,-63,744,14,6)
arms=[]
for k,side in [(1,'L'),(-1,'R')]:
    H=mirror(k);a=V((199,0,582));e=V((247,-6,479));w=V((286,-48,380))
    arm=joint('Shoulder.'+side,body,H@a);fore=joint('Elbow.'+side,arm,H@e);hand=joint('Wrist.'+side,fore,H@w)
    fingers=[];arms.append((k,arm,fore,hand,fingers))
    use(arm,H)
    pivot(a,A,37,69)
    rail(a,e,49,47,IRON,8)
    hose([(226,16,595),(231,41,531),(295,13,536),(275,6,475)],5)
    for j in [-1,1]:
        use(arm,H@T(223,-2,531)@Y(-.43))
        panel(0,27*j,0,49,14,74,9,OD,1.6)
        panel(0,34*j,0,28,4,51,4,SAGE)
        for i in [-1,1]:bolt((17*i,35*j,-26),(0,j,0),2)
        box((25,0,0),(12,37,61),SHADE,4)
        use(arm,H@M.Diagonal((1,j,1,1)))
        if j==1:plate([(143,628),(163,660),(199,674),(244,649),(269,596),(254,580),(220,623),(180,639)],0,87,OD,2.5,.95)
        plate([(154,626),(190,650),(235,633),(256,586),(233,559),(193,554),(174,575)],-42,27,IRON,2)
        plate([(163,626),(192,644),(230,630),(248,590),(231,563),(196,557),(178,574)],-54,16,OD,2,.94)
        panel(206,-63,600,40,3,48,9,OD,.8)
        bolts([(180,614),(216,629),(233,590),(202,569)],-62,3.4)
        for chain in [[(190,638),(208,615),(220,614),(228,606)],[(188,575),(199,592),(198,605),(210,615)]]:
            for (x,z),(xx,zz) in zip(chain,chain[1:]):
                rail((x,-64.5,z),(xx,-64.5,zz),.82,1,IRON,0,0)
        rail((200,-46,669),(241,-46,646),13,7,SAGE,1)
        rail((244,-46,643),(261,-46,597),13,7,SAGE,1)
    use(arm,H)
    hose([(219,-42,566),(231,-32,552),(275,-22,498),(266,-19,481)],3.8)
    panel(242,0,603,27,78,44,9,SHADE,2)
    box((255,0,605),(9,58,39),OD,3)
    for yy in [-23,23]:bolt((260,yy,601),A,3)
    use(fore,H@frame(w,e))
    h=(e-w).length
    pivot((0,0,h),A,22,68)
    cyl((0,0,0),(0,0,h),21,IRON,20)
    shell([(9,0,0,51,51,10),(39,2,0,73,72,14),(88,3,0,71,71,15),(102,0,0,54,53,8)],OD,1.8)
    for j in [-1,1]:
        panel(0,35*j,60,38,10,70,8,SHADE)
        panel(0,41*j,63,27,4,56,5,SAGE)
        for z in [41,85]:bolt((0,44*j,z),(0,j,0),2)
        cyl((-26,j*18,5),(-26,j*18,94),6,NICKEL,12)
    box((39,0,61),(17,52,73),SAGE,6,2)
    for yy in [-16,16]:
        for z in [36,87]:bolt((48,yy,z),A)
    disk((0,0,10),Z,29,12,IRON)
    for yy in [-1,1]:
        for z in [27,66,92]:
            box((0,42*yy,z),(26,2,1.5),IRON,0,.2)
        for z in [45,48,51]:box((12,43*yy,z),(5,1,1),NICKEL,0,0)
    use(hand,H)
    pivot(w,A,17,41)
    J=H@T(*w)@rot(.73)
    use(hand,J)
    shell([(-47,9,0,31,63,6),(-17,5,0,37,55,7),(-6,1,0,28,36,6)],IRON,1.6)
    shell([(-44,23,0,13,64,4),(-14,18,0,16,54,4),(-4,16,0,12,28,3)],OD,1.3)
    for y in [-20,20]:bolt((30,y,-35),A,2)
    for i,digit in enumerate(['Index','Middle','Ring','Little','Thumb']):
        chain=[];fingers.append(chain)
        thumb=i==4
        mat=J@T(-6,-26,-20)@Y(.9) if thumb else J@T(9,(i-1.5)*15,-46)@X((i-1.5)*.062)
        for j,h in enumerate(([22,18,14] if thumb else [22,17,14])):
            h*= [.98,1.07,1,.86,1][i]
            bone=joint('%s.%d.%s'%(digit,j+1,side),hand if j==0 else chain[-1],mat.translation)
            chain.append(bone);use(bone,mat)
            disk((0,0,0),B,6.9,13,IRON,14)
            for sign in [-1,1]:disk((0,sign*6.65,0),B,4,1.4,NICKEL,10)
            mat=mat@Y(([.02,-.51,-.36] if thumb else [.16,.32,.34])[j])
            use(bone,mat)
            box((0,0,-h*.5),(10,11,h),NICKEL,2,.7)
            box((5,0,-h*.51),(5,12,h*.65),OD,1,.6)
            box((-5,0,-h*.5),(4,11,h*.72),BLACK,1,.4)
            mat=mat@T(0,0,-h)
for (key,bevel),(verts,*etc) in buckets.items():
    if key=='Head':
        for idx,(x,y,z) in enumerate(verts):
            limit=1-.195*max(0,min(1,(z/S-724)/31))
            if z/S>725:verts[idx]=(x*limit*.935,y,z)
print('Assembling',len(buckets),flush=True)
objects=[]
for (name,bev),(v,f,ids,sh) in buckets.items():
    mesh=b.data.meshes.new(name);mesh.from_pydata(v,[],f)
    for m in mats:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',ids)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bev:
        ed=[e for e in bm.edges if e.calc_face_angle(0)>.46]
        if ed:bmesh.ops.bevel(bm,geom=ed,offset=bev*S,segments=2,affect='EDGES',material=EDGE,clamp_overlap=True)
    else:
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<.67
        for face in bm.faces:face.smooth=True
    bm.to_mesh(mesh);bm.free();mesh.update()
    ob=b.data.objects.new(name,mesh);s.collection.objects.link(ob);ob.select_set(True);objects.append(ob)
    ob.vertex_groups.new(name=name).add(list(range(len(mesh.vertices))),1,'REPLACE')
b.context.view_layer.objects.active=objects[0];b.ops.object.join()
model=objects[0];model.name='06 | Strider';model.data.name='06 | Assemblies'
print('Joined',len(model.data.vertices),flush=True)
b.ops.object.select_all(action='DESELECT')
data=b.data.armatures.new('Hexapod');rig=b.data.objects.new('STRIDER',data);s.collection.objects.link(rig)
rig.select_set(True);b.context.view_layer.objects.active=rig
b.ops.object.mode_set(mode='EDIT')
for key,p in parents.items():
    eb=data.edit_bones.new(key);eb.head=orig[key]*S;eb.tail=eb.head+V((0,0,.061))
    if p:eb.parent=data.edit_bones[p]
b.ops.object.mode_set(mode='OBJECT');data.display_type='STICK'
model.parent=rig;mod=model.modifiers.new('Linkages','ARMATURE');mod.object=rig

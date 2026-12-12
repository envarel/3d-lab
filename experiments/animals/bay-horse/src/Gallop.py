"""Extend a fresh Bay III scene with a separate three-stride running take."""
import bpy as b
import numpy as np
from math import sin, cos, pi, tau, radians, atan2
from pathlib import Path
import tempfile

s=b.context.scene
assert s.frame_end==120 and s.render.fps==30
s.frame_set(1)
objects=[next(o for o in s.objects if o.name.startswith('%02d   |'%i) and o.type in ('MESH','CURVE')) for i in range(1,5)]
skin,details,mane,tail=objects
root=skin.parent
T=20
stride=3.6
def smooth(t):
    a=np.clip(t,0,1)
    return a*a*(3-2*a)

def pose(a,o,j):
    x,y,z=a.T
    g=tau*j/T
    bob=.038+.071*cos(g+.44)
    pitch=.059*sin(g-.45)
    X=x.copy()
    Y=y+.018*np.sin(g+x*1.7)
    Z=z+bob+pitch*x
    neck=smooth((x-.37+.8*(z-1.38))/.95)
    X+=neck*(.078+.046*sin(g-1))
    Z+=neck*(-.134-.046*cos(g+.45)-.042*(x-1.05)*sin(g))
    if o==tail:
        w=smooth((1.49-z)/1.39)
        X-=.69*w+.069*w*np.cos(g-w*3.4)
        Z+=.43*w+.078*w*np.sin(g-w*3.4)
        Y+=.165*w*np.sin(g-w*2.4)
    if o==mane:
        X-=.033+.018*np.sin(g+x*7)
        Y+=.019*np.cos(g+x*4)
        Z+=.015*np.sin(g+x*5)
    if o in (skin,details):
        for side in (-1,1):
            for front in (False,True):
                # Four successive contacts at 0, 3, 8 and 11 frames.
                t=(j-8*front-3*(side>0))%T
                h=max(0,(t-5)/15)
                lift=sin(pi*h)**2
                dx=stride*(.125-t/T+h*h*(3-2*h))+.046*side
                reach=.716 if front else -.69
                heel=lift*(.95*cos(pi*h)+(.62 if front else .41))
                vx=x-reach
                vz=z-.064
                hoof_x=dx+vx*(cos(heel)-1)+vz*sin(heel)
                hoof_z=lift*(.376 if front else .305)-vx*sin(heel)+vz*(cos(heel)-1)
                # Fold the fore knee forward and carry the hock behind the stifle.
                lower=smooth((z-.105)/.419)
                upper=smooth((z-.51)/.414)
                knee=.58*dx+(.232 if front else -.052)*lift
                elbow=.31*dx+(-.018 if front else .084)*lift
                shin=.45*lower+.55*np.clip((z-.12)/.405,0,1)
                fx=(1-shin)*hoof_x+shin*((1-upper)*knee+upper*elbow)
                fz=(1-shin)*hoof_z+shin*((1-upper)*(.137*lift+.049*(dx/.56)**2)+upper*(bob+pitch*x))
                flag=(x>0 if front else x<0)&(y*side>0)&(z<1.51)
                mask=flag*smooth((1.5-z)/.6)*np.maximum(smooth((abs(x)-.27)/.27),smooth((.93-z)/.2))
                mask*=np.maximum(smooth((abs(y)-.015)/.15),smooth((.98-z)/.28))
                mask*=1-smooth((abs(x)-.83)/.21)*smooth((z-.74)/.27)
                # Rotate cross sections about each leg centreline to preserve thickness
                # through flexion, fading back to the body and rigid hoof at both ends.
                if o==skin:
                    heights=[.09,.165,.23,.35,.44,.525,.61,.74,.84,.94,1.02]
                    centres=([.714,.66,.665,.671,.674,.67,.668,.641,.604,.606,.635] if front else
                             [-.695,-.74,-.744,-.767,-.786,-.8,-.76,-.668,-.605,-.617,-.64])
                    valid=flag & (z>.108) & (z<.96) & (abs(x)>.33)
                    zv=z[valid]
                    offset=x[valid]-np.interp(zv,heights,centres)
                    bend=smooth((zv-.118)/.091)*smooth((.96-zv)/.178)*smooth((.211-abs(offset))/.069)
                    a=np.arctan2(knee-dx,.421+.137*lift-(.376 if front else .305)*lift)
                    c=np.arctan2(elbow-knee,.404+bob+pitch*reach-.137*lift)
                    angle=a+(c-a)*smooth((zv-.428)/.183)
                    angle=np.clip(angle,-1.05,1.05)
                    fx[valid]+=offset*bend*(np.cos(angle)-1)*.69
                    fz[valid]-=offset*bend*np.sin(angle)*.91
                X+=fx*mask
                Z+=(z+fz-Z)*mask
                Y+=(y+side*(.039 if front else -.019)*lift-Y)*mask
                if o==skin:
                    Y+=side*.016*sin(tau*t/T)*np.exp(-((x-reach)/.164)**2-((z-1.23)/.213)**2)
    flex=smooth((x-.44+(z-1.39)*.58)/1.086)
    X+=flex*(.141+.063*(x-1.27)+.105*(z-1.99))
    Z-=flex*(.201+.066*(x-1.27)-.057*(z-1.98))
    Y*=1+.07*flex
    head=smooth((x-1.054+.29*(z-1.91))/.203)
    X+=head*(-.18*(z-1.995)-.022*(x-1.35))
    Z+=head*(.18*(x-1.35)-.018*(z-1.995))
    if o!=mane:
        X+=smooth((z-2.145)/.18)*(np.tanh(y*20)*.024-.046+.013*sin(g))
    Y+=smooth((z-2.145)/.18)*np.sign(y)*.027
    return np.stack((X,Y,Z),axis=1).astype('f').ravel()

def linear(o):
    for fc in o.animation_data.action.fcurves:
        for p in fc.keyframe_points:p.interpolation='LINEAR'

for obj in objects:
    data=obj.data.shape_keys
    assert len(data.key_blocks)==41
    coords=np.empty(3*len(data.key_blocks[0].data),'f')
    data.key_blocks[0].data.foreach_get('co',coords)
    for key in list(data.key_blocks)[1:]:
        key.value=0
        key.keyframe_insert('value',frame=121)
    for j in range(T):
        key=obj.shape_key_add(name='Gallop %02d'%(j+1),from_mix=False)
        key.data.foreach_set('co',pose(coords.reshape(-1,3),obj,j))
        for f in range(121+j,182,T):
            for shift,value in ((-1,0),(0,1),(1,0)):
                key.value=value
                key.keyframe_insert('value',frame=f+shift)
    linear(data)
root.name='Travel | walk and gallop'
for f,x in [(120,119*1.24/40),(121,-4.2),(181,-4.2+stride*3)]:
    root.location.x=x
    root.keyframe_insert('location',frame=f)
linear(root)
cam=s.camera
for j in range(61):
    # Cut between tracking cameras at stride boundaries.
    t=radians([-90,-47,104][min(2,j//20)])
    cam.location=(.20+9.25*cos(t),9.25*sin(t),1.38)
    cam.rotation_euler=(atan2(9.25,.36),0,t+pi/2)
    for k in ('location','rotation_euler'):cam.keyframe_insert(k,frame=121+j)
linear(cam)
for fc in cam.animation_data.action.fcurves:
    for pt in fc.keyframe_points:
        if pt.co.x in [120,140,160]:pt.interpolation='CONSTANT'
for fc in root.animation_data.action.fcurves:
    for pt in fc.keyframe_points:
        if pt.co.x==120:pt.interpolation='CONSTANT'
for j,name in enumerate(('Gallop | profile','Gallop | three-quarter','Gallop | opposite')):
    s.timeline_markers.new(name,frame=121+20*j)
s.frame_end=180
s.frame_set(133)
b.data.texts['About the walk'].write('Bay IV adds a separate gallop take on 121–180. Root position resets at the cut. Three 20-frame strides at 5.4 m/s. Frame 181 is the next stride boundary.\n')
out=Path(tempfile.mkdtemp(prefix='Bay-IV-',dir=Path.cwd()))/'Bay-IV.blend'
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(out)

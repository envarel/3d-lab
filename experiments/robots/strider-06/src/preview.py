import numpy as np,sys,os,time

import moderngl as gl
from PIL import Image
from math import sin,cos,pi

d=np.load('finalmotion.npz')
G=gl.create_standalone_context(backend='egl')
W,H=1536,864
p=G.program(vertex_shader="""#version 330
in vec4 pt;in vec3 normal;in float col;
uniform mat4 m[77];uniform mat3 camera;uniform vec2 framing;
out vec3 N;flat out int ix;
void main(){
mat4 a=m[int(pt.w)]; vec3 pos=camera*((a*vec4(pt.xyz,1)).xyz-vec3(0,0,framing.x));
gl_Position=vec4(pos.x*framing.y*0.5625,pos.y*framing.y,-pos.z*.25,1);
N=camera*mat3(a)*normal;ix=int(col);
}""",fragment_shader="""#version 330
flat in int ix;in vec3 N;out vec4 color;
uniform vec4 paint[16];uniform float finish[16];
void main(){
vec3 n=normalize(N);vec3 c=paint[ix].rgb;float m=paint[ix].a;
vec3 r=reflect(vec3(0,0,-1),n);
float key=max(dot(n,normalize(vec3(-.6,.8,.58))),0.);
float rim=max(dot(n,normalize(vec3(.6,.55,-.51))),0.);
float light=.53+.22*n.y+.95*key+.68*rim;
float shine=pow(max(dot(r,normalize(vec3(-.42,.81,.46))),0.),13.)+.8*pow(max(dot(r,normalize(vec3(.85,.2,.37))),0.),21.);
vec3 v=c*light*(1.-m*.33)+(.02+c*m)*((.3+.24*r.y)+shine*(1.-finish[ix])*3.);
color=vec4(v,1);
}""")
idx=d['indices'];vs=d['vs'][d['ids']];nm=d['nm'].reshape(-1,3)
mi=np.zeros(len(nm),'f');mi[idx]=np.repeat(d['mi'],3)
buf=G.buffer(np.column_stack([vs,nm,mi]).astype('f').tobytes())
vao=G.vertex_array(p,[(buf,'4f 3f 1f','pt','normal','col')],G.buffer(idx.tobytes()))
p['paint'].write(d['mats'][:,:4].copy().tobytes());p['finish'].write(d['mats'][:,4].copy().tobytes())
tex=G.texture((W,H),4,dtype='f2');depth=G.depth_texture((W,H));depth.compare_func=''
fb=G.framebuffer([tex],depth);output=G.simple_framebuffer((W,H))
post=G.program(vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?2:0,gl_VertexID==2?2:0);gl_Position=vec4(uv*2.-1.,0,1);}""",fragment_shader="""#version 330
in vec2 uv;uniform sampler2D src;uniform sampler2D dep;out vec4 color;uniform float ground;
void main(){
float z=texture(dep,uv).r;
if(z>.998){
vec2 xy=(uv-vec2(.5,ground))*vec2(2.8,13.);
float v=.84+.09*uv.y-.26*exp(-dot(xy,xy)*2.);
color=vec4(v,v,v+.009,1);return;}
float ao=0.;
for(int i=0;i<22;i++){
float a=float(i)*2.39996;
vec2 u=uv+vec2(cos(a)*.5625,sin(a))*(.002+.00165*float(i));
float dz=z-texture(dep,u).r;
ao+=smoothstep(.0006,.004,dz)*(1.-smoothstep(.015,.09,dz));}
vec3 c=texture(src,uv).rgb*max(.16,1.-ao*.063);
color=vec4(pow(c/(.8+c),vec3(.45)),1);}
""")
post['src']=0;post['dep']=1;quad=G.vertex_array(post,[])
poses=d['poses'];start=time.time()
for j in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(360)):
    t=j/30
    a=.61+.67*sin(t*.51);e=.138+.067*sin(t*.87)
    if 7.1<t<9.5:a=.61+.67*sin(t*.51)+1.14*sin((t-7.1)*pi/2.4)**2
    z=1.47+.18*max(0,min(1,(t-9.1)*2,(12-t)*2))
    sc=.509-(z-1.47)*.12
    p['camera'].write(np.array([[cos(a),sin(a),0],[-sin(a)*sin(e),cos(a)*sin(e),cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]],'f').T.tobytes())
    p['framing']=(z,sc);post['ground']=.5-.5*z*sc
    fb.use();G.enable(gl.DEPTH_TEST|gl.CULL_FACE);fb.clear(0,0,0,0)
    p['m'].write(poses[j].transpose(0,2,1).copy().tobytes());vao.render()
    output.use();G.disable(gl.DEPTH_TEST|gl.CULL_FACE);tex.use(0);depth.use(1);quad.render(vertices=3)
    im=Image.frombytes('RGB',(W,H),output.read(), 'raw','RGB',0,-1)
    im.resize((1280,720),Image.Resampling.LANCZOS).save('seq/%03d.jpg'%j,quality=96,subsampling=0)
    if j%30==0:print(j,time.time()-start,flush=True)

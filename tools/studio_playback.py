"""Render the library's embedded GLBs offscreen at native 60 Hz with Mesa/ModernGL."""
from pathlib import Path
import sys,struct,json,io,time,subprocess
from math import cos,sin,pi
import numpy as np
import moderngl as gl
from PIL import Image
from glb import arrays

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/hq/video'
OUT.mkdir(exist_ok=True,parents=True)
VTX="""#version 330
in vec3 pos,normal;
in vec2 uv;
in vec4 ids,weights;
uniform mat4 bones[90];
uniform mat3 camera;
uniform vec3 center;
uniform vec2 scale;
out vec3 N;
out vec3 world;
out vec2 coord;
void main(){
 mat4 m=bones[int(ids.x)]*weights.x + bones[int(ids.y)]*weights.y
       +bones[int(ids.z)]*weights.z +bones[int(ids.w)]*weights.w;
 world=(m*vec4(pos,1.)).xyz;
 N=camera*mat3(m)*normal;
 vec3 p=camera*(world-center);
 gl_Position=vec4(p.xy*scale,-p.z*scale.y*.07,1.);
 coord=uv;
}"""
FRAG="""#version 330
in vec3 N,world;
in vec2 coord;
uniform vec3 base,emit;
uniform vec2 finish;
uniform sampler2D albedo,orm;
uniform float floorHeight;
uniform bool wire,ink;
out vec4 color;
void main(){
 if(wire){color=ink?vec4(.55,.84,.98,1):vec4(.08,.12,.18,1);return;}
 vec3 n=normalize(N);
 vec3 c=base*pow(texture(albedo,coord,textureSize(albedo,0).x==2048 ? BIAS : 0.).rgb,vec3(2.2));
 vec2 rm=clamp(finish*texture(orm,coord).gb,.04,1.);
 float r=rm.x,m=rm.y;
 vec3 v=vec3(0,0,1);
 vec3 refl=reflect(-v,n);
 vec3 L=normalize(vec3(-.52,.82,.6));
 vec3 B=normalize(vec3(.57,.47,-.53));
 float nl=max(dot(n,L),0.), edge=max(dot(n,B),0.);
 float k=pow(max(dot(refl,L),0.),mix(65.,4.,r*r));
 float b=pow(max(dot(refl,B),0.),mix(48.,5.,r*r));
 float strip=pow(max(dot(refl,normalize(vec3(.8,.22,.42))),0.),mix(70.,5.,r));
 vec3 light=vec3(.45,.49,.56)+.18*n.y+nl*vec3(1.05,.96,.84)+edge*vec3(.51,.64,.8);
 vec3 f=mix(vec3(.034),c,m);
 float fres=pow(1.-abs(n.z),4.);
 vec3 spec=f*(.35+.26*refl.y+(1.-r*.84)*(k*3.+b*3.5+strip*1.8));
 vec3 rgb=light*c*(1.-.48*m)+spec+.09*fres*(1.-r*.44);
 rgb*=.64+.36*smoothstep(0.,.13,world.y-floorHeight);
 rgb+=emit;
 rgb=rgb*(1.+rgb*.18)/(1.+rgb);
 color=vec4(pow(max(rgb,0.),vec3(.4545)),1.);
}"""
BG="""#version 330
out vec2 st;
void main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);st=v;gl_Position=vec4(v*2.-1.,0.,1.);}"""
FLOOR="""#version 330
in vec2 st;
uniform vec3 spot;
out vec4 color;
void main(){
 vec2 p=(st-vec2(.5,spot.x))/spot.yz;
 float d=dot(p,p);
 float sh=.23*exp(-d*.76)+.19*exp(-d*3.);
 vec3 col=mix(vec3(.85,.86,.87),vec3(.52,.57,.63),smoothstep(.19,1.25,st.y));
 col+=.09-.32*pow(st.x-.51,2.);
 color=vec4(col-sh,1);
}"""


def local(nodes):
    return {key:np.array([node.get(key,default) for node in nodes],dtype='f')
            for key,default in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]}


def world_matrices(nodes,trs,order):
    length=len(nodes)
    m=np.zeros((length,4,4),'f')
    m[:,3,3]=1
    m[:,:3,3]=trs['translation']
    q=trs['rotation']
    x,y,z,w=(q/np.linalg.norm(q,axis=1)[:,None]).T
    rot=np.stack((1-2*(z*z+y*y),2*(x*y-z*w),2*(x*z+y*w),
                  2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),
                  2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)),axis=1).reshape(-1,3,3)
    m[:,:3,:3]=rot*trs['scale'][:,None,:]
    for i,parent in order:
        if 'matrix' in nodes[i]:
            m[i]=np.array(nodes[i]['matrix']).reshape(4,4).T
        if parent is not None:
            m[i]=m[parent]@m[i]
    return m


class Actor:
    def __init__(self,path,size,samples=4):
        self.ctx=g=gl.create_standalone_context(backend='egl')
        self.frame=g.simple_framebuffer(size,components=4,samples=samples)
        self.result=g.simple_framebuffer(size,components=4)
        self.size=size
        self.shader=p=g.program(vertex_shader=VTX,fragment_shader=FRAG.replace(
            'BIAS','-1.4' if path.stem.startswith(('Nova','Orbit')) else '0.'))
        self.bg=g.program(vertex_shader=BG,fragment_shader=FLOOR)
        self.quad=g.vertex_array(self.bg,[])
        p['albedo']=0
        p['orm']=1
        raw=memoryview(path.read_bytes())
        size=struct.unpack_from('<I',raw,12)[0]
        d=json.loads(bytes(raw[20:20+size]))
        data=raw[28+size:]
        values=list(arrays(d,data))
        nodes=self.nodes=d['nodes']
        self.rest=local(nodes)
        self.order=[]
        def visit(i,parent):
            self.order.append((i,parent))
            for j in nodes[i].get('children',[]):
                visit(j,i)
        for i in d['scenes'][0]['nodes']:
            visit(i,None)
        self.clips={}
        for clip in d.get('animations',[]):
            tracks=[]
            for ch in clip['channels']:
                target=ch['target']
                sm=clip['samplers'][ch['sampler']]
                tracks.append((target['node'],target['path'],values[sm['input']][:,0],values[sm['output']]))
            self.clips[clip['name']]=(max(float(t[2][-1]) for t in tracks),tracks)
        self.skin=d.get('skins',[None])[0]
        if self.skin:
            self.bind=values[self.skin['inverseBindMatrices']].reshape(-1,4,4).transpose(0,2,1)
        white=g.texture((1,1),3,b'\xff\xff\xff')
        cache={}
        def texture(info):
            if not info:return white
            idx=d['textures'][info['index']]['source']
            if idx not in cache:
                view=d['bufferViews'][d['images'][idx]['bufferView']]
                start=view.get('byteOffset',0)
                img=Image.open(io.BytesIO(data[start:start+view['byteLength']])).convert('RGB')
                tex=g.texture(img.size,3,img.tobytes())
                tex.build_mipmaps()
                tex.anisotropy=16 if path.stem.startswith(('Nova','Orbit')) else 4
                cache[idx]=tex
            return cache[idx]
        self.batches=[]
        rest=world_matrices(nodes,self.rest,self.order)
        for i,node in enumerate(nodes):
            if 'mesh' not in node:continue
            for pr in d['meshes'][node['mesh']]['primitives']:
                mat=d['materials'][pr['material']]
                info=mat.get('pbrMetallicRoughness',{})
                fac=info.get('baseColorFactor',[1,1,1,1])[:3]
                if 'baseColorFactor' not in info and 'baseColorTexture' not in info:
                    value={'Lugs':.033,'Vulcanised rubber':.022,'Ballistic textile':.016,'Carbon composite':.026}.get(mat['name'])
                    if value is not None:
                        fac=[value,value,value*1.07]
                emit=mat.get('emissiveFactor',[0,0,0])
                rm=(info.get('roughnessFactor',1),info.get('metallicFactor',1))
                att={k:values[j] for k,j in pr['attributes'].items()}
                pos,n=att['POSITION'],att['NORMAL']
                if not self.skin:
                    a=rest[i]
                    pos=pos@a[:3,:3].T+a[:3,3]
                    if path.stem=='Red-Canyon' and (pos[:,0].max()<-202 or pos[:,0].min()>-14 or np.abs(pos[:,2]).min()>97):
                        continue
                    n=n@np.linalg.inv(a[:3,:3])
                uv=att.get('TEXCOORD_'+str(info.get('baseColorTexture',{}).get('texCoord',0)))
                if uv is None:uv=np.zeros((len(pos),2),'f')
                if self.skin:
                    ids=att['JOINTS_0']
                    wt=att['WEIGHTS_0'].astype('f')
                    wt/=np.maximum(wt.sum(axis=1,keepdims=True),1e-9)
                else:
                    ids=np.zeros((len(pos),4),'f')
                    wt=ids.copy()
                    wt[:,0]=1
                verts=np.column_stack((pos,n,uv,ids,wt)).astype('f')
                indices=values[pr['indices']].astype('u4')
                vao=g.vertex_array(p,[(g.buffer(verts),'3f 3f 2f 4f 4f','pos','normal','uv','ids','weights')],g.buffer(indices))
                self.batches.append((mat["name"],vao,tuple(fac),tuple(emit),rm,texture(info.get('baseColorTexture')),texture(info.get('metallicRoughnessTexture'))))
        self.palette=np.repeat(np.eye(4,dtype='f')[None],90,0)

    def pose(self,name,t):
        if not self.skin:return
        trs={k:v.copy() for k,v in self.rest.items()}
        duration,tracks=self.clips[name]
        t=t%duration
        for i,key,times,values in tracks:
            b=times.searchsorted(t,side='right')
            if b>=len(times) or b==0:
                trs[key][i]=values[max(0,b-1)]
                continue
            f=(t-times[b-1])/(times[b]-times[b-1])
            x,y=values[b-1],values[b]
            if key=='rotation' and x@y<0:y=-y
            trs[key][i]=x+(y-x)*f
        world=world_matrices(self.nodes,trs,self.order)
        self.palette[:len(self.bind)]=world[self.skin['joints']]@self.bind

    def draw(self,clip,t,a,e,center,height,width,wire=False):
        self.pose(clip,t)
        W,H=self.size
        span=max(height,width*H/W)
        mat=np.array([[cos(a),0,-sin(a)],[-sin(a)*sin(e),cos(e),-cos(a)*sin(e)],
                      [sin(a)*cos(e),sin(e),cos(a)*cos(e)]],'f')
        p=self.shader
        p['center']=center
        p['camera'].write(mat.T.copy())
        p['bones'].write(self.palette.transpose(0,2,1).copy())
        p['scale']=(2*H/W/span,2/span)
        p['floorHeight']=0.
        p['wire']=wire
        g=self.ctx
        self.frame.use()
        self.frame.clear(.045,.065,.095,1)
        g.disable(gl.DEPTH_TEST)
        if not wire:
            self.bg['spot']=(.5-center[1]*cos(e)/span,.26*width/span*H/W,.028+.073*sin(e))
            self.quad.render(vertices=3)
        g.enable(gl.DEPTH_TEST)
        g.depth_func='<='
        for line in ([False,True] if wire else [False]):
            g.wireframe=line
            p['wire']=wire
            p['ink'] = line
            for key,vao,fac,emit,rm,tex,orm in self.batches:
                if wire and width>100 and key!='Ochre gravel':
                    continue
                p['base']=fac
                p['emit']=emit
                p['finish']=rm
                tex.use(0)
                orm.use(1)
                vao.render()
        g.wireframe=False
        g.copy_framebuffer(self.result,self.frame)
        return self.result.read(components=3)

def source(label):
    name=label.split('_')[0]
    if name in ('Gallop','OrbitHorse','Actions'):name='Bay'
    stem={'Kestrel':'Kestrel','Bronco':'Bronco-DR','Strider':'Strider06','Canyon':'Red-Canyon'}.get(name,name+'-LOD0')
    path=OUT.parent/(stem+'.glb')
    if not path.exists():path=next(ROOT.glob('experiments/*/*/exports/'+stem+'.glb'))
    return path


def shots(label):
    if label.endswith('_Spin'):return [('Hover' if label.startswith('Kestrel') else '',240,.38,2*pi+.38)]
    if label=='Strider':return [('Showcase',720,.61,.61)]
    if label=='Actions':
        return [(k,n*2,a,b) for k,n,a,b in [('Idle',90,.7,.34),('Walk',80,.34,-.12),('Trot',78,-.12,-.48),('Canter',69,2.75,3.13),('Gallop',80,.36,-.22),('Jump',42,-.22,-.31),('Graze',135,-.31,.15)]]
    if label=='Gallop':return [('Gallop',40,a,a+.1) for a in (0,.75,3.28)]
    if label=='OrbitHorse':return [('Walk',240,.3,2*pi+.3)]
    if label=='Kestrel':
        return [('Hover',180,-.57,.41),('Scan',180,.41,2.25),('Cruise',120,2.25,3.95),
                ('Guard',120,3.95,5.65),('Sweep',72,-.63,.52),('Boost',90,.52,.18),('Rotors',60,.18,0)]
    return [('Idle',72,-.34,.11),('Signal',144 if label=='Vesper' else 180,.12,.43),
            ('Walk',144,-.58,-1.38),('Run',96,1.39,.54)]


def view(label,clip,t,a):
    if label=='Strider':
        a=.61+.67*sin(t*.51)
        if 7.1<t<9.5:a+=1.14*sin((t-7.1)*pi/2.4)**2
        return a,.138+.067*sin(t*.87),(0,1.47,0),4.05,5.2
    if label in ('Actions','Gallop','OrbitHorse'):
        return a,.105,(.12,1.52 if clip=='Jump' else 1.17,0),3.65 if clip=='Jump' else 2.8,3.65
    if label.startswith('Kestrel'):return a,.115,(0,1.27,0),3.21,3.21
    if label.startswith('Bronco'):return a,.31,(0,.98,0),3.8,6.38
    if label.startswith('Canyon'):return a,.47,(-108,10,0),120,120
    h={'Nova':1.77,'Orbit':1.86,'Vesper':2.455}[label]
    return a,.068,(0,h*.49,0),h*1.19,h*.95


def render(label,test=False):
    size=((1440,1440) if label.endswith('_Spin') or label=='Kestrel' else
          (1080,1350) if label in ('Orbit','Nova','Vesper') else (1920,1080))
    start=time.time()
    raster = (1728,2160) if label in ('Nova','Orbit') else size
    obj=Actor(source(label),raster)
    vf = 'vflip,scale=%d:%d:flags=lanczos:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p'%size
    seq=shots(label)
    if not test:
        enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
            '-s','%dx%d'%raster,'-framerate','60','-i','-','-filter_threads','1','-vf',
            vf,
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264',
            '-preset','veryfast','-threads','2','-crf','14','-movflags','+faststart',str(OUT/(label+'.mp4'))],stdin=subprocess.PIPE)
    count=0
    for clip,n,first,last in seq:
        for i in ([n//3] if test else range(n)):
            a=first+(last-first)*i/n
            t=i/60
            args=view(label,clip,t,a)
            buf=obj.draw(clip,t,*args)
            if test or count%60==0:
                print(label,clip,count,round(time.time()-start,2),flush=True)
            if test or (label=='Actions' and i==n//3):
                Image.frombytes('RGB',raster,buf,'raw','RGB',0,-1).save(OUT/(label+'-'+clip+'.png'))
            if not test:enc.stdin.write(buf)
            count+=1
        if label.endswith('_Spin'):
            args=view(label,clip,0,.38)
            buf=obj.draw(clip,0,*args,wire=True)
            Image.frombytes('RGB',size,buf,'raw','RGB',0,-1).save(OUT/(label+'-wire.png'))
    if not test:
        enc.stdin.close()
        if enc.wait():raise RuntimeError('FFmpeg failed')
    print('Complete',label,count,flush=True)


if __name__=='__main__':
    render(sys.argv[1],'--test' in sys.argv)

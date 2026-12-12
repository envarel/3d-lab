"""Exercise packaged GLBs with the lab's pinned Three.js runtime."""
from pathlib import Path
import json,sys,time,threading,http.server
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
three=Path(sys.argv[2]).resolve()

# Resolve only known fixtures at startup. Requests select in-memory responses.
def fixture(folder, name, kind):
    path = (folder/name).resolve(strict=True)
    if not path.is_relative_to(folder):
        raise ValueError('Fixture outside runtime directory')
    return path.read_bytes(), kind


modules = ('build/three.module.js', 'build/three.core.js',
           'examples/jsm/loaders/GLTFLoader.js', 'examples/jsm/utils/BufferGeometryUtils.js')
responses = {'/'+name: fixture(three, name, 'text/javascript') for name in modules}
for level in range(4):
    name = f'Bay-LOD{level}.glb'
    responses['/'+name] = fixture(root, name, 'model/gltf-binary')


class Files(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        if self.path=='/':data=b'<body style="margin:0"><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script></body>';kind='text/html'
        elif self.path in responses:data,kind=responses[self.path]
        else:self.send_error(404);return
        self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Files)
threading.Thread(target=server.serve_forever,daemon=True).start()
report=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=browser.new_page(viewport={'width':720,'height':450})
    page.on('pageerror',lambda e:print('ERROR',e))
    page.goto('http://127.0.0.1:%s/'%server.server_port)
    page.evaluate("""async()=>{
    const T=await import('three'),{GLTFLoader}=await import('/examples/jsm/loaders/GLTFLoader.js');
    const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
    R.setSize(720,450);document.body.appendChild(R.domElement);
    const S=new T.Scene(),C=new T.PerspectiveCamera(19,1.6,.01,60);
    S.background=new T.Color(0xb3b4ae);
    const plane=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:0xaea995}));
    plane.rotation.x=-Math.PI/2;plane.position.y=-.005;plane.receiveShadow=true;S.add(plane)
    S.add(new T.HemisphereLight(0xfffdf7,0xe0d4ca,1.4));
    R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap
    for(const [x,y,z,power] of [[3,5,3,2.4],[-1,3,-3,2.1]]){
     const light=new T.DirectionalLight(0xfff4e5,power);light.position.set(x,y,z);S.add(light);
     if(x>0){light.castShadow=true;light.shadow.mapSize.set(1024,1024);light.shadow.normalBias=.008}
    }
    let obj,mixer,clips;
    window.load=async v=>{
      if(obj)S.remove(obj)
      const gltf=await new GLTFLoader().loadAsync('/Bay-LOD'+v+'.glb');obj=gltf.scene;S.add(obj)
      mixer=new T.AnimationMixer(obj);clips=gltf.animations;
      obj.traverse(o=>{if(o.isMesh){o.castShadow=true;o.frustumCulled=false}})
      return clips.map(x=>x.name)
    }
    window.draw=(name,u,angle=0)=>{
      mixer.stopAllAction()
      const clip=clips.find(x=>x.name===name),act=mixer.clipAction(clip);act.play();mixer.setTime(u*clip.duration)
      const radius=name==='Jump'?10.8:8.9;
      C.position.set(.15+radius*Math.sin(angle),1.53,radius*Math.cos(angle));C.lookAt(.15,name==='Jump'?1.51:1.17,0);R.render(S,C)
    }
    window.bench=()=>{
      const gl=R.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info');
      let samples=[],pixel=new Uint8Array(4)
      draw('Gallop',0);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
      for(let i=0;i<20;i++){
       let t=performance.now();draw('Gallop',i/20);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);samples.push(performance.now()-t)
      }
      return {gpu:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):'unknown',calls:R.info.render.calls,triangles:R.info.render.triangles-2,ms:samples}
    }
    }""")
    for i in [int(a) for a in sys.argv[3:] if a.isdigit()]:
        clips=page.evaluate('load',i)
        assert sorted(clips)==sorted('Idle Walk Trot Canter Gallop Jump Graze'.split())
        for name,u,angle in [('Idle',.25,.53),('Gallop',.35,0),('Graze',.5,0),('Jump',.5,0),('Walk',.36,2.78),('Canter',.83,1.43),('Trot',.15,-.45)]:
            page.evaluate('draw("%s",%f,%f)'%(name,u,angle))
            page.screenshot(path=f'{name}{i}.png')
        if i==0 and "--stride" in sys.argv:
            for j in range(20):
                page.evaluate('draw("Gallop",%f)'%(j/20))
                page.screenshot(path='g%02d.png'%j)
        data=page.evaluate('bench()');data['level']=i
        print(data,flush=True);report.append(data)
    if '--movie' in sys.argv:
        import base64,math
        Path('movie').mkdir(exist_ok=True)
        page.evaluate("load",0)
        counter=0
        for name,n,cycles,start,end in [('Idle',90,1,.7,.34),('Walk',40,2,.34,-.12),('Trot',26,3,-.12,-.48),('Canter',23,3,2.75,3.13),('Gallop',20,4,.36,-.22),('Jump',42,1,-.22,-.31),('Graze',135,1,.55,.12)]:
            for f in range(n*cycles):
                angle=start+(end-start)*f/(n*cycles)
                img=page.evaluate('''()=>{draw("%s",%f,%f);return document.querySelector('canvas').toDataURL('image/jpeg',.965).split(',')[1]}'''%(name,f%n/n,angle))
                (Path('movie')/('%04d.jpg'%counter)).write_bytes(base64.b64decode(img));counter+=1
            print('Rendered',name,counter,flush=True)
    browser.close()
server.shutdown()
Path('Runtime.json').write_text(json.dumps(report,indent=2))

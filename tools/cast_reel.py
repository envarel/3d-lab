"""Offline GLB playback capture using the catalog's Three.js install and Chromium."""
import base64
from pathlib import Path
import shutil
import subprocess
import sys
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
THREE = ROOT/'catalog/node_modules/three'
HTML = '''<script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>'''
INIT = """async () => {
 const T=await import('three');
 const {GLTFLoader}=await import('/examples/jsm/loaders/GLTFLoader.js');
 const {RoomEnvironment}=await import('/examples/jsm/environments/RoomEnvironment.js');
 const g=await new GLTFLoader().loadAsync('/actor.glb');
 const renderer=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
 renderer.setSize(640,800);
 const s=new T.Scene(), cam=new T.PerspectiveCamera(24,.8,.01,60);
 s.add(g.scene);
 const pm=new T.PMREMGenerator(renderer);
 s.environment=pm.fromScene(new RoomEnvironment(),.04).texture;
 s.environmentIntensity=.58;
 s.background=new T.Color(0xb9c1c8);
 const key=new T.DirectionalLight(0xfff3e2,1.8);
 key.position.set(4,5,6);s.add(key);
 const rim=new T.DirectionalLight(0xe6f6ff,2.5);
 rim.position.set(-4,3,-3);s.add(rim);
 const mixer=new T.AnimationMixer(g.scene);
 const actions=Object.fromEntries(g.animations.map(c=>[c.name,mixer.clipAction(c)]));
 const h=new T.Box3().setFromObject(g.scene,true).max.y;
 const canvas=document.createElement('canvas');canvas.width=canvas.height=128;
 const ctx=canvas.getContext('2d'), grad=ctx.createRadialGradient(64,64,0,64,64,64);
 grad.addColorStop(0,'#1a2635a8');grad.addColorStop(1,'#1a263500');
 ctx.fillStyle=grad;ctx.fillRect(0,0,128,128);
 const shadow=new T.Mesh(new T.PlaneGeometry(h*.78,h*.42),
  new T.MeshBasicMaterial({transparent:true,map:new T.CanvasTexture(canvas)}));
 shadow.rotation.x=-Math.PI/2;s.add(shadow);
 let current;
 window.draw=([name,time,yaw])=>{
   if(current!==name){mixer.stopAllAction();actions[name].play();current=name}
   mixer.setTime(time);
   cam.position.set(Math.sin(yaw)*h*2.85,h*.58,Math.cos(yaw)*h*2.85);
   cam.lookAt(0,h*.49,0);
   renderer.render(s,cam);
   return renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1];
 };
 return Object.fromEntries(g.animations.map(c=>[c.name,Math.round(c.duration*30)]));
}"""


def capture(browser, source):
    page = browser.new_page()
    def route(req):
        path = req.request.url.split('localhost/',1)[-1]
        if not path:
            return req.fulfill(content_type='text/html',body=HTML)
        if path=='actor.glb':
            return req.fulfill(path=source)
        script = (THREE/path).resolve()
        if script.is_relative_to(THREE) and script.suffix=='.js':
            return req.fulfill(path=script,content_type='application/javascript')
        req.abort()
    page.route('http://localhost/**',route)
    page.goto('http://localhost/')
    lengths = page.evaluate(INIT)
    print(source,lengths,flush=True)
    assert set(lengths)=={'Idle','Signal','Walk','Run'}
    dest = source.parent/'Motion.mp4'
    with subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-r','30','-i','-',
                           '-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p',
                           '-movflags','+faststart',dest],stdin=subprocess.PIPE) as proc:
        for clip,n,yaw,pan in [('Idle',36,-.34,.45),('Signal',lengths['Signal'],.12,.31),
                               ('Walk',lengths['Walk']*2,-.58,-.8),('Run',lengths['Run']*2,1.39,-.85)]:
            for i in range(n):
                data = page.evaluate('args=>window.draw(args)',[clip,i/30,yaw+pan*i/n])
                proc.stdin.write(base64.b64decode(data))
    assert proc.returncode==0
    page.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                    args=['--enable-unsafe-swiftshader'])
        for src in sys.argv[1:]:
            capture(browser, Path(src).resolve())
        browser.close()

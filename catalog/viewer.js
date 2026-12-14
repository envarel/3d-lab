import * as T from 'three';
import {GLTFLoader} from '/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from '/examples/jsm/controls/OrbitControls.js';
import {RoomEnvironment} from '/examples/jsm/environments/RoomEnvironment.js';

function release(root) {
  const resources = new Set();
  root.traverse(o => {
    if (o.isInstancedMesh) resources.add(o);
    if (o.geometry) resources.add(o.geometry);
    if (o.skeleton) resources.add(o.skeleton);
    for (const m of [o.material].flat().filter(Boolean)) {
      resources.add(m);
      for (const item of Object.values(m)) if (item?.isTexture) resources.add(item);
    }
  });
  for (const item of resources) {
    if (item.isTexture) item.image?.close?.();
    item.dispose();
  }
}

// These procedural Blender ramps have no baseColorFactor in the archived GLBs.
const surfaces = new Map([
  ['Vulcanised rubber',[.022,.023,.026,.69]], ['Lugs',[.033,.034,.035,.64]],
  ['Carbon composite',[.026,.029,.035,.32]], ['Ballistic textile',[.016,.018,.021,.84]]
]);
function restoreColors(root) {
  root.traverse(o=>{
    const m=o.material, value=surfaces.get(m?.name);
    if (value && !m.map && m.color.getHex()===0xffffff) {
      m.color.setRGB(value[0],value[1],value[2]);
      m.roughness=value[3];
    }
  });
}

// Only batch static scenery. Keep each region independently frustum-culled.
function batchScenery(root,truck) {
  const groups=new Map();
  for (const child of root.children) {
    if (child===truck || child.isCamera) continue;
    child.traverse(o=>{
      if (!o.isMesh || o.children.length || o.matrixWorld.determinant()<=0) return;
      const {x,z}=new T.Vector3().setFromMatrixPosition(o.matrixWorld);
      const key=[o.geometry.uuid,o.material.uuid,Math.floor(x/50),Math.floor(z/50)].join('/');
      if (!groups.has(key)) groups.set(key,[]);
      groups.get(key).push(o);
    });
  }
  for (const items of groups.values()) {
    if (items.length<2) continue;
    const batch=new T.InstancedMesh(items[0].geometry,items[0].material,items.length);
    items.forEach((o,i)=>{
      batch.setMatrixAt(i,o.matrixWorld);
      const parent=o.parent;
      o.removeFromParent();
      if (parent!==root && !parent.children.length && parent.isGroup) parent.removeFromParent();
    });
    root.add(batch);
  }
}

export function viewer(container, frame) {
  const scene = new T.Scene();
  const renderer = new T.WebGLRenderer({alpha:true, antialias:true});
  const gl=renderer.getContext();
  const debug=gl.getExtension('WEBGL_debug_renderer_info');
  const software=debug && /swiftshader|llvmpipe/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL));
  renderer.setPixelRatio(software ? .72 : Math.min(devicePixelRatio,1.65));
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = .94;
  container.append(renderer.domElement);
  const camera = new T.PerspectiveCamera(35,1,.01,3000);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.autoRotateSpeed = 1.4;
  const env = new RoomEnvironment();
  const pm = new T.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(env,.04).texture;
  scene.environmentIntensity = .85;
  env.dispose();
  pm.dispose();
  function light(color, power, ...pos) {
    const l = new T.DirectionalLight(color,power);
    l.position.set(...pos);
    scene.add(l);
  }
  light(0xffefdc,2.2,4,7,4);
  light(0xc3ddff,3,-3,4,-4);
  scene.add(new T.HemisphereLight(0xe6f1ff,0x988777,.65));
  const grid = new T.GridHelper(30,60,0x999faa,0x999faa);
  grid.material.transparent = true;
  grid.material.opacity = .18;
  const c = document.createElement('canvas');
  c.width=c.height=256;
  const ctx = c.getContext('2d');
  const gradient = ctx.createRadialGradient(128,128,0,128,128,127);
  gradient.addColorStop(0,'rgba(0,0,0,.84)');
  gradient.addColorStop(.54,'rgba(0,0,0,.45)');
  gradient.addColorStop(1,'transparent');
  ctx.fillStyle = gradient;
  ctx.fillRect(0,0,256,256);
  const shadow = new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({
    map:new T.CanvasTexture(c),transparent:true,depthWrite:false}));
  shadow.rotation.x = -Math.PI/2;
  scene.add(shadow,grid);
  let model, mixer, action, target, size, route, follow, truck, heading, radius;
  let flightRoot;
  const lastFlight = new T.Vector3();
  let stamp = 0, wire = false, floor = true, last = 0, dirty = true;
  const clean = () => {
    if (!model) return;
    scene.remove(model.scene);
    mixer.stopAllAction();
    mixer.uncacheRoot(model.scene);
    release(model.scene);
    model=mixer=action=truck=null;
    renderer.renderLists.dispose();
  };
  function home() {
    if (!model) return;
    follow = route;
    if (route) {
      const cam = model.cameras[0];
      cam.getWorldPosition(camera.position);
      controls.target.copy(truck.getWorldPosition(new T.Vector3())).y += 1;
      controls.minDistance=1;
      controls.maxDistance=800;
    } else {
      const factor = Math.min(1,camera.aspect);
      radius = Math.max(size.x/factor,size.y,size.z/factor);
      camera.position.copy(target).addScaledVector(heading,radius*2.43);
      controls.target.copy(target);
      controls.minDistance=radius*.17;
      controls.maxDistance=radius*12;
    }
    controls.update();
    dirty=true;
  }
  controls.addEventListener('start',()=>follow=false);
  controls.addEventListener('change',()=>dirty=true);
  new ResizeObserver(()=>{
    const w=container.clientWidth, h=container.clientHeight;
    if (!w || !h) return;
    camera.aspect=w/h;
    camera.updateProjectionMatrix();
    renderer.setSize(w,h,false);
    home();
  }).observe(container);
  function setWire(value) {
    wire=value;
    model?.scene.traverse(o=>{
      if (o.isMesh) for (const mat of [o.material].flat()) mat.wireframe=value;
    });
    dirty=true;
  }
  function setClip(index) {
    if (!model || !model.animations.length) return;
    mixer.stopAllAction();
    action=mixer.clipAction(model.animations[index]);
    action.reset().setLoop(T.LoopOnce,1).play();
    action.clampWhenFinished=true;
    mixer.update(0);
    dirty=true;
  }
  async function open(url,id,part,signal) {
    const ticket=++stamp;
    clean();
    grid.visible=shadow.visible=false;
    renderer.clear();
    const response=await fetch(url,{signal});
    if (!response.ok) throw Error('Model unavailable');
    const data=await response.arrayBuffer();
    signal.throwIfAborted();
    const asset=await new GLTFLoader().parseAsync(data,'');
    if (ticket!==stamp || signal.aborted) { release(asset.scene); return; }
    model=asset;
    scene.add(model.scene);
    mixer=new T.AnimationMixer(model.scene);
    setClip(0);
    model.scene.updateMatrixWorld(true);
    route=id==='red-canyon' && !part;
    truck=model.scene.getObjectByName('Path_•_metres') || model.scene.children[0];
    flightRoot=['cobra-alpine','f22-afterrain'].includes(id) ? model.scene.getObjectByName('Flight') : null;
    if (flightRoot) lastFlight.copy(flightRoot.position);
    restoreColors(model.scene);
    scene.fog = route ? new T.FogExp2(0xe0ceba,.012) : null;
    camera.near=route ? .12 : .01;
    camera.updateProjectionMatrix();
    if (route) batchScenery(model.scene,truck);
    renderer.setPixelRatio(software ? (route ? .48 : .72) : Math.min(devicePixelRatio,1.65));
    const box=new T.Box3().setFromObject(model.scene);
    target=box.getCenter(new T.Vector3());
    size=box.getSize(new T.Vector3());
    const span=Math.max(...size);
    // Leave room below tall characters for the floating transport controls.
    if (["elias-renn","nova","orbit","vesper","iris"].includes(id)) {
      target.y-=size.y*.075;
      size.y*=1.13;
    }
    heading=(id==='ford-bronco-dr' && !part ? new T.Vector3(-.8,.38,1)
       : new T.Vector3(.45,.29,1)).normalize();
    if (flightRoot) heading=new T.Vector3(-.63,.21,1).normalize();
    grid.visible=floor && !route;
    grid.position.set(target.x,box.min.y-(id==='kestrel' && !part ? span*.075 : .006),target.z);
    grid.scale.setScalar(span*.32);
    shadow.visible=!route;
    shadow.position.copy(grid.position);
    shadow.scale.set(size.x*1.6,Math.max(size.z*1.8,size.x*.7),1);
    setWire(wire);
    home();
    return model.animations;
  }
  function quality(paused) {
    if (!software || !model) return;
    renderer.setPixelRatio(paused ? 1 : (route ? .54 : .88));
    dirty=true;
  }
  function render(now) {
    requestAnimationFrame(render);
    const dt=Math.min((now-last)/1000,1);
    last=now;
    if (!model || container.hidden || document.hidden) return;
    if (action) {
      const time=frame(dt);
      if (time!==action.time) {
        action.time=time;
        mixer.update(0);
        dirty=true;
      }
    }
    if (flightRoot) {
      // Keep orbit and zoom relative to the actor during world-space travel and seeking.
      const delta = flightRoot.position.clone().sub(lastFlight);
      if (delta.lengthSq()>0) {
        camera.position.add(delta);
        controls.target.add(delta);
        target.add(delta);
        lastFlight.copy(flightRoot.position);
        shadow.visible=flightRoot.position.y<.2;
        dirty=true;
      }
    }
    if (follow && !controls.autoRotate) {
      const cam=model.cameras[0];
      cam.getWorldPosition(camera.position);
      controls.target.copy(truck.getWorldPosition(new T.Vector3())).y+=1;
    }
    controls.update(dt);
    if (dirty) {
      renderer.render(scene,camera);
      dirty=false;
    }
  }
  requestAnimationFrame(render);
  return {open,home,setWire,setClip,quality,clear:()=>{clean();renderer.clear();},spin:on=>{controls.autoRotate=on;follow=false;},
    grid:on=>{floor=on;grid.visible=on&&!route;dirty=true;}};
}

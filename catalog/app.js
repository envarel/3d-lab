const $=id=>document.getElementById(id);
const icons=()=>window.lucide.createIcons();
const icon=name=>'<i data-lucide="'+name+'"></i>';
const size=bytes=>bytes<1e6 ? Math.ceil(bytes/1000)+' KB' : (bytes/1e6).toFixed(1)+' MB';
const video=document.querySelector('video');
const assets=await fetch('/assets').then(r=>r.json());
let asset,level,part,view,request,clips=[],elapsed=0,playing=true,loop=true,mode='model';
let error='';
const duration=()=>clips[+$('clip').value]?.duration || 0;
function play(on) {
  playing=on;
  view?.quality(!playing);
  $('play').ariaLabel=on?'Pause':'Play';
  $('play').innerHTML=icon(on?'pause':'play');
  icons();
}
function frame(dt) {
  const total=duration();
  if (!total) return 0;
  if (playing && dt>0) {
    elapsed+=dt*Number($('rate').value);
    if (elapsed>=total) {
      if (loop) elapsed%=total;
      else { elapsed=total;play(false); }
    }
  }
  $('time').value=elapsed/total;
  $('clock').textContent=elapsed.toFixed(2)+' / '+total.toFixed(2)+'s';
  return elapsed;
}
function notice(text) {
  $('notice').hidden=!text;
  $('notice').textContent=text;
}
for (const name of [...new Set(assets.map(a=>a.category))].sort())
  $('category').add(new Option(name,name));
$('category').onchange=list;
function list() {
  const keys=$('query').value.trim().toLowerCase().split(/\s+/);
  const hits=assets.filter(a=>{
    if ($('category').value && a.category!==$('category').value) return false;
    const text=[a.title,a.category,a.description,...a.clips.map(c=>c.name),...a.parts.map(p=>p.file)].join(' ').toLowerCase();
    return keys.every(k=>text.includes(k));
  });
  $('count').textContent=hits.length;
  $('list').innerHTML=hits.map(a=>`<button class="card" data-asset="${a.asset}" aria-current="${asset===a}">
    <img src="/${a.asset}.webp" alt=""><span class="row"><span>${a.title}<small>${a.category}</small></span>
    <span class="space"></span>${asset===a?icon('circle-check'):''}</span></button>`).join('') ||
    '<p>No matches. Try a category, part or clip.</p>';
  document.querySelectorAll('.card').forEach(btn=>btn.onclick=()=>choose(btn.dataset.asset));
  icons();
}
const pretty=file=>file.split('/').pop().replace('.glb','').replaceAll('-',' ').replace(/^./,s=>s.toUpperCase());
function detail() {
  const a=asset, id=a.asset, data=part||a.lods[level];
  const pieces=[...a.parts,a.collision].filter(Boolean);
  $('detail').innerHTML=`
    <div class="eyebrow">${icon({'bay-horse':'paw-print',kestrel:'bot',iris:'bot','cobra-alpine':'plane','f22-afterrain':'plane','strider-06':'bot',vesper:'bot','elias-renn':'user',nova:'user',orbit:'user','ford-bronco-dr':'car','red-canyon':'mountain'}[a.template||id])}${a.category}</div>
    <h1>${a.title}</h1><p>${a.description}</p>
    ${a.available?`<a class="download" href="/${id}.zip" download>${icon('download')} Download kit <small>· ${size(a.size)}</small></a>`:'<p>Run git lfs pull and restart the server.</p>'}
    <div class="formats">${(a.formats||['BLEND','GLB','FBX','OBJ']).map(x=>'<span class="badge">'+x+'</span>').join('')}</div>
    <div class="block"><h3>Level of detail</h3>
    <div class="levels">${a.lods.map((l,i)=>`<button aria-pressed="${!part&&i===level}" title="${size(l.bytes)}" data-level="${i}">LOD ${i}</button>`).join('')}</div>
    <dl><dt>Triangles</dt><dd>${data.triangles.toLocaleString('en-US')}</dd>
    ${data.placed_triangles!==data.triangles?`<dt>With instances</dt><dd>${data.placed_triangles.toLocaleString('en-US')}</dd>`:''}
    <dt>GLB size</dt><dd>${a.available?`<a class="model-link" href="/${id}/${data.file}" download="${id}-${data.file.split('/').pop()}" title="Download selected GLB">${size(data.bytes)} ${icon('download')}</a>`:size(data.bytes)}</dd>
    ${part?'':`<dt>Materials</dt><dd>${a.materials.length}</dd><dt>Animations</dt><dd>${a.clips.length}</dd>
    <dt>Size · m</dt><dd>${a.dimensions_m.map(x=>+x.toFixed(2)).join(' × ')}</dd>`}</dl></div>
    ${a.available&&pieces.length?`<div class="block"><h3>Components</h3>${pieces.map((p,i)=>`<div class="part">
    <button data-piece="${i}" aria-pressed="${part===p}">${icon(p===a.collision?'box-select':'component')}${pretty(p.file)}</button>
    <a href="/${id}/${p.file}" download aria-label="Download ${pretty(p.file)}">${icon('arrow-down-to-line')}</a></div>`).join('')}</div>`:''}
    ${a.available && ['iris','cobra-alpine','f22-afterrain','elias-renn'].includes(id) ? `<div class="block"><h3>Studio renders</h3>
    <div class="levels">${a.renders.map(r=>`<a href="/${id}/${r}" target="_blank" rel="noopener">${r.slice(0,-4)}</a>`).join('')}</div></div>` : ''}
    <div class="block foot"><a href="/${id}.json"  download>${icon('file-json')} Metadata</a>
    <a href="/terms" target="_blank">CC BY 4.0 &amp; exclusions ${icon('arrow-up-right')}</a></div>`;
  document.querySelectorAll('[data-level]').forEach(b=>b.onclick=()=>{
    level=+b.dataset.level;part=null;load();
  });
  document.querySelectorAll('[data-piece]').forEach(b=>b.onclick=()=>{
    const p=pieces[b.dataset.piece];part=p===part?null:p;load();
  });
  icons();
}
function show(tab) {
  mode=tab;
  const film=tab==='film';
  $('videos').hidden=!film;
  $('display').hidden=film;
  $('tools').hidden=film||!view;
  $('notice').hidden=film||!$('notice').textContent;
  $('player').hidden=film||!clips.length;
  $('model').ariaPressed=String(!film);
  $('film').ariaPressed=String(film);
  if (film) {
    const clip = $('which').value === 'turntable' ? 'turntable.mp4' : 'animation.mp4';
    video.src='/'+asset.asset+'/previews/'+clip;
    video.play().catch(()=>{});
  } else video.pause();
}
function studio() {
  const a=asset, id=a.asset;
  mode='still';
  video.pause();
  view?.clear();
  notice('');
  for (const key of ['tools','player','videos','display']) $(key).hidden=true;
  $('detail').innerHTML=`
    <div class="eyebrow">${icon('camera')}${a.category}</div>
    <h1>${a.title}</h1><p>${a.description}</p>
    ${a.available?`<a class="download" href="/${id}.zip" download>${icon('download')} Blender package <small>${size(a.size)}</small></a>
    <div class="block"><h3>Studio renders</h3><div class="levels">${a.renders.map((r,i)=>`<button data-render="${i}">${r.slice(0,-4)}</button>`).join('')}</div></div>`:'<p>Fetch the package with Git LFS.</p>'}
    <p>Open in Blender to play the ${a.frames/a.fps} s camera sequence at ${a.fps} fps.</p>
    <a href="/${id}.json" download>Metadata</a><a href="/terms" target="_blank">CC BY 4.0 &amp; exclusions</a>`;
  const buttons=document.querySelectorAll('[data-render]');
  function preview(i) {
    $('still').src=a.available?'/'+id+'/'+a.renders[i]:'/'+id+'.webp';
    $('still').alt=a.title+' · '+a.renders[i].slice(0,-4);
    buttons.forEach((btn,n)=>btn.ariaPressed=String(i===n));
  }
  buttons.forEach((btn,i)=>btn.onclick=()=>preview(i));
  preview(0);
  icons();
}
async function load() {
  request?.abort();
  const ctrl=request=new AbortController();
  const previous=$('clip').selectedOptions[0]?.text;
  clips=[];
  const still=asset.format==='studio';
  $('still').hidden=!still;
  document.querySelector('.modes').hidden=still;
  if (still) return studio();
  detail();
  show('model');
  $('grid').hidden=(asset.template||asset.asset)==='red-canyon'&&!part;
  $('film').disabled=!asset.available;
  const single=asset.format==='skinned';
  $('which').hidden=single;
  if (single) $('which').value='animation';
  if (!asset.available || !view) {
    view?.clear();
    $('display').style.background='center / contain no-repeat url(/'+asset.asset+'.webp)';
    $('tools').hidden=true;
    return notice(asset.available?error:'Fetch the kit with Git LFS and restart.');
  }
  $('display').style.background='';
  $('stage').classList.toggle('terrain',(asset.template||asset.asset)==='red-canyon'&&!part);
  notice('Loading '+(part?pretty(part.file):'LOD '+level)+'…');
  try {
    const result=await view.open('/'+asset.asset+'/'+(part||asset.lods[level]).file,asset.template||asset.asset,part,ctrl.signal);
    if (ctrl.signal.aborted) return;
    clips=result;
    view.quality(!playing||!clips.length);
    notice('');
    if (!clips.length) return;
    $('clip').replaceChildren(...clips.map((c,i)=>new Option(c.name,i)));
    const selected=Math.max(0,clips.findIndex(c=>c.name===previous));
    $('clip').value=selected;
    view.setClip(selected);
    elapsed=Math.min(elapsed,duration());
    $('player').hidden=mode==='film';
    frame(0);
  } catch(e) {
    if (ctrl.signal.aborted) return;
    console.error(e);
    notice('Model unavailable. Try a smaller LOD or Preview.');
  }
}
function choose(id) {
  asset=assets.find(a=>a.asset===id)||assets[0];
  history.replaceState(null,'','#'+asset.asset);
  document.title=asset.title+' · Envarel 3D Lab';
  part=null;
  level=asset.lods?.length===1?0:(asset.template||asset.asset)==='red-canyon'?2:1;
  $('clip').replaceChildren();
  elapsed=0;
  play(true);
  list();
  load();
}
$('query').oninput=list;
$('model').onclick=()=>show('model');
$('film').onclick=$('which').onchange=()=>show('film');
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():$('stage').requestFullscreen();
if (!document.fullscreenEnabled) $('full').hidden=true;
$('home').onclick=()=>{if ($('spin').ariaPressed==='true') $('spin').click();view.home();};
for (const key of ['spin','wire','grid','loop']) {
  $(key).onclick=()=>{
    const on=$(key).ariaPressed!=='true';
    $(key).ariaPressed=String(on);
    if (key==='loop') loop=on;
    else view[key==='wire'?'setWire':key](on);
  };
}
$('play').onclick=()=>{if (elapsed>=duration()) elapsed=0;play(!playing);};
$('time').oninput=()=>{elapsed=$('time').value*duration();frame(0);};
$('clip').onchange=()=>{elapsed=0;view.setClip(+$('clip').value);play(true);};
const dialog=document.querySelector('dialog');
$('help').onclick=()=>dialog.showModal();
$('close').onclick=()=>dialog.close();
document.onkeydown=e=>{
  if (dialog.open||e.ctrlKey||e.metaKey||e.altKey||e.target.closest('input,select,button,a')) return;
  if (e.key==='/') {e.preventDefault();$('query').focus();}
  if (mode!=='model'||!view||!asset.available) return;
  if (e.key===' '&&clips.length) {e.preventDefault();$('play').click();}
  if (e.key.toLowerCase()==='r') $('home').click();
  if (e.key.toLowerCase()==='w') $('wire').click();
};
try {
  const {viewer}=await import('./viewer.js');
  view=viewer($('display'),frame);
} catch(e) {
  console.warn(e);
  error='3D requires WebGL 2. Select Preview to watch the animation.';
}
choose(location.hash.slice(1));

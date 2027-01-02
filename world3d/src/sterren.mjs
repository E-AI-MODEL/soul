/* The actual space scenes from SOUL PR3, without its obsolete animal or animal
 * post-processing. One independent document, one renderer, one active loop.
 * See docs/ruimte-integratie.md for provenance. */
import * as THREE from 'three';
import {PLANETEN,maakMelkweg,maakArmlicht,clamp} from './space-model.mjs';
import {gloedTexture,planeetTexture,ringTexture,sterrenVeld} from './space-art.mjs';
const $=id=>document.getElementById(id), canvas=$('ruimte'), fallback=$('terugval');
const q=new URLSearchParams(location.search), reduced=matchMedia('(prefers-reduced-motion: reduce)');
const V=(x,y,z)=>new THREE.Vector3(x,y,z), ZON=V(0,0,0), GALAXY=V(0,0,-1500);
const TAU=Math.PI*2, damp=(a,b,k)=>a+(b-a)*k, smoother=t=>t*t*t*(t*(t*6-15)+10);
const controls=['titel','kies','pauze','vlinder','schaal'];
let renderer=null, camera=null, scene=null, solar=null, galaxy=null, galaxyMarker=null, galaxyCount=0, planets=[], sun=null, raf=0, last=0;
let ratio=1, ceiling=1, sizing=0, slowWindows=0, fastWindows=0, measured=[];
let failed=false, paused=reduced.matches, state={mode:'solar',idx:-1,tijd:0,yaw:.55,elev:.72,afstand:0,flight:null};
let gesture=null;const pointers=new Map();let pinching=0;
const ray=new THREE.Raycaster(), point=new THREE.Vector2();
const flights={solar:1500,planet:1100,galaxy:2100};
function modeName(){return state.mode==='galaxy'?'De Melkweg':state.mode==='planet'?PLANETEN[state.idx].naam:'Het zonnestelsel';}
function showFallback(error){
  if(failed)return; failed=true;cancelAnimationFrame(raf);raf=0;canvas.hidden=true;controls.forEach(id=>$(id).hidden=true);$('kaart').hidden=true;$('keuze').hidden=true;$('zonMarker').hidden=true;fallback.hidden=false;delete document.body.dataset.ruimte;
  $('status').textContent='Kijk verder met de afbeeldingen en leesbare planeten.';
  try{renderer?.dispose();}catch{} if(error)console.info('SOUL: ruimtebeeld niet beschikbaar.',String(error));
}
function size(){
  if(!renderer||failed)return;const w=Math.max(1,innerWidth),h=Math.max(1,innerHeight);
  ceiling=Math.min(devicePixelRatio||1,1.8);ratio=Math.min(ratio,ceiling);
  renderer.setPixelRatio(ratio);renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
  if(galaxy?.userData.points)galaxy.userData.points.material.uniforms.uDpr.value=ratio;
}
function fitRadius(r){const f=Math.tan(camera.fov*Math.PI/360)*Math.min(1,camera.aspect);return r/Math.max(.09,f)*1.16;}
function normalDistance(mode,idx=-1){return mode==='solar'?Math.max(205,fitRadius(80)):mode==='galaxy'?Math.max(580,fitRadius(235)):Math.max(PLANETEN[idx].grootte*9,fitRadius(PLANETEN[idx].grootte*(PLANETEN[idx].ring?2.60:1.15)));}
function target(){return state.mode==='galaxy'?GALAXY:state.mode==='planet'?planets[state.idx].mesh.position:ZON;}
function aim(targetPoint){const d=state.afstand,e=state.elev,y=state.yaw;return targetPoint.clone().add(V(d*Math.cos(e)*Math.sin(y),d*Math.sin(e),d*Math.cos(e)*Math.cos(y)));}
function setPose(){const t=target();camera.position.copy(aim(t));camera.lookAt(t);camera.updateMatrixWorld(true);}
function makeAtmosphere(col,opacity){return new THREE.ShaderMaterial({
  uniforms:{kleur:{value:new THREE.Color(col)},sterkte:{value:opacity}},vertexShader:`varying vec3 vN; varying vec3 vW; void main(){vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform vec3 kleur;uniform float sterkte;varying vec3 vN;varying vec3 vW;void main(){float v=clamp(abs(dot(normalize(vN),normalize(cameraPosition-vW))),0.,1.);float f=pow(1.-v,2.7);gl_FragColor=vec4(kleur,f*sterkte);}`,
  transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.BackSide});}
function buildSolar(){
  solar=new THREE.Group();solar.name='Solar system';scene.add(solar);
  const light=new THREE.PointLight(0xffe6bc,18500,0,2);light.position.copy(ZON);solar.add(light);
  sun=new THREE.Mesh(new THREE.SphereGeometry(7,64,40),new THREE.MeshBasicMaterial({map:planeetTexture({kleur:[1,.72,.25],kleur2:[.98,.5,.1],type:2,naam:'Zon'},555)}));sun.name='Zon';solar.add(sun);
  const glow=new THREE.Sprite(new THREE.SpriteMaterial({map:gloedTexture,color:0xffbd63,transparent:true,opacity:.8,depthWrite:false,blending:THREE.AdditiveBlending}));glow.scale.setScalar(44);solar.add(glow);
  const halo=new THREE.Sprite(new THREE.SpriteMaterial({map:gloedTexture,color:0xff8b43,transparent:true,opacity:.20,depthWrite:false,blending:THREE.AdditiveBlending}));halo.scale.setScalar(80);solar.add(halo);
  // The PR3 textures are schematic paintings, not geographical maps.
  planets=PLANETEN.map((p,i)=>{
    const texture=planeetTexture(p,1000+i*37);const mesh=new THREE.Mesh(new THREE.SphereGeometry(p.grootte,48,32),new THREE.MeshStandardMaterial({map:texture,emissiveMap:texture,emissive:0xffffff,emissiveIntensity:.13,roughness:.82,metalness:0}));mesh.name=p.naam;mesh.userData.index=i;mesh.rotation.z=i===6?1.53:i===2?.41:.18;solar.add(mesh);
    if(p.type!==1){const atm=new THREE.Mesh(new THREE.SphereGeometry(p.grootte*1.10,40,28),makeAtmosphere(new THREE.Color(...p.kleur).getHex(),p.naam==='Mars'?.18:.47));mesh.add(atm);}
    const pts=Array.from({length:161},(_,j)=>{const a=j/160*TAU;return V(Math.cos(a)*p.baan,0,Math.sin(a)*p.baan);});const orbit=new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineBasicMaterial({color:0xb1bce9,transparent:true,opacity:.25,depthWrite:false}));solar.add(orbit);
    let ring=null;if(p.ring){ring=new THREE.Mesh(new THREE.RingGeometry(p.grootte*1.45,p.grootte*2.45,96,1),new THREE.MeshBasicMaterial({map:ringTexture,transparent:true,side:THREE.DoubleSide,depthWrite:false}));ring.userData.index=i;const uv=ring.geometry.attributes.uv,pos=ring.geometry.attributes.position;for(let j=0;j<uv.count;j++)uv.setXY(j,Math.hypot(pos.getX(j),pos.getY(j))/p.grootte-1.45,.5);ring.rotation.x=-Math.PI/2+.42;mesh.add(ring);}
    let moon=null;if(p.naam==='Aarde'){moon=new THREE.Mesh(new THREE.SphereGeometry(.48,24,16),new THREE.MeshStandardMaterial({map:planeetTexture({kleur:[.82,.82,.8],kleur2:[.58,.58,.56],type:1,naam:'Maan'},42),roughness:.95}));solar.add(moon);}
    return {...p,mesh,orbit,ring,moon,hoek:i*2.4+.6};
  });
  updatePlanets(0);
}
function buildGalaxy(){
  if(galaxy)return;galaxy=new THREE.Group();galaxy.name='Melkweg (schematisch model)';galaxy.position.copy(GALAXY);scene.add(galaxy);galaxy.visible=false;
  // The exact seeded PR3 point generator; unlike its previous PointsMaterial,
  // preserve the generated alpha and point-size attributes, including faint dust.
  const data=maakMelkweg(innerWidth<700?9000:16000),accent=maakArmlicht(innerWidth<700?2800:4200);galaxyCount=data.aantal+accent.aantal;
  const combined=(a,b)=>{const all=new Float32Array(a.length+b.length);all.set(a);all.set(b,a.length);return all;};
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(combined(data.pos,accent.pos),3));geo.setAttribute('aKleur',new THREE.BufferAttribute(combined(data.kleur,accent.kleur),4));geo.setAttribute('aGrootte',new THREE.BufferAttribute(combined(data.grootte,accent.grootte),1));
  const m=new THREE.ShaderMaterial({uniforms:{uDpr:{value:ratio},uHeight:{value:innerHeight}},vertexShader:`attribute vec4 aKleur;attribute float aGrootte;uniform float uDpr,uHeight;varying vec4 vK;void main(){vK=aKleur;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(aGrootte*uHeight*1.9/max(1.,-p.z)*uDpr,1.1*uDpr,9.*uDpr);}`,
    fragmentShader:`varying vec4 vK;void main(){float r=length(gl_PointCoord-.5)*2.;float a=exp(-r*r*5.)*(1.-smoothstep(.75,1.,r));gl_FragColor=vec4(vK.rgb*.74,a*vK.a*.68);}`,
    transparent:true,depthWrite:false,blending:THREE.AdditiveBlending});
  const points=new THREE.Points(geo,m);galaxy.userData.points=points;galaxy.add(points);
  const core=new THREE.Sprite(new THREE.SpriteMaterial({map:gloedTexture,color:0xffc787,transparent:true,opacity:.38,depthWrite:false,blending:THREE.AdditiveBlending}));core.scale.set(150,72,1);galaxy.add(core);
  galaxyMarker=new THREE.Sprite(new THREE.SpriteMaterial({map:gloedTexture,color:0xffd375,opacity:1,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));galaxyMarker.scale.setScalar(18);const theta=Math.PI/2+Math.log(128/30)/Math.tan(12*Math.PI/180);galaxyMarker.position.set(Math.cos(theta)*128,5,Math.sin(theta)*128);galaxy.add(galaxyMarker);
  galaxy.rotation.y=.4;
}
function updatePlanets(dt){
  for(const p of planets){const a=p.hoek+state.tijd*p.snelheid*.11;p.mesh.position.set(Math.cos(a)*p.baan,0,Math.sin(a)*p.baan);if(dt)p.mesh.rotation.y+=dt*.15;if(p.moon){const t=state.tijd*.8;p.moon.position.copy(p.mesh.position).add(V(Math.cos(t)*3.6,.7,Math.sin(t)*3.6));}}if(dt)sun.rotation.y+=dt*.015;
}
function details(name,text){$('kaartNaam').textContent=name;$('kaartTekst').textContent=text;$('kaart').hidden=false;}
function setUI(){
  const mode=state.mode;document.body.dataset.scene=mode;$('naam').textContent=modeName();document.title=modeName()+' · SOUL';
  $('hint').textContent=mode==='solar'?'Tik op een planeet of kies waar je heen wilt.':mode==='planet'?'Draai om de planeet heen.':'Draai om de Melkweg heen. Zoek onze zon.';
  $('vlinder').querySelector('span').textContent=mode==='galaxy'?'Naar het zonnestelsel':'Naar de Melkweg';$('vlinder').setAttribute('aria-label',mode==='galaxy'?'Naar het zonnestelsel':'Naar de Melkweg');
  $('schaal').querySelector('span').textContent=mode==='galaxy'?'Schematisch model van de Melkweg, geen foto.':'Groottes, afstanden en bewegingen niet op schaal.';
  $('status').textContent=modeName();$('kaart').hidden=true; $('zonMarker').hidden=true;
  if(mode==='planet'){const p=PLANETEN[state.idx];details(p.naam,p.feit);}
  $('planeten').querySelectorAll('button').forEach(b=>b.setAttribute('aria-current',String(b.dataset.mode===mode&&(mode!=='planet'||Number(b.dataset.idx)===state.idx))));
  for(const [i,p] of planets.entries()){p.orbit.visible=mode!=='planet';p.mesh.visible=mode!=='planet'||i===state.idx;if(p.moon)p.moon.visible=mode!=='planet'||i===state.idx;}
}
function setMode(mode,idx=-1,direct=false){
  if(failed||!renderer)return;if(!['solar','planet','galaxy'].includes(mode))return;if(mode==='planet'&&(!Number.isInteger(idx)||idx<0||idx>=8))return;
  if(mode==='galaxy')buildGalaxy();const prev=state.mode, oldTarget=new THREE.Vector3(),forward=new THREE.Vector3();camera.getWorldDirection(forward);oldTarget.copy(camera.position).addScaledVector(forward,Math.max(4,state.afstand));
  if(state.flight)oldTarget.copy(state.flight.liveTarget??oldTarget);
  const from=camera.position.clone();state.mode=mode;state.idx=idx;state.yaw=mode==='planet'?.55:.55;state.elev=mode==='planet'?.24:mode==='galaxy'?1.0:.72;state.afstand=normalDistance(mode,idx);
  solar.visible=mode!=='galaxy'||prev!=='galaxy';if(galaxy)galaxy.visible=mode==='galaxy'||prev==='galaxy';
  state.flight=direct||paused||reduced.matches?null:{from,oldTarget,start:performance.now(),duration:flights[mode]};
  setUI();if(!state.flight){settle();setPose();}else $('zonMarker').hidden=true;renderNow();
}
function settle(){state.flight=null;solar.visible=state.mode!=='galaxy';if(galaxy)galaxy.visible=state.mode==='galaxy';}
function pause(flag){paused=flag||reduced.matches;$('pauze').setAttribute('aria-pressed',String(paused));$('pauze').setAttribute('aria-label',paused?'Beweging afspelen':'Beweging pauzeren');if(paused&&state.flight){settle();setPose();}renderNow();}
function openChoice(){if(failed)return;$('keuze').hidden=false;$('kies').setAttribute('aria-expanded','true');($('planeten').querySelector('[aria-current=true]')||$('planeten').querySelector('button'))?.focus({preventScroll:true});}
function closeChoice(focus=false){$('keuze').hidden=true;$('kies').setAttribute('aria-expanded','false');if(focus)$('kies').focus({preventScroll:true});}
function setupUI(){
  const entries=[{naam:'Het hele zonnestelsel',mode:'solar'},...PLANETEN.map((p,i)=>({naam:`${i+1}. ${p.naam}`,mode:'planet',idx:i})),{naam:'De Melkweg',mode:'galaxy'}];
  $('planeten').replaceChildren(...entries.map(e=>{const b=document.createElement('button');b.type='button';b.textContent=e.naam;b.dataset.mode=e.mode;if(e.idx!==undefined)b.dataset.idx=String(e.idx);b.onclick=()=>{closeChoice();setMode(e.mode,e.idx);canvas.focus({preventScroll:true});};return b;}));
  $('kies').onclick=()=>{$('keuze').hidden?openChoice():closeChoice(true);};$('keuzeSluit').onclick=()=>closeChoice(true);$('kaartSluit').onclick=()=>{$('kaart').hidden=true;canvas.focus({preventScroll:true});};
  $('pauze').onclick=()=>pause(!paused);$('pauze').hidden=reduced.matches;
  $('vlinder').onclick=()=>setMode(state.mode==='galaxy'?'solar':'galaxy');$('zonMarker').onclick=()=>details('Onze zon','De zon is ook een ster. Zij verlicht ons zonnestelsel. Hier staat zij schematisch in de Melkweg, ver weg van het centrum.');
  canvas.addEventListener('keydown',e=>{const keys={ArrowLeft:[-.13,0],ArrowRight:[.13,0],ArrowUp:[0,.11],ArrowDown:[0,-.11]};if(keys[e.key]){e.preventDefault();turn(...keys[e.key]);}else if(['+','=','-'].includes(e.key)){e.preventDefault();zoom(e.key==='-'?1.13:.88);}else if(e.key==='Enter'||e.key===' '){e.preventDefault();openChoice();}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(!$('keuze').hidden)closeChoice(true);else if(!$('kaart').hidden){$('kaart').hidden=true;canvas.focus({preventScroll:true});}else if(state.mode!=='solar')setMode('solar');else location.assign($('terug').href);}});
  document.addEventListener('pointerdown',e=>{if(!$('keuze').hidden&&!$('keuze').contains(e.target)&&!$('kies').contains(e.target))closeChoice(false);});
  reduced.addEventListener('change',()=>{$('pauze').hidden=reduced.matches;pause(reduced.matches);});
}
function turn(dx,dy){if(state.flight)settle();state.yaw+=dx;state.elev=clamp(state.elev+dy,-1.34,1.45);setPose();renderNow();}
function zoom(f){if(state.flight)settle();const normal=normalDistance(state.mode,state.idx),minimum=state.mode==='solar'?18:state.mode==='galaxy'?30:Math.max(PLANETEN[state.idx].grootte*2.5,2);state.afstand=clamp(state.afstand*f,minimum,normal*2.6);setPose();renderNow();}
function picked(x,y){
  if(failed||state.flight||state.mode!=='solar')return;point.set(x/innerWidth*2-1,-y/innerHeight*2+1);ray.setFromCamera(point,camera);
  const solids=[sun,...planets.flatMap(p=>p.ring?[p.mesh,p.ring]:[p.mesh])];const hits=ray.intersectObjects(solids,false);if(hits.length){const i=hits[0].object.userData.index;if(Number.isInteger(i))setMode('planet',i);return;}
  // At overview scale a true sphere can be smaller than a fingertip. A small
  // generous screen target is used only for a visible, unoccluded sphere.
  const projected=planets.map((p,i)=>{const pos=p.mesh.getWorldPosition(new THREE.Vector3()),v=pos.clone().project(camera),d=Math.hypot((v.x*.5+.5)*innerWidth-x,(.5-v.y*.5)*innerHeight-y);return {p,i,v,d,pos};}).filter(o=>o.v.z>=-1&&o.v.z<=1&&Math.abs(o.v.x)<1&&Math.abs(o.v.y)<1&&o.d<25).sort((a,b)=>a.d-b.d);
  for(const o of projected){ray.set(camera.position,o.pos.clone().sub(camera.position).normalize());const front=ray.intersectObjects(solids,false)[0];if(front?.object.userData.index===o.i){setMode('planet',o.i);return;}}
}
function pointersSetup(){
  canvas.addEventListener('pointerdown',e=>{if(e.button!==0&&e.pointerType==='mouse')return;canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);if(pointers.size===1){gesture={x:e.clientX,y:e.clientY,t:e.timeStamp,moved:false};pinching=0;}else gesture=null;});
  canvas.addEventListener('pointermove',e=>{const old=pointers.get(e.pointerId);if(!old)return;pointers.set(e.pointerId,[e.clientX,e.clientY]);if(pointers.size===2){const [a,b]=[...pointers.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinching>0)zoom(pinching/Math.max(1,d));pinching=d;gesture=null;}else if(pointers.size===1){if(gesture&&Math.hypot(e.clientX-gesture.x,e.clientY-gesture.y)>9)gesture.moved=true;if(gesture?.moved)turn(-(e.clientX-old[0])*.005,(e.clientY-old[1])*.005);}});
  const up=e=>{if(!pointers.delete(e.pointerId))return;const g=gesture;gesture=null;pinching=0;if(!g||g.moved||pointers.size||e.type!=='pointerup'||e.timeStamp-g.t>800)return;picked(e.clientX,e.clientY);};canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);canvas.addEventListener('lostpointercapture',e=>{pointers.delete(e.pointerId);gesture=null;pinching=0;});
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(clamp(e.deltaY*.001,-.15,.15)));},{passive:false});
}
function projectMarker(){
  const btn=$('zonMarker');if(!galaxyMarker||state.mode!=='galaxy'||state.flight){btn.hidden=true;return;}const p=galaxyMarker.getWorldPosition(new THREE.Vector3()).project(camera),x=(p.x*.5+.5)*innerWidth,y=(.5-p.y*.5)*innerHeight;
  const ok=p.z>=-1&&p.z<=1&&x>60&&x<innerWidth-60&&y>95&&y<innerHeight-175;btn.hidden=!ok;if(ok){btn.style.left=x+'px';btn.style.top=(y+8)+'px';}
}
function tune(ms){if(ms>0)measured.push(ms);if(measured.length<45||state.flight||pointers.size)return;const a=measured.splice(0),sort=a.sort((x,y)=>x-y),p95=sort[Math.ceil(.95*sort.length)-1];if(p95>27){slowWindows++;fastWindows=0;}else if(p95<15){fastWindows++;slowWindows=0;}else slowWindows=fastWindows=0;let next=ratio;if(slowWindows>=2){next=Math.max(.75,ratio-.2);slowWindows=0;}else if(fastWindows>=3){next=Math.min(ceiling,ratio+.15);fastWindows=0;}if(Math.abs(next-ratio)>.01){ratio=next;size();}}
function tick(now){
  raf=0;if(failed||!renderer||document.hidden)return;let ms=last?now-last:0;last=now;let dt=Math.min(.05,Math.max(0,ms/1000));if(paused||reduced.matches)dt=0;
  if(dt){state.tijd+=dt*(state.mode==='planet'?.12:1);updatePlanets(dt);}
  if(state.flight){const f=state.flight,t=clamp((now-f.start)/f.duration,0,1),e=smoother(t),to=target();camera.position.lerpVectors(f.from,aim(to),e);const at=f.oldTarget.clone().lerp(to,e);f.liveTarget=at;camera.lookAt(at);camera.updateMatrixWorld(true);if(t>=1){settle();setPose();}}
  else setPose();
  try{renderer.render(scene,camera);projectMarker();}catch(e){showFallback(e);return;}
  if(!paused&&!state.flight&&!reduced.matches&&ms>0)tune(ms);if(!paused&&!reduced.matches||state.flight)raf=requestAnimationFrame(tick);
}
function renderNow(){if(!renderer||failed||document.hidden||raf)return;last=0;raf=requestAnimationFrame(tick);}
function launch(){
 try{
  renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance',alpha:false,preserveDrawingBuffer:false});renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.02;renderer.outputColorSpace=THREE.SRGBColorSpace;
  camera=new THREE.PerspectiveCamera(48,innerWidth/innerHeight,.1,8000);scene=new THREE.Scene();scene.background=new THREE.Color(0x030b21);scene.add(new THREE.AmbientLight(0x819cbd,.85));scene.add(sterrenVeld(3000,3800,1234,1.3));scene.add(sterrenVeld(150,3700,7652,2.4));
  ratio=Math.min(devicePixelRatio||1,1.8);size();buildSolar();state.afstand=normalDistance('solar');setPose();
  // First render must be genuine and error-free before replacing the useful
  // static alternative. No dead black canvas on missing/failed scripts.
  renderer.render(scene,camera);const gl=renderer.getContext();if(gl.isContextLost()||gl.getError()!==gl.NO_ERROR)throw new Error('WebGL first frame failed');
  canvas.hidden=false;fallback.hidden=true;controls.forEach(id=>$(id).hidden=false);document.body.dataset.ruimte='live';setupUI();pointersSetup();setUI();pause(reduced.matches);
  const mode=q.get('scene'),idx=Number(q.get('planeet')??2);if(mode==='melkweg')setMode('galaxy',-1,true);else if(mode==='planeet'&&Number.isInteger(idx)&&idx>=0&&idx<8)setMode('planet',idx,true);
  if(q.has('test'))window.__soulSpace={get mode(){return state.mode;},get count(){return planets.length;},get galaxyCount(){return galaxyCount;},get visible(){return {solar:solar.visible,galaxy:!!galaxy?.visible};},get geometry(){return renderer.info.memory.geometries;},get objects(){return scene.children.map(x=>x.name).filter(Boolean);},get triangles(){return renderer.info.render.triangles;},get camera(){return camera.position.toArray();},capture(){renderer.render(scene,camera);return canvas.toDataURL('image/webp',.86);},get projected(){return planets.map(p=>{const v=p.mesh.getWorldPosition(new THREE.Vector3()).project(camera);return {naam:p.naam,x:(v.x*.5+.5)*innerWidth,y:(.5-v.y*.5)*innerHeight};});}};
  renderNow();
 }catch(e){showFallback(e);}
}
addEventListener('resize',()=>{clearTimeout(sizing);sizing=setTimeout(()=>{if(!renderer||failed)return;const old=normalDistance(state.mode,state.idx);size();if(galaxy?.userData.points)galaxy.userData.points.material.uniforms.uHeight.value=innerHeight;state.afstand*=normalDistance(state.mode,state.idx)/old;setPose();renderNow();},90);});
addEventListener('pagehide',()=>{cancelAnimationFrame(raf);raf=0;});addEventListener('pageshow',renderNow);document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(raf);raf=0;}else renderNow();});canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();showFallback('context lost');});
launch();

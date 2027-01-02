import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=s=>document.querySelector(s), stage=$('#stage'), notice=$('#notice'), stats=$('#stats');
const state=window.SoulReviewAssets;
let renderer, camera, controls, scene, root, canvas, model=null, generation=0, angle=0, zUp=true, refCrop=false, needRender=false;
const names={otis:'Otis Otter',uliya:'Uliya Uil',stoffel:'Stoffel Schildpad',lio:'Lio Leeuwenwelp'};
function ref(){const k=$('#character').value; $('#reference').src=refCrop&&k==='otis'?state.otisCrop:state.references[k]; $('#reference').alt='Originele illustratie van '+names[k]; $('#crop').hidden=k!=='otis'; $('#crop').setAttribute('aria-pressed',String(refCrop&&k==='otis')); $('#refStatus').textContent=refCrop&&k==='otis'?'Exact vooraanzicht uit het bronblad.':'Exact bronbestand · ongewijzigd.';}
$('#character').addEventListener('change',()=>{refCrop=false;ref()});$('#crop').onclick=()=>{refCrop=!refCrop;ref()};$('#full').onclick=()=>$('#reference').classList.toggle('expanded'); $('#reference').onclick=()=>$('#reference').classList.toggle('expanded');
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('#reference').classList.remove('expanded')});
ref();
$('#focusModel').onclick=()=>{const on=document.body.classList.toggle('model-focus');$('#focusModel').textContent=on?'Vergelijk':'Groot model';$('#focusModel').setAttribute('aria-pressed',String(on));resize()};
function render(){if(!renderer||needRender)return;needRender=true;requestAnimationFrame(()=>{needRender=false;renderer.render(scene,camera)})}
function resize(){if(!renderer)return;const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);const aspect=w/h;camera.left=-1.24*aspect;camera.right=1.24*aspect;camera.top=1.24;camera.bottom=-1.24;camera.updateProjectionMatrix();render()}
function init(){
  if(renderer)return true;
  try {renderer=new THREE.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'});} catch {notice.textContent='Op dit apparaat is 3D niet beschikbaar. De illustratie blijft leesbaar.';return false;}
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;canvas=renderer.domElement;canvas.setAttribute('aria-label','Draaibaar driedimensionaal model');stage.prepend(canvas);
  scene=new THREE.Scene();camera=new THREE.OrthographicCamera(-1,1,1,-1,.01,100);camera.position.set(0,0,5);
  scene.add(new THREE.HemisphereLight(0xfff6e5,0x899aa0,2.1));const key=new THREE.DirectionalLight(0xffebd5,2.3);key.position.set(3,5,4);scene.add(key);const fill=new THREE.DirectionalLight(0xd0e4ff,1.1);fill.position.set(-4,1,-3);scene.add(fill);
  root=new THREE.Group();scene.add(root);controls=new OrbitControls(camera,canvas);controls.enablePan=false;controls.enableDamping=false;controls.minZoom=.65;controls.maxZoom=3;controls.addEventListener('change',render);canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();notice.textContent='3D-weergave onderbroken; de bron blijft zichtbaar.'});canvas.addEventListener('webglcontextrestored',()=>{notice.textContent='';render()});new ResizeObserver(resize).observe(stage);resize();return true;
}
function validateGlb(buffer){
  if(buffer.byteLength<20||buffer.byteLength>36*1024*1024)throw Error('Kies een GLB kleiner dan 36 MB.');
  const v=new DataView(buffer);if(v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2||v.getUint32(8,true)!==buffer.byteLength||v.getUint32(16,true)!==0x4e4f534a)throw Error('Dit is geen geldige glTF 2.0 GLB.');
  const n=v.getUint32(12,true);if(n>buffer.byteLength-20)throw Error('Onvolledig GLB-bestand.');
  const j=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,n)).trim());
  if(!j.asset||j.asset.version!=='2.0')throw Error('GLB-versie wordt niet ondersteund.');
  const all=[...(j.buffers||[]),...(j.images||[])];if(all.some(x=>x.uri&&!x.uri.startsWith('data:')))throw Error('Het GLB moet alle gegevens en textures bevatten; externe bestanden zijn niet toegestaan.');
  const unsupported=['KHR_draco_mesh_compression','EXT_meshopt_compression','KHR_texture_basisu'];if((j.extensionsUsed||[]).some(e=>unsupported.includes(e)))throw Error('Deze onderzoeksviewer gebruikt ongecomprimeerde GLB; exporteer zonder Draco, Meshopt of KTX2.');
  let tris=0;for(const m of j.meshes||[])for(const p of m.primitives||[]){const num=j.accessors?.[p.indices??p.attributes?.POSITION]?.count||0; if((p.mode??4)===4)tris+=num/3;else if([5,6].includes(p.mode))tris+=Math.max(0,num-2);}
  if(tris>600000)throw Error('Maak voor deze mobiele viewer eerst een model onder 600.000 driehoeken.');
  return {j,tris};
}
function dispose(obj){obj.traverse(o=>{if(!o.isMesh)return;o.geometry.dispose();for(const m of Array.isArray(o.material)?o.material:[o.material]){for(const t of Object.values(m))if(t?.isTexture)t.dispose();m.dispose()}})}
function setAngle(a){angle=a;if(!camera)return;const rad=a*Math.PI/180;camera.position.set(Math.sin(rad)*5,0.12,Math.cos(rad)*5);controls.target.set(0,0,0);controls.update();render()}
function orient(){if(!model)return;root.remove(model);model.rotation.set(0,0,0);model.position.set(0,0,0);model.scale.setScalar(1);
 if(zUp){model.rotation.x=-Math.PI/2;model.rotateOnWorldAxis(new THREE.Vector3(0,1,0),-Math.PI/2);} // Three camera +Z maps to source +X for TripoSR.
 root.add(model);root.updateMatrixWorld(true);const box=new THREE.Box3().setFromObject(model);const size=new THREE.Vector3();box.getSize(size);const scale=1.87/Math.max(size.x,size.y,size.z,0.00001);model.scale.setScalar(scale);root.updateMatrixWorld(true);const center=new THREE.Box3().setFromObject(model).getCenter(new THREE.Vector3());model.position.sub(center);camera.zoom=1;camera.updateProjectionMatrix();setAngle(angle)}
async function load(buffer,name,isSample=false){
 const token=++generation;notice.textContent='Model laden…';let loaded=null;
 try {const {j,tris}=validateGlb(buffer);if(!init())return;
  const loader=new GLTFLoader();loaded=await loader.parseAsync(buffer,'');if(token!==generation){dispose(loaded.scene);return}const newModel=loaded.scene;
  // A vertex-coloured GLB with no material definition must not acquire metallic reflections by default.
  newModel.traverse(o=>{if(!o.isMesh)return;if(!o.geometry.attributes.normal){o.geometry.computeVertexNormals();o.material.flatShading=false;o.material.needsUpdate=true;}if(!j.materials?.length){o.material.metalness=0;o.material.roughness=1;}});
  if(new THREE.Box3().setFromObject(newModel).isEmpty())throw Error('Geen zichtbare geometrie gevonden.');
  if(model){root.remove(model);dispose(model)}model=newModel;zUp=isSample;angle=0;$('#axis').setAttribute('aria-pressed',String(zUp));$('#axis').textContent=zUp?'Z omhoog':'Y omhoog';orient();notice.textContent='';
  stats.textContent=name+' · '+Math.round(tris).toLocaleString('nl-NL')+' driehoeken · '+(buffer.byteLength/1048576).toFixed(2)+' MB · niet goedgekeurd';
  $('#tag').textContent='NOG NIET GOEDGEKEURD';
 }catch(e){if(token!==generation)return;if(loaded?.scene&&loaded.scene!==model)dispose(loaded.scene);notice.textContent='Niet geladen: '+(e.message||'onbekende fout');}
}
function unbase64(s){const binary=atob(s);return Uint8Array.from(binary,c=>c.charCodeAt(0)).buffer}
$('#file').addEventListener('change',async e=>{const f=e.target.files[0];if(!f)return;if(f.size>36*1024*1024){notice.textContent='Kies een GLB kleiner dan 36 MB.';return;}try{await load(await f.arrayBuffer(),f.name)}catch{notice.textContent='Bestand kon niet worden gelezen.';}e.target.value=''});
$('#axis').onclick=()=>{zUp=!zUp;$('#axis').textContent=zUp?'Z omhoog':'Y omhoog';$('#axis').setAttribute('aria-pressed',String(zUp));orient()};
$('#reset').onclick=()=>{if(camera){camera.zoom=1;camera.updateProjectionMatrix();setAngle(0)}};document.querySelectorAll('[data-angle]').forEach(b=>b.onclick=()=>setAngle(Number(b.dataset.angle)));
$('#sample').onclick=()=>{if(state.sample){$('#character').value='otis';refCrop=true;ref();load(unbase64(state.sample),'Otis · CPU-proef',true)}};if(state.sample)$('#sample').click();else $('#sample').hidden=true;

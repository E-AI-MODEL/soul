import * as THREE from 'three';
import {Water} from 'cozywater';
const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.setClearColor(0xa6c9d4);renderer.outputColorSpace=THREE.SRGBColorSpace;document.body.appendChild(renderer.domElement);
const scene=new THREE.Scene();scene.background=new THREE.Color(0xa6c9d4);scene.fog=new THREE.Fog(0xa6c9d4,60,150);const hemi=new THREE.HemisphereLight(0xfff1d0,0x537a80,1.8);scene.add(hemi);const sun=new THREE.DirectionalLight(0xffe6b7,2.4);sun.position.set(-20,25,-20);scene.add(sun);
const camera=new THREE.PerspectiveCamera(51,innerWidth/innerHeight,.1,250);camera.position.set(13,8,19);camera.lookAt(0,0,0);
const water=new Water({renderer,scene,camera,bounds:{size:128},preset:'sea'});await water.ready;
const rocks=[];for(let i=0;i<5;i++){const m=new THREE.Mesh(new THREE.IcosahedronGeometry(1.2,1),new THREE.MeshStandardMaterial({color:0x686b55,roughness:.8}));m.scale.set(1+.12*i,.66+.05*i,.8);m.position.set(-5+i*2.7,.3,-1+Math.sin(i)*2);scene.add(m);water.addObstacle({x:m.position.x,z:m.position.z,radius:1.15,reflect:.5});rocks.push(m)}
window.ready=true;window.step=(dt=.016)=>{water.update(dt);renderer.render(scene,camera);window.draw={triangles:renderer.info.render.triangles,calls:renderer.info.render.calls}};window.setPreset=(p)=>water.setPreset(p,{blend:0});for(let i=0;i<10;i++)window.step(.04);
let prev=performance.now();renderer.setAnimationLoop((now)=>{window.step(Math.min(.05,Math.max(0,(now-prev)/1000)));prev=now});window.pause=()=>renderer.setAnimationLoop(null);

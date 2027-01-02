import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { World } from './world';
import type { Shot } from './camera';

// Provisional character integration only. Models are enabled in explicit preview
// mode; published reader routes retain the original artwork until art approval.
const IDs = ['otis','uliya','lio','stoffel'] as const;
export const isFriend = (id: string) => (IDs as readonly string[]).includes(id);
const sizes: Record<string,number>={otis:1.55,uliya:1.30,lio:1.65,stoffel:1.10};
const V=(x:number,y:number,z:number)=>new THREE.Vector3(x,y,z);
export class Friends {
  active=''; private request=0; private abort?:AbortController;
  private root?:THREE.Group; private light?:THREE.Group; private center=V(0,0,0); private radius=1;
  constructor(private w:World) {}
  private dispose(o:THREE.Object3D){ const materials=new Set<THREE.Material>(), geometries=new Set<THREE.BufferGeometry>(), textures=new Set<THREE.Texture>();o.traverse(child=>{const mesh=child as THREE.Mesh;if(!mesh.isMesh)return;geometries.add(mesh.geometry);for(const m of Array.isArray(mesh.material)?mesh.material:[mesh.material])materials.add(m);});for(const m of materials){for(const value of Object.values(m))if(value instanceof THREE.Texture) textures.add(value);m.dispose();}for(const t of textures)t.dispose();for(const g of geometries)g.dispose();o.removeFromParent(); }
  clear(){this.request++;this.abort?.abort();this.abort=undefined;if(this.root)this.dispose(this.root);this.light?.removeFromParent();this.root=undefined;this.light=undefined;this.active='';}
  async load(id:string,pos:THREE.Vector3,yaw:number){
    if(this.active===id && this.root)return true;
    this.clear();if(!isFriend(id))return false;
    const request=this.request, controller=this.abort=new AbortController();let timer=0;
    try{
      timer=window.setTimeout(()=>controller.abort(),9000);
      const response=await fetch('/assets/friends/'+id+'.glb',{signal:controller.signal});if(!response.ok)throw Error('character unavailable');
      const data=await response.arrayBuffer();if(request!==this.request)return false;
      const gltf=await Promise.race([new GLTFLoader().parseAsync(data,'/assets/friends/').then(g=>{if(controller.signal.aborted){this.dispose(g.scene);throw Error('character canceled');}return g;}),new Promise<never>((_,reject)=>{controller.signal.addEventListener('abort',()=>reject(Error('character timeout')),{once:true});})]);if(request!==this.request||controller.signal.aborted){this.dispose(gltf.scene);return false;}
      // Preserve source hierarchy, materials and UVs. Normalize only the pivot
      // and the world-units scale, not the sculpt or source palette.
      const model=gltf.scene;let mapped=0;model.traverse(o=>{const mesh=o as THREE.Mesh;if(mesh.isMesh)for(const m of Array.isArray(mesh.material)?mesh.material:[mesh.material])if((m as THREE.MeshStandardMaterial).map?.image)mapped++;});if(id!=='lio'&&mapped<(id==='stoffel'?3:2)){this.dispose(model);return false;}model.updateMatrixWorld(true);const box=new THREE.Box3().setFromObject(model), dim=box.getSize(V(0,0,0));if(!Number.isFinite(dim.y)||dim.y<.001){this.dispose(model);return false;}
      const center=box.getCenter(V(0,0,0));model.position.sub(V(center.x,box.min.y,center.z));
      const root=this.root=new THREE.Group(), scale=sizes[id]/dim.y;root.add(model);root.scale.setScalar(scale);pos=this.w.friendGround(pos,Math.min(.6, Math.max(dim.x,dim.z)*scale*.32),id==='otis');root.position.copy(pos);root.rotation.y=yaw;
      // A subtle real-world contact shadow, independent of source model materials.
      const shadow=new THREE.Mesh(new THREE.PlaneGeometry(dim.x*1.12,dim.z*1.12).rotateX(-Math.PI/2),new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{},vertexShader:'varying vec2 vUV;void main(){vUV=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 vUV;void main(){float a=1.-smoothstep(.15,.50,length(vUV-.5));gl_FragColor=vec4(.036,.024,.016,a*.35);}'}));shadow.position.y=.006/scale;root.add(shadow);
      this.center=pos.clone().add(V(0,sizes[id]*.55,0));this.radius=Math.max(sizes[id],dim.x*scale,dim.z*scale);
      const light=this.light=new THREE.Group(), hemi=new THREE.HemisphereLight(0xffe6c6,0xa69b85,.85), key=new THREE.DirectionalLight(0xffe7c7,1.35);key.position.copy(pos).add(V(3,5,4));light.add(hemi,key);this.w.scene.add(root,light);root.traverse(o=>{const mesh=o as THREE.Mesh;if(!mesh.isMesh)return;for(const m of Array.isArray(mesh.material)?mesh.material:[mesh.material])for(const v of Object.values(m))if(v instanceof THREE.Texture)this.w.gl.initTexture(v);});this.active=id;return true;
    }catch(e){if(request===this.request) console.warn('SOUL: de prent blijft beschikbaar.',id,e);return false;}finally{clearTimeout(timer);if(this.abort===controller)this.abort=undefined;}
  }
  shot(id:string,aspect:number):Shot|undefined{if(!this.root||this.active!==id)return;const d=this.radius*Math.max(1.7,1.28/Math.max(.45,aspect)),yaw=this.root.rotation.y+.36;return {pos:this.center.clone().add(V(Math.sin(yaw)*d, this.radius*.20,Math.cos(yaw)*d)),tgt:this.center.clone(),fov:43,roll:0};}
  orbit(shot:Shot,yaw:number,pitch:number,zoom:number):Shot|undefined{if(!this.root||shot.tgt.distanceToSquared(this.center)>.0001)return;const delta=shot.pos.clone().sub(shot.tgt), d=delta.length()*(1-.35*zoom), y=Math.atan2(delta.x,delta.z)+yaw, p=THREE.MathUtils.clamp(Math.asin(delta.y/delta.length())+pitch,-.08,.72);return {...shot,pos:this.center.clone().add(V(Math.sin(y)*Math.cos(p),Math.sin(p),Math.cos(y)*Math.cos(p)).multiplyScalar(d)),tgt:this.center.clone()};}
}

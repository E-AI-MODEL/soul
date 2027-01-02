import * as THREE from 'three';
import * as M from './materials';
import type { World } from './world';
import { Friends } from './friends';
/** What the reader can use: the torch, the book, the map, pictures in their frames, and the golden butterflies that show the way. */
export interface Art { id: string; pos: THREE.Vector3; yaw: number; w: number; h: number; scale: number; src: string; tilt?: number; lift: number }
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export class Things {
  lamp = new THREE.Group(); art = new Map<string, Art & { m: THREE.ShaderMaterial; full?: Promise<void> }>(); ready = false; private lens!: THREE.ShaderMaterial;
  private wings!: THREE.InstancedBufferGeometry; private i0 = new Float32Array(64 * 4); private i1 = new Float32Array(64 * 4);
  private solid: [string, THREE.Mesh][] = []; private ray = new THREE.Raycaster(); // the meshes of each thing that can be tapped
  friends: Friends; private boards = new Map<string,THREE.Object3D>();
  constructor(private w: World) { this.friends=new Friends(w); }
  async meet(id:string){ const a=this.art.get(id);if(!a)return false;const ok=await this.friends.load(id,a.pos.clone(),a.yaw);this.showBoard();return ok; }
  showBoard(){for(const [id,g] of this.boards)g.visible=id!==this.friends.active;}
  leaveFriend(){this.friends.clear();this.showBoard();}

  async load() {
    const w = this.w, sh = w.sh, [lot, wing, page] = await Promise.all([w.lot('things.glb'), w.texture('vlinder.webp'), w.texture('bladzij.webp')]), tex = (n: string) => w.tex.get(n)!, [cx, cy, cz] = w.info.camp;
    const S = (kind: M.Kind, a: number[], b?: number[], t?: THREE.Texture) => () => M.solidMaterial(sh, kind, { tex: t, a, b, birth: -9, ground: 0, dapple: true });
    const mats: Record<string, () => THREE.ShaderMaterial> = { wood: S('wood', [.36, .215, .11], [.82, .57, .33], tex('hout.webp')), rope: S('rope', [.52, .37, .20], [.92, .76, .52]), steen: S('stone', [.30, .30, .31], [.70, .68, .64], tex('steen.webp')), metal: S('metal', [.46, .30, .13]), spiegel: S('metal', [.9, .8, .6]), kaft: S('paint', [.40, .14, .09]), snee: S('cloth', [.93, .84, .66], [.80, .66, .46]), lint: S('cloth', [.70, .16, .12], [.80, .22, .15]), glow: () => M.glowMaterial(sh, -9, 0), lens: () => this.lens = M.lensMaterial(sh), pagina: () => M.artMaterial(sh, page), prent: () => M.artMaterial(sh, null) };
    const put = (name: string, at: THREE.Vector3, yaw: number, scale = 1, into?: THREE.Object3D, id = '') => {
      const g = new THREE.Group(), found: Record<string, THREE.ShaderMaterial> = {}; for (const [k, p] of lot) { const [mat, owner] = k.split('|'); if (owner !== name) continue; const m = mats[mat](); if (m.uniforms.uvScale) m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; const o = new THREE.Mesh(p.geometry, m); o.position.copy(p.node.position); o.scale.copy(p.node.scale); if (mat !== 'glow' && mat !== 'lens') o.layers.enable(1); g.add(o); found[mat] = m; if (id && mat !== 'glow') this.solid.push([id, o]); }
      g.position.copy(at); g.rotation.y = yaw; g.scale.setScalar(scale); (into ?? w.scene).add(g); if(id)this.boards.set(id,g); return found;
    };
    put('lamp', V(0, 0, 0), 0, 1, this.lamp); put('poort', V(cx - 5.51, cy + .47, cz + 6.44), -.245); w.scene.add(this.lamp);
    const board = (id: string, form: 'breed' | 'hoog', pos: THREE.Vector3, yaw: number, scale: number, src: string) => { const [aw, ah] = form === 'breed' ? [1.24, 1.24 * 9 / 16] : [1.08, 1.08 * 2 / 3], m = put(form, pos, yaw, scale, undefined, id).prent; this.art.set(id, { id, pos, yaw, w: aw * scale, h: ah * scale, scale, src, m, lift: (.55 + ah / 2) * scale }); };
    const g = (u: number, v: number, y: number) => V(cx + u, cy + y, cz + v);
    const book = g(-4.66, 2.98, .515); this.art.set('boek', { id: 'boek', pos: book, yaw: .30, w: 1.02, h: .68, scale: 1, src: '', tilt: 1, lift: .05, m: put('boek', book, .30, 1, undefined, 'boek').pagina });
    board('vrienden', 'breed', g(-8.5, 3.9, -.05), 1.15, 1, '/assets/reader/four-friends-landscape-1536.webp');
    board('otis', 'hoog', g(3.5, 4.3, .40), -1.05, 1.15, '/assets/camp.webp');
    board('uliya', 'hoog', V(-11.0, 1.35, 9.5), .42, 2.0, '/assets/owlscene.webp');
    board('lio', 'breed', V(4.2, .95, 5.2), .25, 2.2, '/assets/lionstars.webp');
    board('stoffel','breed',V(-40.2,.11,26.6),2.85,1.25,'/assets/allfour.webp');
    const crate = g(-3.0, 5.5, -.02); put('kist', crate, -.72, 1, undefined, 'kaart'); const top = crate.clone().add(V(0, .535, 0)), map = M.artMaterial(sh, null), sheet = new THREE.Mesh(new THREE.PlaneGeometry(.93, .62).rotateX(-Math.PI / 2), map); { const n = sheet.geometry.attributes.position.count, c = new Float32Array(n * 4).fill(1); sheet.geometry.setAttribute('color', new THREE.BufferAttribute(c, 4)); }
    sheet.position.copy(top); sheet.rotation.y = -.72; w.scene.add(sheet); this.solid.push(['kaart', sheet]); this.art.set('kaart', { id: 'kaart', pos: top, yaw: -.72, w: .93, h: .62, scale: 1, src: w.base + 'kaart.jpg', tilt: 1, lift: 0, m: map });
    // butterflies: two wings on a thin body, all in one draw
    const pos: number[] = [], uv: number[] = [], side: number[] = [], idx: number[] = [], K = 3;
    for (const s of [-1, 1]) for (let i = 0; i <= K; i++) for (const y of [0, 1]) { pos.push(i / K, .5 - y, 0); uv.push(i / K, 1 - y); side.push(s); }
    for (const b of [0, 1]) for (let i = 0; i < K; i++) { const q = b * (K + 1) * 2 + i * 2; idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); }
    const o = pos.length / 3; for (const [x, y] of [[-.035, .0], [0, .22], [.035, 0], [0, -.26]]) { pos.push(x, y, .02); uv.push(.97, .90); side.push(0); } idx.push(o, o + 3, o + 1, o + 1, o + 3, o + 2);
    const geo = this.wings = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('side', new THREE.Float32BufferAttribute(side, 1)); geo.setIndex(idx);
    geo.setAttribute('i0', new THREE.InstancedBufferAttribute(this.i0, 4).setUsage(THREE.DynamicDrawUsage)); geo.setAttribute('i1', new THREE.InstancedBufferAttribute(this.i1, 4).setUsage(THREE.DynamicDrawUsage)); geo.instanceCount = 0;
    const fly = new THREE.Mesh(geo, M.butterflyMaterial(sh, wing)); fly.frustumCulled = false; fly.renderOrder = 12; w.scene.add(fly); this.ready = true;
  }
  /** the illustrations come when the reader gets near them, or asks for one */
  async show(id: string) {
    const a = this.art.get(id); if (!a?.src) return; await (a.full ??= (async () => { const t = await new THREE.TextureLoader().loadAsync(a.src); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; a.m.uniforms.uTex.value = t; a.m.uniforms.uHas.value = 1; })().catch(() => { a.full = undefined; }));
  }
  /** the thing whose own mesh is the surface seen at this point; whatever stands in front of it, leaves too, hides it */
  at(seen: THREE.Vector3, among: string[]) {
    const c = this.w.cam, d = seen.distanceTo(c.position), near = .008 + d * .003; this.ray.set(c.position, seen.clone().sub(c.position).normalize());
    for (const [id, o] of this.solid) if (among.includes(id)) { o.updateWorldMatrix(true, false); for (const h of this.ray.intersectObject(o, false)) if (Math.abs(h.distance - d) < near) return id; }
    return '';
  }
  /** the same illustration in a small size, for when it is only seen from afar */
  async glimpse(id: string, src: string) { const a = this.art.get(id)!, t = await new THREE.TextureLoader().loadAsync(src).catch(() => null); if (!t || a.m.uniforms.uHas.value) return; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; a.m.uniforms.uTex.value = t; a.m.uniforms.uHas.value = 1; }
  near(p: THREE.Vector3) { for (const a of this.art.values()) if (a.id !== 'kaart' && a.src && !a.full && a.pos.distanceTo(p) < 26) this.show(a.id); }
  /** the spot from which a picture exactly fits the screen, without cutting anything off; room < 0: until it covers the whole screen */
  face(id: string, aspect: number, room = 1.0) {
    const a = this.art.get(id)!, fov = 42, t = Math.tan(THREE.MathUtils.degToRad(fov / 2)), d = room < 0 ? Math.min(a.h / 2 / t, a.w / 2 / (t * aspect)) : Math.max(a.h * room / 2 / t, a.w * room / 2 / (t * aspect)), c = a.pos.clone().add(V(0, a.lift, 0)), n = V(Math.sin(a.yaw), 0, Math.cos(a.yaw));
    if (!a.tilt) { c.addScaledVector(n, .012 * a.scale); return { pos: c.clone().addScaledVector(n, d), tgt: c, fov, roll: 0 }; }
    return { pos: c.clone().addScaledVector(n, d * .004).add(V(0, d, 0)), tgt: c, fov, roll: 0 };
  }
  hang(yawpitch: THREE.Vector3, at: THREE.Vector3) { this.lamp.position.copy(at); this.lamp.rotation.set(0, Math.atan2(yawpitch.x, yawpitch.z), 0); this.lamp.children[0].rotation.x = -Math.asin(yawpitch.y) * .6; }
  /** rows: x, y, z, size, yaw, phase, strength */
  butterflies(rows: number[][]) {
    if (!this.ready) return; rows.slice(0, 64).forEach((r, i) => { this.i0.set(r.slice(0, 4), i * 4); this.i1.set([r[4], r[5], r[6], r[7] ?? 0], i * 4); }); this.wings.instanceCount = Math.min(64, rows.length); for (const k of ['i0', 'i1']) (this.wings.attributes[k] as THREE.InstancedBufferAttribute).needsUpdate = true;
  }
}

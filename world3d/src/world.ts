import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from '../node_modules/meshoptimizer/meshopt_decoder_reference.js';
import { EMERGE, Journey, clamp, lerp, smoother } from './camera';
import * as M from './materials';
import { Post } from './post';

interface Info { hero: { pos: number[]; pitch: number; vfov: number; aspect: number }; sun: number[]; bounds: number[]; lava: [number, number, number]; plants: Record<string, [number, number]>; camp: number[]; places: Record<string, number[]> }
type Lot = Map<string, { geometry: THREE.BufferGeometry; node: THREE.Mesh }>;

export class World {
  scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(35, 1.5, .12, 3000);
  journey!: Journey; post: Post; stage = 0; private info!: Info; private tex = new Map<string, THREE.Texture>();
  private sh!: M.Shared; private clock = 0; yaw = 0; pitch = 0; zoom = 0; campReady = false; manual: { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number } | null = null;
  constructor(public gl: THREE.WebGLRenderer, private base: string, private mapImage: HTMLImageElement, public low: boolean) { this.post = new Post(gl, low ? 2 : 4); gl.outputColorSpace = THREE.LinearSRGBColorSpace; gl.toneMapping = THREE.NoToneMapping; }

  private async texture(name: string, o: { repeat?: boolean; image?: HTMLImageElement; top?: boolean } = {}) {
    const t = o.image ? new THREE.Texture(o.image) : await new THREE.TextureLoader().loadAsync(this.base + name);
    if (o.image) { await o.image.decode(); t.needsUpdate = true; } // the picture on the page is the texture: nothing is fetched twice
    t.colorSpace = THREE.NoColorSpace; if (o.top) t.flipY = false; t.anisotropy = this.low ? 2 : Math.min(8, this.gl.capabilities.getMaxAnisotropy());
    if (o.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    this.tex.set(name, t); return t;
  }
  private async lot(name: string): Promise<Lot> {
    const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(this.base + name); const m: Lot = new Map();
    g.scene.updateMatrixWorld(true); g.scene.traverse(o => { const q = o as THREE.Mesh; if (q.isMesh) m.set(q.userData.name ?? q.name, { geometry: q.geometry, node: q }); });
    return m;
  }

  async load(step: (f: number) => void) {
    let done = 0; const all = 18, tick = <T,>(p: Promise<T>) => p.then(x => { step(++done / all); return x; });
    const [info, buf, map, alb, sun, lit, lava, noise, leaf, ground, rock, bark, cloud, land, plants, water, marks, wood] = await Promise.all([
      tick(fetch(this.base + 'wereld.json').then(r => r.json() as Promise<Info>)), tick(fetch(this.base + 'planten.bin').then(r => r.arrayBuffer())),
      tick(this.texture('map', { image: this.mapImage })), tick(this.texture('land-kleur.webp')), tick(this.texture('land-zon.webp')), tick(this.texture('land-licht.webp')), tick(this.texture('lava.webp')), tick(this.texture('ruis.webp', { repeat: true })),
      tick(this.texture('blad.webp', { top: true })), tick(this.texture('grond.webp', { repeat: true })), tick(this.texture('steen.webp', { repeat: true })), tick(this.texture('schors.webp', { repeat: true })), tick(this.texture('wolken.webp')),
      tick(this.lot('terrain.glb')), tick(this.lot('plants.glb')), tick(this.lot('water.glb')), tick(this.lot('landmarks.glb')), tick(this.texture('hout.webp', { repeat: true }))]);
    this.info = info; this.journey = new Journey(new THREE.Vector3(...(info.camp as [number, number, number])));
    const hero = new THREE.PerspectiveCamera(info.hero.vfov, info.hero.aspect, 1, 2000); hero.position.set(...(info.hero.pos as [number, number, number])); hero.rotation.x = -info.hero.pitch * Math.PI / 180; hero.updateMatrixWorld();
    const sunDir = new THREE.Vector3(...(info.sun as [number, number, number]));
    this.sh = { uTime: { value: 0 }, uE: { value: 0 }, uSky: { value: 0 }, uHero: { value: hero.projectionMatrix.clone().multiply(hero.matrixWorldInverse) }, uMap: { value: map }, uNoise: { value: noise }, uSun: { value: sunDir }, uCamp: { value: new THREE.Vector3(...(info.camp as [number, number, number])) }, uLamp: { value: Array.from({ length: 4 }, () => new THREE.Vector3(0, -99, 0)) }, uIn: { value: 0 }, uWet: { value: 1 } };
    const sh = this.sh, uB = { value: new THREE.Vector4(...(info.bounds as [number, number, number, number])) };
    const put = (g: THREE.BufferGeometry, m: THREE.Material, node?: THREE.Object3D, order = 0) => { const o = new THREE.Mesh(g, m); if (node) { o.matrixAutoUpdate = false; o.matrix.copy(node.matrixWorld); } o.renderOrder = order; o.frustumCulled = false; this.scene.add(o); return o; };

    const landM = M.landMaterial(sh, { uAlb: { value: alb }, uSunT: { value: sun }, uLit: { value: lit }, uGround: { value: ground }, uRock: { value: rock }, uLava: { value: lava }, uLB: { value: new THREE.Vector3(...info.lava) }, uB });
    for (const p of land.values()) put(p.geometry, landM, p.node);
    put(new THREE.PlaneGeometry(5200, 5200).rotateX(-Math.PI / 2), M.seaMaterial(sh, { uLit: { value: lit }, uB, uWhale: { value: new THREE.Vector2(info.places.whale[0], info.places.whale[1]) } }), undefined, 1);
    put(new THREE.SphereGeometry(1500, 32, 16), M.skyMaterial(sh), undefined, -1);
    put(this.horizon(), M.farMaterial(sh));
    for (const [k, p] of water) { const m = k === 'fall' ? M.fallMaterial(sh) : M.streamMaterial(sh); m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; put(p.geometry, m, p.node, k === 'fall' ? 3 : 2); }

    // planting: [dark, light] greens per kind
    const green: Record<string, [number[], number[]]> = { king: [[.22, .33, .12], [.60, .60, .18]], spar: [[.18, .32, .14], [.56, .60, .23]], broad: [[.17, .33, .11], [.58, .61, .17]], wide: [[.13, .29, .13], [.47, .55, .17]], round: [[.10, .26, .15], [.37, .48, .18]], conifer: [[.08, .23, .15], [.26, .41, .18]], acacia: [[.28, .38, .12], [.60, .62, .20]], palm: [[.28, .50, .14], [.62, .76, .24]], blossom: [[.30, .44, .16], [.52, .62, .22]], shrub: [[.28, .43, .13], [.66, .70, .22]] };
    const inst = new THREE.InterleavedBuffer(new Uint16Array(buf), 8);
    for (const [key, [first, count]] of Object.entries(info.plants)) {
      const kind = key.split('@')[0];
      for (const part of ['leaf', 'wood', 'stone']) {
        const p = plants.get(`${kind}.${part}`); if (!p) continue;
        const m = part === 'leaf' ? M.leafMaterial(sh, leaf, ...green[kind]) : part === 'stone' ? M.rockMaterial(sh, rock) : M.barkMaterial(sh, bark, kind === 'dead' ? [.30, .24, .20] : [.22, .15, .10], kind === 'dead' ? [.68, .58, .46] : [.56, .41, .27]);
        const o = this.plant(p, inst, first, count, m); if (key.endsWith('@camp')) { o.userData = { kind, part, first, count, inst }; this.coarse.push(o); }
      }
    }
    const at = (k: string) => info.places[k]; // place: birth second and foot
    const when: Record<string, [number, number]> = { boog: [3.6, 1.2], spar: [5.0, at('spruce')[2]], walvis: [1.5, -1] };
    for (const [key, p] of marks) {
      const [mat, place] = key.split('|'), [birth, ground] = when[place];
      const m = mat === 'glow' ? M.glowMaterial(sh, birth, ground) : M.solidMaterial(sh, mat === 'steen' ? 'stone' : mat === 'hout' ? 'wood' : mat === 'schors' ? 'bark' : 'skin',
        { tex: mat === 'steen' ? rock : mat === 'hout' ? wood : bark, a: mat === 'steen' ? [.36, .31, .28] : mat === 'hout' ? [.40, .24, .12] : mat === 'schors' ? [.20, .13, .08] : [.13, .16, .20], b: mat === 'steen' ? [.78, .70, .58] : mat === 'hout' ? [.80, .55, .30] : mat === 'schors' ? [.58, .41, .25] : [.40, .45, .48], birth, ground });
      if (m.uniforms.uvScale) m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1;
      put(p.geometry, m, p.node);
    }
    this.clouds(cloud);
    // light that falls through the clouds over the far country
    this.quads([[-60, 430], [30, 520], [110, 470], [215, 560], [330, 500]].map(([x, l], i) => [x, -6, -430 - i * 22, l, 26 + i * 9, 0, .13 + i * .19, 0]), M.airMaterial(sh, 'ray'), 5);
  }

  /** the camp arrives later, while the reader is still looking at the land */
  async loadCamp() {
    const sh = this.sh, [kamp, buf, lot, near, flags, board] = await Promise.all([fetch(this.base + 'kamp.json').then(r => r.json() as Promise<{ plants: Record<string, [number, number]>; fire: number[] }>), fetch(this.base + 'kamp.bin').then(r => r.arrayBuffer()), this.lot('camp.glb'), this.lot('plants_near.glb'), this.texture('vaandels.webp'), this.texture('bord.webp')]);
    const tex = (n: string) => this.tex.get(n)!, birth = 6.2, ground = .45, [cx, cy, cz] = this.info.camp;
    const S = (kind: M.Kind, a: number[], b?: number[], t?: THREE.Texture) => M.solidMaterial(sh, kind, { tex: t, a, b, birth, ground, dapple: true });
    const mats: Record<string, THREE.ShaderMaterial> = {
      wood: S('wood', [.36, .215, .11], [.82, .57, .33], tex('hout.webp')), rope: S('rope', [.52, .37, .20], [.92, .76, .52]), steen: S('stone', [.25, .255, .27], [.66, .65, .62], tex('steen.webp')), schors: S('bark', [.20, .13, .08], [.58, .41, .25], tex('schors.webp')),
      rood: S('paint', [.84, .24, .11]), geel: S('paint', [.95, .66, .12]), blauw: S('paint', [.10, .46, .76]), donker: S('paint', [.05, .03, .03]), metal: S('metal', [.13, .095, .07]), doek: S('cloth', [.74, .17, .13], [.88, .30, .18]), zeil: S('cloth', [1.0, .84, .60], [.90, .70, .46]),
      vaan: S('flag', [1, 1, 1], undefined, flags), bord: S('flag', [1, 1, 1], undefined, board), glow: M.glowMaterial(sh, birth, ground), val: M.fallMaterial(sh, 1.25) };
    const group = new THREE.Group();
    for (const [k, p] of lot) { const o = new THREE.Mesh(p.geometry, mats[k]); if (mats[k].uniforms.uvScale) mats[k].uniforms.uvScale.value = p.node.userData.uvScale ?? 1; o.matrixAutoUpdate = false; o.matrix.copy(p.node.matrixWorld); o.frustumCulled = false; o.renderOrder = k === 'val' ? 4 : 0; group.add(o); }
    this.scene.add(group);
    const leaf = tex('blad.webp'), bark = tex('schors.webp'), inst = new THREE.InterleavedBuffer(new Uint16Array(buf), 8);
    const green: Record<string, [number[], number[]]> = { tall: [[.10, .25, .12], [.40, .52, .15]], fern: [[.20, .42, .12], [.52, .68, .20]], shrubN: [[.17, .36, .12], [.50, .62, .18]], bloomN: [[.24, .42, .14], [.48, .60, .22]], tuft: [[.30, .44, .12], [.68, .70, .22]], twig: [[.12, .25, .07], [.30, .44, .12]] };
    for (const [k, [first, count]] of Object.entries(kamp.plants)) for (const part of ['leaf', 'wood']) { const p = near.get(`${k}.${part}`); if (p) this.plant(p, inst, first, count, part === 'leaf' ? M.leafMaterial(sh, leaf, ...green[k], { gloss: k === 'twig' ? .10 : .06 }) : M.barkMaterial(sh, bark, [.19, .125, .08], [.60, .44, .28])); }
    if (!this.low) for (const o of this.coarse) { const { kind, part, first, count, inst: all } = o.userData, p = near.get(`${kind}N.${part}`); if (p) { const q = this.plant(p, all, first, count, o.material as THREE.ShaderMaterial, p.node.userData.uvScale); this.scene.remove(o); q.userData.fine = true; } }
    // lamps light their surroundings
    (sh.uLamp.value as THREE.Vector3[]).forEach((l, i) => l.set(...([[cx - 5.15, 3.05, cz - .55], [cx - 5.0, 4.6, cz - 5.0], [cx + 3.9, 6.3, cz - 6.2], [kamp.fire[0], kamp.fire[1] + .5, kamp.fire[2]]][i] as [number, number, number])));
    // air: light between the trunks, spray, fire, dust in the sun
    const rnd = (() => { let s = 9; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
    this.quads(Array.from({ length: 11 }, (_, i) => [cx - 9 + i * 1.9 + rnd(), .4, cz - 8.5 + rnd() * 7, 17, 1.3 + rnd() * 1.6, 0, rnd(), 0]), M.airMaterial(sh, 'shaft'), 8);
    this.quads(Array.from({ length: 34 }, (_, i) => [cx + (rnd() - .5) * 2.6, i % 3 ? cy : 2.0, cz + (i % 3 ? -4.4 : -6.2), .55 + rnd() * .5, 0, .28 + rnd() * .3, rnd(), .9 + rnd() * .7]), M.airMaterial(sh, 'spray'), 9);
    this.quads(Array.from({ length: 16 }, () => [kamp.fire[0], kamp.fire[1] + .12, kamp.fire[2], .34, 0, .8 + rnd() * .6, rnd(), 0]), M.airMaterial(sh, 'flame'), 9);
    this.quads(Array.from({ length: this.low ? 24 : 54 }, () => [cx - 7 + rnd() * 12, .9 + rnd() * 3.6, cz - 4 + rnd() * 8, .035 + rnd() * .035, 0, 0, rnd(), 0]), M.airMaterial(sh, 'mote'), 9);
    // one mirror image of the wood, taken from the middle of the pool
    const rt = new THREE.WebGLCubeRenderTarget(this.low ? 192 : 320, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), eye = new THREE.CubeCamera(.3, 2500, rt); eye.position.set(cx, cy + .15, cz);
    if (this.disposed) return; const keep = [sh.uE.value, sh.uSky.value, sh.uIn.value]; sh.uE.value = EMERGE; sh.uSky.value = 1; sh.uIn.value = 1; eye.update(this.gl, this.scene); [sh.uE.value, sh.uSky.value, sh.uIn.value] = keep;
    const g = new THREE.CircleGeometry(1, 56).rotateX(-Math.PI / 2), pa = g.attributes.position, col = new Float32Array(pa.count * 4); for (let i = 0; i < pa.count; i++) col[i * 4] = i ? 1 : 0; g.setAttribute('color', new THREE.BufferAttribute(col, 4)); g.scale(5.7, 1, 4.2); g.translate(cx, cy, cz);
    const pool = new THREE.Mesh(g, M.poolMaterial(sh, rt.texture, new THREE.Vector2(cx + .1, cz - 4.45))); pool.renderOrder = 3; pool.frustumCulled = false; this.scene.add(pool);
    this.campReady = true;
  }

  private coarse: THREE.Mesh[] = [];
  private plant(p: { geometry: THREE.BufferGeometry; node: THREE.Mesh }, buf: THREE.InterleavedBuffer, first: number, count: number, m: THREE.ShaderMaterial, uv?: number) {
    const g = new THREE.InstancedBufferGeometry(); g.index = p.geometry.index;
    for (const [k, a] of Object.entries(p.geometry.attributes)) g.setAttribute(k, a);
    const part = new THREE.InstancedInterleavedBuffer((buf.array as Uint16Array).subarray(first * 8, (first + count) * 8), 8);
    g.setAttribute('i0', new THREE.InterleavedBufferAttribute(part, 4, 0, true)); g.setAttribute('i1', new THREE.InterleavedBufferAttribute(part, 4, 4, true)); g.instanceCount = count;
    m.uniforms.uvScale.value = uv ?? p.node.userData.uvScale ?? 1;
    const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.matrixAutoUpdate = false; o.matrix.copy(p.node.matrixWorld); this.scene.add(o); return o;
  }

  /** the country beyond the map: a plain, and three ranges that lose themselves in the light */
  private horizon() {
    const pos: number[] = [], idx: number[] = [];
    const n = (x: number, s: number) => { let t = 0, a = 1; for (let o = 0; o < 6; o++) { const q = x * s * 2 ** o + o * 7.3, i = Math.floor(q), f = q - i, h = (k: number) => { const z = Math.sin(k * 127.1 + o * 311.7) * 43758.5453; return z - Math.floor(z); }; t += a * (1 - Math.abs(lerp(h(i), h(i + 1), f * f * (3 - 2 * f)) * 2 - 1)); a *= .52; } return t / 2; };
    for (const [r0, h, seed, depth] of [[330, 24, 1, 130], [600, 62, 9, 210], [960, 120, 4, 300]]) {
      const base = pos.length / 3, W = 900, R = 11;
      for (let i = 0; i <= W; i++) { const a = lerp(-1.25, 1.75, i / W); // radians from north, towards the east
        for (let j = 0; j < R; j++) { const q = j / (R - 1), r = r0 + depth * q + 10 * Math.sin(i * .28 + j * 2); const crest = Math.sin(Math.PI * Math.min(1, q * 1.15)); const edge = clamp((a + 1.25) * 3) * clamp((1.75 - a) * 4);
          pos.push(Math.sin(a) * r, -1 + edge * h * crest * (Math.max(0, n(a * 6 + seed * 3 + j * .065, 1.3)) ** 1.6 * 1.25), -Math.cos(a) * r + 40); } }
      for (let i = 0; i < W; i++) for (let j = 0; j < R - 1; j++) { const k = base + i * R + j; idx.push(k, k + R, k + 1, k + 1, k + R, k + R + 1); }
    }
    // the plain that carries them
    const b = pos.length / 3; pos.push(-148, 1.0, -163, 148, 1.0, -163, 1100, 1.0, -1300, -900, 1.0, -1300, 148, 1.0, 22, 1100, 1.0, 20); idx.push(b, b + 1, b + 2, b, b + 2, b + 3, b + 1, b + 4, b + 5, b + 1, b + 5, b + 2);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    return g;
  }

  private quads(rows: number[][], m: THREE.Material, order: number) {
    const q = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv);
    g.setAttribute('i0', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(0, 4))), 4)); g.setAttribute('i1', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(4, 8))), 4)); g.instanceCount = rows.length;
    const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; this.scene.add(o); return o;
  }
  private clouds(tex: THREE.Texture) {
    // far to near; x, y, z, size, shape, -, mirror, drift
    const c = [[-620, 190, -1050, 620, .9], [-60, 210, -1200, 660, .1], [520, 200, -1100, 640, .4], [1050, 200, -800, 620, .7], [-330, 120, -760, 330, .1], [210, 128, -820, 350, .9], [640, 120, -640, 330, .3], [-470, 84, -520, 210, .6], [-40, 92, -640, 200, .4], [380, 92, -560, 220, .1], [-250, 58, -300, 120, .9], [330, 70, -300, 130, .4], [-225, 46, -120, 86, .1], [205, 44, -110, 70, .9],
      [-96, 24, 34, 34, .9], [104, 30, 30, 46, .1], [62, 9, 92, 40, .9], [88, 12, 78, 46, .1], [-150, 20, 60, 60, .4]];
    this.quads(c.map((q, i) => [...q.slice(0, 5), 0, i % 2, .4 + (i % 3) * .3]), M.puffMaterial(this.sh, tex, false), 6);
    // the mist that gives the Nevelwouden their name, where the map draws it
    this.quads([[-118, 7, -92, 30, .1], [-96, 8, -84, 34, .9], [-74, 9, -96, 30, .4], [-52, 9, -88, 32, .7], [-88, 9, -112, 36, .1], [-60, 10, -116, 34, .9], [-112, 5, -70, 26, .4], [-36, 10, -104, 26, .1]].map((q, i) => [...q, .30 + (i % 3) * .08, i % 2, .15]), M.puffMaterial(this.sh, tex, false), 6);
    const [vx, vy, vz] = this.info.places.volcano, n = 40;
    this.quads(Array.from({ length: n }, (_, i) => [vx, vy - .2, vz, 9, (i * .37) % 1, i / n, (i * .61) % 1, 0]), M.puffMaterial(this.sh, tex, true), 7);
  }

  resize(w: number, h: number, dpr: number) { this.gl.setPixelRatio(dpr); this.gl.setSize(w, h, false); this.cam.aspect = w / h; this.post.size(Math.max(8, Math.round(w * dpr)), Math.max(8, Math.round(h * dpr))); this.journey?.shape(w / h); }

  render(dt: number) {
    this.clock += dt; const s = this.stage, e = Math.min(1, s) * EMERGE, u = this.sh; u.uTime.value = this.clock; u.uE.value = e; u.uSky.value = smoother((e - 2.6) / 4.2); u.uIn.value = this.manual && s > 1.9 ? 1 : smoother((s - 1.45) / .4);
    const shot = this.manual ? { ...this.manual, roll: 0 } : this.journey.at(s), c = this.cam;
    const d = shot.pos.clone().sub(shot.tgt);
    if (!this.manual) {
      const camp = smoother((s - 1.6) / .4);
      if (camp > .5) { // at the water the reader turns their head
        const f = shot.tgt.clone().sub(shot.pos).applyAxisAngle(new THREE.Vector3(0, 1, 0), this.yaw); const side = new THREE.Vector3(0, 1, 0).cross(f).normalize(); f.applyAxisAngle(side, -this.pitch);
        shot.tgt = shot.pos.clone().add(f); shot.fov -= this.zoom * 14;
      } else { // above the land they walk around it
        d.applyAxisAngle(new THREE.Vector3(0, 1, 0), this.yaw); const side = new THREE.Vector3(0, 1, 0).cross(d).normalize(); d.applyAxisAngle(side, -this.pitch); d.multiplyScalar(1 - this.zoom * .35); shot.pos = shot.tgt.clone().add(d);
      }
    }
    c.position.copy(shot.pos); c.up.set(0, 1, 0); c.lookAt(shot.tgt); if (shot.roll) c.rotateZ(shot.roll);
    c.fov = shot.fov; c.near = lerp(1, .12, smoother((s - 1.3) * 3)); c.updateProjectionMatrix(); c.updateMatrixWorld();
    this.post.draw(this.scene, c, u.uSky.value as number, u.uSun.value as THREE.Vector3, lerp(.06, .22, clamp(s - 1)), this.clock);
  }
  /** is this spot on the screen (0..1) on or near the camp? */
  onCamp(x: number, y: number, r: number) { const q = new THREE.Vector3(...(this.info.camp as [number, number, number])).project(this.cam); return Math.hypot((q.x * .5 + .5 - x) * this.cam.aspect, .5 - q.y * .5 - y) < r * Math.max(1, this.cam.aspect); }
  private disposed = false;
  dispose() { this.disposed = true; this.scene.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh) { m.geometry.dispose(); (m.material as THREE.Material).dispose(); } }); this.tex.forEach(t => t.dispose()); this.post.free(); this.gl.dispose(); }
}

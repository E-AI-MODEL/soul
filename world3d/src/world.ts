import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from '../node_modules/meshoptimizer/meshopt_decoder_reference.js';
import { EMERGE, Journey, type Shot, clamp, lerp, smoother } from './camera';
import { Flock, type Form, type Level } from './flock';
import * as M from './materials';
import { Post } from './post';

const ROND = (n: string): 1 | 2 | undefined => /^(broad|wide|round|blossom|shrub|king|tall)/.test(n) ? 1 : /^(conifer|spar)/.test(n) ? 2 : undefined; // plants in the map's own shape
interface Sown { plants: Record<string, [number, number]>; eye: number[]; aim: number[]; glow: number[]; way: number[]; along: number[]; last: number[]; pool: number[] }
interface Info { hero: { pos: number[]; pitch: number; vfov: number; aspect: number }; sun: number[]; bounds: number[]; lava: [number, number, number]; plants: Record<string, [number, number]>; camp: number[]; places: Record<string, number[]> }
const veilig = <T,>(p: Promise<T>, ms: number): Promise<T | undefined> => Promise.race([p.catch(e => { console.info("extra niet geladen", e); return undefined; }), new Promise<undefined>(r => setTimeout(r, ms))]);
type Lot = Map<string, { geometry: THREE.BufferGeometry; node: THREE.Mesh }>;

export class World {
  scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(35, 1.5, .12, 3000);
  journey!: Journey; post: Post; info!: Info; tex = new Map<string, THREE.Texture>(); sh!: M.Shared; clock = 0; campReady = false;
  /** where the reader's eye is, and how the world looks at this moment; src/app.ts and src/entrance.ts set these */
  private noon = new THREE.Vector3(); private evening = new THREE.Vector3(-.3062, .0857, .9481).normalize();
  pose: Shot = { pos: new THREE.Vector3(0, 100, 128), tgt: new THREE.Vector3(), fov: 35, roll: 0 }; emerge = 1; night = 0; dusk = 0; plain = 0; private pool = new THREE.Vector3(); paper = 0; mapFocus = false; // plain: the painted night over the Vlaktes van Borealis
  torch = { on: false, pos: new THREE.Vector3(), dir: new THREE.Vector3(0, 0, 1), power: 0 }; flock = new Flock();
  private eye = new THREE.PerspectiveCamera(70, 1, .17, 24); private shade!: THREE.WebGLRenderTarget; private blank = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); private campOnly: THREE.Object3D[] = [];
  constructor(public gl: THREE.WebGLRenderer, public base: string, public low: boolean) { this.post = new Post(gl, low ? 2 : 4); gl.outputColorSpace = THREE.LinearSRGBColorSpace; gl.toneMapping = THREE.NoToneMapping; this.blank.needsUpdate = true; this.scene.add(this.flock.group); this.eye.layers.set(1); }

  async texture(name: string, o: { repeat?: boolean; top?: boolean; from?: string } = {}) {
    const t = await new THREE.TextureLoader().loadAsync((o.from ?? this.base) + name);
    t.colorSpace = THREE.NoColorSpace; if (o.top) t.flipY = false; t.anisotropy = this.low ? 2 : Math.min(8, this.gl.capabilities.getMaxAnisotropy());
    if (o.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    this.tex.set(name, t); return t;
  }
  async lot(name: string): Promise<Lot> {
    const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(this.base + name); const m: Lot = new Map();
    g.scene.updateMatrixWorld(true); g.scene.traverse(o => { const q = o as THREE.Mesh; if (q.isMesh) m.set(q.userData.name ?? q.name, { geometry: q.geometry, node: q }); });
    return m;
  }

  async load(step: (f: number) => void) {
    const pluk = this.texture('pluk.webp', { top: true }); pluk.catch(() => {}); // asked for along with the rest; without it a tuft is a plain round ball
    let done = 0; const all = 15, tick = <T,>(p: Promise<T>) => p.then(x => { step(++done / all); return x; });
    const [info, buf, alb, sun, lit, lava, noise, leaf, ground, rock, bark, land, plants, water, near] = await Promise.all([
      tick(fetch(this.base + 'wereld.json').then(r => r.json() as Promise<Info>)), tick(fetch(this.base + 'planten.bin').then(r => r.arrayBuffer())),
      tick(this.texture('land-kleur.webp')), tick(this.texture('land-zon.webp')), tick(this.texture('land-licht.webp')), tick(this.texture('lava.webp')), tick(this.texture('ruis.webp', { repeat: true })),
      tick(this.texture('blad.webp', { top: true })), tick(this.texture('grond.webp', { repeat: true })), tick(this.texture('steen.webp', { repeat: true })), tick(this.texture('schors.webp', { repeat: true })),
      tick(this.lot('terrain.glb')), tick(this.lot('plants.glb')), tick(this.lot('water.glb')), tick(this.lot('plants_near.glb'))]); this.plants = plants; this.near = near;
    this.info = info; this.journey = new Journey(new THREE.Vector3(...(info.camp as [number, number, number])));
    const hero = new THREE.PerspectiveCamera(info.hero.vfov, info.hero.aspect, 1, 2000); hero.position.set(...(info.hero.pos as [number, number, number])); hero.rotation.x = -info.hero.pitch * Math.PI / 180; hero.updateMatrixWorld();
    const sunDir = new THREE.Vector3(...(info.sun as [number, number, number]));
    this.noon.copy(sunDir);
    this.sh = { uTime: { value: 0 }, uKlif: { value: this.blank }, uKlifAan: { value: 0 }, uKlifFijn: { value: 1 }, uE: { value: 0 }, uPluk: { value: this.blank }, uPlukAan: { value: 0 }, uSky: { value: 0 }, uHero: { value: hero.projectionMatrix.clone().multiply(hero.matrixWorldInverse) }, uMap: { value: this.blank }, uNoise: { value: noise }, uSun: { value: sunDir }, uCamp: { value: new THREE.Vector3(...(info.camp as [number, number, number])) }, uLamp: { value: Array.from({ length: 4 }, () => new THREE.Vector3(0, -99, 0)) }, uIn: { value: 0 }, uWet: { value: 1 }, uSunC: { value: new THREE.Vector3(3.55, 2.50, 1.28) }, uNight: { value: 0 }, uPass: { value: 0 }, uDusk: { value: 0 }, uTP: { value: this.torch.pos }, uTD: { value: this.torch.dir }, uTI: { value: 0 }, uTM: { value: new THREE.Matrix4() }, uTS: { value: this.blank }, uPlain: { value: 0 }, uGlow: { value: new THREE.Vector3(1, 0, 0) }, uWay: { value: new THREE.Vector3(0, 0, 1) }, uAlong: { value: new THREE.Vector3(1, 0, 0) }, uLast: { value: new THREE.Vector3(0, 1, 0) }, uPool: { value: new THREE.Vector3(0, 0, 1) } };
    await veilig(pluk.then(t => { this.sh.uPluk.value = t; this.sh.uPlukAan.value = 1; }), 1500);
    const sh = this.sh, uB = { value: new THREE.Vector4(...(info.bounds as [number, number, number, number])) };
    const put = this.put; this.uB = uB;

    const landM = M.landMaterial(sh, { uAlb: { value: alb }, uSunT: { value: sun }, uLit: { value: lit }, uGround: { value: ground }, uRock: { value: rock }, uLava: { value: lava }, uLB: { value: new THREE.Vector3(...info.lava) }, uB });
    this.landM = landM; this.squares(land);
    put(new THREE.PlaneGeometry(5200, 5200).rotateX(-Math.PI / 2), M.seaMaterial(sh, { uLit: { value: lit }, uB, uWhale: { value: new THREE.Vector2(info.places.whale[0], info.places.whale[1]) } }), undefined, 1);
    put(new THREE.SphereGeometry(1500, 32, 16), M.skyMaterial(sh), undefined, .6); // near things first, then the land, the far country and last the sky: what stands behind something is not worked out
    put(this.horizon(), M.farMaterial(sh), undefined, .5);
    for (const [k, p] of water) { const m = k === 'fall' ? M.fallMaterial(sh) : M.streamMaterial(sh); m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; put(p.geometry, m, p.node, k === 'fall' ? 3 : 2); }

    const all16 = new Uint16Array(buf);
    const list = Object.entries(info.plants).map(([key, [first, count]]) => [key.split('@')[0], all16.subarray(first * 8, (first + count) * 8)] as const), away = ['king', 'spar', 'acacia', 'dead'];   // these grow only beyond the camp
    for (const [k, rec] of list) if (!away.includes(k)) this.grow(k, rec); this.later = () => { for (const [k, rec] of list) if (away.includes(k)) this.grow(k, rec); };
    const s = this.low ? 512 : 1024; this.shade = new THREE.WebGLRenderTarget(s, s, { depthTexture: new THREE.DepthTexture(s, s, THREE.UnsignedIntType) }); this.shade.depthTexture!.minFilter = this.shade.depthTexture!.magFilter = THREE.NearestFilter;
    this.post.lamp = { mist: M.beamMaterial(sh, { uDepth: { value: null }, uInv: { value: new THREE.Matrix4() }, uEye: { value: new THREE.Vector3() } }), on: false, at: this.torch.pos, glare: new THREE.Vector3() };
  }
  private uB!: THREE.IUniform; private landM!: THREE.Material; private tiles = new Map<string, { b: THREE.Box3; fine?: THREE.Mesh; coarse?: THREE.Mesh }>(); // the land in squares, each in a fine and a coarse form
  private squares(lot: Lot) {
    for (const [k, p] of lot) {
      const o = this.put(p.geometry, this.landM, p.node, .4); o.frustumCulled = true; if (k === 'terrain.camp') { o.layers.enable(1); continue; }
      const id = k.split('.')[1], t = this.tiles.get(id) ?? { b: new THREE.Box3() }; this.tiles.set(id, t); t.b.union(new THREE.Box3().setFromBufferAttribute(p.geometry.attributes.position as THREE.BufferAttribute).applyMatrix4(p.node.matrixWorld)); t[k.endsWith('.ver') ? 'coarse' : 'fine'] = o;
    }
  }
  private beach: THREE.Object3D[] = []; private evening_!: THREE.Object3D; private peaks?: THREE.Object3D; private later = () => {}; private wide?: Lot; private plants!: Lot; private near!: Lot;
  private put = (g: THREE.BufferGeometry, m: THREE.Material, node?: THREE.Object3D, order = 0) => { const o = new THREE.Mesh(g, m); if (node) { o.matrixAutoUpdate = false; o.matrix.copy(node.matrixWorld); } o.renderOrder = order; o.frustumCulled = false; this.scene.add(o); return o; };

  /** plants of one kind, from the finest form to the simplest; distances are in heights of the plant itself */
  private grow(kind: string, rec: Uint16Array) {
    const sh = this.sh, tex = (n: string) => this.tex.get(n)!;
    // [dark, light] greens per kind
    const green: Record<string, [number[], number[]]> = { king: [[.235, .29, .075], [.64, .61, .15]], spar: [[.19, .25, .085], [.54, .54, .16]], broad: [[.235, .285, .070], [.645, .615, .145]], wide: [[.205, .26, .072], [.57, .56, .145]], round: [[.175, .235, .078], [.48, .50, .145]], conifer: [[.17, .225, .085], [.43, .465, .15]], acacia: [[.28, .36, .11], [.58, .62, .19]], palm: [[.28, .50, .14], [.62, .76, .24]], blossom: [[.30, .36, .14], [.54, .56, .20]], shrub: [[.255, .30, .075], [.64, .61, .155]],
      tall: [[.15, .235, .085], [.47, .52, .145]], fern: [[.20, .36, .10], [.52, .63, .18]], shrubN: [[.19, .29, .085], [.53, .59, .155]], bloomN: [[.24, .36, .12], [.50, .58, .19]], tuft: [[.30, .44, .12], [.68, .70, .22]], twig: [[.14, .24, .065], [.33, .43, .115]] };
    const camp = ['tall', 'fern', 'shrubN', 'bloomN', 'tuft', 'twig'].includes(kind);
    const forms = (name: string): Form[] => (['leaf', 'wood', 'stone'] as const).flatMap(part => {
      const p = this.plants.get(`${name}.${part}`) ?? this.wide?.get(`${name}.${part}`) ?? this.near.get(`${name}.${part}`); if (!p) return [];
      const m = part === 'leaf' ? M.leafMaterial(sh, tex('blad.webp'), ...green[kind], ROND(name) ? { rond: ROND(name), gloss: .02, hour: kind === 'king' ? 1 : undefined } : camp ? { gloss: kind === 'twig' ? .10 : .06 } : kind === 'king' ? { hour: 1 } : {}) : part === 'stone' ? M.rockMaterial(sh, tex('steen.webp')) : camp ? M.barkMaterial(sh, tex('schors.webp'), [.19, .125, .08], [.60, .44, .28]) : M.barkMaterial(sh, tex('schors.webp'), kind === 'dead' ? [.20, .135, .09] : ROND(name) ? [.17, .095, .05] : [.22, .15, .10], kind === 'dead' ? [.60, .43, .28] : ROND(name) ? [.50, .295, .155] : [.56, .41, .27], 1.1, kind === 'king' ? 1 : 0);
      if (part === 'leaf' && ROND(name)) m.uniforms.uLeaf = sh.uPluk; m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; return [{ geometry: p.geometry, matrix: p.node.matrixWorld, material: m }];
    });
    const plan: Record<string, [[number, string][], number?]> = {
      king: [[[0, 'king'], [7, 'kingL']]], broad: [[[0, 'broadN'], [3.2, 'broad'], [13, 'broadL']]], wide: [[[0, 'wideN'], [3.2, 'wide'], [13, 'wideL']]], conifer: [[[0, 'coniferN'], [3.2, 'conifer'], [14, 'coniferL']]], round: [[[0, 'round'], [13, 'roundL']]], blossom: [[[0, 'blossom'], [13, 'blossomL']]],
      shrub: [[[0, 'shrubN'], [7, 'shrub'], [24, 'shrubL']], 165], tall: [[[0, 'tall'], [3.2, 'tallL']]], fern: [[[0, 'fern']], 70], tuft: [[[0, 'tuft']], 62], shrubN: [[[0, 'shrubN'], [16, 'shrub']], 110], bloomN: [[[0, 'bloomN']], 90], twig: [[[0, 'twig']], 26], rock: [[[0, 'rock']], 160] };
    if (kind === 'acacia' || kind === 'dead') { for (const odd of [0, 1]) this.flock.add(Uint16Array.from([...rec].filter((_, i) => (i >> 3) % 2 === odd)), ['', 'L'].map((far, i) => ({ from: i * 8, name: kind + far, forms: forms(kind + (odd ? 'B' : '') + far) }))); return; }   // two of a kind
    const [lv, end] = plan[kind] ?? [[[0, kind]]]; this.flock.add(rec, lv.map(([from, n]): Level => ({ from, name: n as string, forms: forms(n as string) })), end);
  }

  /** what lies beyond the camp: fetched while the reader is still at the water */
  async loadRest() {
    const klif = veilig(this.texture('klif.webp', { repeat: true }).then(t => { this.sh.uKlif.value = t; this.sh.uKlifAan.value = 1; }), 4000); // asked for along with the rest
    const vlakte = veilig(fetch(this.base + 'vlakte.bin').then(r => { if (!r.ok) throw new Error('vlakte.bin ' + r.status); return r.arrayBuffer(); }).then(b => b.byteLength % 16 ? new ArrayBuffer(0) : b), 4000);
    const [wide, cloud, marks, land, meadow, leaf, , shore, peaks, crowns, palm, seeds, sown] = await Promise.all([this.lot('plants_far.glb'), this.texture('wolken.webp'), this.lot('landmarks.glb'), this.lot('land.glb'), this.lot('meadow.glb'), this.texture('weide.webp', { top: true }), this.texture('schors-oud.webp', { repeat: true }), this.lot('strand.glb'), this.lot('gletsjer.glb'), fetch(this.base + 'strand.bin').then(r => r.arrayBuffer()), this.texture('strand.webp', { top: true }), fetch(this.base + 'weide.bin').then(r => r.arrayBuffer()), fetch(this.base + 'weide.json').then(r => r.json() as Promise<Sown>)]), info = this.info, sh = this.sh, rock = this.tex.get('steen.webp')!, bark = this.tex.get('schors.webp')!, wood = this.tex.get('hout.webp')!, put = this.put;
    this.squares(land); this.wide = wide; this.later(); const at = (k: string) => info.places[k]; // place: birth second and foot
    const when: Record<string, [number, number]> = { boog: [3.6, 1.2], spar: [5.0, at('spruce')[2]], walvis: [1.5, -1] };
    for (const [key, p] of marks) {
      const [mat, place] = key.split('|'), [birth, ground] = when[place];
      const m = mat === 'glow' ? M.glowMaterial(sh, birth, ground) : M.solidMaterial(sh, mat === 'steen' ? 'stone' : mat === 'hout' ? 'wood' : mat === 'schors' ? 'bark' : 'skin',
        { tex: mat === 'steen' ? rock : mat === 'hout' ? wood : bark, a: mat === 'steen' ? [.36, .31, .28] : mat === 'hout' ? [.40, .24, .12] : mat === 'schors' ? [.20, .13, .08] : [.13, .16, .20], b: mat === 'steen' ? [.78, .70, .58] : mat === 'hout' ? [.80, .55, .30] : mat === 'schors' ? [.58, .41, .25] : [.40, .45, .48], birth, ground });
      if (m.uniforms.uvScale) m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1;
      put(p.geometry, m, p.node);
    }
    { const o = put(new THREE.PlaneGeometry(36, 17).rotateX(-Math.PI / 2), M.swampMaterial(sh), undefined, 2); o.position.set(-10.8, .74, -36.4); }
    await klif;
    this.clouds(cloud); this.meadow(meadow, leaf, new Uint16Array(seeds), sown);
    this.flock.add(new Uint16Array(crowns), [[0, 'shrub'], [14, 'shrubL']].map(([from, n]) => { const p = this.plants.get(`${n}.leaf`) ?? wide.get(`${n}.leaf`)!, m = M.leafMaterial(sh, this.tex.get('blad.webp')!, [.17, .20, .055], [.54, .53, .135], { rond: 1, gloss: .02 }); m.uniforms.uLeaf = sh.uPluk; m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; return { from: from as number, name: 'woud', forms: [{ geometry: p.geometry, matrix: p.node.matrixWorld, material: m }] }; }));
    { const p = this.near.get('tuft.leaf')!, m = M.leafMaterial(sh, this.tex.get('blad.webp')!, [.46, .40, .12], [.98, .78, .30], { gloss: .03 }); m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1;
      this.flock.add(new Uint16Array((await vlakte ?? new ArrayBuffer(0)) as ArrayBuffer), [{ from: 0, name: 'halm.vlakte', forms: [{ geometry: p.geometry, matrix: p.node.matrixWorld, material: m }] }], 62); }
    for (const [, p] of peaks) { const m = M.peakMaterial(sh, rock); m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; this.peaks = put(p.geometry, m, p.node); this.peaks.visible = false; }
    for (const [k, p] of shore) { // the beach across from Tualu, only when the reader is near it
      const m = k === 'groen' ? M.shoreMaterial(sh, 'leaf', palm) : k === 'verf' ? M.shoreMaterial(sh, 'paint') : M.solidMaterial(sh, 'stone', { tex: rock, a: [.64, .35, .18], b: [1.28, .82, .50], birth: 0, ground: 0 });
      if (m.uniforms.uvScale) m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; const o = put(p.geometry, m, p.node); o.visible = false; this.beach.push(o);
    }
    // light that falls through the clouds over the far country
    this.quads([[-60, 430], [30, 520], [110, 470], [215, 560], [330, 500]].map(([x, l], i) => [x, -6, -430 - i * 22, l, 26 + i * 9, 0, .13 + i * .19, 0]), M.airMaterial(sh, 'ray'), 5);
  }

  /** the grass and flowers of Borealis, and the Koningsboom as the night illustration paints it from close by */
  private meadow(lot: Lot, leaf: THREE.Texture, all: Uint16Array, o: Sown) {
    const sh = this.sh, bark = this.tex.get('schors-oud.webp')!, land = { value: this.tex.get('land-kleur.webp')! }; for (const [k, v] of [['uGlow', o.glow], ['uWay', o.way], ['uAlong', o.along], ['uLast', o.last], ['uPool', o.pool]] as const) (sh[k].value as THREE.Vector3).set(...(v as [number, number, number])); this.pool.set(...(o.pool as [number, number, number]));
    const form = (n: string, material: THREE.ShaderMaterial): Form => { const p = lot.get(n)!; material.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; return { geometry: p.geometry, matrix: p.node.matrixWorld, material }; }, rec = (k: string) => all.subarray(o.plants[k][0] * 8, (o.plants[k][0] + o.plants[k][1]) * 8), M_ = (k: 'grass' | 'flower' | 'strap' | 'moss') => M.meadowMaterial(sh, leaf, land, this.uB, k);
    this.flock.add(rec('gras'), [{ from: 0, name: 'gras', forms: [form('gras.leaf', M_('grass'))] }, { from: 13, name: 'grasL', forms: [form('grasL.leaf', M_('grass'))] }], 52); this.flock.add(rec('halm'), [{ from: 0, name: 'halm', forms: [form('halm.leaf', M_('grass'))] }, { from: 60, name: 'halmL', forms: [form('halmL.leaf', M_('grass'))] }], 190);
    this.flock.add(rec('viool'), [{ from: 0, name: 'viool', forms: [form('viool.leaf', M_('flower'))] }], 160); this.flock.add(rec('geel'), [{ from: 0, name: 'viool.geel', forms: [form('geel.leaf', M_('flower'))] }], 110); this.flock.add(rec('mos'), [{ from: 0, name: 'halm.mos', forms: [form('mos.leaf', M_('moss'))] }], 110); this.flock.add(rec('lelie'), [{ from: 0, name: 'lelie', forms: [form('lelie.leaf', M_('strap'))] }], 60);
    this.flock.add(rec('nacht'), [{ from: 0, name: 'nacht', forms: [form('nacht.leaf', M.leafMaterial(sh, leaf, [.24, .26, .08], [.74, .72, .20], { hour: 2 })), form('nacht.wood', M.barkMaterial(sh, bark, [.25, .20, .18], [.68, .55, .46], 1.1, 2))] }]);
  }

  /** the camp arrives later, while the reader is still looking at the land */
  async loadCamp() {
    const sh = this.sh, [kamp, buf, lot, flags, board] = await Promise.all([fetch(this.base + 'kamp.json').then(r => r.json() as Promise<{ plants: Record<string, [number, number]>; fire: number[] }>), fetch(this.base + 'kamp.bin').then(r => r.arrayBuffer()), this.lot('camp.glb'), this.texture('vaandels.webp'), this.texture('bord.webp'), this.texture('hout.webp', { repeat: true })]);
    const tex = (n: string) => this.tex.get(n)!, birth = 6.2, ground = .45, [cx, cy, cz] = this.info.camp;
    const S = (kind: M.Kind, a: number[], b?: number[], t?: THREE.Texture) => M.solidMaterial(sh, kind, { tex: t, a, b, birth, ground, dapple: true });
    const mats: Record<string, THREE.ShaderMaterial> = {
      wood: S('wood', [.36, .215, .11], [.82, .57, .33], tex('hout.webp')), rope: S('rope', [.52, .37, .20], [.92, .76, .52]), steen: S('stone', [.25, .255, .27], [.66, .65, .62], tex('steen.webp')), schors: S('bark', [.20, .13, .08], [.58, .41, .25], tex('schors.webp')),
      rood: S('paint', [.84, .24, .11]), geel: S('paint', [.95, .66, .12]), blauw: S('paint', [.10, .46, .76]), donker: S('paint', [.05, .03, .03]), metal: S('metal', [.13, .095, .07]), doek: S('cloth', [.74, .17, .13], [.88, .30, .18]), zeil: S('cloth', [1.0, .84, .60], [.90, .70, .46]),
      vaan: S('flag', [1, 1, 1], undefined, flags), bord: S('flag', [1, 1, 1], undefined, board), glow: M.glowMaterial(sh, birth, ground), val: M.fallMaterial(sh, 1.25) };
    const group = new THREE.Group();
    for (const [k, p] of lot) { const o = new THREE.Mesh(p.geometry, mats[k]); if (mats[k].uniforms.uvScale) mats[k].uniforms.uvScale.value = p.node.userData.uvScale ?? 1; o.matrixAutoUpdate = false; o.matrix.copy(p.node.matrixWorld); o.frustumCulled = false; o.renderOrder = k === 'val' ? 4 : 0; if (k !== 'val') o.layers.enable(1); if (['rope', 'metal', 'bord', 'donker'].includes(k)) this.campOnly.push(o); group.add(o); }
    this.scene.add(group);
    const all = new Uint16Array(buf); for (const [k, [first, count]] of Object.entries(kamp.plants)) this.grow(k, all.subarray(first * 8, (first + count) * 8));
    // lamps light their surroundings
    (sh.uLamp.value as THREE.Vector3[]).forEach((l, i) => l.set(...([[cx - 5.15, 3.05, cz - .55], [cx - 5.0, 4.6, cz - 5.0], [cx + 3.9, 6.3, cz - 6.2], [kamp.fire[0], kamp.fire[1] + .5, kamp.fire[2]]][i] as [number, number, number])));
    // air: light between the trunks, spray, fire, dust in the sun
    const rnd = (() => { let s = 9; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
    const air = (...a: Parameters<World['quads']>) => this.campOnly.push(this.quads(...a));
    air(Array.from({ length: 11 }, (_, i) => [cx - 9 + i * 1.9 + rnd(), .4, cz - 8.5 + rnd() * 7, 17, 1.3 + rnd() * 1.6, 0, rnd(), 0]), M.airMaterial(sh, 'shaft'), 8);
    air(Array.from({ length: 34 }, (_, i) => [cx + (rnd() - .5) * 2.6, i % 3 ? cy : 2.0, cz + (i % 3 ? -4.4 : -6.2), .55 + rnd() * .5, 0, .28 + rnd() * .3, rnd(), .9 + rnd() * .7]), M.airMaterial(sh, 'spray'), 9);
    air(Array.from({ length: 16 }, () => [kamp.fire[0], kamp.fire[1] + .12, kamp.fire[2], .34, 0, .8 + rnd() * .6, rnd(), 0]), M.airMaterial(sh, 'flame'), 9);
    air(Array.from({ length: this.low ? 30 : 64 }, () => [cx - 7 + rnd() * 12, .9 + rnd() * 3.6, cz - 4 + rnd() * 8, .035 + rnd() * .035, 0, 0, rnd(), 0]), M.airMaterial(sh, 'mote'), 9);
    // one mirror image of the wood, taken from the middle of the pool
    const rt = new THREE.WebGLCubeRenderTarget(this.low ? 192 : 320, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), eye = new THREE.CubeCamera(.3, 2500, rt); eye.position.set(cx, cy + .15, cz);
    if (this.disposed) return; const keep = [sh.uE.value, sh.uSky.value, sh.uIn.value, sh.uNight.value, sh.uTI.value], sun = (sh.uSunC.value as THREE.Vector3).clone(); sh.uE.value = EMERGE; sh.uSky.value = 1; sh.uIn.value = 1; sh.uNight.value = 0; sh.uTI.value = 0; (sh.uSunC.value as THREE.Vector3).set(3.55, 2.50, 1.28);
    const wide = new THREE.PerspectiveCamera(178, 1, .3, 2500); wide.position.copy(eye.position); wide.lookAt(cx, cy + 4, cz); wide.updateMatrixWorld(); this.flock.update(wide, .6);
    eye.update(this.gl, this.scene); [sh.uE.value, sh.uSky.value, sh.uIn.value, sh.uNight.value, sh.uTI.value] = keep; (sh.uSunC.value as THREE.Vector3).copy(sun);
    const g = new THREE.CircleGeometry(1, 56).rotateX(-Math.PI / 2), pa = g.attributes.position, col = new Float32Array(pa.count * 4); for (let i = 0; i < pa.count; i++) col[i * 4] = i ? 1 : 0; g.setAttribute('color', new THREE.BufferAttribute(col, 4)); g.scale(5.7, 1, 4.2); g.translate(cx, cy, cz);
    const pool = new THREE.Mesh(g, M.poolMaterial(sh, rt.texture, new THREE.Vector2(cx + .1, cz - 4.45))); pool.renderOrder = 3; pool.frustumCulled = false; this.scene.add(pool);
    this.campReady = true;
  }

  /** the country beyond the map: a plain, and three ranges that lose themselves in the light */
  private horizon() {
    const pos: number[] = [], idx: number[] = [];
    const n = (x: number, s: number) => { let t = 0, a = 1; for (let o = 0; o < 6; o++) { const q = x * s * 2 ** o + o * 7.3, i = Math.floor(q), f = q - i, h = (k: number) => { const z = Math.sin(k * 127.1 + o * 311.7) * 43758.5453; return z - Math.floor(z); }; t += a * (1 - Math.abs(lerp(h(i), h(i + 1), f * f * (3 - 2 * f)) * 2 - 1)); a *= .52; } return t / 2; };
    for (const [r0, h, seed, depth] of [[330, 24, 1, 130], [600, 62, 9, 210], [960, 120, 4, 300]]) {
      const base = pos.length / 3, W = this.low ? 420 : 560, R = 8;
      for (let i = 0; i <= W; i++) { const a = lerp(-1.25, 1.75, i / W); // radians from north, towards the east
        for (let j = 0; j < R; j++) { const q = j / (R - 1), r = r0 + depth * q + 10 * Math.sin(i * .28 + j * 2); const crest = Math.sin(Math.PI * Math.min(1, q * 1.15)); const edge = clamp((a + 1.25) * 3) * clamp((1.75 - a) * 4) * (1 - .62 * Math.exp(-(((a + .06) / .11) ** 2))); // lower where the last light of Borealis lies
          pos.push(Math.sin(a) * r, -1 + edge * h * crest * (Math.max(0, n(a * 6 + seed * 3 + j * .065, 1.3)) ** 1.6 * 1.25), -Math.cos(a) * r + 40); } }
      for (let i = 0; i < W; i++) for (let j = 0; j < R - 1; j++) { const k = base + i * R + j; idx.push(k, k + R, k + 1, k + 1, k + R, k + R + 1); }
    }
    // the plain that carries them
    const b = pos.length / 3; pos.push(-148, 1.0, -163, 148, 1.0, -163, 1100, 1.0, -1300, -900, 1.0, -1300, 148, 1.0, 22, 1100, 1.0, 20); idx.push(b, b + 1, b + 2, b, b + 2, b + 3, b + 1, b + 4, b + 5, b + 1, b + 5, b + 2);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    return g;
  }

  quads(rows: number[][], m: THREE.Material, order: number) {
    const q = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv);
    g.setAttribute('i0', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(0, 4))), 4)); g.setAttribute('i1', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(4, 8))), 4)); g.instanceCount = rows.length;
    const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; this.scene.add(o); return o;
  }
  private clouds(tex: THREE.Texture) {
    // far to near; x, y, z, size, shape, -, mirror, drift
    const c = [[-620, 190, -1050, 620, .9], [-60, 210, -1200, 660, .1], [520, 200, -1100, 640, .4], [1050, 200, -800, 620, .7], [-330, 120, -760, 330, .1], [210, 128, -820, 350, .9], [640, 120, -640, 330, .3], [-470, 84, -520, 210, .6], [-40, 92, -640, 200, .4], [380, 92, -560, 220, .1], [-250, 58, -300, 120, .9], [330, 70, -300, 130, .4], [-225, 46, -120, 86, .1], [205, 44, -110, 70, .9],
      [-96, 24, 34, 34, .9], [104, 30, 30, 46, .1], [62, 9, 92, 40, .9], [88, 12, 78, 46, .1], [-150, 20, 60, 60, .4]];
    this.quads(c.map((q, i) => [...q.slice(0, 5), 0, i % 2, .4 + (i % 3) * .3]), M.puffMaterial(this.sh, tex, false), 6);
    // the evening clouds over Tualu, where the painting has them: pixel, pixel, size of a 1536 by 1024 picture, seen from the beach
    const E = [[1085, 100, 95], [1040, 165, 110], [985, 225, 115], [925, 268, 95], [862, 300, 62], [1120, 195, 115], [1180, 190, 85], [1190, 240, 95], [815, 318, 42], [1290, 235, 70], [1230, 288, 70], [1350, 275, 80], [1165, 312, 55], [1100, 332, 38], [1420, 262, 55], [455, 245, 60], [430, 300, 85], [505, 310, 80], [375, 325, 80], [545, 355, 65], [605, 378, 52], [675, 388, 42], [310, 345, 70], [600, 430, 52], [685, 448, 42], [520, 440, 42], [940, 382, 36], [1005, 370, 38], [880, 396, 26], [700, 262, 34], [760, 274, 24], [670, 225, 40], [955, 42, 30], [1010, 22, 26], [1400, 402, 62], [1490, 390, 56], [1330, 412, 42], [1600, 330, 90], [1760, 260, 110], [-80, 300, 120], [90, 380, 90]], [f, g] = [-.2756, .9613], w = .9326;
    this.evening_ = this.quads(E.map(([x, y, r], i) => { const a = (x / 1536 - .5) * w * 1.5, D = 380; return [-39.23 + (f - g * a) * D, .85 + (.482 - y / 1024) * w * D, 23.01 + (g + f * a) * D, r * (r > 70 ? 3.6 : 2.7) * w / 1024 * D, [.1, .4, .7, .9][(i * 7) % 4], 0, (i * 3) % 2, .05]; }), M.puffMaterial(this.sh, tex, false, true), 5); this.evening_.visible = false;
    // the mist that gives the Nevelwouden their name, where the map draws it
    this.quads([[-118, 7, -92, 30, .1], [-96, 8, -84, 34, .9], [-74, 9, -96, 30, .4], [-52, 9, -88, 32, .7], [-88, 9, -112, 36, .1], [-60, 10, -116, 34, .9], [-112, 5, -70, 26, .4], [-36, 10, -104, 26, .1]].map((q, i) => [...q.slice(0, 3), q[3] * 1.5, 0, 0, (i * .61) % 1, 1.1]), M.airMaterial(this.sh, 'mist'), 6);
    this.quads([[-66, 12, -82, 26], [-56, 12.5, -88, 30], [-74, 13, -94, 34], [-48, 11.5, -84, 24], [-63, 14, -104, 42], [-82, 12.5, -84, 32], [-44, 12.5, -96, 32], [-57, 9.5, -74, 20], [-70, 9.5, -73, 22], [-86, 15, -106, 48], [-38, 14, -110, 46], [-60, 17, -118, 60]].map((q, i) => [...q, 0, 0, (i * .37) % 1, 1]), M.airMaterial(this.sh, 'mist'), 6);
    const [vx, vy, vz] = this.info.places.volcano, n = 40;
    this.quads(Array.from({ length: n }, (_, i) => [vx, vy - .2, vz, 9, (i * .37) % 1, i / n, (i * .61) % 1, 0]), M.puffMaterial(this.sh, tex, true), 7);
  }

  resize(w: number, h: number, dpr: number, reshape = true) { this.gl.setPixelRatio(dpr); this.gl.setSize(w, h, false); this.cam.aspect = w / h; this.post.size(Math.max(8, Math.round(w * dpr)), Math.max(8, Math.round(h * dpr))); if (reshape) this.journey?.shape(w / h); }

  render(dt: number) {
    this.clock += dt; const e = this.emerge * EMERGE, u = this.sh, { pos, tgt, fov, roll } = this.pose, c = this.cam, n = this.night, k = this.info.camp;
    // under the trees of the camp the light is green and close; above them it is the open air
    const inside = (1 - smoother((Math.hypot(pos.x - k[0], (pos.z - k[2]) * 1.15) - 15) / 24)) * (1 - smoother((pos.y - 5.5) / 9)) * (this.emerge < 1 ? 0 : 1) * (1 - this.dusk);
    u.uTime.value = this.clock; u.uE.value = e; u.uSky.value = smoother((e - 2.6) / 4.2) * (1 - this.paper); u.uIn.value = inside; u.uNight.value = n; u.uDusk.value = this.dusk * (1 - n); u.uPlain.value = this.plain; if (this.pool.z) { const t = this.cam.aspect < .9; (u.uPool.value as THREE.Vector3).set(...(t ? [this.pool.x + .2, this.pool.y + .4, this.pool.z * 1.35] : this.pool.toArray()) as [number, number, number]); } // a tall screen looks from farther back
    (u.uSun.value as THREE.Vector3).copy(this.noon).lerp(this.evening, this.dusk).normalize(); // at Tualu the sun stands low over the sea
    (u.uSunC.value as THREE.Vector3).set(3.55, 2.50, 1.28).lerp(new THREE.Vector3(2.9, 1.25, .62), this.dusk).lerp(new THREE.Vector3(.50, .30, .34).lerp(new THREE.Vector3(.040, .105, .170), inside), n).lerp(new THREE.Vector3(.055, .065, .14), this.plain);
    c.position.copy(pos); c.up.set(0, 1, 0); c.lookAt(tgt); if (roll) c.rotateZ(roll);
    c.fov = fov; c.near = pos.y > 22 ? 1 : .07; c.updateProjectionMatrix(); c.updateMatrixWorld();
    const far = Math.hypot(pos.x - k[0], pos.y - k[1], pos.z - k[2]) > 62; for (const o of this.campOnly) o.visible = !far;
    if (this.peaks) this.peaks.visible = this.emerge === 1 && this.plain < .01 && Math.hypot(pos.x + 60, pos.y - 8, pos.z + 48) < 56; if (this.evening_) this.evening_.visible = this.dusk > .01; for (const o of this.beach) o.visible = this.emerge === 1 && Math.hypot(pos.x + 39.2, pos.y, pos.z - 23) < 40 && this.dusk > .01; for (const t of this.tiles.values()) { const far = t.b.distanceToPoint(pos) > (this.low ? 34 : 52); if (t.fine) t.fine.visible = !far || !t.coarse; if (t.coarse) t.coarse.visible = far || !t.fine; }
    // During the close-up of the physical map keep its original artwork unobstructed.
    // Restore every plant as soon as the terrain starts rising.
    this.flock.group.visible = !this.mapFocus;
    this.flock.hide = new Set([...(this.plain > .995 ? ['king', 'kingL', 'halm.vlakte'] : []), ...(this.plain < .005 ? ['nacht'] : []), ...(this.dusk < .01 ? ['woud'] : [])]); this.flock.update(c, (this.low ? .55 : .58) * (1 - .35 * n * inside), 1 - .5 * inside); this.shine(); // inside the wood the far undergrowth is out of sight
    this.post.draw(this.scene, c, u.uSky.value as number, u.uSun.value as THREE.Vector3, lerp(.06, .22, inside) * (1 - n) * (1 - .9 * this.dusk), this.clock);
  }
  /** the surface that the last drawn picture shows at a point (0..1 from the top left); null for the sky */
  surface(x: number, y: number) { const { width: w, height: h } = this.post.main; x = (Math.floor(x * w) + .5) / w; y = 1 - (Math.floor((1 - y) * h) + .5) / h; const d = this.post.depthAt(x, 1 - y); return d > .999999 ? null : new THREE.Vector3(x * 2 - 1, 1 - y * 2, d * 2 - 1).unproject(this.cam); }
  /** the torch's own view of the scene tells what it can reach */
  private shine() {
    const t = this.torch, u = this.sh, l = this.post.lamp!; l.on = t.on && t.power > .001; u.uTI.value = l.on ? t.power : 0; if (!l.on) { u.uTS.value = this.blank; return; }
    const e = this.eye; e.position.copy(t.pos); e.up.set(0, 1, 0); e.lookAt(t.pos.clone().add(t.dir)); e.updateMatrixWorld(); (u.uTM.value as THREE.Matrix4).multiplyMatrices(e.projectionMatrix, e.matrixWorldInverse);
    u.uTS.value = this.blank; u.uPass.value = 1; this.gl.autoClear = true; this.gl.setRenderTarget(this.shade); this.gl.render(this.scene, e); this.gl.setRenderTarget(null); u.uPass.value = 0; u.uTS.value = this.shade.depthTexture;
    // light that falls into the eye itself, by the same cone and the same falloff as on everything else
    const d = this.cam.position.clone().sub(t.pos), r = d.length(), a = d.dot(t.dir) / r, sm = THREE.MathUtils.smoothstep; const E = 1.15 * t.power * (sm(a, .848, .985) * .62 + sm(a, .962, .998) * .9) / (r * r + .5), g = .72 * (1 - Math.exp(-E * .075));
    const face = -d.dot(this.cam.getWorldDirection(new THREE.Vector3())) / r; l.glare.set(1, .74, .40).multiplyScalar(g * sm(face, -.98, .55)); // fades as the lamp slides out of view, over the reader's head
  }
  private disposed = false;
  dispose() { this.disposed = true; this.scene.traverse(o => { const m = o as THREE.Mesh; if (m.isMesh) { m.geometry.dispose(); (m.material as THREE.Material).dispose(); } }); this.tex.forEach(t => t.dispose()); this.shade?.dispose(); this.post.free(); this.gl.dispose(); }
}

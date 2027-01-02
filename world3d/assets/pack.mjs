// Turns the authored arrays into compact GLB files: quantised attributes, EXT_meshopt_compression, no textures inside.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
const here = path.dirname(fileURLToPath(import.meta.url));
const work = path.join(here, '../.work'), out = path.join(here, '../../source/public/assets/wereld');
fs.mkdirSync(out, { recursive: true });
await MeshoptEncoder.ready; await MeshoptSimplifier.ready;

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

class Glb {
  constructor() { this.chunks = []; this.len = 0; this.fallback = 0; this.j = { asset: { version: '2.0', generator: 'SOUL world3d', copyright: 'SOUL' }, extensionsUsed: ['KHR_mesh_quantization', 'EXT_meshopt_compression'], extensionsRequired: ['KHR_mesh_quantization', 'EXT_meshopt_compression'], scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], accessors: [], bufferViews: [], buffers: [] }; }
  view(bytes, count, stride, mode, target) {
    const enc = MeshoptEncoder.encodeGltfBuffer(new Uint8Array(bytes.buffer, bytes.byteOffset, bytes.byteLength), count, stride, mode, 0);
    const pad = (4 - (enc.length % 4)) % 4;
    const v = { buffer: 1, byteOffset: this.fallback, byteLength: count * stride, target, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: this.len, byteLength: enc.length, byteStride: stride, mode, count } } };
    if (mode === 'ATTRIBUTES') v.byteStride = stride;
    this.chunks.push(enc, new Uint8Array(pad)); this.len += enc.length + pad; this.fallback += (count * stride + 3) & ~3;
    return this.j.bufferViews.push(v) - 1;
  }
  acc(view, type, comp, count, extra = {}) { return this.j.accessors.push({ bufferView: view, componentType: comp, type, count, ...extra }) - 1; }
  /** p,n,t,c Float32Arrays, i Uint32Array; extra: {NAME: Float32Array 0..1} */
  mesh(name, { p, n, t, c, i, extra = {} }) {
    const count0 = p.length / 3;
    const [remap, count] = MeshoptEncoder.reorderMesh(i, true, true);   // rewrites i in place
    const mv = (src, w) => { const d = new Float32Array(count * w); for (let v = 0; v < count0; v++) { const q = remap[v]; if (q !== 0xffffffff) for (let k = 0; k < w; k++) d[q * w + k] = src[v * w + k]; } return d; };
    p = mv(p, 3); if (n) n = mv(n, 3); if (t) t = mv(t, 2); if (c) c = mv(c, 4);
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let v = 0; v < count; v++) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[v * 3 + k]); hi[k] = Math.max(hi[k], p[v * 3 + k]); }
    const mid = lo.map((a, k) => (a + hi[k]) / 2), half = Math.max(...lo.map((a, k) => (hi[k] - a) / 2), 1e-6);
    const attributes = {};
    const P = new Int16Array(count * 4); const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
    for (let v = 0; v < count; v++) for (let k = 0; k < 3; k++) { const q = Math.round((p[v * 3 + k] - mid[k]) / half * 32767); P[v * 4 + k] = q; mn[k] = Math.min(mn[k], q); mx[k] = Math.max(mx[k], q); }
    attributes.POSITION = this.acc(this.view(P, count, 8, 'ATTRIBUTES', 34962), 'VEC3', 5122, count, { normalized: true, min: mn, max: mx });
    if (n) { const N = new Int8Array(count * 4); for (let v = 0; v < count; v++) for (let k = 0; k < 3; k++) N[v * 4 + k] = Math.round(clamp(n[v * 3 + k], -1, 1) * 127); attributes.NORMAL = this.acc(this.view(N, count, 4, 'ATTRIBUTES', 34962), 'VEC3', 5120, count, { normalized: true }); }
    let uvScale = 1;
    if (t) { let m = 1; for (const q of t) m = Math.max(m, Math.abs(q)); uvScale = m > 1 ? m : 1; const T = new Int16Array(count * 2); for (let v = 0; v < count * 2; v++) T[v] = Math.round(t[v] / uvScale * 32767); attributes.TEXCOORD_0 = this.acc(this.view(T, count, 4, 'ATTRIBUTES', 34962), 'VEC2', 5122, count, { normalized: true }); }
    if (c) { const C = new Uint8Array(count * 4); for (let v = 0; v < count * 4; v++) C[v] = Math.round(clamp(c[v], 0, 1) * 255); attributes.COLOR_0 = this.acc(this.view(C, count, 4, 'ATTRIBUTES', 34962), 'VEC4', 5121, count, { normalized: true }); }
    for (const [k, a] of Object.entries(extra)) { const w = a.length / count0, b = mv(a, w), A = new Uint8Array(count * 4); for (let v = 0; v < count; v++) for (let q = 0; q < w; q++) A[v * 4 + q] = Math.round(clamp(b[v * w + q], 0, 1) * 255); attributes[k] = this.acc(this.view(A, count, 4, 'ATTRIBUTES', 34962), ['SCALAR', 'VEC2', 'VEC3', 'VEC4'][w - 1], 5121, count, { normalized: true }); }
    const short = count < 65536, I = short ? new Uint16Array(i) : i;
    const indices = this.acc(this.view(I, I.length, short ? 2 : 4, 'TRIANGLES', 34963), 'SCALAR', short ? 5123 : 5125, I.length);
    const mesh = this.j.meshes.push({ name, primitives: [{ attributes, indices }] }) - 1;
    this.j.scenes[0].nodes.push(this.j.nodes.push({ name, mesh, translation: mid, scale: [half, half, half], extras: { uvScale } }) - 1);
    return { count, tris: I.length / 3 };
  }
  write(file) {
    this.j.buffers = [{ byteLength: this.len }, { byteLength: this.fallback, extensions: { EXT_meshopt_compression: { fallback: true } } }];
    let js = Buffer.from(JSON.stringify(this.j)); js = Buffer.concat([js, Buffer.alloc((4 - js.length % 4) % 4, 0x20)]);
    const head = Buffer.alloc(20); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + js.length + 8 + this.len, 8); head.writeUInt32LE(js.length, 12); head.writeUInt32LE(0x4e4f534a, 16);
    const bh = Buffer.alloc(8); bh.writeUInt32LE(this.len, 0); bh.writeUInt32LE(0x004e4942, 4);
    fs.writeFileSync(path.join(out, file), Buffer.concat([head, js, bh, ...this.chunks.map(c => Buffer.from(c))]));
    console.log(file, (fs.statSync(path.join(out, file)).size / 1024).toFixed(0), 'KiB');
  }
}

function load(name) {
  const meta = JSON.parse(fs.readFileSync(path.join(work, name + '.json'))), b = fs.readFileSync(path.join(work, name + '.bin'));
  const ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), r = {};
  for (const [k, e] of Object.entries(meta)) { r[k] = {}; for (const a of 'pntc') r[k][a] = new Float32Array(ab, e[a][0], e[a][1]); r[k].i = new Uint32Array(ab.slice(e.i[0], e.i[0] + e.i[1] * 4)); }
  return r;
}
const has = n => fs.existsSync(path.join(work, n + '.json'));
const pick = process.argv.slice(2), want = n => !pick.length || pick.includes(n);

for (const n of ['plants', 'plants_near', 'water', 'landmarks', 'camp', 'things', 'meadow', 'strand', 'gletsjer']) if (want(n) && has(n)) {
  const g = new Glb(), away = new Glb(); let tris = 0;
  for (const [k, m] of Object.entries(load(n))) {
    const part = { steen: .32, 'steen|boog': .42 }[k];   // round stones keep their shape with far fewer faces
    if (part) { const [i] = MeshoptSimplifier.simplify(Uint32Array.from(m.i), Float32Array.from(m.p), 3, Math.floor(m.i.length * part / 3) * 3, .02, []); m.i = i; }
    tris += (n === 'plants' && /^(king|spar|acacia|dead)/.test(k) ? away : g).mesh(k, m).tris;
  }
  g.write(n + '.glb'); if (away.len) away.write('plants_far.glb'); console.log('  ', tris, 'triangles');
}

if (want('terrain')) {
  const M = JSON.parse(fs.readFileSync(path.join(work, 'terrain.json')));
  const H = new Float32Array(fs.readFileSync(path.join(work, 'terrain.f32')).buffer.slice(0)), W = M.n;
  const B = H.subarray(W * W);
  const px = i => M.x0 + (i + .5) * M.dx, pz = j => M.z0 + (j + .5) * M.dz;
  const pos = new Float32Array(W * W * 3), lock = new Uint8Array(W * W);
  for (let j = 0, k = 0; j < W; j++) for (let i = 0; i < W; i++, k++) { pos[k * 3] = px(i); pos[k * 3 + 1] = H[k]; pos[k * 3 + 2] = pz(j); }
  const near = [], squares = new Map(), N = 5;   // the land in squares; equal borders, so a fine square fits beside a coarse one
  for (let j = 0; j < W - 1; j++) for (let i = 0; i < W - 1; i++) {
    const a = j * W + i, b = a + 1, c = a + W, d = c + 1;
    if (Math.max(H[a], H[b], H[c], H[d]) < -1.7) continue;
    const inC = Math.hypot(px(i) - M.camp[0], pz(j) - M.camp[1]) < 21;
    const q = Math.floor(i / W * N) + N * Math.floor(j / W * N); (inC ? near : squares.get(q) ?? squares.set(q, []).get(q)).push(a, c, b, b, c, d);
  }
  const g = new Glb();
  const less = (idx, tris, name, flags) => { const [si] = MeshoptSimplifier.simplify(new Uint32Array(idx), pos, 3, Math.min(Math.round(tris) * 3, idx.length), 1, flags); g.mesh(name, { p: pos, i: new Uint32Array(si), extra: { _BIRTH: Float32Array.from(B, v => v / 8) } }); return si; };
  const rest = new Glb();   // squares far from the camp keep their coarse form until this second file is in
  less(near, 24000, 'terrain.camp', ['LockBorder']);
  // first the whole land at once, then cut: the squares share the corners along their borders
  const all = [...squares.values()].flat(), [land] = MeshoptSimplifier.simplify(new Uint32Array(all), pos, 3, 110000 * 3, 1, ['LockBorder']), cut = new Map(); let fine = 0, coarse = 0;
  for (let k = 0; k < land.length; k += 3) { const t = [land[k], land[k + 1], land[k + 2]], x = (t[0] % W + t[1] % W + t[2] % W) / 3, y = ((t[0] / W | 0) + (t[1] / W | 0) + (t[2] / W | 0)) / 3, q = Math.floor(x / W * N) + N * Math.floor(y / W * N); (cut.get(q) ?? cut.set(q, []).get(q)).push(...t); }
  for (const [q, idx] of cut) { fine += idx.length / 3; coarse += less(idx, idx.length / 3 * .34, `land.${q}.ver`, ['LockBorder']).length / 3; (Math.hypot(px((q % N + .5) * W / N) - M.camp[0], pz((Math.floor(q / N) + .5) * W / N) - M.camp[1]) < 48 ? g : rest).mesh(`land.${q}`, { p: pos, i: new Uint32Array(idx), extra: { _BIRTH: Float32Array.from(B, v => v / 8) } }); }
  console.log('land', land.length / 3, '->', fine, 'fine,', coarse, 'coarse, in', cut.size, 'squares');
  g.write('terrain.glb'); rest.write('land.glb');
}

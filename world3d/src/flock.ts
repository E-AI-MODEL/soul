import * as THREE from 'three';
/** Draws only the plants that can be seen, each at the detail its distance asks for.
 *  Plants stand in square plots; plots outside the view are skipped as a whole. */
export interface Form { geometry: THREE.BufferGeometry; matrix: THREE.Matrix4; material: THREE.ShaderMaterial }
/** from: nearest distance at which this form is used, in multiples of the plant's own height */
export interface Level { from: number; forms: Form[]; name?: string }
interface Plot { x: number; y: number; z: number; r: number; d: number; size: number; ids: Uint32Array }
interface Draw { mesh: THREE.Mesh; data: THREE.InstancedInterleavedBuffer; geo: THREE.InstancedBufferGeometry; tris: number }
interface Kind { rec: Uint16Array; plots: Plot[]; levels: { from: number; draws: Draw[]; n: number }[]; end: number }
const CELL = 22;

export class Flock {
  group = new THREE.Group(); private kinds: Kind[] = []; private frustum = new THREE.Frustum(); private m = new THREE.Matrix4(); private s = new THREE.Sphere(); private was = ''; drawn = 0; hide = new Set<string>(); // names of forms that are not there at this hour
  /** rec: eight numbers per plant, as written by surface.py; end: beyond this distance (in heights) it is too small to see */
  add(rec: Uint16Array, levels: Level[], end = 1e9, width = .8) {
    const n = rec.length / 8, cells = new Map<string, number[]>();
    for (let i = 0; i < n; i++) { const k = Math.floor((rec[i * 8] / 65535 * 400) / CELL) + ',' + Math.floor((rec[i * 8 + 2] / 65535 * 400) / CELL); (cells.get(k) ?? cells.set(k, []).get(k)!).push(i); }
    const plots = [...cells.values()].map(ids => {
      const b = new THREE.Box3(), v = new THREE.Vector3(); let size = 0;
      for (const i of ids) { const s = rec[i * 8 + 3] / 65535 * 16; size = Math.max(size, s); v.set(rec[i * 8] / 65535 * 400 - 200, rec[i * 8 + 1] / 65535 * 60 - 10, rec[i * 8 + 2] / 65535 * 400 - 200); b.expandByPoint(v); v.y += s; b.expandByPoint(v); }
      const q = b.getBoundingSphere(new THREE.Sphere()); return { x: q.center.x, y: q.center.y, z: q.center.z, r: q.radius + size * width, d: 0, size, ids: Uint32Array.from(ids) };
    });
    this.kinds.push({ rec, plots, end, levels: levels.map((l, rank) => ({ from: l.from, n: 0, draws: l.forms.map(f => {
      const geo = new THREE.InstancedBufferGeometry(); geo.index = f.geometry.index; for (const [k, a] of Object.entries(f.geometry.attributes)) geo.setAttribute(k, a);
      const data = new THREE.InstancedInterleavedBuffer(new Uint16Array(n * 8), 8); data.setUsage(THREE.DynamicDrawUsage);
      geo.setAttribute('i0', new THREE.InterleavedBufferAttribute(data, 4, 0, true)); geo.setAttribute('i1', new THREE.InterleavedBufferAttribute(data, 4, 4, true)); geo.instanceCount = 0;
      const mesh = new THREE.Mesh(geo, f.material); mesh.name = l.name ?? ''; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.matrix.copy(f.matrix); mesh.visible = false; mesh.renderOrder = -.3 + Math.min(rank, 2) * .1; if (!/^(?!tall).*L$|king|spar|acacia|dead|palm|blossom|rock|gras|halm|viool|lelie|nacht/.test(l.name ?? '')) mesh.layers.enable(1); /* far forms stand out of the torch's reach */ this.group.add(mesh);
      return { mesh, data, geo, tris: (geo.index?.count ?? 0) / 3 };
    }) })) });
    this.was = '';
  }
  /** detail: how soon the simpler forms take over (1 = as authored) */
  update(cam: THREE.PerspectiveCamera, detail = 1, reach = 1) {
    const p = cam.position, e = cam.matrixWorld.elements, key = [p.x, p.y, p.z].map(v => v.toFixed(2)).join() + [e[8], e[9], e[10], cam.fov, cam.aspect].map(v => v.toFixed(3)).join() + [...this.hide]; if (key === this.was) return; this.was = key;
    this.frustum.setFromProjectionMatrix(this.m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const zoom = detail * 50 / cam.fov; this.drawn = 0;
    for (const k of this.kinds) {
      for (const l of k.levels) l.n = 0;
      // near plots first: what they cover need not be painted
      for (const c of k.plots) c.d = Math.hypot(c.x - p.x, c.y - p.y, c.z - p.z); k.plots.sort((a, b) => a.d - b.d);
      for (const c of k.plots) {
        const d = c.d; this.s.center.set(c.x, c.y, c.z); this.s.radius = c.r; if (d - c.r > k.end * reach * c.size * zoom || !this.frustum.intersectsSphere(this.s)) continue;
        for (const i of c.ids) {
          const o = i * 8, r = k.rec, size = r[o + 3] / 65535 * 16, q = Math.hypot(r[o] / 65535 * 400 - 200 - p.x, r[o + 1] / 65535 * 60 - 10 + size * .5 - p.y, r[o + 2] / 65535 * 400 - 200 - p.z) / size / zoom; if (q > k.end * reach) continue;
          let L = 0; while (L + 1 < k.levels.length && q >= k.levels[L + 1].from) L++; const l = k.levels[L];
          for (const w of l.draws) (w.data.array as Uint16Array).set(r.subarray(o, o + 8), l.n * 8); l.n++;
        }
      }
      for (const l of k.levels) for (const w of l.draws) { w.mesh.visible = l.n > 0 && !this.hide.has(w.mesh.name); w.geo.instanceCount = l.n; if (w.mesh.visible) { w.data.clearUpdateRanges(); w.data.addUpdateRange(0, l.n * 8); w.data.needsUpdate = true; this.drawn += w.tris * l.n; } }
    }
  }
}

import * as THREE from 'three';
/* Camera journey. Arc-length path, centripetal Catmull-Rom and ease_io follow blueprintEAI houses/courtyard/film.py (MIT). */
const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smoother = (x: number) => { x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10); };
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export function easeIo(x: number, a = .3, b = .35) {
  x = clamp(x); const vm = 1 / (1 - a / 2 - b / 2);
  if (x < a) return vm * x * x / (2 * a);
  if (x < 1 - b) return vm * (a / 2 + (x - a));
  const y = 1 - x; return 1 - vm * y * y / (2 * b);
}

function catmull(pts: THREE.Vector3[], n = 40) {
  const P = [pts[0].clone().multiplyScalar(2).sub(pts[1]), ...pts, pts[pts.length - 1].clone().multiplyScalar(2).sub(pts[pts.length - 2])];
  const mix = (a: THREE.Vector3, b: THREE.Vector3, t0: number, t1: number, t: number) => a.clone().multiplyScalar((t1 - t) / (t1 - t0)).addScaledVector(b, (t - t0) / (t1 - t0));
  const out: THREE.Vector3[] = [];
  for (let i = 1; i < P.length - 2; i++) {
    const [p0, p1, p2, p3] = [P[i - 1], P[i], P[i + 1], P[i + 2]];
    const t0 = 0, t1 = t0 + Math.max(Math.sqrt(p1.distanceTo(p0)), 1e-4), t2 = t1 + Math.max(Math.sqrt(p2.distanceTo(p1)), 1e-4), t3 = t2 + Math.max(Math.sqrt(p3.distanceTo(p2)), 1e-4);
    for (let k = 0; k < n; k++) {
      const t = t1 + (t2 - t1) * k / n;
      const a1 = mix(p0, p1, t0, t1, t), a2 = mix(p1, p2, t1, t2, t), a3 = mix(p2, p3, t2, t3, t);
      out.push(mix(mix(a1, a2, t0, t2, t), mix(a2, a3, t1, t3, t), t1, t2, t));
    }
  }
  out.push(pts[pts.length - 1].clone());
  return out;
}

export class Path {
  p: THREE.Vector3[]; c = [0]; L = 0;
  constructor(pts: THREE.Vector3[]) { this.p = catmull(pts); for (let i = 1; i < this.p.length; i++) this.c.push(this.c[i - 1] + this.p[i].distanceTo(this.p[i - 1])); this.L = this.c[this.c.length - 1]; }
  at(s: number) {
    s = clamp(s, 0, this.L); let lo = 0, hi = this.c.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (this.c[m] <= s) lo = m; else hi = m; }
    const g = this.c[hi] - this.c[lo];
    return this.p[lo].clone().lerp(this.p[hi], g > 0 ? (s - this.c[lo]) / g : 0);
  }
}

export interface Shot { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll: number }
export const EMERGE = 9.5, FLIGHT = 10.5; // seconds
const HERO_POS = v(0, 100, 128), HERO_T = v(0, 0, 0);

/** All framing is a pure function of the stage (0 map, 1 world, 2 camp) and the screen shape, so it runs backwards exactly. */
export class Journey {
  camp: THREE.Vector3; fly!: Path; look!: Path; tall = 0; aspect = 1.5;
  over!: Shot; arrive!: Shot;
  constructor(camp: THREE.Vector3) { this.camp = camp; this.shape(1.5); }
  shape(aspect: number) {
    this.aspect = aspect; const t = this.tall = clamp((1.35 - aspect) / (1.35 - .5)), c = this.camp;
    const rel = (x: number, y: number, z: number) => v(c.x + x, c.y + y, c.z + z);
    this.over = { pos: v(lerp(-8, -24, t), lerp(51, 64, t), lerp(117, 122, t)), tgt: v(lerp(2, -16, t), lerp(2, 0, t), lerp(-18, 6, t)), fov: lerp(44, 54, t), roll: 0 };
    this.arrive = { pos: rel(-5.1, 1.42, 4.85), tgt: rel(lerp(-2.45, -1.0, t), lerp(1.95, 2.1, t), lerp(-4.6, -5.2, t)), fov: clamp(2 * THREE.MathUtils.radToDeg(Math.atan(.755 / aspect)), 52, 66), roll: 0 }; // sign and slides both stay in view
    const o = this.over.pos, a = this.arrive.pos;
    this.fly = new Path([o, v(lerp(o.x, c.x - 52, .55), 30, 74), rel(-43, 9, 14), rel(-28, 3.0, 6.2), rel(-20.5, 1.7, -.5), rel(-14, 1.45, -.9), rel(-9.6, 1.4, 1.0), rel(-6.9, 1.48, 3.4), a.clone()]);
    this.look = new Path([this.over.tgt, rel(-3, 2, -4), rel(-6, 1.9, .6), rel(-3.4, 1.6, 1.9), rel(0, 1.8, -.2), rel(1.6, 1.9, -2.4), rel(.6, 1.85, -4.0), this.arrive.tgt.clone()]);
  }
  /** fov that fits the whole painting on this screen */
  heroFov() { const tv = Math.tan(THREE.MathUtils.degToRad(17.5)); return 2 * THREE.MathUtils.radToDeg(Math.atan(Math.max(tv, tv * 1.5 / this.aspect))); }
  at(s: number): Shot {
    if (s <= 1) {
      const e = s * EMERGE, k = smoother((e - 1.5) / (EMERGE - 1.5)), o = this.over;
      // the height comes down first, the distance follows: the land tilts up into a horizon instead of sliding past
      const pos = HERO_POS.clone().lerp(o.pos, k); pos.y += 7 * Math.sin(Math.PI * k);
      return { pos, tgt: HERO_T.clone().lerp(o.tgt, smoother(k * 1.05)), fov: lerp(this.heroFov(), o.fov, k), roll: 0 };
    }
    const x = s - 1, q = easeIo(x, .34, .42);
    const ahead = clamp(q + .0);
    return { pos: this.fly.at(q * this.fly.L), tgt: this.look.at(Math.pow(ahead, .72) * this.look.L), fov: lerp(this.over.fov, this.arrive.fov, smoother(x * 1.15)), roll: .055 * Math.sin(Math.PI * clamp((x - .42) / .5)) };
  }
}

import * as THREE from 'three';
import { Path, type Shot, clamp, lerp, smoother } from './camera';
import { spot } from './spots';
import { separate } from './signs';
import type { World } from './world';
import type { Things } from './things';
/** Where the eye is at every place, and how one flies between them. */
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export interface Flight { time: number; at(k: number): Shot }
export interface Cue { off?: boolean; id: string; name: string; pos: THREE.Vector3; size: number; edge: number; x: number; y: number }

export class Route {
  aspect = 1.5; look = { yaw: 0, pitch: 0, zoom: 0 };
  constructor(public w: World, public t: Things) {}
  shape(aspect: number) { this.aspect = aspect; }
  shot(id: string): Shot {
    const s = spot(id)!, j = this.w.journey, tall = clamp((1.35 - this.aspect) / .85);
    if (id === 'kamp') return j.arrive; if (id === 'wereld') return j.over;
    if (s.kind === 'plek') { if (s.tall && tall > .5) return { pos: V(...(s.tall.eye as [number, number, number])), tgt: V(...(s.tall.aim as [number, number, number])), fov: s.tall.fov, roll: 0 }; const e = V(...(s.eye as [number, number, number])), a = V(...(s.aim as [number, number, number])); return { pos: e.addScaledVector(e.clone().sub(a).setY(2).normalize(), tall * (s.close ? 0 : 5)), tgt: a, fov: lerp(s.fov ?? 50, s.close ? 74 : 64, tall), roll: 0 }; }
    if (s.kind === 'prent') { const f = this.t.face(id, this.aspect, 1.26), d = .085 * this.t.art.get(id)!.h; f.pos.y -= d; f.tgt.y -= d; return f; }
    if (s.kind === 'boek') { const a = this.t.art.get('boek')!, k = lerp(.95, 1.5, tall), n = V(Math.sin(a.yaw), 0, Math.cos(a.yaw)); return { pos: a.pos.clone().addScaledVector(n, .62 * k).add(V(0, .95 * k, 0)), tgt: a.pos.clone().addScaledVector(n, .03), fov: 48, roll: 0 }; }
    return this.t.face(id, this.aspect, 1);
  }
  /** where the butterfly for a spot hovers, seen from another spot */
  private mark(id: string, from: string) {
    // Departure into space: an independent document, never a fake terrain destination.
    if(id==='zonnestelsel'){const s=this.shot(from),d=s.tgt.clone().sub(s.pos).normalize(),right=new THREE.Vector3().crossVectors(d,V(0,1,0)).normalize();return s.pos.clone().addScaledVector(d,5).addScaledVector(right,1.05);}
    if (from === 'wereld') return V(...(spot(id)!.fly as [number, number, number])); if(id==='borealis'){const p=spot(id)!.fly!;return V(p[0],p[1],p[2]);} if(id==='heelal'){const s=this.shot(from),d=s.tgt.clone().sub(s.pos).normalize();return s.pos.clone().addScaledVector(d,5).add(V(0,2.0,0));} const c = this.w.journey.camp;
    if (id === 'wereld') return V(c.x - 2.4, c.y + 4.35, c.z - 3.2); // high between the trees: the way up
    const a = this.t.art.get(id)!; return a.tilt ? a.pos.clone().add(V(id === 'boek' ? -.34 : 0, id === 'boek' ? .66 : .42, -.1)) : a.pos.clone().add(V(0, (a.lift + a.h / 2) + .34 * a.scale, 0)).add(V(Math.sin(a.yaw), 0, Math.cos(a.yaw)).multiplyScalar(.3));
  }
  /** the same shot, looked around in */
  turned(s: Shot, k = 1): Shot {
    const l = this.look, d = s.tgt.clone().sub(s.pos), r = d.length(), yaw = Math.atan2(d.x, d.z) - l.yaw * k, p = clamp(Math.asin(d.y / r) + l.pitch * k, -1.25, 1.50);
    if (Math.abs(d.y / r) > .97) return s;
    return { pos: s.pos.clone(), tgt: s.pos.clone().add(V(Math.sin(yaw) * Math.cos(p), Math.sin(p), Math.cos(yaw) * Math.cos(p)).multiplyScalar(r)), fov: s.fov * (1 - .38 * l.zoom * k), roll: s.roll };
  }
  limits(id: string) { return ['borealis','heelal'].includes(id) ? { yaw: 3.2, pitch: 1.45 } : id === 'wereld' ? { yaw: .8, pitch: .28 } : spot(id)!.kind === 'plek' ? { yaw: id === 'kamp' ? 3.4 : 1.2, pitch: .5 } : { yaw: .12, pitch: .08 }; }
  flight(from: Shot, to: Shot, a: string, b: string): Flight {
    const d = from.pos.distanceTo(to.pos), c = this.w.journey.camp, out = [V(c.x - 3.0, c.y + 2.7, c.z + 6.7), V(c.x - 4.2, c.y + 8.5, c.z + 13)], inCamp = (id: string) => id === 'kamp' || spot(id)!.up === 'kamp', via: THREE.Vector3[] = [];
    const atlas = a === 'wereld' || b === 'wereld';
    const near = atlas || d < 20 && inCamp(a) === inCamp(b);
    if (!near) {
      if (inCamp(a)) via.push(...out.map(p => p.clone())); const s = via.at(-1) ?? from.pos, e = inCamp(b) ? out[1] : to.pos, far = s.distanceTo(e), h = Math.max(s.y, e.y) + Math.min(16, far * .16);
      if (far > 14) for (const q of [.3, .7]) via.push(V(lerp(s.x, e.x, q), Math.max(lerp(s.y, e.y, q), Math.min(h, lerp(s.y, e.y, q) + far * .2)), lerp(s.z, e.z, q)));
      if (inCamp(b)) via.push(out[1].clone(), out[0].clone());
    }
    const path = new Path([from.pos, ...via, to.pos].filter((p, i, l) => !i || p.distanceTo(l[i - 1]) > 1e-3)), L = path.L, ang = (s: Shot) => { const v = s.tgt.clone().sub(s.pos), r = v.length(); return [Math.atan2(v.x, v.z), Math.asin(clamp(v.y / r, -1, 1)), r]; };
    const A = ang(from), B = ang(to); let dy = B[0] - A[0]; dy -= Math.round(dy / (2 * Math.PI)) * 2 * Math.PI;
    return { time: clamp(1.5 + Math.sqrt(L) * .42, 1.7, 6.8), at: k => {
      const q = smoother(k), t = smoother(clamp(k * 1.08)), yaw = A[0] + dy * t, p = lerp(A[1], B[1], t), pos = L > 1e-3 ? path.at(q * L) : to.pos.clone();
      // A world flight climbs once or descends once, rather than hopping over successive waypoint hills.
      if (atlas) { pos.x = lerp(from.pos.x, to.pos.x, q); pos.z = lerp(from.pos.z, to.pos.z, q); const altitude = to.pos.y > from.pos.y ? 1 - (1 - q) ** 2.8 : q ** 2.8; pos.y = lerp(from.pos.y, to.pos.y, altitude); }
      if (k >= 1) return to; return { pos, tgt: pos.clone().add(V(Math.sin(yaw) * Math.cos(p), Math.sin(p), Math.cos(yaw) * Math.cos(p)).multiplyScalar(lerp(A[2], B[2], t))), fov: lerp(from.fov, to.fov, t) + (atlas ? 0 : 6 * Math.sin(Math.PI * k) * clamp(L / 60)), roll: atlas ? 0 : lerp(from.roll, to.roll, t) - .014 * Math.sin(Math.PI * k) * clamp(dy, -1, 1) };
    } };
  }
  /** every way on from here, with its place on the screen; what lies out of view waits at the edge on that side */
  cues(id: string): Cue[] {
    const cam = this.w.cam, t = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)), px = clamp(.90 - .09 / cam.aspect, .70, .88), got: Cue[] = [];
    for (const to of spot(id)!.to) {
      let pos = this.mark(to, id), q = pos.clone().applyMatrix4(cam.matrixWorldInverse), x = q.x / (-q.z * t * cam.aspect), y = q.y / (-q.z * t), edge = 0; const d = q.length();
      if (q.z > -.2 || Math.abs(x) > px + .05 || y < -.80 || y > .84) {
        const ahead = q.z <= -.2; edge = (ahead ? x : q.x) >= 0 ? 1 : -1; x = ahead && Math.abs(x) <= px ? x : edge * px; y = clamp(ahead ? y : 0, -.42, .62); const busy = () => got.some(c => c.edge === edge && Math.abs(1 - 2 * c.y - y) < .19);
        const own = y; for (let i = 1; i < 10 && busy(); i++) y = clamp(own + (i % 2 ? .1 : -.1) * (i + i % 2), -.42, .62); // not on top of each other
        pos = V(x * 3 * t * cam.aspect, y * 3 * t, -3).applyMatrix4(cam.matrixWorld);
      }
      got.push({ id: to, name: spot(to)!.name, pos, edge, size: (edge ? 3 : d) * t * (edge ? .085 : id === 'wereld' ? .075 : .10) * clamp(cam.aspect, .62, 1), x: x * .5 + .5, y: .5 - y * .5 });
    }
    if (id === 'wereld') {
      const shown = separate(got, innerWidth, innerHeight);
      for (let i=0; i<got.length; i++) {
        const c=got[i], u=shown[i], depth=c.pos.clone().applyMatrix4(cam.matrixWorldInverse);
        depth.x += (u.x-c.x)*2*(-depth.z)*t*cam.aspect; depth.y -= (u.y-c.y)*2*(-depth.z)*t;
        c.pos=depth.applyMatrix4(cam.matrixWorld); c.x=u.x;c.y=u.y;
      }
    }
    return got;
  }
  /** how far to turn to look at the way on to `id` */
  toward(id: string, from: string) { const s = this.shot(from), a = s.tgt.clone().sub(s.pos), b = this.mark(id, from).sub(s.pos); let y = Math.atan2(a.x, a.z) - Math.atan2(b.x, b.z); y -= Math.round(y / (2 * Math.PI)) * 2 * Math.PI; const m = this.limits(from), t = THREE.MathUtils.degToRad(s.fov / 2), dp = Math.asin(b.y / b.length()) - Math.asin(a.y / a.length()); return { yaw: clamp(y, -m.yaw, m.yaw), pitch: Math.abs(dp) < t * .55 ? 0 : clamp(dp - Math.sign(dp) * t * .4, -m.pitch, m.pitch) }; }
  /** what is really seen at a point of the screen (0..1): a thing by its own mesh, or from above the place whose ground it is */
  pick(from: string, x: number, y: number) {
    const to = spot(from)!.to, p = this.w.surface(x, y); if (!p) return ''; if (from !== 'wereld') return this.t.at(p, to);
    let id = '', best = 1; if (p.y > .25) for (const k of to) { const f = spot(k)!.fly; if (!f?.[3]) continue; const d = Math.hypot(p.x - f[0], p.z - f[2]) / f[3]; if (d < best) { best = d; id = k; } } return id; // the sea belongs to no one
  }
  /** on a journey one butterfly flies ahead */
  lead(time: number, k: number) { const c = this.w.cam, t = Math.tan(THREE.MathUtils.degToRad(c.fov / 2)), a = Math.sin(Math.PI * clamp(k * 1.1)), p = V((.10 * Math.sin(time * .82) + .05) * 4 * t * Math.min(1, c.aspect), (-.14 + .055 * Math.sin(time * 1.14)) * 4 * t, -4 - 2 * k).applyMatrix4(c.matrixWorld); return a < .05 ? [] : [[p.x, p.y, p.z, .52 * t * a, Math.atan2(c.position.x - p.x, c.position.z - p.z) + .7, .3, a, 0]]; }
  rows(cues: Cue[], hot = '') { const p = this.w.cam.position; return cues.map((c, i) => [c.pos.x, c.pos.y, c.pos.z, c.size * (c.id === hot ? 1.3 : 1), Math.atan2(p.x - c.pos.x, p.z - c.pos.z), i * .37 + .11, 1, c.id === hot ? 1 : 0]); }
  /** tests and stills: one resting view */
  async still(k: string, v: string) {
    const w = this.w; if (k === 'kaart') { await this.t.show('kaart'); w.sh.uMap.value = this.t.art.get('kaart')!.m.uniforms.uTex.value; w.emerge = Number(v); w.paper = Number(v) < .02 ? 1 : 0; w.pose = w.journey.at(Number(v)); return []; }
    const [id, yaw = '0', pitch = '0'] = v.split(','), s = spot(id)!; w.night = s.night ?? 0; w.dusk = s.dusk ?? 0; w.plain = s.plain ?? 0; this.look = { yaw: +yaw, pitch: +pitch, zoom: 0 };
    for (const a of ['vrienden', 'otis', 'uliya', 'lio','stoffel']) await this.t.show(a); if (id === 'kaart') await this.t.show(id);
    for (const [a, o] of this.t.art) o.m.uniforms.uShow.value = a === id && s.kind !== 'boek' ? 1 : 0;
    w.torch.dir.set(.3, -.2, 1).normalize(); w.torch.pos.set(w.journey.camp.x - 5.51, w.journey.camp.y + 2.44, w.journey.camp.z + 6.44); this.t.hang(w.torch.dir, w.torch.pos);
    w.pose = this.turned(this.shot(id)); w.cam.position.copy(w.pose.pos); w.cam.up.set(0, 1, 0); w.cam.lookAt(w.pose.tgt); w.cam.fov = w.pose.fov; w.cam.updateProjectionMatrix(); w.cam.updateMatrixWorld(); const c = this.cues(id); this.t.butterflies(this.rows(c)); return c.map(({ id, x, y }) => ({ id, x: +x.toFixed(4), y: +y.toFixed(4) }));
  }
}

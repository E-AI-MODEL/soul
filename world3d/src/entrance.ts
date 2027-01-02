import * as THREE from 'three';
import { Path, type Shot, clamp, lerp, smoother } from './camera';
import type { World } from './world';
/** The way in. A torch hangs on a rope in the dark camp. Its beam wanders over trees, sign and water, turns to the reader,
 *  fills the view, and the reader is drawn forward past it while day breaks. Every frame is a function of the time t alone. */
const LENGTH = 9.2;
const TURN = [3.1, 4.9], PULL = [3.9, 8.9], DAWN = [5.5, 8.3]; // seconds: the torch turns, the reader moves, the day comes
const ease = (t: number, a: number, b: number) => smoother((t - a) / (b - a));

export class Entrance {
  static LENGTH = LENGTH;
  lamp: THREE.Vector3; private way!: Path; private pass!: Path; private hold!: THREE.Vector3; private end!: Shot; private c: THREE.Vector3; 
  constructor(private w: World) { this.c = w.journey.camp; this.lamp = this.rel(-5.51, 2.44, 6.44); this.shape(); }
  private rel = (x: number, y: number, z: number) => new THREE.Vector3(this.c.x + x, this.c.y + y, this.c.z + z);
  shape() {
    this.end = this.w.journey.arrive; const l = this.lamp;
    const approach = this.rel(-6.1, 1.78, 8.8);
    this.hold = l.clone().add(approach.clone().sub(l).normalize().multiplyScalar(.82));
    this.way = new Path([this.rel(-6.75, 1.62, 11.9), this.rel(-6.55, 1.64, 11.0), approach, this.hold.clone()]);
    this.pass = new Path([this.hold.clone(), new THREE.Vector3(l.x - .08, l.y - .44, l.z + .7), new THREE.Vector3(l.x + .06, l.y - .62, l.z - .1), this.end.pos.clone()]);
  }
  at(t: number) {
    const w = this.w, l = this.lamp, k = .22 * ease(t, .15, 3.9) + .78 * ease(t, PULL[0], 6.6), day = ease(t, DAWN[0], DAWN[1]);
    const past = t >= 6.6, pos = past ? this.pass.at(ease(t, 6.6, PULL[1]) * this.pass.L) : this.way.at(k * this.way.L);
    // the rope untwists: a slow turn with a little swing in it, then the lamp faces the reader and stays on them
    const a = pos.clone().sub(l), toMe = Math.atan2(a.x, a.z), full = toMe - 2 * Math.PI, lift = Math.asin(clamp(a.y / a.length(), -1, 1));
    // from the sign on the left, past the fall, to the slides on the right, and on around to the landing side
    const roam = lerp(-2.95, -4.15, smoother((t + .2) / 3.9)) + .05 * Math.sin(t * 1.9), turn = ease(t, TURN[0], TURN[1]);
    const yaw = lerp(roam, full, turn), pitch = lerp(.02 + .05 * Math.sin(t * .8 + .6), lift, turn);
    // once the reader has passed, the lamp keeps hanging where it pointed last
    w.torch.pos.copy(l); w.torch.dir.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).normalize();
    w.torch.power = lerp(115, 40, turn) * ease(t, .15, 1.3) * (1 - ease(t, 6.3, 7.25)); w.torch.on = t < 7.9; w.night = 1 - day;
    // Lock the light to the optical axis while it addresses the reader.
    // Only release the gaze as the lamp is dimming and the camera passes beneath it.
    const aimed = l.clone().add(new THREE.Vector3(lerp(.35, .0, turn), lerp(-.36, .0, turn), 0));
    const leave = ease(t, 6.6, 8.45);
    const gaze = l.clone().sub(this.hold).normalize().lerp(this.end.tgt.clone().sub(pos).normalize(), leave).normalize();
    const ahead = past ? pos.clone().addScaledVector(gaze, lerp(.82, this.end.tgt.distanceTo(pos), leave)) : aimed;
    w.pose = { pos, tgt: ahead, fov: lerp(54, this.end.fov, ease(t, 5.2, LENGTH)), roll: .02 * Math.sin(t * .7) * (1 - ease(t, 5, 7)) };
    return yaw;
  }
}

import * as THREE from 'three';
/** Bloom, sun rays and a warm film grade. Written for phones: small targets, few taps. */
const VS = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false;
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const mat = (fs: string, u: Record<string, unknown>) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'precision highp float; varying vec2 v;' + fs, depthTest: false, depthWrite: false, uniforms: Object.fromEntries(Object.entries(u).map(([k, value]) => [k, { value }])) });

export class Post {
  main!: THREE.WebGLRenderTarget; chain: THREE.WebGLRenderTarget[] = []; rays!: THREE.WebGLRenderTarget; air!: THREE.WebGLRenderTarget; lamp: { mist: THREE.ShaderMaterial; on: boolean; at: THREE.Vector3; glare: THREE.Vector3 } | null = null;
  down = mat(`uniform sampler2D t; uniform vec2 px; uniform float first;
    void main(){ vec3 c = vec3(0.); float w = 0.; for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { vec3 s = min(texture2D(t, v + vec2(i, j) * px).rgb, vec3(14.)); float l = max(s.r, max(s.g, s.b)); if (first > .5) s *= smoothstep(1.5, 3.6, l); float k = (2. - abs(float(i))) * (2. - abs(float(j))); c += s * k; w += k; } gl_FragColor = vec4(c / w, 1.); }`, { t: null, px: new THREE.Vector2(), first: 0 });
  up = mat(`uniform sampler2D t; uniform vec2 px; uniform float k; void main(){ vec3 c = texture2D(t, v).rgb * 4.; c += texture2D(t, v + px * vec2(1., 1.)).rgb + texture2D(t, v + px * vec2(-1., 1.)).rgb + texture2D(t, v + px * vec2(1., -1.)).rgb + texture2D(t, v + px * vec2(-1., -1.)).rgb; gl_FragColor = vec4(c / 8. * k, 1.); }`, { t: null, px: new THREE.Vector2(), k: 1 });
  ray = mat(`uniform sampler2D t; uniform vec2 sun; void main(){ vec2 d = (sun - v) / 26.; vec2 p = v; vec3 c = vec3(0.); float w = 1.; for (int i = 0; i < 26; i++) { c += texture2D(t, clamp(p, .002, .998)).rgb * w; p += d; w *= .95; } gl_FragColor = vec4(c / 15., 1.); }`, { t: null, sun: new THREE.Vector2(.8, 1.1) });
  end = mat(`uniform sampler2D t, b, r, m; uniform float on, rayOn, grain, fade, beam; uniform vec2 res, lens, shape; uniform vec3 glare;
    vec3 film(vec3 x){ return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
    void main(){
      vec2 e = 1. / res; vec3 c = texture2D(t, v).rgb;
      // a touch of local contrast: brush-crisp edges
      vec3 nb = (min(texture2D(t, v + vec2(e.x, 0.)).rgb, 4.) + min(texture2D(t, v - vec2(e.x, 0.)).rgb, 4.) + min(texture2D(t, v + vec2(0., e.y)).rgb, 4.) + min(texture2D(t, v - vec2(0., e.y)).rgb, 4.)) * .25;
      c = max(c + (min(c, vec3(4.)) - nb) * .38 * on, c * .5);
      c += texture2D(b, v).rgb * .07 * on + texture2D(r, v).rgb * vec3(1., .86, .6) * rayOn;
      if (beam > .001) {
        vec2 o = 1.5 * e; vec3 mist = (texture2D(m, v + o).rgb + texture2D(m, v - o).rgb + texture2D(m, v + vec2(o.x, -o.y)).rgb + texture2D(m, v - vec2(o.x, -o.y)).rgb + texture2D(m, v + vec2(3. * e.x, 0.)).rgb + texture2D(m, v - vec2(3. * e.x, 0.)).rgb + texture2D(m, v + vec2(0., 3. * e.y)).rgb + texture2D(m, v - vec2(0., 3. * e.y)).rgb) / 8.;
        // no wash of white: bright mist rolls off softly and keeps its colour
        mist /= 1. + max(mist.r, mist.g) * 1.5; c = (c + mist * beam) / (1. + .55 * glare.r);
        // light that reaches the eye itself spreads in it: a wide soft glow around the lamp, as strong as what falls on the camera
        float q = length((v - lens) * shape); c += glare * vec3(1., .86, .66) * (.22 + .08 / (1. + q * q * 1.7) + .60 * exp(-q * q * 30.));
      }
      c = pow(film(c), vec3(1. / 2.2));
      float l = dot(c, vec3(.3, .59, .11));
      vec3 g = mix(vec3(l), c, 1.10); g = mix(g, g * g * (3. - 2. * g), .24); g = mix(g, g * mix(vec3(.86, .97, 1.16), vec3(1.06, 1.0, .92), smoothstep(.06, .62, l)), .8);
      g += vec3(.006, .034, .046) * (1. - smoothstep(0., .42, l));   // shadows are never black: teal, as painted
      vec2 q = v - .5; g *= 1. - .30 * smoothstep(.35, .98, length(q * vec2(1.05, 1.15)) * 1.25);
      c = mix(c, g, on);
      c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233)) + grain) * 43758.5453) - .5) * .012 * on;
      gl_FragColor = vec4(c * fade, 1.);
    }`, { t: null, b: null, r: null, m: null, beam: 0, lens: new THREE.Vector2(), shape: new THREE.Vector2(1, 1), glare: new THREE.Vector3(), on: 0, rayOn: 0, grain: 0, fade: 1, res: new THREE.Vector2() });
  /** how deep the picture is at one point (0..1 from the bottom left): 0 is right at the eye, 1 is the sky */
  private probe = mat(`uniform sampler2D t; uniform vec2 at; void main(){ float d = min(texture2D(t, at).r, .99999994); vec4 e = fract(d * vec4(1., 255., 65025., 16581375.)); gl_FragColor = e - e.yzww * vec4(1. / 255., 1. / 255., 1. / 255., 0.); }`, { t: null, at: new THREE.Vector2() });
  private dot = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false });
  depthAt(x: number, y: number) {
    this.probe.uniforms.t.value = this.main.depthTexture; this.probe.uniforms.at.value.set(x, y); this.pass(this.probe, this.dot); const b = new Uint8Array(4); this.r.readRenderTargetPixels(this.dot, 0, 0, 1, 1, b); this.r.setRenderTarget(null);
    return b[0] / 255 + b[1] / 255 / 255 + b[2] / 255 / 65025 + b[3] / 255 / 16581375;
  }
  constructor(private r: THREE.WebGLRenderer, public samples: number) {}
  size(w: number, h: number) {
    if(this.main?.width===w&&this.main.height===h&&this.main.samples===this.samples)return;
    this.free(); const o = { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false } as const;
    this.main = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: this.samples, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType) });
    this.air = new THREE.WebGLRenderTarget(Math.max(4, w >> 1), Math.max(4, h >> 1), o);
    for (let i = 0, a = w, b = h; i < 5; i++) { a = Math.max(4, a >> 1); b = Math.max(4, b >> 1); this.chain.push(new THREE.WebGLRenderTarget(a, b, o)); }
    this.rays = new THREE.WebGLRenderTarget(Math.max(4, w >> 2), Math.max(4, h >> 2), o);
  }
  free() { this.main?.depthTexture?.dispose(); this.main?.dispose(); this.air?.dispose(); this.rays?.dispose(); this.chain.forEach(c => c.dispose()); this.chain = []; }
  private pass(m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null, add = false) { m.blending = add ? THREE.AdditiveBlending : THREE.NoBlending; quad.material = m; this.r.setRenderTarget(to); this.r.render(quad, cam); }
  draw(scene: THREE.Scene, c: THREE.PerspectiveCamera, on: number, sun: THREE.Vector3, rays: number, clock: number) {
    const r = this.r; r.autoClear = true; r.setRenderTarget(this.main); r.render(scene, c); r.autoClear = false;
    const s = sun.clone().multiplyScalar(500).add(c.position).project(c), facing = sun.dot(c.getWorldDirection(new THREE.Vector3())), rayOn = on * rays * THREE.MathUtils.smoothstep(facing, .05, .6);
    if (on > .01) {
      let src = this.main;
      for (const [i, d] of this.chain.entries()) { this.down.uniforms.t.value = src.texture; this.down.uniforms.px.value.set(1 / src.width, 1 / src.height); this.down.uniforms.first.value = i ? 0 : 1; this.pass(this.down, d); src = d; }
      if (rayOn > 0) { this.ray.uniforms.t.value = this.chain[1].texture; this.ray.uniforms.sun.value.set(THREE.MathUtils.clamp(s.x * .5 + .5, -.4, 1.4), THREE.MathUtils.clamp(s.y * .5 + .5, -.3, 1.5)); this.pass(this.ray, this.rays); }
      for (let i = this.chain.length - 1; i > 0; i--) { const a = this.chain[i]; this.up.uniforms.t.value = a.texture; this.up.uniforms.px.value.set(1 / a.width, 1 / a.height); this.pass(this.up, this.chain[i - 1], true); }
    }
    const u = this.end.uniforms, l = this.lamp; u.beam.value = l?.on ? .30 + .70 * THREE.MathUtils.smoothstep(l.at.distanceTo(c.position), .8, 3.6) : 0; // close to the lamp the glow in the eye takes over from the lit mist
    if (l?.on) {
      const q = l.mist.uniforms; q.uDepth.value = this.main.depthTexture; (q.uInv.value as THREE.Matrix4).multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse).invert(); (q.uEye.value as THREE.Vector3).copy(c.position);
      this.pass(l.mist, this.air); u.m.value = this.air.texture; const a = l.at.clone().applyMatrix4(c.matrixWorldInverse), z = Math.max(-a.z, a.length() * .25), f = Math.tan(c.fov * Math.PI / 360); u.lens.value.set(a.x / z / f / c.aspect * .5 + .5, a.y / z / f * .5 + .5); u.shape.value.set(Math.min(1, c.aspect) * 2, Math.min(1, c.aspect) * 2 / c.aspect); (u.glare.value as THREE.Vector3).copy(l.glare);
    }
    u.res.value.set(this.main.width, this.main.height); u.t.value = this.main.texture; u.b.value = this.chain[0].texture; u.r.value = this.rays.texture; u.on.value = on; u.rayOn.value = rayOn; u.grain.value = (clock * 7.3) % 10;
    this.pass(this.end, null); r.setRenderTarget(null);
  }
}

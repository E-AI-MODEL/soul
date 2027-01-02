// The proof as exact replacements on a copy of world3d/src. Each text must occur exactly once, so a changed source stops the script.
const M = 'world3d/src/materials.ts', W = 'world3d/src/world.ts';

/** stone that stands: the open cliff texture from the side, its own slope in the light, and the colour of the ground without the smear from above */
const KLIF = /* glsl */ `
uniform sampler2D uKlif; uniform float uKlifAan;
// r: direction that gets the light, a: how light the stone is. rib = 1: folds run down the flank (Berg en Dal, Telios); 0: layers lie flat (Runevaar)
vec4 klif(vec3 p, vec3 n, float k, float rib){
  vec2 w = pow(abs(n.xz), vec2(4.)); w = max(w / (w.x + w.y + 1e-4) - .12, 0.); w /= w.x + w.y + 1e-4; vec4 o = vec4(0.);
  // only the directions that count: a flat side costs one look at the texture instead of two
  if (w.x > 0.) { vec3 a = texture2D(uKlif, mix(p.zy, p.yz, rib) * k).rgb; vec2 da = a.rg * 2. - 1.; da = mix(da, da.yx, rib); o += vec4(0., da.y, da.x, a.b) * w.x; }
  if (w.y > 0.) { vec3 b = texture2D(uKlif, mix(p.xy, p.yx, rib) * k + .37).rgb; vec2 db = b.rg * 2. - 1.; db = mix(db, db.yx, rib); o += vec4(db.x, db.y, 0., b.b) * w.y; }
  return o;
}
`;

const ROTS = /* glsl */ `
      if (uKlifAan > .5) {
        vec3 nn = gn.y < 0. ? -gn : gn; float steil = smoothstep(.93, .76, nn.y) * smoothstep(1.5, 2.6, vP.y) * settle * mix(1., .35, 1. - smoothstep(17., 21., distance(vP.xz, vec2(48.6, 16.8)))) * smoothstep(13., 19., distance(vP.xz, uCamp.xz));
        if (steil > .003) {
          float rood = smoothstep(34., 26., distance(vP.xz, vec2(18., -61.))), far1 = smoothstep(150., 50., d), far2 = smoothstep(46., 12., d);
          vec4 q1 = klif(vP, nn, .052, 1.), q2 = klif(vP, nn, .19, 1.), q3 = far2 > .01 ? klif(vP, nn, .62, 1. - rood) : vec4(0., 0., 0., .5);
          vec3 n2 = normalize(nn + q1.xyz * 2.1 + q2.xyz * (.8 + .6 * far1) + q3.xyz * .8 * far2);
          float v = mix(.5, q1.a, .8) * .5 + q2.a * .34 + mix(.5, q3.a, far2) * .16, vouw = smoothstep(.24, .54, v);
          vec3 grond = lin(texture2D(uAlb, uv, 4.).rgb); 
          // painted stone: warm ochre on the lit side, brown to violet-grey in the folds (values read off references/world-panorama.jpg)
          vec3 licht = mix(lin(vec3(.88, .665, .40)), lin(vec3(.90, .50, .30)), rood), donker = mix(lin(vec3(.315, .24, .235)), lin(vec3(.42, .19, .17)), rood);
          float asch = 1. - smoothstep(17., 21., distance(vP.xz, vec2(48.6, 16.8))), sneeuw = smoothstep(.42, .60, grond.b); // ash of Telios and snow keep their own colour
          vec3 steen = mix(donker, licht, smoothstep(.20, .80, v)) * mix(.38, 1.12, vouw); steen = mix(steen, grond * mix(.45, 1.7, v), sneeuw); steen = mix(steen, mix(vec3(.012, .010, .014), vec3(.150, .092, .078), smoothstep(.25, .85, v)), asch);
          // the large folds stay those of the land itself
          float kreuk = clamp(dot(lin(texture2D(uAlb, uv, 2.).rgb), vec3(.3, .6, .1)) / max(dot(grond, vec3(.3, .6, .1)), .004), .35, 1.3); steen *= mix(1., kreuk, mix(.85, 1., rood)); steil *= mix(1., .78, rood);
          float open_ = sat(pow(texture2D(uSunT, uv, 2.).r, 1.667) * 1.7), z = clamp(dot(n2, uSun) * 1.55 + .04, 0., 1.35);
          alb = mix(alb, steen * mix(vec3(.80, .86, 1.10), vec3(1.05, 1.0, .95), sat(z)), steil); sun = mix(sun, mix(mix(.28, .15, rood), 1., open_) * z, steil); rotsAo = mix(1., mix(.62, 1.1, vouw), steil);
        }
        // the plain: long strokes of dry grass, ochre to olive, as painted, in place of bare sand
        vec3 g0 = lin(texture2D(uAlb, uv, 2.).rgb); float goud = (1. - st) * smoothstep(.7, 1.1, vP.y) * smoothstep(5., 3.4, vP.y) * smoothstep(1.15, 1.45, g0.r / max(g0.g, .01)) * smoothstep(.24, .16, g0.b / max(g0.r, .01)) * smoothstep(.10, .18, g0.r);
        if (goud > .003) {
          vec2 s = vP.xz; float l1 = texture2D(uNoise, s * vec2(.011, .027)).r, l2 = texture2D(uNoise, s * vec2(.052, .19) + .31).g, l3 = texture2D(uGround, s * vec2(.10, .42)).r, l4 = d < 60. ? texture2D(uGround, s * vec2(.55, 1.5)).g : .5;
          float dicht = smoothstep(16., 5., d), halm = mix(l2 * .46 + l3 * .34 + mix(.5, l4, near) * .20, .5 + (l3 - .5) * .35 + (l4 - .5) * .55 + (l2 - .5) * .2, dicht), olijf = smoothstep(.46, .66, l1 * .62 + l2 * .38);
          vec3 gras = mix(lin(vec3(.50, .33, .085)), lin(vec3(.89, .595, .20)), smoothstep(.34, .62, halm)); gras = mix(gras, mix(lin(vec3(.25, .26, .085)), lin(vec3(.62, .49, .16)), smoothstep(.34, .62, halm)), olijf * .8);
          alb = mix(alb, gras, goud * settle * .88);
        }
      }
`;

export const patches = {
  rots_en_vlakte: [
    [M, "export function landMaterial(sh: Shared, own: Shared) {", 'const KLIF = /* glsl */ `' + KLIF + '`;\n\nexport function landMaterial(sh: Shared, own: Shared) {'],
    [M, "}`, DAPPLE + /* glsl */ `\n    uniform sampler2D uAlb, uSunT, uLit, uGround, uRock, uLava;", "}`, DAPPLE + KLIF + /* glsl */ `\n    uniform sampler2D uAlb, uSunT, uLit, uGround, uRock, uLava;"],
    [M, "      float ao = mix(.9, sk, settle); ao = max(ao, .20);\n", "      float rotsAo = 1.;" + ROTS + "      float ao = mix(.9, sk, settle); ao = max(ao, .20) * rotsAo;\n"],
    [W, "uTime: { value: 0 }, uE: { value: 0 },", "uTime: { value: 0 }, uKlif: { value: this.blank }, uKlifAan: { value: 0 }, uE: { value: 0 },"],
    [W, "    this.clouds(cloud); this.meadow(", "    this.texture('klif.webp', { repeat: true }).then(t => { sh.uKlif.value = t; sh.uKlifAan.value = 1; }); await Promise.all([this.klaar('klif.webp')]);\n    this.clouds(cloud); this.meadow("],
    [W, "  /** what lies beyond the camp: fetched", "  private async klaar(n: string) { while (!this.tex.has(n)) await new Promise(r => setTimeout(r, 20)); await 0; }\n\n  /** what lies beyond the camp: fetched"],
  ],
  verte: [
    [M, "varying vec3 vP, vN;\n    void main(){\n      float n = texture2D(uNoise, vP.xz * .006).r", "` + KLIF + `varying vec3 vP, vN;\n    void main(){\n      float n = texture2D(uNoise, vP.xz * .006).r"],
    [M, "      vec3 c = alb * (SUNC * sat(dot(N, uSun)) + amb(N.y) * .9);\n      vec3 lit = haze(c, vP, 1.15);", `      float berg = smoothstep(3., 10., vP.y) * uKlifAan, sch = 1.;
      if (uKlifAan > .5) { // dry country far off: strokes and belts, not one colour
        float b2 = texture2D(uNoise, vP.xz * vec2(.0021, .0068) + .6).r * .6 + texture2D(uNoise, vP.xz * vec2(.011, .034)).g * .4; alb = mix(alb, mix(vec3(.10, .105, .045), vec3(.50, .27, .07), smoothstep(.38, .62, b2)), .8 * (1. - berg)); }
      if (berg > .003) { vec4 q1 = klif(vP, N, .0075, 1.), q2 = klif(vP, N, .026, 1.); N = normalize(N + (q1.xyz * 1.9 + q2.xyz * 1.1) * berg); float v = q1.a * .6 + q2.a * .4; sch = mix(1., mix(.22, 1.35, smoothstep(.27, .62, v)), berg); alb = mix(alb, mix(vec3(.045, .055, .085), vec3(.30, .215, .135), v), berg); }
      vec3 c = alb * (SUNC * sat(dot(N, uSun) * mix(1., 1.5, berg)) + amb(N.y) * .9) * sch;
      vec3 lit = haze(c, vP, mix(1.15, .46, uKlifAan)); lit = mix(lit, mix(lit, vec3(.13, .17, .25), .36 * smoothstep(250., 700., distance(vP, cameraPosition))), uKlifAan * (1. - uNight) * (1. - uDusk));`],
  ],
  gras: [
    [W, "    for (const [, p] of peaks) {", `    { const p = this.near.get('tuft.leaf')!, m = M.leafMaterial(sh, this.tex.get('blad.webp')!, [.46, .40, .12], [.98, .78, .30], { gloss: .03 }); m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1;
      this.flock.add(new Uint16Array(await fetch(this.base + 'vlakte.bin').then(r => r.arrayBuffer()) as ArrayBuffer), [{ from: 0, name: 'halm.vlakte', forms: [{ geometry: p.geometry, matrix: p.node.matrixWorld, material: m }] }], 62); }
    for (const [, p] of peaks) {`],
    [W, "['king', 'kingL'] : [])", "['king', 'kingL', 'halm.vlakte'] : [])"],
  ],
  // softer and rounder, as the crowns in the illustrations: light falls on a crown as on one round shape, no black facets inside, far less sharpening. Only on request.
  zacht: [
    [M, "INST + 'void main(){ place(1.); }', DAPPLE + /* glsl */ `\n    uniform sampler2D uLeaf; uniform vec3 uA, uTB;", "INST + 'varying float vH; void main(){ place(1.); vec3 o = (vP - vec3(i0.x * 400. - 200., i0.y * 60. - 10., i0.z * 400. - 200.)) / max(i0.w * 16., .01); vH = clamp(o.y, 0., 1.); vN = normalize(mix(normalize(vN), normalize(o - vec3(0., .45, 0.) + 1e-4), .44)); }', DAPPLE + /* glsl */ `\n    varying float vH; uniform sampler2D uLeaf; uniform vec3 uA, uTB;"],
    [M, "      float ao = vC.r, lit = vI.z * vC.a; if(uIn > 0.)", "      float ao = mix(max(vC.r, .46), .55 + .45 * vH, .22), lit = vI.z * vC.a; if(uIn > 0.)"],
    [M, "float sun = smoothstep(-.08, .95, nd) * mix(.0, 1., smoothstep(.15, .95, ao)) * lit;", "float sun = smoothstep(-.35, 1., nd) * mix(.0, 1., smoothstep(.15, .95, ao)) * lit;"],
    ['world3d/src/post.ts', "* .38 * on, c * .5)", "* .12 * on, c * .5)"],
  ],
};

export function apply(read, write, only) {
  const files = new Map();
  for (const [name, list] of Object.entries(patches)) { if (!(only ?? ['rots_en_vlakte', 'verte', 'gras']).includes(name)) continue;
    for (const [f, a, b] of list) { const s = files.get(f) ?? read(f), n = s.split(a).length - 1; if (n !== 1) throw new Error(`${name}: text occurs ${n} times in ${f}: ${a.slice(0, 70)}`); files.set(f, s.replace(a, () => b)); } }
  for (const [f, s] of files) write(f, s);
}

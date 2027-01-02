// The proof as exact replacements on a copy of world3d/src. Each text must occur exactly once, so a changed source stops the script.
const M = 'world3d/src/materials.ts', W = 'world3d/src/world.ts';
const LEAF_VS = "INST + 'void main(){ place(1.); }', DAPPLE + /* glsl */ `\n    uniform sampler2D uLeaf; uniform vec3 uA, uTB;";

/** stone that stands: the open cliff texture from the side, its own slope in the light, and the colour of the ground without the smear from above */
const KLIF = /* glsl */ `
uniform sampler2D uKlif; uniform float uKlifAan, uKlifFijn;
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
        vec3 nn = gn.y < 0. ? -gn : gn; float steil = (1. - smoothstep(.76, .93, nn.y)) * smoothstep(1.5, 2.6, vP.y) * settle * mix(1., .35, 1. - smoothstep(17., 21., distance(vP.xz, vec2(48.6, 16.8)))) * smoothstep(13., 19., distance(vP.xz, uCamp.xz));
        if (steil > .003) {
          float rood = 1. - smoothstep(26., 34., distance(vP.xz, vec2(18., -61.))), far1 = 1. - smoothstep(50., 150., d), far2 = (1. - smoothstep(12., 46., d)) * uKlifFijn;
          vec4 q1 = klif(vP, nn, .052, 1.), q2 = klif(vP, nn, .19, 1.), q3 = far2 > .01 ? klif(vP, nn, .62, 1. - rood) : vec4(0., 0., 0., .5);
          vec3 n2 = normalize(nn + q1.xyz * 2.1 + q2.xyz * (.8 + .6 * far1) + q3.xyz * .8 * far2);
          float v = mix(.5, q1.a, .8) * .5 + q2.a * .34 + mix(.5, q3.a, far2) * .16, vouw = smoothstep(.24, .54, v);
          vec3 grond = lin(texture2D(uAlb, uv, 4.).rgb); 
          // painted stone: warm ochre on the lit side, brown to violet-grey in the folds (values between references/world-map.jpg and its bare paper)
          vec3 licht = mix(lin(vec3(.80, .545, .315)), lin(vec3(.88, .48, .29)), rood), donker = mix(lin(vec3(.27, .175, .135)), lin(vec3(.42, .19, .17)), rood);
          float asch = 1. - smoothstep(17., 21., distance(vP.xz, vec2(48.6, 16.8))), sneeuw = smoothstep(.42, .60, grond.b); // ash of Telios and snow keep their own colour
          vec3 steen = mix(donker, licht, smoothstep(.20, .80, v)) * mix(.38, 1.12, vouw); steen = mix(steen, grond * mix(.45, 1.7, v), sneeuw); steen = mix(steen, mix(vec3(.012, .010, .014), vec3(.150, .092, .078), smoothstep(.25, .85, v)), asch);
          // the large folds stay those of the land itself
          float kreuk = clamp(dot(lin(texture2D(uAlb, uv, 2.).rgb), vec3(.3, .6, .1)) / max(dot(grond, vec3(.3, .6, .1)), .004), .35, 1.3); steen *= mix(1., kreuk, mix(.85, 1., rood)); steil *= mix(1., .78, rood);
          float open_ = sat(pow(texture2D(uSunT, uv, 2.).r, 1.667) * 1.7), z = clamp(dot(n2, uSun) * 1.55 + .04, 0., 1.35);
          alb = mix(alb, steen * mix(vec3(.92, .86, .92), vec3(1.05, 1.0, .95), sat(z)), steil); sun = mix(sun, mix(mix(.28, .15, rood), 1., open_) * z, steil); rotsAo = mix(1., mix(.62, 1.1, vouw), steil);
        }
        // the plain: long strokes of dry grass, ochre to olive, as painted, in place of bare sand
        vec3 g0 = lin(texture2D(uAlb, uv, 2.).rgb); float goud = (1. - st) * smoothstep(.7, 1.1, vP.y) * (1. - smoothstep(3.4, 5., vP.y)) * smoothstep(1.15, 1.45, g0.r / max(g0.g, .01)) * (1. - smoothstep(.16, .24, g0.b / max(g0.r, .01))) * smoothstep(.10, .18, g0.r);
        if (goud > .003) {
          vec2 s = vP.xz; float l1 = texture2D(uNoise, s * vec2(.011, .027)).r, l2 = texture2D(uNoise, s * vec2(.052, .19) + .31).g, l3 = texture2D(uGround, s * vec2(.10, .42)).r, l4 = d < 60. ? texture2D(uGround, s * vec2(.55, 1.5)).g : .5;
          float dicht = 1. - smoothstep(5., 16., d), halm = mix(l2 * .46 + l3 * .34 + mix(.5, l4, near) * .20, .5 + (l3 - .5) * .35 + (l4 - .5) * .55 + (l2 - .5) * .2, dicht), olijf = smoothstep(.46, .66, l1 * .62 + l2 * .38);
          vec3 gras = mix(lin(vec3(.50, .33, .085)), lin(vec3(.89, .595, .20)), smoothstep(.34, .62, halm)); gras = mix(gras, mix(lin(vec3(.25, .26, .085)), lin(vec3(.62, .49, .16)), smoothstep(.34, .62, halm)), olijf * .8);
          alb = mix(alb, gras, goud * settle * .88);
        }
      }
`;

/** an extra that is late or missing may cost quality, never the world: after `ms` the world goes on, and a late answer still lands through its own then() */
const VEILIG = 'const veilig = <T,>(p: Promise<T>, ms: number): Promise<T | undefined> => Promise.race([p.catch(e => { console.info("extra niet geladen", e); return undefined; }), new Promise<undefined>(r => setTimeout(r, ms))]);\n';

// A tuft is a square that turns to the eye, a bough a strip that turns around its own axis; both are lit as the round thing they stand for.
const ROND_VS = /* glsl */ `varying vec2 vQ; varying vec4 vAs; uniform float uTak;
void main(){
  place(1.); float b = vC.a * .5 * kS; vec2 q = (fract(vU * 2.) - .5) * 2.024; vQ = q; vC.a = 1.;
  vAs = vec4(0.);
  vec3 R = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), U = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
  if (uTak > .5) { vec3 as = normalize(vN), V = normalize(cameraPosition - vP), e = as - V * dot(as, V); float l = length(e); e = l > .04 ? e / l : U; vec3 s = cross(V, e); s *= s.y < 0. ? -1. : 1.; vAs = vec4(s, 1.);
    vP += s * -q.y * b * .5 + e * q.x * b * .35; vN = normalize(as * .55 + vec3(0., .75, 0.)); }
  else { vec3 c = vP, F = vec3(viewMatrix[0][2], 0., viewMatrix[2][2]); vP += (R * q.x - U * q.y) * b;
    float l = length(F); if (l > .5) { F /= l; vec3 D = normalize(vP - cameraPosition); vP += D * clamp(dot(c - vP, F) / min(dot(D, F), -.3), -b, b); } } // same picture, upright depth: a sheet of mist no longer cuts a ball in half
  gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);
}`;
const ROND_FS = /* glsl */ `varying vec2 vQ; varying vec4 vAs; uniform float uTak;
    vec3 bol(vec3 n){ vec3 F = vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]); if (uTak > .5) { float y = clamp(-vQ.y, -1., 1.); return normalize(n * .8 + vAs.xyz * y * .75 + F * sqrt(1. - y * y) * .25); }
      vec3 R = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), U = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); vec2 q = vQ / max(1., length(vQ)); return normalize(n * .75 + (R * q.x - U * q.y + F * sqrt(max(0., 1. - dot(q, q)))) * .62); }
`;

export const patches = {
  rots_en_vlakte: [
    [M, "export function landMaterial(sh: Shared, own: Shared) {", 'const KLIF = /* glsl */ `' + KLIF + '`;\n\nexport function landMaterial(sh: Shared, own: Shared) {'],
    [M, "}`, DAPPLE + /* glsl */ `\n    uniform sampler2D uAlb, uSunT, uLit, uGround, uRock, uLava;", "}`, DAPPLE + KLIF + /* glsl */ `\n    uniform sampler2D uAlb, uSunT, uLit, uGround, uRock, uLava;"],
    [M, "      float ao = mix(.9, sk, settle); ao = max(ao, .20);\n", "      float rotsAo = 1.;" + ROTS + "      float ao = mix(.9, sk, settle); ao = max(ao, .20) * rotsAo;\n"],
    [W, "uTime: { value: 0 }, uE: { value: 0 },", "uTime: { value: 0 }, uKlif: { value: this.blank }, uKlifAan: { value: 0 }, uKlifFijn: { value: 1 }, uE: { value: 0 },"],
    [W, "    this.clouds(cloud); this.meadow(", "    await klif;\n    this.clouds(cloud); this.meadow("],
    [W, "  async loadRest() {\n", "  async loadRest() {\n    const klif = veilig(this.texture('klif.webp', { repeat: true }).then(t => { this.sh.uKlif.value = t; this.sh.uKlifAan.value = 1; }), 4000); // asked for along with the rest\n"],
    [W, "type Lot = Map<", VEILIG + "type Lot = Map<"],
  ],
  verte: [
    [M, "varying vec3 vP, vN;\n    void main(){\n      float n = texture2D(uNoise, vP.xz * .006).r", "` + KLIF + `varying vec3 vP, vN;\n    void main(){\n      float n = texture2D(uNoise, vP.xz * .006).r"],
    [M, "      vec3 c = alb * (SUNC * sat(dot(N, uSun)) + amb(N.y) * .9);\n      vec3 lit = haze(c, vP, 1.15);", `      float berg = smoothstep(3., 10., vP.y) * uKlifAan, sch = 1.;
      if (uKlifAan > .5) { // dry country far off: strokes and belts, not one colour
        float b2 = texture2D(uNoise, vP.xz * vec2(.0021, .0068) + .6).r * .6 + texture2D(uNoise, vP.xz * vec2(.011, .034)).g * .4; alb = mix(alb, mix(vec3(.10, .105, .045), vec3(.50, .27, .07), smoothstep(.38, .62, b2)), .8 * (1. - berg)); }
      if (berg > .003) { vec4 q1 = klif(vP, N, .0075, 1.), q2 = klif(vP, N, .026, 1.); N = normalize(N + (q1.xyz * 1.9 + q2.xyz * 1.1) * berg); float v = q1.a * .6 + q2.a * .4; sch = mix(1., mix(.22, 1.35, smoothstep(.27, .62, v)), berg); alb = mix(alb, mix(vec3(.016, .040, .078), vec3(.175, .155, .145), v), berg); }
      vec3 c = alb * (SUNC * sat(dot(N, uSun) * mix(1., 1.5, berg)) + amb(N.y) * .9) * sch;
      vec3 lit = haze(c, vP, mix(1.15, mix(.62, .22, berg), uKlifAan)); lit = mix(lit, mix(lit, vec3(.070, .125, .215), .58 * smoothstep(250., 700., distance(vP, cameraPosition))), uKlifAan * (1. - uNight) * (1. - uDusk));`],
  ],
  gras: [
    [W, "    const [wide, cloud, marks,", "    const vlakte = veilig(fetch(this.base + 'vlakte.bin').then(r => { if (!r.ok) throw new Error('vlakte.bin ' + r.status); return r.arrayBuffer(); }).then(b => b.byteLength % 16 ? new ArrayBuffer(0) : b), 4000);\n    const [wide, cloud, marks,"],
    [W, "    for (const [, p] of peaks) {", `    { const p = this.near.get('tuft.leaf')!, m = M.leafMaterial(sh, this.tex.get('blad.webp')!, [.46, .40, .12], [.98, .78, .30], { gloss: .03 }); m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1;
      this.flock.add(new Uint16Array((await vlakte ?? new ArrayBuffer(0)) as ArrayBuffer), [{ from: 0, name: 'halm.vlakte', forms: [{ geometry: p.geometry, matrix: p.node.matrixWorld, material: m }] }], 62); }
    for (const [, p] of peaks) {`],
    [W, "['king', 'kingL'] : [])", "['king', 'kingL', 'halm.vlakte'] : [])"],
  ],
  // the map's own trees: planten.py writes the shapes, this draws them
  kruinen: [
    [M, "  uniform float uvScale, uDur;\n  void place(float flex){", "  uniform float uvScale, uDur; float kS;\n  void place(float flex){"],
    [M, "vP = w; vN = n; vU = uv * uvScale;", "kS = size * g; vP = w; vN = n; vU = uv * uvScale;"],
    [M, "gloss?: number; hour?: number } = {}) {", "gloss?: number; hour?: number; rond?: 1 | 2 } = {}) { // rond 1: a round tuft that turns to the eye; 2: a bough"],
    [M, "uGloss: { value: opt.gloss ?? .05 } },", "uGloss: { value: opt.gloss ?? .05 }, uTak: { value: opt.rond === 2 ? 1 : 0 } },"],
    [M, LEAF_VS, LEAF_VS.replace("INST + 'void main(){ place(1.); }'", "(opt.rond ? INST + ROND_VS : INST + 'void main(){ place(1.); }')").replace('/* glsl */ `', "(opt.rond ? ROND_FS : '') + /* glsl */ `")],
    [M, "export function leafMaterial(", 'const ROND_VS = /* glsl */ `' + ROND_VS + '`;\nconst ROND_FS = /* glsl */ `' + ROND_FS + '`;\n\nexport function leafMaterial('],
    // without the picture of the leaves a tuft is still a round tuft
    [M, "      vec4 t = texture2D(uLeaf, vU);\n      float a = (t.a - uCut)", "      vec4 t = texture2D(uLeaf, vU); ${opt.rond ? 'if (uPlukAan < .5) t = vec4(vec3(.72, .74, .58), 1.06 - length(vQ) * .6);' : ''}\n      float a = (t.a - uCut)"],
    [M, "vec3 N = normalize(vN), Vw = normalize(cameraPosition - vP);\n      float petal", "vec3 N = normalize(vN), Vw = normalize(cameraPosition - vP); ${opt.rond ? 'N = bol(N);' : ''}\n      float petal"],
    [M, "uniform vec3 uCamp, uLamp[4]; uniform float uWet;", "uniform vec3 uCamp, uLamp[4]; uniform float uWet, uPlukAan;"],
    [W, "uE: { value: 0 }, uSky:", "uE: { value: 0 }, uPluk: { value: this.blank }, uPlukAan: { value: 0 }, uSky:"],
    [W, "    const sh = this.sh, uB = {", "    await veilig(pluk.then(t => { this.sh.uPluk.value = t; this.sh.uPlukAan.value = 1; }), 1500);\n    const sh = this.sh, uB = {"],
    [W, "    let done = 0; const all = 15,", "    const pluk = this.texture('pluk.webp', { top: true }); pluk.catch(() => {}); // asked for along with the rest; without it a tuft is a plain round ball\n    let done = 0; const all = 15,"],
    [W, "M.leafMaterial(sh, tex('blad.webp'), ...green[kind], camp ? {", "M.leafMaterial(sh, tex('blad.webp'), ...green[kind], ROND(name) ? { rond: ROND(name), gloss: .02, hour: kind === 'king' ? 1 : undefined } : camp ? {"],
    [W, "      m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; return [{ geometry: p.geometry, matrix: p.node.matrixWorld, material: m }];", "      if (part === 'leaf' && ROND(name)) m.uniforms.uLeaf = sh.uPluk; m.uniforms.uvScale.value = p.node.userData.uvScale ?? 1; return [{ geometry: p.geometry, matrix: p.node.matrixWorld, material: m }];"],
    [W, "interface Sown {", "const ROND = (n: string): 1 | 2 | undefined => /^(broad|wide|round|blossom|shrub|king)/.test(n) ? 1 : n.startsWith('conifer') ? 2 : undefined; // plants in the map's own shape\ninterface Sown {"],
    [W, "[.07, .17, .07], [.50, .54, .14]); m.uniforms.uvScale.value", "[.17, .20, .055], [.54, .53, .135], { rond: 1, gloss: .02 }); m.uniforms.uLeaf = sh.uPluk; m.uniforms.uvScale.value"],
  ],
  // greens of the map: olive, warm light, deep shade without the blue; the brown of the old paper is left out
  loofkleur: [
    [W, "tall: [[.10, .25, .12], [.40, .52, .15]]", "tall: [[.15, .235, .085], [.47, .52, .145]]"],
    [W, "[.20, .135, .09] : [.22, .15, .10], kind === 'dead' ? [.60, .43, .28] : [.56, .41, .27]", "[.20, .135, .09] : ROND(name) ? [.17, .095, .05] : [.22, .15, .10], kind === 'dead' ? [.60, .43, .28] : ROND(name) ? [.50, .295, .155] : [.56, .41, .27]"],
    [W, "broad: [[.17, .33, .11], [.58, .61, .17]], wide: [[.13, .29, .13], [.47, .55, .17]], round: [[.10, .26, .15], [.37, .48, .18]], conifer: [[.08, .23, .15], [.26, .41, .18]], acacia: [[.28, .38, .12], [.60, .62, .20]]", "broad: [[.235, .285, .070], [.645, .615, .145]], wide: [[.205, .26, .072], [.57, .56, .145]], round: [[.175, .235, .078], [.48, .50, .145]], conifer: [[.17, .225, .085], [.43, .465, .15]], acacia: [[.28, .36, .11], [.58, .62, .19]]"],
    [W, "blossom: [[.30, .44, .16], [.52, .62, .22]], shrub: [[.28, .43, .13], [.66, .70, .22]],", "blossom: [[.30, .36, .14], [.54, .56, .20]], shrub: [[.255, .30, .075], [.64, .61, .155]],"],
    [W, "king: [[.22, .33, .12], [.60, .60, .18]], spar: [[.18, .32, .14], [.56, .60, .23]]", "king: [[.235, .29, .075], [.64, .61, .15]], spar: [[.19, .25, .085], [.54, .54, .16]]"],
    [M, "tint = mix(tint, tint * vec3(.66, .88, 1.25), smoothstep(.62, .78, hue) * .85);", "tint = mix(tint, tint * vec3(.74, .88, 1.02), smoothstep(.62, .78, hue) * .85);"],
    [M, "tint = mix(tint, tint * vec3(1.22, 1.0, .72), smoothstep(.16, .06, hue) * .6);", "tint = mix(tint, tint * vec3(1.10, 1.0, .80), (1. - smoothstep(.06, .16, hue)) * .6);"],
    [M, "tint = mix(tint * vec3(.55, .84, 1.16), tint * vec3(1.05, 1.03, .92)", "tint = mix(tint * vec3(.78, .84, .68), tint * vec3(1.05, 1.02, .92)"],
  ],
};

export function apply(read, write, only) {
  const files = new Map();
  for (const [name, list] of Object.entries(patches)) { if (!(only ?? Object.keys(patches)).includes(name)) continue;
    for (const [f, a, b] of list) { const s = files.get(f) ?? read(f), n = s.split(a).length - 1; if (n !== 1) throw new Error(`${name}: text occurs ${n} times in ${f}: ${a.slice(0, 70)}`); files.set(f, s.replace(a, () => b)); } }
  for (const [f, s] of files) write(f, s);
}

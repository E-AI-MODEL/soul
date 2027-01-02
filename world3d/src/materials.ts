import * as THREE from 'three';
import { COMMON, WATER } from './glsl';

export type Shared = Record<string, THREE.IUniform>;
const V = (c: number[]) => new THREE.Vector3(...(c as [number, number, number]));

function make(shared: Shared, own: Shared, vs: string, fs: string, opt: Partial<THREE.ShaderMaterialParameters> = {}) {
  // in the torch's own shadow picture only the depth counts
  const i = fs.lastIndexOf('void main(){') + 12; if (!opt.transparent && !fs.includes('/*pass*/')) fs = fs.slice(0, i) + ' if (uPass > .5) { gl_FragColor = vec4(1.); return; }' + fs.slice(i);
  const m = new THREE.ShaderMaterial({ uniforms: { ...shared, ...own }, vertexShader: COMMON + vs, fragmentShader: COMMON + fs, ...opt });
  // uniforms are shared by reference: one clock for everything
  for (const k of Object.keys(shared)) m.uniforms[k] = shared[k];
  return m;
}

/** sun through leaves, lamps, and the green depth of the wood around the camp */
export const DAPPLE = /* glsl */ `
uniform vec3 uCamp, uLamp[4]; uniform float uWet, uPlukAan;
float dapple(vec3 p){
  vec2 q = p.xz - uSun.xz * (p.y / uSun.y); q += .05 * sin(uTime * vec2(.7, .9) + q.yx * 1.3);
  float n = texture2D(uNoise, q * .060).r * .62 + texture2D(uNoise, q * .23).g * .38;
  float open = (1. - smoothstep(2., 11., length((p.xz - uCamp.xz) * vec2(.8, 1.))));
  return mix(.10, 1.12, smoothstep(.50 - .13 * open, .60 - .05 * open, n));
}
vec3 lamp(vec3 p, vec3 n, vec3 alb){ if(uIn <= 0.) return vec3(0.); vec3 s = vec3(0.); for (int i = 0; i < 4; i++) { vec3 d = uLamp[i] - p; float r = dot(d, d); s += sat(dot(n, d) / sqrt(r) * .6 + .4) / (r + .25); } return alb * vec3(2.6, 1.25, .38) * s * .55 * uIn; }
vec3 glade(vec3 c, vec3 p){ if(uIn <= 0.) return c; float d = distance(p, cameraPosition); if(d <= 5.) return c; float f = (1. - exp(-pow(max(d - 5., 0.) * .042, 1.5))) * uIn; vec3 v = (p - cameraPosition) / d; float s = pow(sat(dot(v, uSun) * .5 + .5), 3.);
  return mix(c, mix(mix(vec3(.010, .066, .078), vec3(.13, .21, .11), s), vec3(.004, .030, .050), uNight), f * .74); }
`;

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

export function landMaterial(sh: Shared, own: Shared) {
  return make(sh, own, /* glsl */ `
    attribute float _birth; varying vec3 vP; varying float vB;
    void main(){
      vec4 w = sink(modelMatrix * vec4(position, 1.)); vB = _birth * 8.;
      float g = back(sat((uE - vB) / 1.5));
      w.y *= g; w = sink(w); vP = w.xyz;
      gl_Position = projectionMatrix * viewMatrix * w;
    }`, DAPPLE + KLIF + /* glsl */ `
    uniform sampler2D uAlb, uSunT, uLit, uGround, uRock, uLava; uniform vec3 uLB; uniform vec4 uB; varying vec3 vP; varying float vB;
    void main(){
      vec2 uv = vec2((vP.x - uB.x) / (uB.y - uB.x), 1. - (vP.z - uB.z) / (uB.w - uB.z));
      vec2 k = born(vB, 1.5, vP);
      vec3 alb = lin(texture2D(uAlb, uv).rgb);
      float d = distance(vP, cameraPosition);
      float near = (1. - smoothstep(8., 70., d));
      float g1 = texture2D(uGround, vP.xz * .16).r, g2 = texture2D(uGround, vP.zx * .61).r;
      alb *= 1. + ((g1 - .5) * 1.0 + (g2 - .5) * 1.5 * near) * (.35 + .65 * near);
      // bare rock gets its own grain on steep faces, where a texture from above would smear
      vec3 gn = normalize(cross(dFdx(vP), dFdy(vP))); float st = (1. - smoothstep(.60, .86, abs(gn.y))) * smoothstep(1.2, 3., vP.y);
      // the ground close by is earth and short growth, not a colour: small hollows that take light and shade, blades and grit in them
      float cl = (1. - smoothstep(5., 22., d)) * (1. - st), fine = 0., hollow = 0.; if (cl > .01) { vec2 q = vP.xz, s = uSun.xz * .035; fine = texture2D(uGround, q * .93).r; float f2 = texture2D(uGround, q.yx * 2.7).g; hollow = (fine - texture2D(uGround, (q + s) * .93).r) * 3.2 + (f2 - texture2D(uGround, (q.yx + s.yx * .4) * 2.7).g) * 1.6;
        float green = smoothstep(.50, .66, texture2D(uNoise, q * .17).r * .55 + fine * .45); alb *= 1. + cl * (clamp(hollow, -.5, .5) + (f2 - .5) * .5); alb = mix(alb, alb * vec3(.62, .96, .60), cl * green * .55); }
      float settle = smoothstep(.55, 1., k.x);
      // where painted stone takes over completely, and on flat ground, the older stone is never seen: its nine looks at the texture are left out there
      vec3 nn = gn.y < 0. ? -gn : gn; float rood = 1. - smoothstep(26., 34., distance(vP.xz, vec2(18., -61.))), asch = 1. - smoothstep(17., 21., distance(vP.xz, vec2(48.6, 16.8)));
      float steil = uKlifAan < .5 ? 0. : (1. - smoothstep(.76, .93, nn.y)) * smoothstep(1.5, 2.6, vP.y) * settle * mix(1., .35, asch) * smoothstep(13., 19., distance(vP.xz, uCamp.xz)) * mix(1., .78, rood);
      float rk = 0., rf = 0., emb = 1.;
      if (st > 0. && steil < 1.) {
      vec3 tw = pow(abs(gn), vec3(3.)); tw /= tw.x + tw.y + tw.z;
      vec3 e1 = uSun * .30; vec3 pe = vP + e1;
      rk = texture2D(uRock, vP.zy * .085).r * tw.x + texture2D(uRock, vP.xz * .085).r * tw.y + texture2D(uRock, vP.xy * .085).r * tw.z;
      rf = texture2D(uRock, vP.zy * .33).r * tw.x + texture2D(uRock, vP.xz * .33).r * tw.y + texture2D(uRock, vP.xy * .33).r * tw.z;
      float rl = texture2D(uRock, pe.zy * .085).r * tw.x + texture2D(uRock, pe.xz * .085).r * tw.y + texture2D(uRock, pe.xy * .085).r * tw.z;
      emb = clamp(1. + (rk - rl) * 2.6, .25, 1.9); }
      alb *= mix(vec3(1.13, 1.02, .97), vec3(.33 + rk * .86 + rf * .60), st);
      float sun = pow(texture2D(uSunT, uv).r, 1.667);
      float sk = texture2D(uLit, vec2(clamp(uv.x, .001, .999) * .5, uv.y)).r; vec2 lq = (vP.xz - uLB.xy) / uLB.z; float lv = max(abs(lq.x - .5), abs(lq.y - .5)) < .495 ? texture2D(uLava, vec2(lq.x, 1. - lq.y)).r : 0.;
      // close by, every rock face takes its own light: crisp edges between the sunny and the shaded side
      float face = clamp(dot(gn.y < 0. ? -gn : gn, uSun) * 1.75 - .12, .06, 1.55), crag = (1. - smoothstep(.78, .93, abs(gn.y))) * smoothstep(1.6, 3.2, vP.y) * (1. - smoothstep(30., 90., d));
      sun = mix(.55, sun * mix(1., emb, st), settle); sun = mix(sun, sqrt(max(sun, .03)) * face, crag * .75); alb = mix(alb, alb * mix(vec3(.72, .80, 1.04), vec3(1.08, 1.03, .97), sat(face)), crag * .8);
      if(uIn > 0.) sun = mix(sun, max(sun, .42) * dapple(vP), uIn * (1. - smoothstep(8., 16., distance(vP.xz, uCamp.xz))));
      float rotsAo = 1.;
      if (uKlifAan > .5) {
        if (steil > .003) {
          float far1 = 1. - smoothstep(50., 150., d), far2 = (1. - smoothstep(12., 46., d)) * uKlifFijn;
          vec4 q1 = klif(vP, nn, .052, 1.), q2 = klif(vP, nn, .19, 1.), q3 = far2 > .01 ? klif(vP, nn, .62, 1. - rood) : vec4(0., 0., 0., .5);
          vec3 n2 = normalize(nn + q1.xyz * 2.1 + q2.xyz * (.8 + .6 * far1) + q3.xyz * .8 * far2);
          float v = mix(.5, q1.a, .8) * .5 + q2.a * .34 + mix(.5, q3.a, far2) * .16, vouw = smoothstep(.24, .54, v);
          vec3 grond = lin(texture2D(uAlb, uv, 4.).rgb); 
          // painted stone: warm ochre on the lit side, brown to violet-grey in the folds (values between references/world-map.jpg and its bare paper)
          vec3 licht = mix(lin(vec3(.80, .545, .315)), lin(vec3(.88, .48, .29)), rood), donker = mix(lin(vec3(.27, .175, .135)), lin(vec3(.42, .19, .17)), rood);
          float sneeuw = smoothstep(.42, .60, grond.b); // ash of Telios and snow keep their own colour
          vec3 steen = mix(donker, licht, smoothstep(.20, .80, v)) * mix(.38, 1.12, vouw); steen = mix(steen, grond * mix(.45, 1.7, v), sneeuw); steen = mix(steen, mix(vec3(.012, .010, .014), vec3(.150, .092, .078), smoothstep(.25, .85, v)), asch);
          // the large folds stay those of the land itself
          float kreuk = clamp(dot(lin(texture2D(uAlb, uv, 2.).rgb), vec3(.3, .6, .1)) / max(dot(grond, vec3(.3, .6, .1)), .004), .35, 1.3); steen *= mix(1., kreuk, mix(.85, 1., rood));
          float open_ = sat(pow(texture2D(uSunT, uv, 2.).r, 1.667) * 1.7), z = clamp(dot(n2, uSun) * 1.55 + .04, 0., 1.35);
          alb = mix(alb, steen * mix(vec3(.92, .86, .92), vec3(1.05, 1.0, .95), sat(z)), steil); sun = mix(sun, mix(mix(.28, .15, rood), 1., open_) * z, steil); rotsAo = mix(1., mix(.62, 1.1, vouw), steil);
        }
        // the plain: long strokes of dry grass, ochre to olive, as painted, in place of bare sand
        float goud = (1. - st) * smoothstep(.7, 1.1, vP.y) * (1. - smoothstep(3.4, 5., vP.y)); vec3 g0 = goud > .003 ? lin(texture2D(uAlb, uv, 2.).rgb) : vec3(0.); goud *= smoothstep(1.15, 1.45, g0.r / max(g0.g, .01)) * (1. - smoothstep(.16, .24, g0.b / max(g0.r, .01))) * smoothstep(.10, .18, g0.r);
        if (goud > .003) {
          vec2 s = vP.xz; float l1 = texture2D(uNoise, s * vec2(.011, .027)).r, l2 = texture2D(uNoise, s * vec2(.052, .19) + .31).g, l3 = texture2D(uGround, s * vec2(.10, .42)).r, l4 = d < 60. ? texture2D(uGround, s * vec2(.55, 1.5)).g : .5;
          float dicht = 1. - smoothstep(5., 16., d), halm = mix(l2 * .46 + l3 * .34 + mix(.5, l4, near) * .20, .5 + (l3 - .5) * .35 + (l4 - .5) * .55 + (l2 - .5) * .2, dicht), olijf = smoothstep(.46, .66, l1 * .62 + l2 * .38);
          vec3 gras = mix(lin(vec3(.50, .33, .085)), lin(vec3(.89, .595, .20)), smoothstep(.34, .62, halm)); gras = mix(gras, mix(lin(vec3(.25, .26, .085)), lin(vec3(.62, .49, .16)), smoothstep(.34, .62, halm)), olijf * .8);
          alb = mix(alb, gras, goud * settle * .88);
        }
      }
      float ao = mix(.9, sk, settle); ao = max(ao, .20) * rotsAo;
      vec3 c = alb * (SUNC * sun + amb(.8) * ao * 1.15 + vec3(.10, .07, .03) * ao);
      // wet edge of the sea
      float wet = (1. - smoothstep(.0, .34, vP.y)) * step(vP.y, .4);
      c *= 1. - .45 * wet;
      float lava = smoothstep(.12, .8, lv) * smoothstep(5.6, 7.2, uE);
      float fl = lava > 0. ? texture2D(uNoise, vP.xz * .12 + vec2(0., -uTime * .03)).b : 0.;
      if (uPlain > .001) { // the meadow under the grass: olive in the dark, gold where the last light lies, grey-violet farther off
        float gr = (1. - smoothstep(2.6, 4.6, vP.y)) * smoothstep(.45, .8, vP.y) * (1. - st), m1 = texture2D(uNoise, vP.xz * vec2(.11, .26)).r, m2 = texture2D(uGround, vP.xz * .9).r; vec3 mead = mix(vec3(.022, .036, .008), vec3(.085, .088, .016), smoothstep(.3, .7, m1 * .6 + m2 * .4)); mead = mix(mead, vec3(.10, .100, .085) * (.75 + .5 * m2), .8 * smoothstep(7., 18., d));
        alb = mix(alb * .55, mead, gr); c = mix(c, alb * (amb(.8) * ao * 1.5 + vec3(.66, .64, .72) * smoothstep(3.6, 11., d) + vec3(3.0, 1.8, .45) * (.05 + .60 * pool(vP)) * (1. - smoothstep(6., 34., d))), uPlain * gr); }
      if (uDusk > .001) { // the beach in the last sun: gold that lies in soft low waves, grain that glints, and a wet edge that holds the sky
        float sd = (1. - smoothstep(.55, 1.0, vP.y)) * (1. - smoothstep(12., 40., d)) * (1. - st); vec2 q = vP.xz; vec2 al = vec2(.93, .36); vec2 w = vec2(dot(q, al), dot(q, vec2(-al.y, al.x)));
        float r1 = texture2D(uNoise, w * vec2(.22, .40)).r, r2 = texture2D(uNoise, w * vec2(.31, 1.02) + .4).g, g = texture2D(uGround, q * 3.1).r, g3 = texture2D(uGround, q.yx * 7.7).r, l = smoothstep(.30, .72, r1 * .55 + r2 * .45) + (g - .5) * .55 + (g3 - .5) * 1.5 * (1. - smoothstep(1., 7., d));
        vec3 s = mix(lin(vec3(.875, .545, .265)), lin(vec3(.985, .70, .345)), sat(l)); float tilt = smoothstep(.9, 3.6, d); s = ungrade(s * mix(.86, 1.10, tilt)); s += vec3(2.2, 1.5, .7) * smoothstep(.76, .86, g3) * .35 * (1. - smoothstep(1., 5., d));
        float wl = (1. - smoothstep(.06, .26, vP.y + (r2 - .5) * .10)); vec2 sn = normalize(uSun.xz), pv = q - cameraPosition.xz; float off = abs(dot(pv, vec2(-sn.y, sn.x))) / (.14 * d + .2);
        s = mix(s, ungrade(lin(vec3(.80, .56, .46))) * (.8 + .4 * r2) + vec3(2.0, 1.1, .35) * exp(-off * off) * .6, wl * .85); c = mix(c, s, uDusk * sd); }
      c += torch(vP, gn.y < 0. ? -gn : gn, alb);
      c += vec3(3.3, .46, .03) * lava * (.22 + 1.1 * fl) ;
      c = glade(haze(c, vP, 1.), vP);
      gl_FragColor = reveal(c, vP, k.y);
    }`);
}

/** flat reach of land far beyond the map, and the ranges on the horizon */
export function farMaterial(sh: Shared) {
  return make(sh, {}, /* glsl */ `
    varying vec3 vP, vN;
    void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; vN = normal; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */ `
    ` + KLIF + `varying vec3 vP, vN;
    void main(){
      vec3 N = normalize(vN + vec3(0., 1e-4, 0.)), alb = vec3(0.); float berg = smoothstep(3., 10., vP.y) * uKlifAan, sch = 1., top = 0.;
      if (berg < 1.) { // under a full mountain nothing of the plain is seen
      float n = texture2D(uNoise, vP.xz * .006).r, n2 = texture2D(uNoise, vP.xz * .031).g;
      alb = mix(vec3(.56, .27, .06), vec3(.17, .19, .045), smoothstep(.40, .62, n * .6 + n2 * .4) * .85);
      // belts of wood far out on the plain, long and low as painted
      float belt = smoothstep(.48, .72, texture2D(uNoise, vP.xz * vec2(.0040, .0095) + .2).b * .7 + n2 * .3) * (1. - smoothstep(2., 7., vP.y)); alb = mix(alb, vec3(.040, .075, .024), belt * .55);
      alb = mix(alb, vec3(.17, .135, .12), smoothstep(4., 13., vP.y + n2 * 6.));
      if (uKlifAan > .5) { // dry country far off: strokes and belts, not one colour
        float b2 = texture2D(uNoise, vP.xz * vec2(.0021, .0068) + .6).r * .6 + texture2D(uNoise, vP.xz * vec2(.011, .034)).g * .4; alb = mix(alb, mix(vec3(.10, .105, .045), vec3(.50, .27, .07), smoothstep(.38, .62, b2)), .8 * (1. - berg)); } }
      if (berg > .003) { vec4 q1 = klif(vP, N, .0075, 1.), q2 = klif(vP, N, .026, 1.); N = normalize(N + (q1.xyz * 1.9 + q2.xyz * 1.1) * berg); float v = q1.a * .6 + q2.a * .4; sch = mix(1., mix(.22, 1.35, smoothstep(.27, .62, v)), berg); alb = mix(alb, mix(vec3(.012, .032, .070), vec3(.190, .160, .140), v), berg);
        top = berg * smoothstep(.30, .85, dot(N, uSun)) * smoothstep(8., 34., vP.y) * smoothstep(.34, .60, v); } // the gold of the panorama, only where a high flank faces the sun
      vec3 c = alb * (SUNC * sat(dot(N, uSun) * mix(1., 1.5, berg)) + amb(N.y) * .9) * sch;
      vec3 lit = haze(c, vP, mix(1.15, mix(.62, .22, berg), uKlifAan)); float dag = uKlifAan * (1. - uNight) * (1. - uDusk); lit = mix(lit, vec3(.070, .125, .215), dag * .58 * smoothstep(250., 700., distance(vP, cameraPosition)) * (1. - .6 * top)); lit = mix(lit, vec3(1.02, .56, .22), dag * .66 * top); gl_FragColor = vec4(uSky >= 1. ? lit : mix(paint(vP), lit, uSky), 1.);
    }`);
}

const INST = /* glsl */ `
  attribute vec4 i0, i1; attribute vec4 color;
  varying vec3 vP, vN; varying vec2 vU; varying vec4 vC; varying vec3 vI;
  uniform float uvScale, uDur; float kS;
  void place(float flex){
    vec3 p = (modelMatrix * vec4(position, 1.)).xyz;
    float birth = i1.z * 10., size = i0.w * 16., low;
    float g = back(sat((uE - birth) / uDur));
    float a = i1.x * 2. * PI, c = cos(a), s = sin(a);
    p.xz = mat2(c, -s, s, c) * p.xz; vec3 n = normal; n.xz = mat2(c, -s, s, c) * n.xz;
    vec3 base = vec3(i0.x * 400. - 200., i0.y * 60. - 10., i0.z * 400. - 200.); low = sinkK(base.xz); size *= low * (uDusk > .5 && distance(base.xz, vec2(-37.966, 27.115)) < .3 ? 0. : 1.); base.y = mix(min(base.y, 1.3), base.y, low);
    vec3 w = base + p * size * vec3(.55 + .45 * g, 1., .55 + .45 * g) * g;
    float t = uTime * 1.1 + base.x * .21 + base.z * .17;
    float sway = flex * color.g * size * p.y;
    w.x += sway * (.011 * sin(t) + .006 * sin(t * 2.7 + p.y * 9.)); w.z += sway * .008 * cos(t * .83);
    w.y += flex * color.g * size * .006 * sin(t * 3.1 + p.x * 14. + p.z * 11.);
    kS = size * g; vP = w; vN = n; vU = uv * uvScale; vC = color; vI = vec3(i1.y, birth, i1.w);
    gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.);
  }`;

const ROND_VS = /* glsl */ `varying vec2 vQ; varying float vLos; varying vec4 vAs; uniform float uTak;
void main(){
  place(1.); float b = vC.a * .5 * kS; vec2 q = (fract(vU * vec2(3., 2.)) - .5) * 2.024; vQ = q; vC.a = 1.;
  vLos = step(.667, vU.x); if (vLos > .5) { float w = fract(dot(position, vec3(37.1, 17.7, 53.3))) * 6.2832; q = mat2(cos(w), sin(w), -sin(w), cos(w)) * q; } // a loose sprig lies any way round
  vAs = vec4(0.);
  vec3 R = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), U = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
  if (uTak > .5) { vec3 as = normalize(vN), V = normalize(cameraPosition - vP), e = as - V * dot(as, V); float l = length(e); e = l > .04 ? e / l : U; vec3 s = cross(V, e); s *= s.y < 0. ? -1. : 1.; vAs = vec4(s, 1.);
    vP += s * -q.y * b * .5 + e * q.x * b * .35; vN = normalize(as * .55 + vec3(0., .75, 0.)); }
  else { vec3 c = vP, F = vec3(viewMatrix[0][2], 0., viewMatrix[2][2]); vP += (R * q.x - U * q.y) * b;
    float l = length(F); if (l > .5) { F /= l; vec3 D = normalize(vP - cameraPosition); vP += D * clamp(dot(c - vP, F) / min(dot(D, F), -.3), -b, b); } } // same picture, upright depth: a sheet of mist no longer cuts a ball in half
  gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);
}`;
const ROND_FS = /* glsl */ `varying vec2 vQ; varying float vLos; varying vec4 vAs; uniform float uTak;
    vec3 bol(vec3 n){ if (vLos > .5) return n; /* a sprig takes the light of the whole shrub */ vec3 F = vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]); if (uTak > .5) { float y = clamp(-vQ.y, -1., 1.); return normalize(n * .8 + vAs.xyz * y * .75 + F * sqrt(1. - y * y) * .25); }
      vec3 R = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), U = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); vec2 q = vQ / max(1., length(vQ)); return normalize(n * .75 + (R * q.x - U * q.y + F * sqrt(max(0., 1. - dot(q, q)))) * .62); }
`;

export function leafMaterial(sh: Shared, tex: THREE.Texture, a: number[], b: number[], opt: { dur?: number; cut?: number; shade?: THREE.Texture; gloss?: number; hour?: number; rond?: 1 | 2 } = {}) { // rond 1: a round tuft that turns to the eye; 2: a bough
  return make(sh, { uLeaf: { value: tex }, uA: { value: V(a) }, uTB: { value: V(b) }, uvScale: { value: 1 }, uDur: { value: opt.dur ?? 1.1 }, uCut: { value: opt.cut ?? .42 }, uGloss: { value: opt.gloss ?? .05 }, uTak: { value: opt.rond === 2 ? 1 : 0 } },
    (opt.rond ? INST + ROND_VS : INST + 'void main(){ place(1.); }'), DAPPLE + (opt.rond ? ROND_FS : '') + /* glsl */ `
    uniform sampler2D uLeaf; uniform vec3 uA, uTB; uniform float uCut, uGloss, uDur;
    varying vec3 vP, vN; varying vec2 vU; varying vec4 vC; varying vec3 vI;
    void main(){
      vec4 t = texture2D(uLeaf, vU); ${opt.rond ? 'if (uPlukAan < .5) t = vec4(vec3(.72, .74, .58), 1.06 - length(vQ) * .6);' : ''}
      float a = (t.a - uCut) / max(fwidth(t.a), .06) + .5;
      if (a < .05) discard; ${WHEN(opt.hour)} /*pass*/ if (uPass > .5) { gl_FragColor = vec4(1.); return; }
      vec3 N = normalize(vN), Vw = normalize(cameraPosition - vP); ${opt.rond ? 'N = bol(N);' : ''}
      float petal = smoothstep(.06, .16, t.b - t.g);
      float hue = fract(vI.x * 7.31), pick = vI.x;
      // no two neighbours alike: blue-green, moss, olive and a few golden crowns
      vec3 tint = mix(uA, uTB, sat(vC.b * .42 + pick * .62 - .06));
      tint = mix(tint, tint * vec3(.74, .88, 1.02), smoothstep(.62, .78, hue) * .85); tint = mix(tint, tint * vec3(1.10, 1.0, .80), (1. - smoothstep(.06, .16, hue)) * .6); tint *= mix(.76, 1.14, fract(pick * 13.7));
      // sunlit tops lean to yellow, the depths of a crown to blue-green
      tint = mix(tint * vec3(.78, .84, .68), tint * vec3(1.05, 1.02, .92), smoothstep(.18, .85, vC.r));
      vec3 alb = mix(lin(t.rgb) * lin(tint) * vec3(1.78, 1.50, 1.60), lin(t.rgb) * vec3(1.15, .50, .72) * mix(.75, 1.15, vC.b), petal);
      float ao = vC.r, lit = vI.z * vC.a; if(uIn > 0.) lit *= mix(1., .25 + .95 * dapple(vP), uIn * (1. - smoothstep(2., 6.5, vP.y)));
      float nd = dot(N, uSun);
      float sun = smoothstep(-.08, .95, nd) * mix(.0, 1., smoothstep(.15, .95, ao)) * lit;
      float thru = pow(sat(dot(-Vw, uSun) * .5 + .5), 3.) * sat(.55 - nd * .5) * ao * lit;
      vec3 c = alb * (SUNC * sun + amb(N.y) * ao * ao * .95);
      c += alb * vec3(1.25, 1.0, .25) * thru * 1.7;
      vec3 h = normalize(uSun + Vw);
      c += SUNC * pow(sat(dot(N, h)), 22.) * uGloss * ao * lit * t.g;
      c += last(vP, N, alb, ao * ao * ${opt.hour === 2 ? '.50' : '.35'});
      c += torch(vP, N, alb) * (.55 + .45 * ao) + alb * vec3(1.1, 1., .3) * torch(vP, -N, vec3(1.)) * .25;
      float m = born(vI.y - .15, uDur, vP).y;
      c *= mix(vec3(1.), vec3(.64, .50, .62), uDusk);
      c *= mix(vec3(1.), vec3(.74, .88, 1.04), uIn * smoothstep(3., 9., distance(vP, cameraPosition)));
      c = haze(c, vP, 1.); ${opt.rond ? `{ // in the Nevelwouden the mist hangs between the crowns, so no tuft sticks out of it on its own
        float nv = 1. - smoothstep(16., 34., length((vP.xz - vec2(-80., -104.)) * vec2(.8, 1.))); if (nv > 0.) c = mix(c, mix(vec3(.60, .62, .64), vec3(.012, .03, .05), uNight), nv * .62 * smoothstep(30., 52., distance(vP, cameraPosition)) * (1. - uDusk)); }` : ''}
      c = glade(c, vP);
      gl_FragColor = vec4(reveal(c, vP, m).rgb, a);
    }`, { side: THREE.DoubleSide, alphaToCoverage: true });
}

export function barkMaterial(sh: Shared, tex: THREE.Texture, c0: number[], c1: number[], dur = 1.1, hour = 0) { // hour 2: the old bark of the night picture, with its own leaning grooves
  return make(sh, { uTex: { value: tex }, uA: { value: V(c0) }, uTB: { value: V(c1) }, uvScale: { value: 1 }, uDur: { value: dur } }, INST + 'void main(){ place(0.); }', DAPPLE + /* glsl */ `
    uniform sampler2D uTex; uniform vec3 uA, uTB; uniform float uDur;
    varying vec3 vP, vN; varying vec2 vU; varying vec4 vC; varying vec3 vI;
    void main(){
      ${WHEN(hour)} float t = texture2D(uTex, vU).r, close = (1. - smoothstep(5., 14., distance(vP, cameraPosition)));
      vec3 alb = lin(mix(uA, uTB, t)); vec3 N = normalize(vN);
      ${hour === 2 ? `{ vec2 g = (texture2D(uTex, vU).gb - .5) * 2.; vec3 dx = cross(dFdy(vP), N), dy = cross(N, dFdx(vP)); vec2 ux = dFdx(vU), uy = dFdy(vU); vec3 T = dx * ux.x + dy * uy.x, B = dx * ux.y + dy * uy.y; N = normalize(N - (T * g.x + B * g.y) * inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)) * 1.5); }` : ''}
      ${hour === 2 ? '' : `{ float h = texture2D(uTex, vU, 1.).r * .022; vec3 dx = dFdx(vP), dy = dFdy(vP), r1 = cross(dy, N), r2 = cross(N, dx); float det = dot(dx, r1); N = normalize(abs(det) * N - sign(det) * (dFdx(h) * r1 + dFdy(h) * r2) * close); }`} // grooves that catch the light
      float ms = smoothstep(.42, .75, texture2D(uNoise, vP.xz * .3 + vP.y * .1).r + .3 * vC.b - .12 * step(vC.b, .01)) * uIn; alb = mix(alb, lin(vec3(.30, .38, .11)) * (.5 + t), ms * .55);${hour === 2 ? ' alb = mix(alb, mix(vec3(.018, .028, .007), vec3(.10, .125, .022), texture2D(uNoise, vP.xz * 1.9 + vP.y).r * .7 + .5 * t), smoothstep(.34, .72, vC.b * .9 + (texture2D(uNoise, vP.xz * .9 + vP.yy * .6).g - .5) * .9));' : ''}
      vec3 c = alb * (SUNC * sat(dot(N, uSun)) * vI.z * vC.a * .8 * (uIn > 0. ? mix(1., dapple(vP), uIn) : 1.) + amb(N.y) * vC.r * mix(1., .7, uIn));
      vec3 Vw = normalize(cameraPosition - vP);
      c += alb * SUNC * pow(1. - sat(dot(N, Vw)), 3.) * sat(dot(N, uSun) + .4) * .4 * vC.r; c += last(vP, N, alb, vC.r * vC.r * (.35 + .8 * t)${hour === 2 ? ' * (.05 + 1.15 * smoothstep(.02, .80, dot(normalize(vN), uLast)))' : ''}) + alb * vec3(.055, .070, .165) * uPlain + torch(vP, N, alb);
      gl_FragColor = reveal(glade(haze(c, vP, 1.), vP), vP, born(vI.y - .15, uDur, vP).y);
    }`);
}

/** two forms of one tree: hour 1 stands there by day, hour 2 on the plain at night; in between both are half there */
const WHEN = (hour = 0) => hour ? `{ float w = fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5453); if (${hour === 1 ? 'w < uPlain * 1.02 - .01' : 'w > uPlain * 1.02 - .01'}) discard; }` : '';

/** grass, flowers and long leaves. By day they wear the colour of the ground they grow from; at night that of the painting */
export function meadowMaterial(sh: Shared, tex: THREE.Texture, land: THREE.IUniform, uB: THREE.IUniform, kind: 'grass' | 'flower' | 'strap' | 'moss') {
  return make(sh, { uLeaf: { value: tex }, uAlb: land, uB, uvScale: { value: 1 }, uDur: { value: 1.1 } }, INST.replace('void place(', 'varying vec3 vG; uniform sampler2D uAlb; uniform vec4 uB; void place(') + `void main(){ place(${kind === 'strap' ? '3.' : '9.'}); vec2 q = vec2(i0.x * 400. - 200., i0.z * 400. - 200.); vG = texture2D(uAlb, vec2((q.x - uB.x) / (uB.y - uB.x), 1. - (q.y - uB.z) / (uB.w - uB.z))).rgb; }`, DAPPLE + /* glsl */ `
    uniform sampler2D uLeaf; varying vec3 vP, vN, vG; varying vec2 vU; varying vec4 vC; varying vec3 vI;
    void main(){
      vec4 t = texture2D(uLeaf, vU); float a = (t.a - .36) / max(fwidth(t.a), .06) + .5; if (a < .05) discard; /*pass*/ if (uPass > .5) { gl_FragColor = vec4(1.); return; }
      float solid = step(.99, vC.a) * step(abs(vU.x - .75) + abs(vU.y - .985), .004), tip = vC.r, l = mix(dot(t.rgb, vec3(.35, .5, .15)) * 1.15, mix(.50, .95, vC.b), solid), petal = max(smoothstep(.02, .14, t.b - t.g), step(vU.x, .25) * step(vU.y, .5) * smoothstep(.36, .52, t.r - t.b)) * (1. - solid);
      vec3 N = normalize(vN), Vw = normalize(cameraPosition - vP), day = lin(vG) * mix(.45, 1.5, tip * l) * mix(vec3(.86, 1.06, .80), vec3(1.10, 1.02, .9), vI.x), night = mix(vec3(.022, .036, .008), mix(vec3(.19, .215, .022), vec3(.34, .27, .035), vI.x * .7 + .3 * vC.b), tip * l);
      ${kind === 'strap' ? 'day = mix(lin(vec3(.20, .36, .08)), lin(vec3(.52, .62, .16)), tip * vC.b); night = mix(vec3(.014, .034, .008), vec3(.24, .30, .030), tip * tip * (.35 + .65 * vC.b));' : ''}
      vec3 flo = lin(t.rgb) * vec3(.72, .58, .84), c = mix(day, flo, petal) * (SUNC * (.30 + .70 * sat(dot(N, uSun))) * vI.z + amb(.7)) * mix(.55, 1., tip);
      if (uPlain > .001) { float p = pool(vP), d = distance(vP, cameraPosition), flat_ = smoothstep(9., 20., d); tip = mix(tip, .62, flat_); night = mix(night, vec3(.085, .095, .035), flat_ * .8); float side = .5 + .5 * sat(dot(N, uLast)); vec3 al = mix(mix(night, vec3(.115, .115, .100), .6 * smoothstep(7., 18., d)), flo * 1.25, petal), lit = al * (amb(.8) * 1.7 + vec3(.80, .78, .86) * smoothstep(3.6, 11., d)) * tip + al * vec3(.95, 1.35, .30) * .16 * tip * tip * (1. - smoothstep(1.5, 5., d)) + al * mix(vec3(3.45, 1.98, .92), vec3(1.9, 1.5, 1.7), petal) * (.055 + 1.45 * p) * (.25 + .75 * tip) * side * (1. - smoothstep(8., 36., d)) + al * vec3(1.6, 1.1, .12) * pow(sat(dot(-Vw, normalize(uGlow + vec3(0., .25, 0.)))), 3.) * tip * tip * (.20 + 1.1 * p) + flo * petal * vec3(.34, .20, .40) * .45${kind === 'moss' ? ' + al * vec3(3.2, 2.0, .62) * (.16 + .62 * smoothstep(.1, .9, dot(N, uLast))) * tip * tip' : ''};
        c = mix(c, lit, uPlain); }
      c += torch(vP, N, day);
      gl_FragColor = vec4(glade(haze(c, vP, 1.), vP), a);
    }`, { side: THREE.DoubleSide, alphaToCoverage: true });
}

/** the summits of the Gletsjer from close by: vertex colour is sky light, sun, layer of rock and how well the place holds snow */
export function peakMaterial(sh: Shared, rock: THREE.Texture) {
  return make(sh, { uRock: { value: rock }, uvScale: { value: 1 } }, /* glsl */ `
    attribute vec4 color; varying vec3 vP, vN; varying vec4 vC;
    void main(){ vec4 w = modelMatrix * vec4(position, 1.); w.y -= 1.6 * (1. - (1. - smoothstep(40., 56., distance(cameraPosition, vec3(-60., 8., -48.))))); vC = color; vN = normalize(mat3(modelMatrix) * normal); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */ `
    uniform sampler2D uRock; varying vec3 vP, vN; varying vec4 vC;
    float tri(vec3 p, vec3 w, float k){ return texture2D(uRock, p.zy * k).r * w.x + texture2D(uRock, p.xz * k).r * w.y + texture2D(uRock, p.xy * k).r * w.z; }
    void main(){
      vec3 N = normalize(vN), tw = pow(abs(N), vec3(3.)); tw /= tw.x + tw.y + tw.z; float d = distance(vP, cameraPosition), near = (1. - smoothstep(8., 40., d));
      float r1 = tri(vP, tw, .11), r2 = tri(vP, tw, .43), e1 = tri(vP + uSun * .22, tw, .11), e2 = tri(vP + uSun * .06, tw, .43), emb = clamp((r1 - e1) * 2.4 + (r2 - e2) * 1.3, -.5, .6);
      float s = vC.a - .5 + (r1 - .5) * .30 + (r2 - .5) * .16, e = max(fwidth(s), .012), snow = smoothstep(-e, e, s), edge = (1. - smoothstep(.0, .10, abs(s))) * (1. - snow);
      float sun = vC.g * clamp(dot(N, uSun) * 1.35 + emb * (1. - .75 * snow), 0., 1.4), ao = vC.r * 1.25;
      vec3 stone = lin(mix(vec3(.27, .225, .215), vec3(.63, .525, .445), sat(vC.b * .65 + r1 * .45 + r2 * .25 - .22))) * (1. - .45 * edge), ice = lin(mix(vec3(.86, .89, .97), vec3(.99, .975, .95), sat(sun)));
      vec3 c = stone * (SUNC * sun + amb(N.y) * ao * .85 + vec3(.16, .10, .05) * ao), cs = ice * (SUNC * sun * .52 + mix(vec3(.25, .30, .46), vec3(.34, .37, .47), N.y) * ao * 1.05);
      c = mix(c, cs, snow); c *= mix(vec3(1.), vec3(.07, .11, .18), uNight);
      gl_FragColor = vec4(haze(c, vP, 1.), 1.);
    }`, {});
}

/** the beach of Tualu: leaves (the vertex colour is their light) and things that carry their own paint (the vertex colour is the paint) */
export function shoreMaterial(sh: Shared, kind: 'leaf' | 'paint', tex?: THREE.Texture) {
  return make(sh, { uTex: { value: tex ?? null }, uvScale: { value: 1 } }, /* glsl */ `
    attribute vec4 color; uniform float uvScale; varying vec3 vP, vN; varying vec2 vU; varying vec4 vC;
    void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vU = uv * uvScale; vC = color; vN = normalize(mat3(modelMatrix) * normal); ${kind === 'leaf' ? 'float t = uTime * .9 + w.x * .8 + w.z * .6; w.xyz += color.g * vec3(.028 * sin(t), .020 * sin(t * 1.3 + w.x * 2.), .022 * cos(t * .8));' : ''} vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */ `
    uniform sampler2D uTex; varying vec3 vP, vN; varying vec2 vU; varying vec4 vC;
    void main(){
      vec3 N = normalize(vN), Vw = normalize(cameraPosition - vP); if (!gl_FrontFacing) N = -N; float a = 1.;
      ${kind === 'leaf' ? `vec4 t = texture2D(uTex, vU); a = (t.a - .42) / max(fwidth(t.a), .06) + .5; if (a < .05) discard; /*pass*/ if (uPass > .5) { gl_FragColor = vec4(1.); return; }
      float k = dot(t.rgb, vec3(.4, .5, .1)), ao = vC.r; vec3 alb = lin(mix(vec3(.09, .25, .07), vec3(.40, .50, .10), sat(vC.b * .60 + k * .75 - .30)) * (.40 + .85 * k));
      float nd = dot(N, uSun), thru = sat(-nd * .7 + .25) * ao, rim = pow(sat(dot(-Vw, uSun) * .5 + .5), 2.);
      vec3 c = alb * (SUNC * (sat(nd) * .75 + .16) * ao + amb(N.y) * ao * .95) + alb * vec3(1.9, 1.35, .22) * thru * (.15 + .75 * rim) + lin(vec3(.95, .74, .22)) * smoothstep(.62, .95, k) * ao * (.06 + .20 * rim); c *= .78;` : `float n = texture2D(uNoise, vP.xz * 1.7 + vP.y * 2.3).r, n2 = texture2D(uNoise, vP.zy * 6.1 + vP.x * 4.).g, petal = vC.a; vec3 alb = lin(vC.rgb) * mix(.70 + .36 * n + .30 * n2, 1., petal);
      float nd = dot(N, uSun); vec3 side = normalize(vec3(-.55, .55, -.25)); // the warm sky opposite, which the painting lets fall on everything close by
      vec3 c = alb * (SUNC * (sat(nd) * .9 + petal * sat(-nd) * .5) + amb(N.y) * mix(.62, .9, petal) + mix(vec3(1.25, .74, .40), vec3(1.05, .86, .80), petal) * sat(dot(N, side) * .75 + .25) * mix(.9, 1., petal)) + alb * SUNC * pow(1. - sat(dot(N, Vw)), 3.) * sat(nd + .5) * .3; c *= .60;`}
      c += torch(vP, N, lin(vec3(.3, .4, .15))) * .6; c *= mix(vec3(1.), vec3(.06, .10, .17), uNight);
      gl_FragColor = vec4(haze(c, vP, 1.), a);
    }`, { side: THREE.DoubleSide, ...(kind === 'leaf' ? { alphaToCoverage: true } : {}) });
}

export function rockMaterial(sh: Shared, tex: THREE.Texture, dur = .8) {
  return make(sh, { uTex: { value: tex }, uvScale: { value: 1 }, uDur: { value: dur } }, INST + 'void main(){ place(0.); }', DAPPLE + /* glsl */ `
    uniform sampler2D uTex; uniform float uDur;
    varying vec3 vP, vN; varying vec2 vU; varying vec4 vC; varying vec3 vI;
    void main(){
      vec3 N = normalize(vN);
      float t = texture2D(uTex, vP.xz * .35 + vP.y * .2).r * .6 + texture2D(uTex, vP.zy * .5).r * .4;
      vec3 alb = lin(mix(vec3(.30, .26, .25), vec3(.72, .64, .54), t) * mix(.82, 1.12, vI.x));
      alb = mix(alb, lin(vec3(.35, .42, .14)) * (.6 + .8 * t), vC.b * step(1.2, vP.y) * .7);
      vec3 c = alb * (SUNC * sat(dot(N, uSun)) * vI.z * .95 + amb(N.y) * vC.r);
      c *= 1. - .45 * (1. - smoothstep(.05, .35, vP.y)); c += torch(vP, N, alb);
      gl_FragColor = reveal(glade(haze(c, vP, 1.), vP), vP, born(vI.y - .1, uDur, vP).y);
    }`);
}

export function seaMaterial(sh: Shared, own: Shared) {
  return make(sh, own, /* glsl */ `
    varying vec3 vP; void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, WATER + /* glsl */ `
    uniform sampler2D uLit; uniform vec4 uB; uniform vec2 uWhale; varying vec3 vP;
    void main(){
      vec2 q = vec2((vP.x - uB.x) / (uB.y - uB.x), 1. - (vP.z - uB.z) / (uB.w - uB.z));
      vec2 o = max(abs(q - .5) - .497, 0.);
      float e = texture2D(uLit, vec2(clamp(q.x, .003, .997) * .5 + .5, clamp(q.y, .003, .997))).r * 2. - 1.;
      float d = sign(e) * e * e * 24. + max(o.x * 300., o.y * 250.);
      vec3 Vw = cameraPosition - vP; float dist = length(Vw); Vw /= dist;
      float far = exp(-dist * .0065);
      vec3 N = ripple(vP.xz, 1., far);
      float n1 = texture2D(uNoise, vP.xz * .013 + uTime * .0012).r, n2 = texture2D(uNoise, vP.xz * vec2(.05, .09) - uTime * vec2(.004, .002)).b;
      float dd = d + (n1 - .5) * 7.;
      vec3 deep = vec3(.005, .088, .112), midc = vec3(.008, .215, .215), shal = vec3(.06, .46, .37);
      vec3 body = mix(shal, midc, smoothstep(.3, 7., dd)); body = mix(body, deep, smoothstep(6., 23., dd + n2 * 5.));
      body *= .80 + .50 * n2 * (.4 + .6 * far) + .25 * n1;
      vec3 c = water(body, N, Vw, 1.);
      // lines of foam that roll in, and a lace along the sand
      float lace = texture2D(uNoise, vP.xz * .16 + uTime * .004).g * .65 + texture2D(uNoise, vP.xz * .43).r * .35;
      float roll = sin(d * 2.3 + uTime * .85 + n1 * 9.) * .5 + .5;
      float foam = smoothstep(.80, .98, roll) * (1. - smoothstep(.8, 5.5, d)) * smoothstep(.38, .62, lace);
      foam += (1. - smoothstep(.1, 1.25, d + sin(uTime * .7 + n1 * 12.) * .28)) * smoothstep(.33, .56, lace);
      float crest = smoothstep(.84, .95, n2) * smoothstep(.52, .72, lace) * .10 * smoothstep(3., 12., d);
      // rings around the whale
      float w = distance(vP.xz, uWhale); foam += smoothstep(.7, 1., sin(w * 2.1 - uTime * 1.6)) * (1. - smoothstep(1.5, 7., w)) * .5 * smoothstep(.35, .6, lace);
      c = mix(c, vec3(1.25, 1.18, 1.05), sat(foam * .85 + crest));
      if (uDusk > .001) { // the evening sea of Tualu: deep blue far off, clear blue-green nearer, long rows that roll in and break on the sand
        const vec2 F0 = vec2(-.2756, .9613); vec2 rel = vP.xz - vec2(-39.23, 23.01); float s0 = max(dot(rel, F0), .5), la = dot(rel, vec2(-F0.y, F0.x)), dr = mix(d, s0 - 3.9, smoothstep(1.5, 5., d)); vec2 pq = vec2(la / (1.5 + s0) * 2.6, log(s0) * 3.4);
        float sw = dr * mix(2.1, 1.2, smoothstep(2., 9., dr)) + uTime * .42 + n1 * 2.5 + (texture2D(uNoise, vP.xz * .045).b - .5) * 2.5, row = sin(sw) * .5 + .5, up = smoothstep(.45, 1., row), fine = texture2D(uNoise, pq * vec2(.30, .55) + uTime * vec2(.004, .012)).r, fine2 = texture2D(uNoise, pq * vec2(.85, 2.1) + uTime * vec2(.006, .024)).g;
        vec3 v1 = ungrade(lin(vec3(.215, .340, .545))), v2 = ungrade(lin(vec3(.050, .440, .530))), v3 = ungrade(lin(vec3(.160, .620, .570))), v4 = ungrade(lin(vec3(.50, .66, .52)));
        vec3 b2 = mix(v4, v3, smoothstep(.1, 1.3, d)); b2 = mix(b2, v2, smoothstep(1.2, 4.6, d)); b2 = mix(b2, v1, smoothstep(5., 15., d));
        b2 *= .46 + .62 * up * (1. - smoothstep(3., 16., dr)) + 1.1 * smoothstep(.30, .72, fine * .5 + fine2 * .5); float f2 = pow(1. - max(dot(normalize(vec3(N.x * .5, 1., N.z * .5)), Vw), 0.), 4.); b2 = mix(b2, mix(vec3(.55, .22, .22), vec3(.28, .18, .30), smoothstep(6., 30., dist)), f2 * .20 * (.2 + fine2));
        // the road of the sun: short bright strokes, close together near the horizon
        vec2 sd = normalize(uSun.xz), pv = vP.xz - cameraPosition.xz; float off = abs(dot(pv, vec2(-sd.y, sd.x))) / (.055 * dist + .30), stroke = smoothstep(.47, .66, fine2 * .55 + fine * .35 + .14 * exp(-off * off)); float road = exp(-off * off * 1.3);
        b2 += vec3(3.0, 1.75, .42) * road * (.06 + .62 * stroke) * smoothstep(.15, .6, d) + vec3(1.5, .95, .40) * smoothstep(.72, .82, fine2 * .6 + fine * .45) * .16 * smoothstep(.5, 2., d);
        float br = smoothstep(.80, .97, row) * (1. - smoothstep(1.6, 3.0, d)) * smoothstep(.15, .5, d), fo = br * smoothstep(.34, .60, lace + .12 * up) + (1. - smoothstep(.06, .34, abs(d - .10 - .12 * sin(uTime * .5 + n1 * 14.) - .25 * (lace - .5)))) * smoothstep(.30, .50, lace + .1) + .45 * smoothstep(.60, .70, lace) * (1. - smoothstep(.2, .9, d));
        b2 = mix(b2, mix(vec3(.62, .56, .60), vec3(1.5, 1.12, .80), smoothstep(.45, .7, lace) * .6 + .4 * road), sat(fo) * .72); c = mix(c, b2, uDusk); foam = mix(foam, sat(fo), uDusk); }
      // patches where the low sun breaks on the swell
      float patch_ = smoothstep(.50, .68, texture2D(uNoise, vP.xz * .0075 + .37).r) * smoothstep(3., 11., d); float gl = smoothstep(.66, .80, texture2D(uNoise, vP.xz * vec2(.17, .52) + uTime * vec2(.011, .019)).r * .6 + n2 * .4);
      c += vec3(2.2, 1.25, .42) * patch_ * gl * .42 * uSky * (1. - uDusk);
      c *= mix(vec3(1.), vec3(.05, .10, .15), uNight); c = haze(c, vP, .9 * (1. - .85 * uDusk));
      float m = born(min(.15 + length(vP.xz - uWhale) * .012, 3.2), 1.2, vP).y;
      vec4 r = reveal(c, vP, m);
      float al = mix(1., smoothstep(-.55, .9, d + foam), m);
      if (al < .02) discard;
      gl_FragColor = vec4(r.rgb, al);
    }`, { transparent: true });
}

export function streamMaterial(sh: Shared, own: Shared = {}) {
  return make(sh, { ...own, uvScale: { value: 1 } }, /* glsl */ `
    attribute vec4 color; uniform float uvScale; varying vec3 vP; varying vec2 vU; varying vec4 vC;
    void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; vU = uv * uvScale; vC = color; gl_Position = projectionMatrix * viewMatrix * w; }`, WATER + DAPPLE + /* glsl */ `
     varying vec3 vP; varying vec2 vU; varying vec4 vC;
    void main(){
      // the water runs from the mountain lakes to the sea
      float start = 3.5 + vC.a * 2.7, m = smoothstep(0., .35, uE - start);
      if (m < .01) discard;
      vec3 Vw = cameraPosition - vP; float dist = length(Vw); Vw /= dist;
      vec2 f = vec2(vU.x * vC.b * 4., vU.y);
      float s1 = texture2D(uNoise, vec2(f.x * .22, f.y * .060 - uTime * .060)).r, s2 = texture2D(uNoise, vec2(f.x * .55, f.y * .13 - uTime * .11)).g;
      vec3 N = normalize(vec3((s1 - .5) * .5, 1., (s2 - .5) * .5));
      float lake = step(.9, vC.b); if (lake > .5) { s1 = texture2D(uNoise, vP.xz * vec2(.05, .11) + uTime * .004).r; s2 = texture2D(uNoise, vP.zx * .21 - uTime * .006).g; N = normalize(vec3((s1 - .5) * .35, 1., (s2 - .5) * .35)); }
      vec3 body = mix(mix(vec3(.012, .22, .26), vec3(.05, .42, .41), s1), mix(vec3(.004, .085, .115), vec3(.012, .20, .22), s1 * .6 + s2 * .4), lake);
      vec3 c = mix(water(body, N, Vw, .5), mix(body * .75, vec3(.05, .16, .10), .25 + .55 * pow(1. - sat(dot(N, Vw)), 4.)) + vec3(.5, .45, .2) * smoothstep(.62, .75, s1 * .5 + s2 * .5), uIn);
      float foam = smoothstep(.60, .80, s2 * .5 + s1 * .25 + vC.r * .42) * mix(1., .30, (1. - smoothstep(14., 40., dist))); c *= mix(1., .62, uIn);
      float front = (1. - smoothstep(0., .5, uE - start - .25));
      c = mix(c, vec3(1.15, 1.16, 1.1), sat(foam * .8 + front)); c *= mix(vec3(1.), vec3(.05, .10, .15), uNight); c += torch(vP, N, vec3(.06, .24, .25));
      gl_FragColor = vec4(glade(haze(c, vP, 1.), vP), m * (1. - smoothstep(.955, 1., vC.a + .016 * (s1 - .5))));
    }`, { transparent: true, side: THREE.DoubleSide });
}

export function fallMaterial(sh: Shared, speed = 1) {
  return make(sh, { uvScale: { value: 1 }, uSp: { value: speed } }, /* glsl */ `
    attribute vec4 color; uniform float uvScale; varying vec3 vP; varying vec2 vU; varying vec4 vC;
    void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; vU = uv * uvScale; vC = color; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */ `
    uniform float uSp; varying vec3 vP; varying vec2 vU; varying vec4 vC;
    void main(){
      float m = smoothstep(0., .4, uE - 3.5 - vC.a * 2.7);
      float w = vC.b * 4., x = vU.x * w;
      float y = vU.y, t = uTime * uSp;
      float a = texture2D(uNoise, vec2(x * .42, y * .055 - t * .34)).r, b = texture2D(uNoise, vec2(x * .95 + .3, y * .11 - t * .55)).g, c0 = texture2D(uNoise, vec2(x * .21 + .6, y * .03 - t * .22)).b;
      float s = a * .45 + b * .35 + c0 * .3;
      float st = texture2D(uNoise, vec2(x * 1.9 + .17, y * .045 - t * .42)).g;
      vec3 deep = vec3(.045, .21, .31), mid = vec3(.20, .46, .58), pale = vec3(.86, .98, 1.02);
      vec3 c = mix(deep, mid, smoothstep(.22, .52, s)); c = mix(c, pale, smoothstep(.46, .74, s * .55 + st * .5)); c *= mix(.72, 1.05, smoothstep(.2, .8, vC.g));
      float e = min(vU.x, 1. - vU.x) * w; float al = smoothstep(.0, .22, e - (b - .45) * .3) * mix(.75, 1., s);
      al *= mix(1., smoothstep(.22, .5, s + .12), vC.g * .35);
      c = c * mix(vec3(1.), vec3(.035, .075, .115), uNight) + torch(vP, normalize(cameraPosition - vP), pale * .5);
      gl_FragColor = vec4(haze(c, vP, 1.), sat(al) * m);
    }`, { transparent: true, side: THREE.DoubleSide, depthWrite: false });
}

export function skyMaterial(sh: Shared) {
  return make(sh, {}, /* glsl */ `varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); gl_Position = vec4(p.xy, p.w * .99999, p.w); }`, /* glsl */ `
    varying vec3 vD;
    void main(){
      vec3 d = normalize(vD); if (d.y < -.08 && uSky >= 1. && uDusk <= 0.) { gl_FragColor = vec4(.3, .35, .5, 1.); return; } /* the sea always covers this */ vec3 c = sky(d);
      // high thin cloud
      vec2 p = d.xz / (abs(d.y) + .12);
      float n = texture2D(uNoise, p * .05 + uTime * .0006).r * .6 + texture2D(uNoise, p * vec2(.13, .22) - uTime * .0009).b * .4;
      float k = smoothstep(.48, .78, n) * smoothstep(.01, .16, d.y) * (1. - uPlain);
      float s = pow(sat(dot(d, uSun)), 3.);
      c = mix(c, mix(vec3(.72, .62, .76), vec3(1.55, 1.1, .74), s + .25) * mix(vec3(1.), vec3(.022, .050, .085), uNight) * mix(vec3(1.), vec3(.80, .30, .32), uDusk), k * mix(.62, .45, uDusk));
      // in the camp the wood goes on behind the last trunks: only high up does the sky come through
      float lf = texture2D(uNoise, vec2(atan(d.x, -d.z) * .55, d.y * .5), 4.).r;
      c = mix(c, mix(vec3(.010, .058, .066), vec3(.07, .15, .085), pow(sat(dot(d, uSun) * .5 + .5), 2.4)) * mix(.55, 1.3, smoothstep(.35, .65, lf)) + vec3(.10, .15, .05) * smoothstep(.30, .90, texture2D(uNoise, vec2(atan(d.x, -d.z) * .5, d.y * .8), 3.5).r) * smoothstep(.02, .6, d.y), uIn * (1. - uNight) * (1. - smoothstep(.70, 1.1, d.y + (lf - .5) * .4)));
      if (uNight > .001) { c *= 1. - .5 * k * uNight; float tr = (1. - smoothstep(.30, .40, d.y + (lf - .5) * .5)); c = mix(c, vec3(.003, .018, .030), tr * uNight * uIn); }
      vec3 far = cameraPosition + d * 900.;
      gl_FragColor = vec4(uSky >= 1. ? c : mix(paint(far), c, uSky), 1.);
    }`, { side: THREE.BackSide, depthWrite: false });
}

/** clouds and smoke: soft sprites that always face the reader */
export function puffMaterial(sh: Shared, tex: THREE.Texture, smoke: boolean, eve = false) {
  return make(sh, { uTex: { value: tex } }, /* glsl */ `
    attribute vec4 i0, i1; varying vec2 vU; varying vec3 vP; varying float vA; varying float vK;
    void main(){
      float life = 1., size = i0.w; vec3 c = i0.xyz;
      ${smoke ? `life = fract(uTime * .018 + i1.y); size *= .55 + 2.1 * life; c += vec3(25. * pow(life, 1.25), 11. * pow(life, .7), -9. * life);` : `c.x += uTime * .12 * i1.w;`}
      vec3 r = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), u = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
      ${smoke ? `float a = i1.z * 6.28 + life * .8; vec2 p = mat2(cos(a), -sin(a), sin(a), cos(a)) * position.xy;` : `vec2 p = position.xy * vec2(i1.z < .5 ? 1. : -1., 1.);`}
      vP = c + (r * p.x + u * p.y) * size;
      float cell = floor(i1.x * 3.99); vU = (uv + vec2(mod(cell, 2.), 1. - floor(cell / 2.))) * .5;
      float d = distance(c, cameraPosition);
      vA = ${smoke ? `(1. - uPlain * .85) * smoothstep(6.3, 7.5, uE) * smoothstep(0., .08, life) * pow(1. - life, .6)` : `${eve ? "uDusk * uDusk" : "(1. - uPlain) * (1. - uDusk * .8)"} * uSky * (1. - i1.y) * smoothstep(size * .35, size * 1.1, d)`}; vK = life;
      gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);
    }`, /* glsl */ `
    uniform sampler2D uTex; varying vec2 vU; varying vec3 vP; varying float vA, vK;
    void main(){
      vec4 t = texture2D(uTex, vU); if (t.a * vA < .01) discard;
      vec3 d = normalize(vP - cameraPosition); float s = pow(sat(dot(d, uSun) * .5 + .5), 2.);
      float l = smoothstep(.35, .98, t.r);
      ${smoke ? `vec3 c = mix(vec3(.085, .06, .075), mix(vec3(.50, .36, .32), vec3(.95, .66, .46), s), l); c += vec3(2.4, .55, .10) * pow(1. - vK, 7.) * (1.1 - l * .6);`
      : `vec3 c = mix(mix(vec3(.22, .23, .44), vec3(.50, .33, .42), s), mix(vec3(.98, .84, .86), vec3(2.3, 1.62, .98), s), l); c = mix(c, vec3(1.0, .62, .55), t.g * .30 * (1. - l));`}
      c *= mix(vec3(1.), mix(vec3(.060, .050, .105), vec3(.016, .038, .066), uIn), uNight); c *= mix(vec3(1.), vec3(1., .55, .50), uDusk);
      ${eve ? `float n = exp(-pow(acos(sat(dot(normalize(d.xz), normalize(uSun.xz)))) * 2.1, 2.)), lo = (1. - smoothstep(.06, .34, d.y)); l = smoothstep(.45, .92, t.r);
      c = ungrade(lin(mix(mix(vec3(.60, .43, .66), vec3(.86, .46, .45), lo * (.4 + .6 * n)), mix(vec3(.99, .72, .68), vec3(1., .74, .46), n * (.35 + .65 * lo)), l))); gl_FragColor = vec4(c, t.a * vA);` : `gl_FragColor = vec4(haze(c, vP, ${smoke ? '.5' : '.10'}), t.a * vA);`}
    }`, { transparent: true, depthWrite: false });
}

/** Everything built or worn by hand and water: boards, rope, stone, painted tubes, cloth. Light is baked per vertex. */
export type Kind = 'wood' | 'rope' | 'stone' | 'bark' | 'paint' | 'cloth' | 'flag' | 'metal' | 'skin';
export function solidMaterial(sh: Shared, kind: Kind, o: { tex?: THREE.Texture; a: number[]; b?: number[]; birth: number; ground: number; pivot?: [number, number]; dapple?: boolean; rough?: number }) {
  const cloth = kind === 'cloth' || kind === 'flag';
  return make(sh, { uTex: { value: o.tex ?? null }, uA: { value: V(o.a) }, uTB: { value: V(o.b ?? o.a) }, uBirth: { value: o.birth }, uGr: { value: o.ground }, uvScale: { value: 1 } }, /* glsl */ `
    attribute vec4 color; uniform float uvScale, uBirth, uGr; varying vec3 vP, vN, vO; varying vec2 vU; varying vec4 vC;
    void main(){
      vec4 w = sink(modelMatrix * vec4(position, 1.)); vO = w.xyz; vC = color; vU = uv * uvScale; vN = normalize(mat3(modelMatrix) * normal);
      float g = back(sat((uE - uBirth) / 1.1)); w.y = uGr + (w.y - uGr) * g; if (g <= 0.) w.y = -40.;
      ${cloth ? `float t = uTime * 1.7 + w.x * 1.9 + w.z * 1.3; float k = color.g; w.xyz += vec3(.06 * sin(t) + .03 * sin(t * 2.3 + w.y * 4.), .012 * sin(t * 1.7), .09 * sin(t * .9 + w.y * 2.) ) * k * ${kind === 'flag' ? '1.' : '.35'}; vN = normalize(vN + k * vec3(.25 * cos(t), 0., .25 * cos(t * .9 + w.y * 2.)));` : ''}
      vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w;
    }`, DAPPLE + /* glsl */ `
    uniform sampler2D uTex; uniform vec3 uA, uTB; uniform float uBirth; varying vec3 vP, vN, vO; varying vec2 vU; varying vec4 vC;
    vec3 bump(vec3 N, float h, float k){ vec3 dx = dFdx(vP), dy = dFdy(vP); vec3 r1 = cross(dy, N), r2 = cross(N, dx); float det = dot(dx, r1); vec3 gr = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2); return normalize(abs(det) * N - gr * k); }
    void main(){
      vec3 N = normalize(vN), Vw = normalize(cameraPosition - vP); ${cloth || kind === 'skin' ? 'if (dot(N, Vw) < 0.) N = -N;' : ''}
      float ao = vC.r, rough = .8, spec = .25; vec3 alb = lin(uA); float near = (1. - smoothstep(4., 26., distance(vP, cameraPosition)));
      ${kind === 'wood' ? `float h = texture2D(uTex, vU).r, h2 = texture2D(uTex, vU * 2.7 + .31).r; alb = lin(mix(uA, uTB, h * .72 + h2 * .18)) * mix(.74, 1.18, vC.b); N = bump(N, texture2D(uTex, vU, 1.5).r * .010, near); rough = .62; spec = .35;` : ''}
      ${kind === 'rope' ? `float h = sin((vU.y * 7. + vU.x * 2.) * 6.2832) * .5 + .5; alb = lin(mix(uA, uTB, h)); N = bump(N, h * .006, near); ` : ''}
      ${kind === 'bark' ? `float h = texture2D(uTex, vU).r; alb = lin(mix(uA, uTB, h)); N = bump(N, texture2D(uTex, vU, 2.).r * .05, near); float ms = smoothstep(.45, .8, texture2D(uNoise, vO.xz * .3 + vO.y * .1).r + .35 * vC.b); alb = mix(alb, lin(vec3(.33, .40, .12)) * (.5 + h), ms * .6);` : ''}
      ${kind === 'stone' ? `vec3 tw = pow(abs(N), vec3(3.)); tw /= tw.x + tw.y + tw.z; float h = texture2D(uTex, vO.zy * .42).r * tw.x + texture2D(uTex, vO.xz * .42).r * tw.y + texture2D(uTex, vO.xy * .42).r * tw.z;
        float f = texture2D(uTex, vO.zy * 1.7).r * tw.x + texture2D(uTex, vO.xz * 1.7).r * tw.y + texture2D(uTex, vO.xy * 1.7).r * tw.z;
        alb = lin(mix(uA, uTB, h * .7 + f * .35)); float hs = texture2D(uTex, vO.zy * .42, 2.5).r * tw.x + texture2D(uTex, vO.xz * .42, 2.5).r * tw.y + texture2D(uTex, vO.xy * .42, 2.5).r * tw.z; vec3 pe = vO + uSun * .035;
        float fl = texture2D(uTex, pe.zy * 1.7).r * tw.x + texture2D(uTex, pe.xz * 1.7).r * tw.y + texture2D(uTex, pe.xy * 1.7).r * tw.z; float hl = texture2D(uTex, (vO + uSun * .14).zy * .42, 1.).r * tw.x + texture2D(uTex, (vO + uSun * .14).xz * .42, 1.).r * tw.y + texture2D(uTex, (vO + uSun * .14).xy * .42, 1.).r * tw.z; float emb = clamp(1. + (f - fl) * 1.2 * near + (h - hl) * 2.0, .35, 1.8); 
        float mn = texture2D(uNoise, vO.xz * .37 + vO.y * .21).g; float ms = smoothstep(.50, .78, vC.b * .9 + (mn - .5) * 1.1 + (hs - .5) * .8);
        alb = mix(alb, lin(mix(vec3(.20, .30, .06), vec3(.52, .60, .15), f * .8 + mn * .4)), ms * .92);
        float wet = (1. - smoothstep(.35, .85, vO.y + (mn - .5) * .5)) * step(vO.y, 1.2) * uWet; alb *= 1. - .5 * wet; rough = mix(.72, .22, wet); spec = mix(.25, .8, wet);` : ''}
      ${kind === 'paint' ? `float h = texture2D(uNoise, vO.xz * .6 + vO.y * .35).r; alb = lin(uA) * mix(.82, 1.1, h); rough = .26; spec = .75;` : ''}
      ${kind === 'cloth' ? `float h = texture2D(uNoise, vU * .7).g; alb = lin(mix(uA, uTB, vC.b)) * mix(.78, 1.12, h);` : ''}
      ${kind === 'flag' ? `alb = lin(texture2D(uTex, vec2(vU.x, 1. - vU.y)).rgb);` : ''}
      ${kind === 'metal' ? `rough = .4; spec = .9;` : ''}
      ${kind === 'skin' ? `float h = texture2D(uNoise, vU * .35).r; alb = lin(mix(uA, uTB, smoothstep(.55, .8, h))); rough = .22; spec = .9;` : ''}
      float sh = vC.a ${kind === 'stone' ? '* emb' : ''} ${o.dapple ? '* dapple(vP)' : ''};
      float nd = dot(N, uSun);
      vec3 c = alb * (SUNC * (${cloth ? 'abs(nd) * .8 + .12' : 'sat(nd)'}) * sh + amb(N.y) * ao * ${o.dapple ? '.74' : '1.'});
      c += alb * vec3(.30, .34, .12) * ao * ${o.dapple ? '.5' : '0.'};                       // green light from the leaves
      vec3 hv = normalize(uSun + Vw); float sp = pow(sat(dot(N, hv)), mix(180., 8., rough));
      float fr = .04 + .96 * pow(1. - sat(dot(N, Vw)), 5.);
      c += SUNC * sp * spec * sh * mix(2.2, .35, rough) + sky(reflect(-Vw, N)) * fr * spec * ao * (1. - rough) * .8;
      ${o.dapple ? 'c += (lamp(vP, N, alb) * mix(1., 1.25, uNight) + torch(vP, N, alb)) * ao; vec3 tl = normalize(uTP - vP); c += torch(vP, tl, vec3(1.)) * pow(sat(dot(N, normalize(tl + Vw))), mix(120., 10., rough)) * spec * .9;' : ''}
      c = haze(c, vP, 1.); ${o.dapple ? 'c = glade(c, vP);' : ''}
      float m = smoothstep(.15, .6, (uE - uBirth) / 1.1);
      gl_FragColor = reveal(c, vP, m);
    }`, { side: cloth || kind === 'skin' ? THREE.DoubleSide : THREE.FrontSide, defines: {} });
}

export function glowMaterial(sh: Shared, birth: number, ground: number) {
  return make(sh, { uBirth: { value: birth }, uGr: { value: ground } }, /* glsl */ `uniform float uBirth, uGr; varying vec3 vP; varying vec3 vN; void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); float g = back(sat((uE - uBirth) / 1.1)); w.y = g <= 0. ? -40. : uGr + (w.y - uGr) * g; vP = w.xyz; vN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */ `
    uniform float uBirth; varying vec3 vP, vN; void main(){ float f = .9 + .1 * sin(uTime * 7. + vP.x * 3.) * sin(uTime * 4.3 + vP.z * 5.); float e = sat(abs(dot(normalize(vN), normalize(cameraPosition - vP)))); gl_FragColor = vec4(vec3(5.2, 2.3, .55) * f * mix(.55, 1.15, e) * smoothstep(uBirth + .7, uBirth + 1.6, uE), 1.); }`, { side: THREE.DoubleSide });
}

/** the pool: deep green glass with the wood mirrored in it, broken where the fall comes down */
export function poolMaterial(sh: Shared, env: THREE.Texture, fall: THREE.Vector2) {
  return make(sh, { uEnv: { value: env }, uFall: { value: fall } }, /* glsl */ `varying vec3 vP; attribute vec4 color; varying vec4 vC; void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; vC = color; gl_Position = projectionMatrix * viewMatrix * w; }`, DAPPLE + /* glsl */ `
    uniform samplerCube uEnv; uniform vec2 uFall; varying vec3 vP; varying vec4 vC;
    void main(){
      vec3 Vw = normalize(cameraPosition - vP); vec2 p = vP.xz; float r = distance(p, uFall); vec2 away = (p - uFall) / max(r, .1);
      float near = (1. - smoothstep(1., 7., r)), d = distance(vP, cameraPosition), f = exp(-d * .05);
      vec2 a = texture2D(uNoise, p * .10 + uTime * vec2(.010, .016)).rg - .5, b = texture2D(uNoise, p.yx * .33 - uTime * vec2(.022, .014)).gr - .5, c0 = texture2D(uNoise, p * .9 + uTime * vec2(-.03, .04)).rg - .5;
      float ring = sin(r * 7.5 - uTime * 5.) * near * .10;
      vec2 n2 = (a * .20 + b * .12 * f + c0 * .035 * f) * (.45 + 1.2 * near) + away * ring; vec3 N = normalize(vec3(n2.x, 1., n2.y));
      float fr = .03 + .97 * pow(1. - max(dot(N, Vw), 0.), 4.2);
      vec3 R = reflect(-Vw, N); R.y = abs(R.y);
      // the mirror image was taken from the middle of the pool: bend the ray so that near things stay near
      vec3 o = vP - uCamp; float B = dot(o, R), T = -B + sqrt(max(B * B - dot(o, o) + 190., 0.)); vec3 q = o + R * T;
      vec3 mir = textureCube(uEnv, vec3(-q.x, q.y, q.z)).rgb; mir = mix(mir, mir * vec3(.035, .075, .13) + vec3(.002, .010, .018), uNight);
      float edge = smoothstep(.72, 1.02, vC.r), sun = dapple(vP);
      vec3 body = mix(vec3(.006, .165, .235), vec3(.022, .36, .39), edge * .8 + near * .35) * (.62 + .75 * sun);
      float ca = texture2D(uNoise, p * .42 + a * .6 + uTime * .012).b; body += vec3(.07, .32, .26) * smoothstep(.70, .92, ca) * sun * .55;
      body *= mix(1., .07, uNight); vec3 c = mix(body, mir, sat(fr * .80 + .06)); c += torch(vP, N, vec3(.05, .22, .24)); { vec3 tl = normalize(uTP - vP); c += torch(vP, tl, vec3(1.)) * pow(sat(dot(N, normalize(tl + Vw))), 90.) * 1.6; }
      c += SUNC * pow(sat(dot(normalize(R), uSun)), 260.) * 5. * sun;
      float lace = texture2D(uNoise, p * .55 - away * uTime * .10).g * .6 + texture2D(uNoise, p * 1.5 - away * uTime * .22).r * .4;
      float foam = (1. - smoothstep(.2, 3.2, r)) * smoothstep(.36, .60, lace + .28 * (1. - smoothstep(.2, 1.6, r))) + smoothstep(.95, 1.0, vC.r) * smoothstep(.5, .62, lace) * .4;
      float spark = smoothstep(.86, .93, texture2D(uNoise, p * 1.3 + uTime * .05).g * .5 + texture2D(uNoise, p * 2.1 - uTime * .04).r * .5) * sun * f;
      c = mix(c, vec3(1.0, 1.12, 1.10) * (.62 + .5 * sun) * mix(vec3(1.), vec3(.035, .07, .10), uNight) + torch(vP, N, vec3(.8)), sat(foam)); c += vec3(1.3, 1.3, 1.0) * spark * (1. - .9 * uNight);
      float m = smoothstep(5.9, 6.5, uE); gl_FragColor = vec4(mix(haze(c, vP, 1.), glade(c, vP), uIn), m);
    }`, { transparent: true });
}

/** soft light: shafts between the trees, spray, a small fire. kind per instance */
export function airMaterial(sh: Shared, mode: 'shaft' | 'ray' | 'spray' | 'flame' | 'mote' | 'mist') {
  const common = 'vec3 r = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), u = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);';
  const vs = {
    shaft: `vec3 ax = uSun; vec3 sd = normalize(cross(ax, cameraPosition - i0.xyz)); vP = i0.xyz + ax * (position.y + .5) * i0.w + sd * position.x * i1.x;`,
    ray: `vec3 ax = normalize(vec3(.46, .80, -.12)); vec3 sd = normalize(cross(ax, cameraPosition - i0.xyz)); vP = i0.xyz + ax * (position.y + .5) * i0.w + sd * position.x * i1.x * (1.4 - position.y);`,
    spray: `float l = fract(uTime * i1.y + i1.z); vL = l; vec3 c = i0.xyz + vec3(sin(i1.z * 40.) * l * 1.5 * i1.w, (l * 1.1 - l * l * .9) * i1.w, (.3 + .8 * i1.z) * l * i1.w); vP = c + (r * position.x + u * position.y) * i0.w * (.5 + l);`,
    flame: `float l = fract(uTime * i1.y + i1.z); vL = l; vec3 c = i0.xyz + vec3(sin(i1.z * 40. + uTime * 3.) * .09 * (1. - l), l * .95, cos(i1.z * 31.) * .10 * (1. - l)); vP = c + (r * position.x + vec3(0., 1., 0.) * position.y * 1.5) * i0.w * (1. - l * .75);`,
    mote: `vec3 c = i0.xyz + vec3(sin(uTime * .21 + i1.z * 50.), sin(uTime * .17 + i1.z * 23.) * .5, cos(uTime * .19 + i1.z * 71.)) * .7; vL = .5 + .5 * sin(uTime * .9 + i1.z * 90.); vP = c + (r * position.x + u * position.y) * i0.w;`,
    mist: `vec3 c = i0.xyz + vec3(sin(uTime * .05 + i1.z * 40.) * 2.5, 0., cos(uTime * .04 + i1.z * 23.) * 1.5); vL = smoothstep(i0.w * .25, i0.w * .9, distance(c, cameraPosition)); vP = c + (r * position.x + vec3(0., 1., 0.) * position.y * .42) * i0.w;`,
  }[mode];
  const fs = {
    mist: `float e = (1. - smoothstep(.0, 1., length(vU * 2. - 1.))), n = texture2D(uNoise, vU * vec2(.30, .16) + vec2(vK * 3.1 + uTime * .0016, vK)).r * .65 + texture2D(uNoise, vU * vec2(.8, .5) - uTime * .002 + vK).b * .35; gl_FragColor = vec4(vec3(.66, .72, .78) * e * smoothstep(.26, .72, n) * .40 * i1f * vL * uSky * mix(1., .10, uNight) * (1. - uPlain), 1.);`,
    shaft: `float e = sat(1. - abs(vU.x * 2. - 1.)); float n = texture2D(uNoise, vec2(vU.x * .35 + vK, uTime * .006)).r; float a = pow(e, 1.6) * smoothstep(0., .22, vU.y) * (1. - smoothstep(.45, 1., vU.y)) * smoothstep(.34, .70, n); gl_FragColor = vec4(vec3(1.5, 1.22, .58) * a * .24 * uIn * (1. - uNight) * smoothstep(3.5, 9., distance(vP, cameraPosition)), 1.);`,
    ray: `float e = sat(1. - abs(vU.x * 2. - 1.)); float n = texture2D(uNoise, vec2(vU.x * .2 + vK, uTime * .003)).r; gl_FragColor = vec4(vec3(1.35, .95, .48) * pow(e, 1.5) * smoothstep(0., .10, vU.y) * (1. - smoothstep(.12, .62, vU.y)) * (.35 + n) * .17 * uSky * (1. - uIn) * (1. - uNight), 1.);`,
    spray: `float e = (1. - smoothstep(.0, 1., length(vU * 2. - 1.))); float a = e * e * smoothstep(0., .12, vL) * (1. - vL) * smoothstep(6.6, 7.6, uE); gl_FragColor = vec4(vec3(.72, .90, .92) * a * .20 * mix(1., .05, uNight), 1.);`,
    flame: `vec2 q = vU * 2. - 1.; q.x *= 1. + .8 * max(q.y, 0.); float e = (1. - smoothstep(.1, 1., length(q))); gl_FragColor = vec4(mix(vec3(3.6, 1.9, .5), vec3(2.2, .35, .04), vL) * e * (1. - vL) * .8 * smoothstep(7., 8., uE), 1.);`,
    mote: `float e = (1. - smoothstep(0., 1., length(vU * 2. - 1.))); gl_FragColor = vec4(mix(vec3(1.9, 1.5, .6), vec3(4.6, 2.5, .5), uNight) * e * e * vL * uIn, 1.);`,
  }[mode];
  return make(sh, {}, DAPPLE + `attribute vec4 i0, i1; varying vec2 vU; varying vec3 vP; varying float vL, vK, i1f; void main(){ ${common} vU = uv; i1f = i1.w; vL = 0.; vK = i1.z; ${vs} gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`, DAPPLE + `varying vec2 vU; varying vec3 vP; varying float vL, vK, i1f; void main(){ ${fs} }`, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
}

/** mist in the beam, seen from the reader's eye: single scattering along the line of sight, as far as the scene allows */
export function beamMaterial(sh: Shared, own: Shared) {
  return make(sh, own, 'varying vec2 vU; void main(){ vU = uv; gl_Position = vec4(position.xy, 0., 1.); }', /* glsl */ `
    uniform sampler2D uDepth; uniform mat4 uInv; uniform vec3 uEye; varying vec2 vU;
    void main(){
      if (uTI < .001) { gl_FragColor = vec4(0., 0., 0., 1.); return; }
      float z = texture2D(uDepth, vU).r; vec4 e = uInv * vec4(vec3(vU, z) * 2. - 1., 1.); vec3 v = e.xyz / e.w - uEye; float end = min(length(v), 24.); v = normalize(v);
      // more samples where the lamp is near: equal steps of angle, as seen from the lamp
      float mid = dot(uTP - uEye, v), D = max(length(uEye + v * mid - uTP), .012), a = atan(-mid, D), b = atan(end - mid, D);
      float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), L = 0.;
      for (int i = 0; i < STEPS; i++) {
        float t = clamp(mid + D * tan(mix(a, b, (float(i) + j) / float(STEPS))), 0., end); vec3 p = uEye + v * t, d = normalize(p - uTP);
        float c = dot(d, -v), g = .45, ph = .20 + .18 * (1. - g * g) / pow(1. + g * g - 2. * g * c, 1.5);
        float mist = .55 + .9 * texture2D(uNoise, p.xz * .05 + vec2(p.y * .07 + uTime * .006, uTime * .004)).r;
        L += torchCone(p) * torchSeen(p) * ph * mist;
      }
      gl_FragColor = vec4(TORCHC * uTI * .017 * L * (b - a) / (D * float(STEPS)), 1.);
    }`, { depthTest: false, depthWrite: false, defines: { STEPS: 18 }, transparent: true, blending: THREE.NoBlending });
}

/** a printed or painted sheet. In the world it takes part in the light; held before the eye it shows exactly the colours of its picture */
export function artMaterial(sh: Shared, tex: THREE.Texture | null) {
  return make(sh, { uTex: { value: tex }, uHas: { value: tex ? 1 : 0 }, uShow: { value: 0 }, uvScale: { value: 1 } }, /* glsl */ `
    attribute vec4 color; uniform float uvScale; varying vec3 vP, vN; varying vec2 vU; varying vec4 vC; void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vU = uv * uvScale; vC = color; gl_Position = projectionMatrix * viewMatrix * w; }`, DAPPLE + /* glsl */ `
    uniform sampler2D uTex; uniform float uShow, uHas; varying vec3 vP, vN; varying vec2 vU; varying vec4 vC;
    void main(){
      vec3 t = mix(vec3(.86, .76, .58), texture2D(uTex, vU).rgb, uHas), a = lin(t); vec3 N = normalize(vN);
      vec3 c = a * (SUNC * sat(dot(N, uSun) * .7 + .3) * (uIn > 0. ? mix(1., .35 + .65 * dapple(vP), uIn) : 1.) * .62 + amb(.6) * 1.1 + vec3(.34, .24, .13) * mix(1., .5, uNight)) * mix(1., vC.r, .7) + torch(vP, N, a) + lamp(vP, N, a) * .5;
      c = glade(haze(c, vP, 1.), vP); gl_FragColor = vec4(mix(c, ungrade(a), uShow), 1.);
    }`, { side: THREE.DoubleSide });
}
/** the glass of the torch: brightest when it looks straight at you */
export function lensMaterial(sh: Shared) {
  return make(sh, {}, 'varying vec3 vP; void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }', /* glsl */ `
    varying vec3 vP; void main(){ float f = sat(dot(normalize(cameraPosition - vP), uTD)); gl_FragColor = vec4(mix(vec3(.05, .06, .07), TORCHC * (.5 + 7. * pow(f, 6.)), sat(uTI * .05)), 1.); }`, { side: THREE.DoubleSide });
}
/** the golden butterfly of the four friends */
export function butterflyMaterial(sh: Shared, tex: THREE.Texture) {
  return make(sh, { uTex: { value: tex } }, /* glsl */ `
    attribute vec4 i0, i1; attribute float side; varying vec2 vU; varying float vS, vE; varying vec3 vP;
    void main(){
      float beat = sin(uTime * 7.5 + i1.y * 9.), open = .52 + .42 * beat * (.55 + .45 * sin(uTime * .9 + i1.y * 5.));
      vec3 p = vec3(position.x * side * cos(open), position.y * .96, position.x * sin(open) * abs(side)); if (side == 0.) p = position;
      float t = -.42 + .1 * beat; p.yz = mat2(cos(t), sin(t), -sin(t), cos(t)) * p.yz; float r = .28 * sin(i1.y * 17.); p.xy = mat2(cos(r), sin(r), -sin(r), cos(r)) * p.xy;
      float c = cos(i1.x), s = sin(i1.x); p.xz = vec2(c * p.x + s * p.z, -s * p.x + c * p.z);
      vec3 w = i0.xyz + p * i0.w + vec3(.25 * sin(uTime * .8 + i1.y * 11.), .22 * sin(uTime * 1.3 + i1.y * 7.) + .05 * beat, .2 * cos(uTime * .7 + i1.y * 3.)) * i0.w;
      vP = w; vU = uv; vS = i1.z; vE = i1.w; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.);
    }`, /* glsl */ `
    uniform sampler2D uTex; varying vec2 vU; varying float vS, vE; varying vec3 vP;
    void main(){ float a = texture2D(uTex, vU).r; if (vS < .001) discard; float l = smoothstep(.45, .95, a);
      vec3 gold = mix(mix(vec3(1.9, .62, .02), vec3(2.6, .92, .06), uNight), mix(vec3(3.8, 2.0, .18), vec3(5.2, 3.7, 1.15), uNight), l) * (1. + .6 * vE);
      float alpha=smoothstep(.05,.28,a)*mix(.90,1.,l)*vS;
      if(vS < .999){
        // A handful of soft, tiny stars inside the wing envelope, held in world space.
        vec2 grid=vU*vec2(12.,9.), cell=floor(grid), q=fract(grid)-.5;
        float r=fract(sin(dot(cell,vec2(127.1,311.7)))*43758.5);
        float pulse=4.*vS*(1.-vS), small=.07+.06*r;
        float core=exp(-dot(q,q)/(small*small))*step(.74,r);
        float rays=exp(-abs(q.x)*27.-abs(q.y)*10.)+exp(-abs(q.y)*27.-abs(q.x)*10.);
        float sparkle=pulse*min(1.,core+.22*rays*step(.74,r))*.62;
        alpha*=smoothstep(r-.18,r+.16,vS);
        gold=mix(gold,vec3(3.2,2.1,1.0),sparkle);
        alpha=max(alpha,sparkle*max(.25,smoothstep(.02,.22,a)));
      }
      if(alpha<.014)discard; gl_FragColor=vec4(gold,alpha); }`, { transparent: true, depthWrite: false, side: THREE.DoubleSide });
}

/** dark, still water between the dead trees */
export function swampMaterial(sh: Shared) {
  return make(sh, {}, /* glsl */ `varying vec3 vP; void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */ `
    varying vec3 vP; void main(){
      vec3 V = cameraPosition - vP; float dist = length(V); V /= dist; float far = exp(-dist * .02);
      vec2 a = texture2D(uNoise, vP.xz * .11 + uTime * .004).rg - .5, b = texture2D(uNoise, vP.xz * .31 - uTime * .006).gb - .5; vec3 N = normalize(vec3((a.x + b.x) * .10 * far, 1., (a.y + b.y) * .10 * far));
      vec3 r = reflect(-V, N); r.y = abs(r.y); float f = .05 + .80 * pow(1. - sat(dot(N, V)), 3.5); float weed = smoothstep(.50, .66, texture2D(uNoise, vP.xz * .17 + 3.).r + .25 * texture2D(uNoise, vP.xz * .9).b - .12);
      vec3 body = mix(vec3(.020, .048, .036), vec3(.10, .17, .035) * (.6 + texture2D(uNoise, vP.xz * 1.7).r), weed) * mix(1., .12, uNight);
      gl_FragColor = reveal(haze(mix(body, sky(r) * .85, f * (1. - .8 * weed)), vP, 1.), vP, smoothstep(5.2, 6.4, uE));
    }`);
}

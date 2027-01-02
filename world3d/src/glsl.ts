/** One lighting model for the whole world, so land, leaves, wood and water belong together. */
export const COMMON = /* glsl */ `
precision highp float;
uniform float uTime, uE, uSky;
uniform mat4 uHero;
uniform sampler2D uMap, uNoise;
uniform vec3 uSun, uSunC;
uniform float uNight, uPass, uDusk, uIn;
uniform vec3 uTP, uTD; uniform float uTI; uniform mat4 uTM; uniform sampler2D uTS;
#define SUNC uSunC
#define PI 3.14159265
vec3 lin(vec3 c){ return pow(max(c, 0.), vec3(2.2)); }
float sat(float x){ return clamp(x, 0., 1.); }
// inverse of the film curve in post.ts: painted pixels come out of the grading exactly as they went in
vec3 ungrade(vec3 y){
  y = clamp(y, 0., .985);
  vec3 a = 2.43 * y - 2.51, b = .59 * y - .03, c = .14 * y;
  return max((-b - sqrt(max(b * b - 4. * a * c, 0.))) / (2. * a), 0.);
}
// the painting, seen from the exact spot it was painted from: anything can wear it
vec3 paint(vec3 wp){
  vec4 q = uHero * vec4(wp, 1.);
  vec2 uv = q.xy / max(q.w, .001) * .5 + .5;
  vec2 o = max(abs(uv - .5) - .5, 0.);
  float off = smoothstep(0., .004, max(o.x, o.y));
  float dark = exp(-length(o * vec2(1.5, 1.)) * 3.2);
  vec3 desk = lin(vec3(.135, .085, .052)) * (.35 + .65 * dark);
  return ungrade(q.w < 0. ? desk * .35 : mix(lin(texture2D(uMap, clamp(uv, 0., 1.)).rgb), desk, off));
}
// how far a thing born at b has become real: x = growth, y = material
vec2 born(float b, float dur, vec3 wp){
  float u = sat((uE - b) / dur);
  float n = texture2D(uNoise, wp.xz * .021).r * .6 + texture2D(uNoise, wp.xz * .11).g * .4;
  float m = smoothstep(0., .34, (uE - b) / dur * .9 - .28 - n * .42);
  return vec2(u, m);
}
float back(float u){ float s = .9, v = u - 1.; return u <= 0. ? 0. : 1. + (s + 1.) * v * v * v + s * v * v; }
vec3 sky(vec3 d){
  float h = max(d.y, 0.), s = max(dot(d, uSun), 0.);
  vec2 f = d.xz / max(length(d.xz), 1e-4); float side = dot(f, normalize(uSun.xz)) * .5 + .5;
  vec3 hor = mix(vec3(.34, .40, .66), vec3(1.22, .78, .46), pow(side, 3.0));
  vec3 mid = mix(vec3(.115, .25, .58), vec3(.34, .40, .66), pow(side, 2.6));
  vec3 top = vec3(.05, .13, .37);
  vec3 c = mix(hor, mid, smoothstep(0., .15, h)); c = mix(c, top, smoothstep(.10, .7, h));
  if (uDusk > .001) c = mix(c, mix(mix(vec3(1.25, .36, .07), vec3(.74, .17, .30), smoothstep(0., .20, h)), vec3(.20, .10, .46), smoothstep(.14, .62, h)) * mix(.55, 1.15, side), uDusk);
  c += mix(vec3(1.5, .95, .45), vec3(1.5, .48, .16), uDusk) * (pow(s, 7.) * .28 + pow(s, 60.) * .7) + vec3(5., 3.4, 1.1) * smoothstep(.9988, .9993, s) * uDusk;
  if (uNight > .001) { // the deep teal night of the four friends, with a few large stars
    vec3 n = mix(vec3(.012, .070, .115), vec3(.004, .020, .052), smoothstep(0., .55, h));
    vec2 g = vec2(atan(d.x, -d.z) * 22., d.y * 26.), id = floor(g), q = fract(g) - .5; float r = fract(sin(dot(id, vec2(41.3, 289.1))) * 43758.5);
    q += (vec2(fract(r * 57.), fract(r * 91.)) - .5) * .6; n += vec3(.75, .88, 1.) * step(.80, r) * smoothstep(.10, .0, length(q)) * (.3 + 1.6 * fract(r * 13.)) * smoothstep(.05, .3, h);
    // away from the trees: the last light lies along the horizon and the Milky Way stands above it, as in the picture of the plains
    n = mix(n, mix(vec3(.50, .17, .085), vec3(.085, .045, .15), smoothstep(.0, .13, h)), smoothstep(.30, .0, h) * (1. - uIn));
    vec3 ax = normalize(vec3(.62, .52, .59)); float mw = dot(d, ax), al = atan(dot(d, normalize(cross(ax, vec3(0., 1., 0.)))), dot(d, cross(ax, normalize(cross(ax, vec3(0., 1., 0.))))));
    vec4 dust = texture2D(uNoise, vec2(al * .32, mw * .8)); float band = exp(-mw * mw * 46.) * (.35 + 1.1 * smoothstep(.35, .75, dust.r)) * (1. - .75 * exp(-pow(mw * 16. + (dust.g - .5) * 2.4, 2.)) * smoothstep(.35, .6, dust.b));
    vec2 g2 = vec2(al * 70., mw * 70.), i2 = floor(g2), q2 = fract(g2) - .5; float r2 = fract(sin(dot(i2, vec2(127.1, 311.7))) * 43758.5); q2 += (vec2(fract(r2 * 57.), fract(r2 * 91.)) - .5) * .6;
    n += (1. - uIn) * smoothstep(.06, .35, h) * (band * mix(vec3(.10, .10, .34), vec3(.42, .22, .50), smoothstep(.45, .7, dust.g)) + vec3(.8, .85, 1.) * smoothstep(.17, .03, length(q2)) * step(.80 - .35 * band, r2) * (.25 + 1.1 * fract(r2 * 13.)));
    c = mix(c, n, uNight);
  }
  return c;
}
vec3 haze(vec3 c, vec3 wp, float amt){
  vec3 v = wp - cameraPosition; float d = length(v);
  vec3 dir = v / d; dir.y = max(dir.y, 0.) * .5 + .015;
  float low = exp(-max(wp.y, 0.) * .035);
  float f = 1. - exp(-pow(max(d - 55., 0.) * .00165, 1.6) * (.35 + .75 * low) * amt);
  // gold lies low over the land, slate blue hangs around the peaks; brighter towards the sun
  float sd = pow(sat(dot(v / d, uSun) * .5 + .5), 3.5);
  float gold = smoothstep(170., 420., d);
  vec3 air = mix(mix(vec3(.15, .20, .25), mix(vec3(.34, .29, .24), vec3(.98, .62, .28), sd), gold), mix(vec3(.055, .095, .185), vec3(.20, .20, .28), sd), smoothstep(1., 42., wp.y));
  return mix(c, mix(mix(air, vec3(.62, .26, .20), uDusk * .7), mix(vec3(.050, .026, .070), vec3(.006, .034, .055), uIn), uNight), f * .90);
}
vec3 amb(float up){ return mix(mix(vec3(.20, .17, .13), vec3(.23, .46, .80), up * .5 + .5), mix(vec3(.004, .012, .020), vec3(.012, .040, .075), up * .5 + .5) + (1. - uIn) * mix(vec3(.050, .030, .030), vec3(.055, .050, .125), up * .5 + .5), uNight); }
// ---- the torch: one real spot light with a shadow map. What it shines on and what hangs in the air use the same function.
float torchSeen(vec3 p){
  vec3 d = uTP - p; vec4 q = uTM * vec4(p + d / max(length(d), .01) * .055, 1.); if (q.w <= 0.) return 0.;
  vec3 s = q.xyz / q.w * .5 + .5; if (abs(s.x - .5) > .5 || abs(s.y - .5) > .5) return 0.;
  vec2 e = 1.3 / vec2(textureSize(uTS, 0)); float v = 0.;
  for (int i = 0; i < 4; i++) v += step(s.z, texture2D(uTS, s.xy + e * (vec2(i & 1, i >> 1) * 2. - 1.) * .75).r);
  return v * .25;
}
float torchCone(vec3 p){ vec3 d = p - uTP; float c = dot(d / max(length(d), .001), uTD); return smoothstep(.848, .985, c) * .62 + smoothstep(.962, .998, c) * .9 + smoothstep(.55, .95, c) * .035; }
const vec3 TORCHC = vec3(1.0, .70, .36);
vec3 torch(vec3 p, vec3 n, vec3 alb){
  if (uTI < .001) return vec3(0.);
  vec3 d = uTP - p; float r2 = dot(d, d), k = torchCone(p); if (k < .002) return vec3(0.);
  return alb * TORCHC * uTI * k / (r2 + .5) * torchSeen(p) * (sat(dot(n, d) / sqrt(r2)) * .8 + .2);
}
vec4 reveal(vec3 c, vec3 wp, float m){
  float rim = 4. * m * (1. - m);
  return vec4(mix(paint(wp), c, m) + vec3(1.5, .70, .16) * rim * rim * .20, 1.);
}
`;

export const WATER = /* glsl */ `
vec3 ripple(vec2 p, float k, float far){
  vec2 a = texture2D(uNoise, p * .047 * k + uTime * vec2(.006, .011)).rg - .5;
  vec2 b = texture2D(uNoise, p.yx * .11 * k - uTime * vec2(.013, .008)).rg - .5;
  vec2 c = texture2D(uNoise, p * .31 * k + uTime * vec2(-.021, .027)).gr - .5;
  vec2 n = (a * .9 + b * .7 * far + c * .6 * far * far);
  return normalize(vec3(n.x * .55, 1., n.y * .55));
}
vec3 water(vec3 body, vec3 n, vec3 v, float gloss){
  float f = .025 + .975 * pow(1. - max(dot(n, v), 0.), 5.);
  vec3 r = reflect(-v, n); r.y = abs(r.y) + .02;
  vec3 c = mix(body, sky(normalize(r)) * .9, f * .85);
  float s = max(dot(normalize(r), uSun), 0.);
  c += vec3(6., 3.9, 1.7) * (pow(s, 420.) * 1.5 + pow(s, 60.) * .045) * vec3(1., .86, .62) * gloss;
  return c;
}
`;

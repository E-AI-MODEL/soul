/** One lighting model for the whole world, so land, leaves, wood and water belong together. */
export const COMMON = /* glsl */ `
precision highp float;
uniform float uTime, uE, uSky;
uniform mat4 uHero;
uniform sampler2D uMap, uNoise;
uniform vec3 uSun;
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
  c += vec3(1.5, .95, .45) * (pow(s, 7.) * .28 + pow(s, 60.) * .7);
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
  return mix(c, air, f * .90);
}
const vec3 SUNC = vec3(3.55, 2.50, 1.28);
vec3 amb(float up){ return mix(vec3(.20, .17, .13), vec3(.23, .46, .80), up * .5 + .5); }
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

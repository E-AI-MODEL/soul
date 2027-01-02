/** One lighting model for the whole world, so land, leaves, wood and water belong together. */
export const COMMON = /* glsl */ `
precision highp float;
uniform float uTime, uE, uSky;
uniform mat4 uHero;
uniform sampler2D uMap, uNoise;
uniform vec3 uSun, uSunC;
uniform float uNight, uPass, uDusk, uIn;
uniform float uPlain; uniform vec3 uGlow, uWay, uAlong, uLast, uPool; // the night over the plains of Borealis: where the last light lies, the Milky Way, the warm light from the side, the lit spot in the grass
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
  float age = (uE - b) / dur;
  // With normalized noise <= 1, both growth and material are saturated here.
  if(age >= 1.20) return vec2(1.);
  float u = sat(age);
  float n = texture2D(uNoise, wp.xz * .021).r * .6 + texture2D(uNoise, wp.xz * .11).g * .4;
  float m = smoothstep(0., .34, age * .9 - .28 - n * .42);
  return vec2(u, m);
}
float back(float u){ float s = .9, v = u - 1.; return u <= 0. ? 0. : 1. + (s + 1.) * v * v * v + s * v * v; }
// The map draws mountains and woods far larger than the country between them. Whoever stands on the plain at night sees them as the
// painting does: every place at its own bearing, in its own order, but low along the horizon.
float sinkK(vec2 p){ return mix(1., .36, uPlain * smoothstep(27., 44., distance(p, cameraPosition.xz))); }
vec4 sink(vec4 w){ w.y = mix(min(w.y, 1.3), w.y, sinkK(w.xz)); return w; }
float skyPoints(vec2 g){
  vec2 id = floor(g), q = fract(g) - .5; float r = fract(sin(dot(id, vec2(41.3, 289.1))) * 43758.5);
  q += (vec2(fract(r * 57.), fract(r * 91.)) - .5) * .6;
  return step(.80, r) * (1. - smoothstep(0., .10, length(q))) * (.3 + 1.6 * fract(r * 13.));
}
vec3 skyStars(vec2 s, float band, float core, float tier){
  vec2 j = floor(s), o = fract(s) - .5;
  float h1 = fract(sin(dot(j, vec2(127.1, 311.7))) * 43758.5), h2 = fract(h1 * 57.3), h3 = fract(h1 * 91.7);
  o += (vec2(h2, h3) - .5) * .7;
  float on = step(.90 - (.24 * band + .30 * core) * (.5 + tier * .5), h1), r = .075 + .10 * h3 * h3;
  return mix(vec3(.55, .72, 1.), vec3(1., .90, .80), step(.8, h2)) * on * (1. - smoothstep(0., r, length(o))) * (.35 + 2.4 * pow(h3, 5.) + band * .5);
}
vec3 sky(vec3 d){
  float h = max(d.y, 0.), s = max(dot(d, uSun), 0.);
  vec2 f = d.xz / max(length(d.xz), 1e-4); float side = dot(f, normalize(uSun.xz)) * .5 + .5;
  vec3 hor = mix(vec3(.34, .40, .66), vec3(1.22, .78, .46), pow(side, 3.0));
  vec3 mid = mix(vec3(.115, .25, .58), vec3(.34, .40, .66), pow(side, 2.6));
  vec3 top = vec3(.05, .13, .37);
  vec3 c = mix(hor, mid, smoothstep(0., .15, h)); c = mix(c, top, smoothstep(.10, .7, h));
  if (uDusk > .001) { // the evening of the painting: gold around the sun, rose, then lilac and clear blue above
    float e = d.y, nr = exp(-pow(acos(clamp(dot(f, normalize(uSun.xz)), -1., 1.)) * 1.55, 2.));
    vec3 p = mix(vec3(.86, .50, .60), vec3(1.0, .68, .22), nr); p = mix(p, mix(vec3(.90, .50, .55), vec3(.98, .62, .24), nr), smoothstep(.02, .09, e)); p = mix(p, mix(vec3(.82, .50, .64), vec3(.95, .56, .36), nr), smoothstep(.09, .20, e));
    p = mix(p, vec3(.69, .54, .77), smoothstep(.16, .29, e)); p = mix(p, vec3(.47, .56, .93), smoothstep(.26, .42, e)); p = ungrade(lin(mix(p, vec3(.30, .44, .88), smoothstep(.42, .8, e))));
    c = mix(c, p, uDusk);
  }
  float evs = pow(s, 90.) * .55 + pow(s, 700.) * .8; c += mix(vec3(1.5, .95, .45) * (pow(s, 7.) * .28 + pow(s, 60.) * .7), vec3(1.5, 1.0, .10) * evs * .6 + vec3(9., 7.5, 4.) * smoothstep(.99958, .99970, s), uDusk);
  if (uNight > .001) { // the deep teal night of the four friends, with a few large stars
    vec3 n = mix(vec3(.012, .070, .115), vec3(.004, .020, .052), smoothstep(0., .55, h));
    // Azimuth is undefined at the zenith. A stereographic polar chart is smooth there,
    // with an overlap that preserves the illustrated lower sky and has no hard seam.
    float polar = smoothstep(.60, .76, h);
    float points = 0.;
    if(polar < 1.) points += (1. - polar) * skyPoints(vec2(atan(d.x, -d.z) * 22., d.y * 26.));
    if(polar > 0.) points += polar * skyPoints(d.xz * 44. / (1. + h));
    n += vec3(.75, .88, 1.) * points * smoothstep(.05, .3, h);
    // away from the trees: the last light lies along the horizon and the Milky Way stands above it, as in the picture of the plains
    n = mix(n, mix(vec3(.50, .17, .085), vec3(.085, .045, .15), smoothstep(.0, .13, h)), (1. - smoothstep(.0, .30, h)) * (1. - uIn));
    vec3 ax = normalize(vec3(.62, .52, .59)); float mw = dot(d, ax), al = atan(dot(d, normalize(cross(ax, vec3(0., 1., 0.)))), dot(d, cross(ax, normalize(cross(ax, vec3(0., 1., 0.))))));
    vec4 dust = texture2D(uNoise, vec2(al * .32, mw * .8)); float band = exp(-mw * mw * 46.) * (.35 + 1.1 * smoothstep(.35, .75, dust.r)) * (1. - .75 * exp(-pow(mw * 16. + (dust.g - .5) * 2.4, 2.)) * smoothstep(.35, .6, dust.b));
    vec2 g2 = vec2(al * 70., mw * 70.), i2 = floor(g2), q2 = fract(g2) - .5; float r2 = fract(sin(dot(i2, vec2(127.1, 311.7))) * 43758.5); q2 += (vec2(fract(r2 * 57.), fract(r2 * 91.)) - .5) * .6;
    n += (1. - uIn) * smoothstep(.06, .35, h) * (band * mix(vec3(.10, .10, .34), vec3(.42, .22, .50), smoothstep(.45, .7, dust.g)) + vec3(.8, .85, 1.) * (1. - smoothstep(.03, .17, length(q2))) * step(.80 - .35 * band, r2) * (.25 + 1.1 * fract(r2 * 13.)));
    if (uPlain > .001) { // the sky of the painting: orange on the horizon, rose, violet, then deep blue, and the Milky Way rising to the right
      float gl = exp(-pow(acos(clamp(dot(f, normalize(uGlow.xz)), -1., 1.)) * 3.0, 2.)), e = d.y * 1.28;
      vec3 p = mix(vec3(.50, .31, .56), vec3(1.0, .57, .30), gl); p = mix(p, mix(vec3(.50, .31, .62), vec3(.95, .47, .36), gl), smoothstep(.012, .052, e)); p = mix(p, vec3(.53, .33, .80), smoothstep(.040, .082, e));
      p = mix(p, vec3(.33, .27, .64), smoothstep(.062, .125, e)); p = mix(p, vec3(.075, .175, .47), smoothstep(.10, .19, e)); p = mix(p, vec3(.026, .130, .36), smoothstep(.17, .29, e)); p = ungrade(lin(mix(p, vec3(.018, .078, .255), smoothstep(.28, .48, e))));
      p += vec3(1.5, .40, .05) * exp(-pow(max(e - .006, 0.) * 30., 2.)) * pow(gl, 3.);
      // long thin clouds, lit from below
      float az = atan(d.x, -d.z); float st = texture2D(uNoise, vec2(az * .55, e * 7.5 + .2)).r * .65 + texture2D(uNoise, vec2(az * 1.3, e * 17.)).g * .35; p = mix(p, mix(vec3(.42, .11, .26), vec3(1.25, .34, .22), gl * (1. - smoothstep(.01, .13, e))), smoothstep(.54, .70, st) * smoothstep(.012, .035, e) * (1. - smoothstep(.06, .13, e)) * .7);
      float w = dot(d, uWay), t = atan(dot(d, normalize(cross(uWay, uAlong))), dot(d, uAlong)); vec4 q1 = texture2D(uNoise, vec2(t * .55, w * 1.1 + .3)), q3 = texture2D(uNoise, vec2(t * 1.9, w * 3.1));
      float band2 = exp(-pow(w * (7.5 + 3. * q1.r) + (q1.g - .5) * .9, 2.)), core = exp(-pow(w * 17. + (q1.b - .5) * 1.6, 2.)) * smoothstep(.34, .62, q3.r * .6 + q1.r * .5), dark = smoothstep(.50, .66, q3.g * .6 + q1.b * .45) * exp(-pow(w * 13. + .25, 2.));
      // along its spine the painting has a chain of bright clouds, white at heart, rose and violet around it, and a few great stars
      vec3 KNOTS = vec3(0.); const vec4 KN[7] = vec4[7](vec4(.119, -.031, .5, 1.), vec4(.190, -.015, .55, 0.), vec4(.246, 0., 1., 0.), vec4(.307, -.007, .8, 1.), vec4(.404, -.005, 1., 0.), vec4(.458, -.003, .55, 1.), vec4(.504, 0., .9, 1.));
      for (int i = 0; i < 7; i++) { vec2 k = vec2(t, w) - KN[i].xy; float r2 = dot(k, k) * (1. + 1.2 * (q3.g - .5)); KNOTS += KN[i].z * (mix(vec3(.30, .48, 1.5), vec3(.85, .34, 1.15), KN[i].w) * exp(-r2 * 1700.) * .24 + vec3(1.3, 1.15, 1.7) * (exp(-r2 * 30000.) * .7 + exp(-r2 * 160000.) * 3.)); }
      float cl1 = texture2D(uNoise, vec2(t * 3.3, w * 4.7 + .4)).r, cl2 = texture2D(uNoise, vec2(t * 8.3, w * 9.1)).g, clump = smoothstep(.40, .74, cl1 * .58 + cl2 * .48), sp = exp(-pow(w * 24. + (q1.b - .5) * 2.0, 2.)) * smoothstep(.08, .34, t) * (.55 + 1.1 * smoothstep(.2, .5, t));
      float rise = smoothstep(.10, .30, e); p += rise * (band2 * vec3(.006, .030, .15) * (.1 + q1.r) + smoothstep(.02, .30, t) * core * mix(vec3(.10, .22, .85), vec3(.46, .20, .74), smoothstep(.44, .60, q3.b * .5 + q1.g * .5)) * .30 * (.35 + 1.5 * clump) + sp * clump * clump * mix(vec3(.26, .42, 1.35), vec3(.90, .50, 1.15), smoothstep(.46, .66, cl2)) * .40 + KNOTS) * (1. - .6 * dark);
      // The former asin(clamp(e)) flattened all latitudes above 51.4 degrees into one row.
      // Keep the illustrated low sky, then crossfade to a true polar chart before that point.
      for (int i = 0; i < 3; i++) {
        float k = 74. + 62. * float(i), tier = float(i); vec3 stars = vec3(0.);
        if (polar < 1.) stars += (1. - polar) * skyStars(vec2(az, asin(clamp(e, -1., 1.))) * k + tier * 7.3, band2, core, tier);
        if (polar > 0.) stars += polar * skyStars(2. * d.xz * k / (1. + h) + tier * 7.3, band2, core, tier);
        p += stars * smoothstep(.06, .22, e);
      }
      n = mix(n, p, uPlain);
    }
    c = mix(c, n, uNight);
  }
  return c;
}
vec3 haze(vec3 c, vec3 wp, float amt){
  vec3 v = wp - cameraPosition; float d = length(v);
  // These branches have exactly zero contribution in the original equation,
  // and do not touch any texture reads or derivative-sensitive operations.
  if(uPlain > 0.) {
    vec3 at = mix(vec3(.050, .045, .125), vec3(.17, .085, .15), exp(-pow(acos(clamp(dot(normalize(v.xz), normalize(uGlow.xz)), -1., 1.)) * 1.5, 2.)) * (1. - smoothstep(0., 9., wp.y)));
    c = mix(c, at, uPlain * (1. - exp(-max(d - 15., 0.) * .024)) * .90);
    if(uPlain >= 1.) return c;
  }
  if(d <= 55. || amt <= 0.) return c;
  float low = exp(-max(wp.y, 0.) * .035);
  float f = 1. - exp(-pow(max(d - 55., 0.) * .00165, 1.6) * (.35 + .75 * low) * amt);
  float sd = pow(sat(dot(v / d, uSun) * .5 + .5), 3.5);
  float gold = smoothstep(170., 420., d);
  vec3 air = mix(mix(vec3(.15, .20, .25), mix(vec3(.34, .29, .24), vec3(.98, .62, .28), sd), gold), mix(vec3(.055, .095, .185), vec3(.20, .20, .28), sd), smoothstep(1., 42., wp.y));
  return mix(c, mix(mix(air, vec3(.62, .26, .20), uDusk * .7), mix(vec3(.050, .026, .070), vec3(.006, .034, .055), uIn), uNight), f * .90 * (1. - uPlain));
}
vec3 amb(float up){ return mix(mix(mix(vec3(.20, .17, .13), vec3(.23, .46, .80), up * .5 + .5), mix(vec3(.004, .012, .020), vec3(.012, .040, .075), up * .5 + .5) + (1. - uIn) * mix(vec3(.050, .030, .030), vec3(.055, .050, .125), up * .5 + .5), uNight), mix(vec3(.030, .026, .040), vec3(.050, .060, .145), up * .5 + .5), uPlain); }
// ---- the last light over the plain: warm, low, from the right; n toward it, k how freely it passes
vec3 last(vec3 p, vec3 n, vec3 alb, float k){ // k: how freely it passes
  if(uPlain < .001) return vec3(0.); k *= (1. - smoothstep(9., 20., distance(p, cameraPosition))); return alb * vec3(3.2, 1.72, .62) * uPlain * pow(sat(dot(n, uLast) * .80 + .20), 2.2) * k; }
float pool(vec3 p){ vec2 q = (p.xz - uPool.xy) * vec2(.62, 1.25) / uPool.z; return exp(-dot(q, q)); }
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
  // The original mix and rim reduce exactly to c for an emerged surface.
  if(m >= 1.) return vec4(c,1.);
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

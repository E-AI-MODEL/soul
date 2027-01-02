/* ---- TIJDELIJKE PROEF: een vriend als echt model, met dezelfde zon, bladschaduw, lampen, nacht en nevel als het kamp. Niet voor de site. */
export function friendMaterial(sh: Shared, maps: { color: THREE.Texture; normal: THREE.Texture; orm: THREE.Texture }, land: { sun: THREE.IUniform; b: THREE.IUniform }, spec = 1) {
  return make(sh, { uCol: { value: maps.color }, uNor: { value: maps.normal }, uOrm: { value: maps.orm }, uSunT: land.sun, uB: land.b, uSpec: { value: spec } }, /* glsl */ `
    varying vec3 vP, vN; varying vec2 vU;
    void main(){ vec4 w = sink(modelMatrix * vec4(position, 1.)); vP = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vU = uv; gl_Position = projectionMatrix * viewMatrix * w; }`, DAPPLE + /* glsl */ `
    uniform sampler2D uCol, uNor, uOrm, uSunT; uniform vec4 uB; uniform float uSpec; varying vec3 vP, vN; varying vec2 vU;
    vec3 detail(vec3 N){ vec3 q0 = dFdx(vP), q1 = dFdy(vP); vec2 s0 = dFdx(vU), s1 = dFdy(vU); vec3 a = cross(q1, N), b = cross(N, q0), T = a * s0.x + b * s1.x, B = a * s0.y + b * s1.y; float d = max(dot(T, T), dot(B, B)), k = d == 0. ? 0. : inversesqrt(d); vec3 n = texture2D(uNor, vU).xyz * 2. - 1.; return normalize(T * n.x * k + B * n.y * k + N * n.z); }
    void main(){
      vec3 alb = lin(texture2D(uCol, vU).rgb), orm = texture2D(uOrm, vU).rgb, N = detail(normalize(vN)), Vw = normalize(cameraPosition - vP); float ao = orm.r, rough = orm.g, spec = .25 * uSpec;
      float sh = mix(1., dapple(vP), uIn), nd = dot(N, uSun);
      vec3 c = alb * (SUNC * sat(nd) * sh + amb(N.y) * ao * mix(1., .74, uIn)) + alb * vec3(.30, .34, .12) * ao * .5 * uIn;
      vec3 hv = normalize(uSun + Vw); float sp = pow(sat(dot(N, hv)), mix(180., 8., rough)), fr = .04 + .96 * pow(1. - sat(dot(N, Vw)), 5.);
      c += SUNC * sp * spec * sh * mix(2.2, .35, rough) + sky(reflect(-Vw, N)) * fr * spec * ao * (1. - rough) * .8;
      c += (lamp(vP, N, alb) * mix(1., 1.25, uNight) + torch(vP, N, alb)) * ao;
      gl_FragColor = vec4(glade(haze(c, vP, 1.), vP), 1.);
    }`);
}
/** zachte schaduw op de grond; het kamp heeft ingebakken licht en kent geen bewegende schaduw */
export function restMaterial(sh: Shared) {
  return make(sh, {}, 'varying vec2 vU; void main(){ vU = (uv * 2. - 1.) * vec2(1.95, 3.3); gl_Position = projectionMatrix * viewMatrix * sink(modelMatrix * vec4(position, 1.)); }', `varying vec2 vU; float vlek(vec2 p, vec2 c, float r){ vec2 q = (p - c) / r; return exp(-dot(q, q)); }
    void main(){ vec2 m = vec2(abs(vU.x), vU.y); float buik = .70 * exp(-pow(length(vU / vec2(1.45, 2.1)), 4.)), poot = .92 * max(vlek(m, vec2(.93, -1.45), .62), vlek(m, vec2(.88, 1.15), .62)); gl_FragColor = vec4(vec3(.012, .010, .006), 1. - (1. - buik) * (1. - poot)); }`, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
}

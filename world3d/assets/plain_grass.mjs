// Where dry grass grows on the plain: reads heights, colours and water from the existing world files and writes vlakte.bin
// (8 x uint16 per tuft, the format of planten.bin). node plain_grass.mjs <repository root> <out.bin>, after pack.mjs
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [root, out] = process.argv.slice(2), { serve, stage } = await import(pathToFileURL(path.resolve(root, 'world3d/test/server.mjs')));
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const s = await serve(path.resolve(root, 'source/public'), 0, { '/_kijk': stage }), b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage();
p.on('pageerror', e => console.log('[error]', e.message)); await p.goto(s.url + '/_kijk');
const r = await p.evaluate(async () => {
  const S = window.SoulWereld, T = S.THREE, gl = new S.THREE.WebGLRenderer({ canvas: document.getElementById('c') }), W = new S.World(gl, '/assets/wereld/', true); await W.load(() => {}); await W.loadRest();
  const X0 = -150, Z0 = -165, c = .25, nx = 1200, nz = 1000, H = new Float32Array(nx * nz).fill(-99), N = new Float32Array(nx * nz), wet = new Uint8Array(nx * nz);
  const fill = (g, m, put) => { const a = g.attributes.position, ix = g.index, v = [0, 1, 2].map(() => new T.Vector3()); for (let i = 0; i < ix.count; i += 3) { for (let k = 0; k < 3; k++) v[k].fromBufferAttribute(a, ix.getX(i + k)).applyMatrix4(m);
    const [A, B, C] = v, d = (B.z - C.z) * (A.x - C.x) + (C.x - B.x) * (A.z - C.z); if (Math.abs(d) < 1e-9) continue; const n = B.clone().sub(A).cross(C.clone().sub(A)).normalize(), e = .002;
    for (let z = Math.max(0, Math.ceil((Math.min(A.z, B.z, C.z) - Z0) / c)); z <= Math.min(nz - 1, (Math.max(A.z, B.z, C.z) - Z0) / c); z++) for (let x = Math.max(0, Math.ceil((Math.min(A.x, B.x, C.x) - X0) / c)); x <= Math.min(nx - 1, (Math.max(A.x, B.x, C.x) - X0) / c); x++) {
      const px = X0 + x * c, pz = Z0 + z * c, u = ((B.z - C.z) * (px - C.x) + (C.x - B.x) * (pz - C.z)) / d, w = ((C.z - A.z) * (px - C.x) + (A.x - C.x) * (pz - C.z)) / d; if (u < -e || w < -e || u + w > 1 + e) continue; put(z * nx + x, u * A.y + w * B.y + (1 - u - w) * C.y, Math.abs(n.y)); } } };
  for (const f of ['terrain.glb', 'land.glb']) for (const [k, q] of await W.lot(f)) if (!k.endsWith('.ver')) fill(q.geometry, q.node.matrixWorld, (i, y, n) => { if (y > H[i]) { H[i] = y; N[i] = n; } });
  for (const [, q] of await W.lot('water.glb')) fill(q.geometry, q.node.matrixWorld, i => { for (let a = -3; a <= 3; a++) for (let d = -3; d <= 3; d++) wet[i + a * nx + d] = 1; });
  const im = W.tex.get('land-kleur.webp').image, cv = new OffscreenCanvas(nx, nz), cx = cv.getContext('2d'); cx.drawImage(im, 0, 0, nx, nz); const K = cx.getImageData(0, 0, nx, nz).data;
  let seed = 41; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  // the readers' own places on dry ground: eye, aim, tufts
  const P = [[6.4, 15, 9.3, -6, 1300], [-9, -22, -11, -38, 800], [-40, -19, -45, -37, 900], [-57, -25, -54, -50, 250], [13, -36, 18, -62, 900], [32, 44, 48, 17, 450], [52, -12, 68, -50, 200]], rec = [], n = {};
  const noise = (x, z) => Math.sin(x * .31 + 1.7 * Math.sin(z * .23)) * .5 + Math.sin(z * .47 + 1.3 * Math.sin(x * .19 + 2)) * .5;
  for (const [ex, ez, ax, az, want] of P) { const a0 = Math.atan2(ax - ex, az - ez); let got = 0; for (let t = 0; t < want * 14 && got < want; t++) {
    const r = 1.2 * Math.pow(46 / 1.2, Math.pow(rnd(), .60)), a = a0 + (rnd() * 2 - 1) * (r < 4 ? 2.2 : 1.25), x = ex + Math.sin(a) * r, z = ez + Math.cos(a) * r, i = Math.round((z - Z0) / c) * nx + Math.round((x - X0) / c);
    if (!(H[i] > .9 && H[i] < 4.2) || N[i] < .90 || wet[i]) continue; const [R, G, B] = [K[i * 4], K[i * 4 + 1], K[i * 4 + 2]]; if (R + G < 190 || B / R > .52 || R / G < .9 || R / G > 2.1) continue;
    if (Math.hypot(x - 9.3, z + 6) < 2.2 || rnd() > .30 + 1.1 * noise(x, z)) continue; // tufts stand in drifts, never in the trunk
    const size = (.36 + .010 * r) * (.6 + .8 * rnd()); rec.push([(x + 200) / 400, (H[i] - .02 * size + 10) / 60, (z + 200) / 400, size / 16, rnd(), rnd(), 0, 1]); got++; } n[ex + ',' + ez] = got; }
  rec.sort((a, b) => Math.floor(a[2] * 80) - Math.floor(b[2] * 80) || a[0] - b[0]);
  return { n, d: rec.flat().map(v => Math.round(Math.min(1, Math.max(0, v)) * 65535)) };
});
await b.close(); s.close(); fs.writeFileSync(out, Buffer.from(Uint16Array.from(r.d).buffer)); console.log('tufts', r.d.length / 8, JSON.stringify(r.n), fs.statSync(out).size, 'bytes');

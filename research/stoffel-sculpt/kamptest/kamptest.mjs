// node kamptest.mjs WERKMAP plaat|upload|beeld UIT breedte hoogte zuinig(0|1) licht.glb medium.glb [herhalingen]
// Het echte kamp van de site, met Stoffel erbij. Tijden zijn pas gestopt als de browser de tekening echt af heeft (readPixels).
import { createRequire } from 'node:module'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const [map, mode, out, w, h, low, licht, medium, reps = 4] = process.argv.slice(2), { serve, stage } = await import(pathToFileURL(path.resolve(map, 'world3d/test/server.mjs')));
const pub = path.resolve(map, 'source/public'), AT = [-31.141, .959, 25.798], YAW = -.45, SCALE = .22, KIJK = 'cam=-32.5,1.85,29.1,-30.9,1.35,25.3,48';
const s = await serve(pub, 0, { '/_kijk': stage.replace('wereld.js', 'proef.js') }), fout = [];
fs.copyFileSync(licht, pub + '/assets/wereld/_licht.glb'); fs.copyFileSync(medium, pub + '/assets/wereld/_medium.glb');
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const open = async () => {
  const p = await b.newPage({ viewport: { width: +w, height: +h } }); p.on('pageerror', e => fout.push(e.message)); p.on('console', m => m.type() === 'error' && fout.push(m.text()));
  await p.goto(s.url + '/_kijk'); await p.evaluate(([w, h, l]) => open3d(w, h, l, false), [+w, +h, low === '1']);
  await p.evaluate(async k => { window.S3 = SoulWereld.THREE; window.noFlies = true; await frame(k); W.render(0); Proef.wacht(W.gl); }, KIJK); return p; };
const zet = (p, k) => p.evaluate(async ([k, a, y, s]) => { const r = await Proef.zet(W, `/assets/wereld/_${k}.glb`, a, y, s); (window.G ??= {})[k] = r.group; r.group.visible = false; return r.info; }, [k, AT, YAW, SCALE]);
let r = {};
if (mode === 'upload') { r = { licht: [], medium: [] };
  // telkens een nieuwe pagina, om en om, zodat geen model van een warme cache profiteert
  for (let i = 0; i < +reps; i++) for (const k of i % 2 ? ['medium', 'licht'] : ['licht', 'medium']) { const p = await open(); r[k].push(await zet(p, k)); await p.close(); }
} else if (mode === 'beeld') { const p = await open(); await zet(p, 'licht'); await zet(p, 'medium');
  r = await p.evaluate(blokken => { const t = { zonder: [], licht: [], medium: [] }, telling = {}, V = S3.Vector3, i = W.gl.info; i.autoReset = false; const kies = k => { for (const g in G) G[g].visible = g === k; };
    for (const k in t) { kies(k); i.reset(); W.render(0); Proef.wacht(W.gl); telling[k] = { driehoeken: i.render.triangles, tekenopdrachten: i.render.calls }; }
    for (let b = 0; b < blokken; b++) for (const k of [['zonder', 'licht', 'medium'], ['licht', 'medium', 'zonder'], ['medium', 'zonder', 'licht']][b % 3]) {
      kies(k); W.render(0); Proef.wacht(W.gl); // aanloopbeeld, telt niet mee
      for (let i = 0; i < 4; i++) { const a = -.35 + .7 * ((b * 4 + i) % 12) / 11, c = new V(-31.1, 1.4, 25.8); W.pose = { pos: new V(c.x - .4 + Math.sin(a) * 2.5, 1.7, c.z + Math.cos(a) * 2.5), tgt: c, fov: 48, roll: 0 }; const q = performance.now(); W.render(.016); Proef.wacht(W.gl); t[k].push(performance.now() - q); } }
    return { t, telling }; }, +reps);
  r.samenvatting = {}; for (const k in r.t) { const q = r.t[k].map(x => +x.toFixed(1)).sort((a, b) => a - b); r.t[k] = q; r.samenvatting[k] = { beelden: q.length, mediaan: q[q.length >> 1], p95: q[Math.ceil(q.length * .95) - 1] }; }
} else { const p = await open(); await zet(p, 'licht'); await zet(p, 'medium');
  const kader = { overzicht: KIJK, dichtbij: 'cam=-32.2,1.55,27.4,-31.3,1.42,26.2,42', schild: 'cam=-29.3,2.1,25.3,-31.1,1.25,25.8,46', nacht: KIJK + ',1' };
  for (const k of ['licht', 'medium']) { await p.evaluate(k => { for (const g in G) G[g].visible = g === k; }, k); for (const [n, c] of Object.entries(kader)) { const d = await p.evaluate(a => shot(a, 'image/png'), c); fs.writeFileSync(`${out}-${k}-${n}.png`, Buffer.from(d.split(',')[1], 'base64')); } } }
if (mode !== 'plaat') fs.writeFileSync(out, JSON.stringify({ proef: mode, breedte: +w, hoogte: +h, zuinig: low === '1', browser: 'Chromium ' + b.version(), tekenaar: 'SwiftShader (software)', processor: os.cpus()[0].model + ' x' + os.cpus().length, meldingen: fout, ...r }, null, 1));
await b.close(); s.close(); console.log(mode, fout.length ? fout : 'geen meldingen', JSON.stringify(r.samenvatting ?? r).slice(0, 1500)); process.exit(fout.length ? 1 : 0);

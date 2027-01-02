// Same camera, clock and size for both builds: pictures, triangles and draw calls. For time see tijd.mjs.
// node meet.mjs <temporary folder> <width> <height> <1 light | 0 full> beeld
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [dir, w, h, low, what] = process.argv.slice(2), W_ = +w, H_ = +h, name = `${w}x${h}`;
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const SHOTS = ['cam=0,100,128,0,38.434,49.199,35', 'plek=wereld', 'plek=berg-en-dal', 'plek=koningsboom', 'plek=grus', 'plek=runevaar', 'plek=telios', 'plek=moeras', 'plek=sculptor', 'plek=eloria', 'plek=spar', 'plek=kamp', 'plek=tualu', 'plek=borealis', 'kaart=0', 'kaart=.5', 'kaart=.8'];
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), P = {}, S = {}, errors = [];
await Promise.all(['voor', 'na'].map(async n => { const { serve, stage } = await import(pathToFileURL(path.resolve(dir, n, 'world3d/test/server.mjs'))); S[n] = await serve(path.resolve(dir, n, 'source/public'), 0, { '/_kijk': stage }); const p = P[n] = await b.newPage({ viewport: { width: W_, height: H_ } });
  p.on('pageerror', e => errors.push(n + ' ' + e.message)); p.on('console', m => { if (m.type() === 'error' || /Shader Error|INVALID/.test(m.text())) errors.push(n + ' ' + m.text().slice(0, 300)); }); await p.goto(S[n].url + '/_kijk'); await p.evaluate(([w, h, l]) => open3d(w, h, l), [W_, H_, low === '1']); }));
const out = {}; fs.mkdirSync(path.join(dir, 'uit'), { recursive: true });
if (what === 'beeld') for (const a of SHOTS) { const r = {}; await Promise.all(['voor', 'na'].map(async n => { const q = await P[n].evaluate(async a => { W.gl.info.autoReset = false; W.gl.info.reset(); const d = await shot(a, 'image/png'); return { d, t: W.gl.info.render.triangles, c: W.gl.info.render.calls }; }, a); fs.writeFileSync(path.join(dir, 'uit', `${n}-${name}-${a.replace(/\W/g, '-')}.png`), Buffer.from(q.d.split(',')[1], 'base64')); r[n] = { driehoeken: q.t, tekenopdrachten: q.c }; })); out[a] = r; }
await b.close(); Object.values(S).forEach(s => s.close()); fs.writeFileSync(path.join(dir, 'uit', `${what}-${name}.json`), JSON.stringify(out, null, 1)); if (errors.length) { console.log('FOUTEN', [...new Set(errors)].join('\n')); process.exit(1); }
for (const [k, v] of Object.entries(out)) console.log(k.padEnd(20), JSON.stringify(v));

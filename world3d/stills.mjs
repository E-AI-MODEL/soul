// Pictures of the scene itself: the first frame of the entrance, and every place for devices without 3D.  node stills.mjs [place ...]
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { serve, stage } from './test/server.mjs';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const pub = path.resolve(import.meta.dirname, '../source/public'), out = pub + '/assets/wereld/beeld'; fs.mkdirSync(out, { recursive: true });
const ALL = ['nacht', 'kamp', 'wereld', 'spar', 'koningsboom', 'borealis', 'heelal', 'telios', 'berg-en-dal', 'runevaar', 'moeras', 'grus', 'sculptor', 'eloria', 'tualu'], want = process.argv.slice(2).length ? process.argv.slice(2) : ALL;
const s = await serve(pub, 0, { '/_kijk': stage }), file = out + '/plekken.json', plek = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file)) : {};
const jobs = [[1500, 1000, '', 'liggend'], [750, 1400, '-staand', 'staand']].flatMap(f => [0, 1].map(k => [...f, want.filter((_, i) => i % 2 === k)])).filter(j => j[4].length);
await Promise.all(jobs.map(async ([w, h, tail, kind, list]) => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: w, height: h } });
  await p.goto(s.url + '/_kijk'); await p.evaluate(([w, h]) => open3d(w, h), [w, h]); await p.evaluate(() => { window.noFlies = true; });
  for (const n of list) { const d = await p.evaluate(a => shot(a, 'image/webp', .80), n === 'nacht' ? 'in=0' : 'plek=' + n); fs.writeFileSync(`${out}/${n}${tail}.webp`, Buffer.from(d.split(',')[1], 'base64')); if (n !== 'nacht') (plek[n] ??= {})[kind] = await p.evaluate(() => C.map(({ id, x, y }) => ({ id, x, y }))); }
  await b.close();
})); s.close(); fs.writeFileSync(file, JSON.stringify(plek)); for (const f of fs.readdirSync(out)) console.log(f, Math.round(fs.statSync(`${out}/${f}`).size / 1024), 'KiB');

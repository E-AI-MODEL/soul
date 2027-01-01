// Pictures of the scene itself, for devices without 3D: node stills.mjs (needs a Chromium; sharp-free, encodes webp in the browser)
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { serve, stage } from './test/server.mjs';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const out = path.resolve(import.meta.dirname, '../source/public/voorproef/beeld'); fs.mkdirSync(out, { recursive: true });
const s = await serve(path.resolve(import.meta.dirname, '../source/public'), 0, { '/_kijk': stage });
await Promise.all([[1500, 1000, ''], [750, 1400, '-staand']].map(async ([w, h, tail]) => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: w, height: h } });
  await p.goto(s.url + '/_kijk'); await p.evaluate(([w, h]) => open3d(w, h), [w, h]);
  for (const [n, t] of [['wereld', 1], ['kamp', 2]]) { const d = await p.evaluate(t => shot(t, 'image/webp', .84), t); fs.writeFileSync(`${out}/${n}${tail}.webp`, Buffer.from(d.split(',')[1], 'base64')); }
  await b.close();
})); s.close(); for (const f of fs.readdirSync(out)) console.log(f, Math.round(fs.statSync(`${out}/${f}`).size / 1024), 'KiB');

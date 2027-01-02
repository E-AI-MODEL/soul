// Stills: node test/shoot.mjs out-prefix WxH stage[:yaw:pitch] ...   or  cam=x,y,z,tx,ty,tz,fov,stage
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { serve, stage } from './server.mjs';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const [prefix, size, ...shots] = process.argv.slice(2), [w, h] = size.split('x').map(Number);
const s = await serve(path.resolve(import.meta.dirname, '../../source/public'), 0, { '/_kijk': stage });
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: w, height: h } });
p.on('console', m => { if (!/ReadPixels/.test(m.text())) console.log('[page]', m.text().slice(0, 1800)); }); p.on('pageerror', e => console.log('[error]', e.message));
await p.goto(s.url + '/_kijk'); await p.evaluate(([w, h, l]) => open3d(w, h, l), [w, h, !!process.env.LOW]);
for (const [i, a] of shots.entries()) { const png = process.env.PNG, d = await p.evaluate(([a, t]) => shot(a, t), [a, png ? 'image/png' : 'image/jpeg']), f = `${prefix}${i}.${png ? 'png' : 'jpg'}`; fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); console.log(f, a); }
await b.close(); s.close();

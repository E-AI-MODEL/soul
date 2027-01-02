// Screenshots of the real page with its butterflies and words: node test/screens.mjs out-folder phone|desktop [place ...]   (build the site first)
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs'; import { serve } from './server.mjs';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright'), [out, kind, ...places] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const s = await serve(path.resolve(import.meta.dirname, '../../dist')), b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const c = await b.newContext(kind === 'phone' ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 800 } });
for (const place of places) {
  const p = await c.newPage(); p.setDefaultTimeout(110000); await p.goto(`${s.url}/?proef=12#${place === 'boek' ? 'kamp' : place}`);
  await p.waitForFunction(() => window.soulProef && document.body.dataset.plek !== 'nacht' && !document.body.dataset.reis); if (place === 'boek') { await p.evaluate(() => document.querySelector('[data-naar="boek"]').click()); await p.waitForFunction(() => document.body.dataset.plek === 'boek' && document.querySelector('#boek iframe').dataset.klaar === ''); }
  await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/${kind}-${place}.jpg`, type: 'jpeg', quality: 90 }); console.log(kind, place); await p.close();
}
await b.close(); s.close();

// node test/outline.mjs <folder> : the Koningsboom alone as the browser draws it, black on white, level from the front (8 sides) and from the map's own camera
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { serve, stage } from './server.mjs';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright'), out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const s = await serve(path.resolve(process.env.SITE ?? path.join(import.meta.dirname, '../../dist')), 0, { '/_kijk': stage }), b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 900, height: 600 } });
await p.goto(s.url + '/_kijk'); await p.evaluate(() => open3d(900, 600, false).then(() => { window.S3 = SoulWereld.THREE; })); const [x, z] = [11.4, -5.7];
const views = Array.from({ length: 8 }, (_, i) => `cam=${x + 60 * Math.sin(i * Math.PI / 4)},6,${z + 60 * Math.cos(i * Math.PI / 4)},${x},5.2,${z},12`);
for (const [i, v] of [...views, 'cam=0,100,128,0,0,0,35'].entries()) {
  const png = await p.evaluate(async v => { await frame(v); const m = W.post.main, w = m.width, h = m.height, king = W.flock.group.children.filter(o => /king/.test(o.name) && o.geometry.instanceCount), shot = () => { const a = new Uint16Array(w * h * 4); W.gl.readRenderTargetPixels(m, 0, 0, w, h, a); return a; };
    const all = W.scene.children.map(o => [o, o.visible]), f = W.flock.group.children.map(o => [o, o.visible]); all.forEach(([o]) => o.visible = o === W.flock.group); f.forEach(([o]) => o.visible = king.includes(o)); const draw = () => { W.gl.setRenderTarget(m); W.gl.clear(); W.gl.render(W.scene, W.cam); return shot(); }, a = draw(); king.forEach(o => o.visible = false); const e = draw(); all.forEach(([o, q]) => o.visible = q); f.forEach(([o, q]) => o.visible = q);
    const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), d = g.createImageData(w, h); for (let i = 0; i < w * h; i++) { const q = ((h - 1 - (i / w | 0)) * w + i % w) * 4, on = Math.abs(a[q] - e[q]) + Math.abs(a[q + 1] - e[q + 1]) + Math.abs(a[q + 2] - e[q + 2]) > 8; d.data.set([on ? 0 : 255, on ? 0 : 255, on ? 0 : 255, 255], i * 4); } g.putImageData(d, 0, 0); return c.toDataURL('image/png').split(',')[1]; }, v);
  fs.writeFileSync(`${out}/k${i}.png`, Buffer.from(png, 'base64'));
}
await b.close(); s.close();

// node test/run.mjs [part ...]   parts: files world desktop phone calm nogl speed webkit   (default: all, one after another)
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import crypto from 'node:crypto'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { serve, stage } from './server.mjs';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const root = path.resolve(import.meta.dirname, '../..'), pub = process.env.SITE ? path.resolve(process.env.SITE) : path.join(root, 'source/public'), shots = process.env.SHOTS ?? path.join(root, 'world3d/.work/test'); fs.mkdirSync(shots, { recursive: true });
let bad = 0; const ok = (c, what, more = '') => { if (!c) bad++; console.log(c ? '  ok  ' : ' FAIL ', what, more); };
const SOFT = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], sleep = ms => new Promise(r => setTimeout(r, ms));
const gz = f => zlib.gzipSync(fs.readFileSync(f)).length, sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');

async function open(opt, args = SOFT, url = '?proef=10') {
  const s = await serve(pub), b = await chromium.launch({ args }), c = await b.newContext(opt), p = await c.newPage(), noise = [], out = [];
  p.on('console', m => { if (/error|warning/.test(m.type()) && !/ReadPixels/.test(m.text())) noise.push(m.text().slice(0, 300)); }); p.on('pageerror', e => noise.push('pageerror ' + e.message));
  p.on('request', r => { if (!r.url().startsWith(s.url) && !r.url().startsWith('data:')) out.push(r.url()); });
  await p.goto(s.url + '/voorproef/' + url);
  const at = (n, t = 75000) => p.waitForFunction(n => document.body.dataset.plek === n && !document.body.hasAttribute('data-bezig'), n, { timeout: t });
  return { s, b, p, at, noise, out, close: async () => { await b.close(); s.close(); } };
}
// values that are no number (or infinite) in the picture before grading: half floats with every exponent bit set; -1 if nothing could be read
const broken = t => { frame(t); const m = W.post.main, a = new Uint16Array(m.width * m.height * 4); W.gl.readRenderTargetPixels(m, 0, 0, m.width, m.height, a); let n = 0, some = 0; for (const x of a) { if (x) some++; if ((x & 0x7c00) === 0x7c00) n++; } return some ? n : -1; };
const text = (p, id) => p.$eval('#' + id, e => e.hidden ? null : e.textContent.trim());

const parts = {
  async files() {
    const v = path.join(pub, 'voorproef');
    ok(sha(path.join(v, 'kaart.jpg')) === sha(path.join(root, 'references/world-map.jpg')), 'first frame is the supplied illustration, byte for byte');
    const kb = f => Math.round((/\.(js|css|html)$/.test(f) ? gz(f) : fs.statSync(f).size) / 1024), sum = l => l.reduce((a, f) => a + kb(path.join(v, f)), 0);
    const all = fs.readdirSync(path.join(v, 'wereld')).map(f => 'wereld/' + f), camp = all.filter(f => /camp\.glb|kamp\.|plants_near|vaandels|bord/.test(f)), world = all.filter(f => !camp.includes(f));
    console.log('       KiB: page without art', sum(['index.html', 'voorproef.css', 'voorproef.js']), '| illustration', kb(path.join(v, 'kaart.jpg')), '| world', sum(['wereld.js', ...world]), '| camp', sum(camp));
    ok(sum(['index.html', 'voorproef.css', 'voorproef.js']) < 1024, 'page below 1 MB without art'); ok(sum(['wereld.js', ...world]) <= 3 * 1024, 'world below 3 MB');
    const html = fs.readFileSync(path.join(v, 'index.html'), 'utf8'); ok(/noindex/.test(html), 'preview is not indexed');
    ok(!/https?:\/\/(?!www\.w3\.org)/.test(html + fs.readFileSync(path.join(v, 'voorproef.js'), 'utf8')), 'no outside addresses in the page');
  },
  /** the scene itself: start equals the illustration, and the way back shows the same frames */
  async world() {
    const s = await serve(pub, 0, { '/_kijk': stage }), b = await chromium.launch({ args: SOFT }), p = await b.newPage({ viewport: { width: 768, height: 512 } });
    await p.goto(s.url + '/_kijk'); await p.evaluate(() => open3d(1536, 1024));
    const r = await p.evaluate(async () => {
      const cv = document.createElement('canvas'); cv.width = 1536; cv.height = 1024; const g = cv.getContext('2d', { willReadFrequently: true }), c = document.getElementById('c');
      const grab = a => { frame(a); g.drawImage(c, 0, 0); return g.getImageData(0, 0, 1536, 1024).data; };
      const diff = (a, b) => { let m = 0, q = 0; for (let i = 0; i < a.length; i++) if (i % 4 < 3) { const d = Math.abs(a[i] - b[i]); q += d; if (d > m) m = d; } return [q / (a.length * .75), m]; };
      const im = new Image(); im.src = '/voorproef/kaart.jpg'; await im.decode(); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0); const src = g.getImageData(0, 0, 1536, 1024).data;
      const zero = grab(0), half = grab(.5), one = grab(1), fly = grab(1.5), camp = grab(2);
      return { start: diff(zero, src), turn: diff(grab(1), grab('1:.4')), back: [diff(grab(1.5), fly), diff(grab(1), one), diff(grab(.5), half), diff(grab(0), zero)], camp: diff(camp, one) };
    });
    ok(r.start[0] < 2.5, '3D view at the start lies on the illustration', `mean difference ${r.start[0].toFixed(2)} of 255`);
    ok(r.back.every(d => d[1] === 0), 'way back shows the same frames', JSON.stringify(r.back.map(d => d[1]))); ok(r.turn[0] > 8, 'turning shows another view', r.turn[0].toFixed(1));
    for (const t of [1, 1.6, 2]) { const n = await p.evaluate(broken, t); ok(n === 0, `no broken pixels at ${t}`, n); }
    await b.close(); s.close();
  },
  async desktop() {
    const t = await open({ viewport: { width: 720, height: 450 } }), { p } = t;
    ok(await text(p, 'ga') === 'Ontdek de wereld', 'one clear action at the start'); ok(await p.$eval('#terug', e => e.hidden), 'no way back where there is none');
    await p.focus('#ga'); await p.keyboard.press('Enter'); await t.at('wereld'); ok(true, 'world reached by keyboard'); ok(await text(p, 'ga') === 'Naar Kamp Otterstroom', 'next action names the camp');
    ok(t.s.log.filter(x => x[0].endsWith('kaart.jpg')).length === 1, 'illustration fetched once');
    await p.click('#stil'); ok(await p.$eval('#stil', e => e.getAttribute('aria-label')) === 'Ga verder', 'movement can be stopped'); await p.click('#stil');
    await p.click('#ga'); await sleep(600); ok(await text(p, 'terug') === 'Ga terug', 'the journey can be turned around'); await p.click('#terug'); await t.at('wereld'); ok(true, 'turned around in flight');
    await p.click('#ga'); await t.at('kamp'); ok(p.url().endsWith('#kamp'), 'camp has its own address'); await p.screenshot({ path: shots + '/desktop-kamp.jpg' });
    await p.goBack(); await t.at('wereld'); ok(true, 'browser Back returns to the world');
    await p.keyboard.press('Escape'); await t.at('kaart'); ok(await p.$eval('#wereld', e => !e.classList.contains('aan')), 'back on the illustration itself');
    ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); ok(!t.out.length, 'no requests to other hosts', t.out.join(' ')); await t.close();
  },
  async phone() {
    const t = await open({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 }), { p } = t;
    await p.screenshot({ path: shots + '/telefoon-kaart.jpg' });
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('button,a')].filter(e => e.offsetParent).every(e => e.getBoundingClientRect().height >= 44)), 'no sideways scroll, tap targets at least 44 px');
    await p.tap('#ga'); await t.at('wereld'); await p.screenshot({ path: shots + '/telefoon-wereld.jpg' });
    const c = await p.context().newCDPSession(p), touch = (type, x) => c.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y: 430 }] });
    await touch('touchStart', 300); for (let x = 280; x > 90; x -= 38) await touch('touchMove', x); await touch('touchEnd'); await sleep(2500); await p.screenshot({ path: shots + '/telefoon-gedraaid.jpg' });
    ok(await p.$eval('#tip', e => e.hidden), 'swipe turns the view, and the hint goes away'); ok(await p.evaluate(() => scrollY === 0), 'page stays put');
    await p.tap('#ga'); await t.at('kamp'); await p.screenshot({ path: shots + '/telefoon-kamp.jpg' });
    await p.setViewportSize({ width: 844, height: 390 }); await sleep(3000); const r = await p.$eval('#wereld', e => [e.width / e.height, innerWidth / innerHeight]); ok(Math.abs(r[0] - r[1]) < .05, 'turning the phone keeps the proportions', r.map(x => x.toFixed(2)).join(' / ')); await p.screenshot({ path: shots + '/telefoon-liggend.jpg' });
    ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); await t.close();
  },
  async calm() {
    const t = await open({ viewport: { width: 720, height: 450 }, reducedMotion: 'reduce' }, SOFT, '?proef=1#kamp'), { p } = t;
    await t.at('kamp'); ok(true, 'deep link opens the camp, without a flight'); ok(await p.$eval('#stil', e => e.hidden), 'nothing moves, so no stop button');
    await p.click('#terug'); await t.at('wereld'); await p.click('#terug'); await t.at('kaart'); ok(true, 'reduced motion: back in two steps'); ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); await t.close();
  },
  async nogl() {
    for (const [what, args, url] of [['without WebGL', ['--disable-gpu', '--disable-3d-apis'], ''], ['without a graphics chip', SOFT, '']]) {
      const t = await open({ viewport: { width: 720, height: 450 } }, args, url), { p } = t, seen = () => p.waitForFunction(() => { const i = document.querySelector('#still.aan img'); return i && i.complete && i.naturalWidth > 0; });
      await p.click('#ga'); await t.at('wereld'); await seen(); await p.click('#ga'); await t.at('kamp'); await seen(); await sleep(1000); await p.screenshot({ path: shots + `/zonder-3d.jpg` });
      await p.click('#terug'); await p.click('#terug'); await t.at('kaart'); ok(true, what + ': pictures of the same scene, all the way there and back'); await t.close();
    }
    const t = await open({ viewport: { width: 720, height: 450 } }); await t.p.click('#ga'); await t.at('wereld'); await t.p.evaluate(() => document.getElementById('wereld').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext());
    await t.p.waitForSelector('#still.aan', { state: 'attached' }); await t.p.click('#ga'); await t.at('kamp'); ok(true, 'graphics lost on the way: carries on with pictures'); await t.close();
  },
  /** what the page asks of a device; times are this machine's, in software, and say nothing about a phone */
  async speed() {
    const s = await serve(pub, 0, { '/_kijk': stage }), b = await chromium.launch({ args: SOFT }), p = await b.newPage();
    await p.goto(s.url + '/voorproef/'); const lcp = await p.evaluate(() => new Promise(r => new PerformanceObserver(l => r(Math.round(l.getEntries().at(-1).startTime))).observe({ type: 'largest-contentful-paint', buffered: true }))); console.log('       illustration painted after', lcp, 'ms (local server)');
    for (const [w, h, low] of [[1280, 800, false], [390, 844, true]]) { await p.goto(s.url + '/_kijk'); const t = Date.now(); await p.evaluate(a => open3d(...a), [w, h, low]); const load = Date.now() - t;
      const r = await p.evaluate(() => { const g = W.gl, c = g.getContext(), px = new Uint8Array(4), out = {}; g.info.autoReset = false; for (const a of [0, .5, 1, 1.6, 2]) { frame(a); g.info.reset(); const t = performance.now(); frame(a); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, px); out[a] = [Math.round(performance.now() - t), g.info.render.calls, Math.round(g.info.render.triangles / 1000)]; } return [out, g.info.memory]; });
      console.log(`       ${w}x${h}${low ? ' (light version)' : ''}: loaded and compiled in ${load} ms; stage: [ms in software, draw calls, thousand triangles]`, JSON.stringify(r[0]), JSON.stringify(r[1])); ok(r[0][2][1] < 200, 'fewer than 200 draw calls'); }
    await b.close(); s.close();
  },
  /** WebKitGTK through its own driver: the engine family of Safari, not Safari itself */
  async webkit() {
    const s = await serve(pub, 0, { '/_kijk': stage }), port = 4700 + process.pid % 200, D = ':' + (90 + process.pid % 9), env = { ...process.env, DISPLAY: D, LIBGL_ALWAYS_SOFTWARE: '1', WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS: '1', NO_PROXY: '127.0.0.1', no_proxy: '127.0.0.1' }; for (const k of ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY']) delete env[k];
    const kids = [spawn('Xvfb', [D, '-screen', '0', '900x700x24'], { stdio: 'ignore' })]; await sleep(800); kids.push(spawn('WebKitWebDriver', ['--port=' + port], { env, stdio: 'ignore' })); await sleep(1200);
    const rpc = async (m, u, b) => { const r = await fetch(`http://127.0.0.1:${port}${u}`, { method: m, body: b && JSON.stringify(b) }), j = await r.json(); if (j.value?.error) throw new Error(j.value.error + ' ' + j.value.message); return j.value; };
    try {
      const n = await rpc('POST', '/session', { capabilities: { alwaysMatch: { 'webkitgtk:browserOptions': { binary: '/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser', args: ['--automation'] } } } }), S = '/session/' + n.sessionId; console.log('      ', n.capabilities.browserName, n.capabilities.browserVersion);
      const js = (script, ...args) => rpc('POST', S + '/execute/sync', { script, args }), snap = async f => fs.writeFileSync(`${shots}/${f}.png`, Buffer.from(await rpc('GET', S + '/screenshot'), 'base64'));
      const at = async (w, t = 90) => { for (let i = 0; i < t * 2; i++) { if (await js('return document.body.dataset.plek === arguments[0] && !document.body.hasAttribute("data-bezig")', w)) return; await sleep(500); } throw new Error('webkit never reached ' + w); };
      const click = id => js('document.getElementById(arguments[0]).click()', id);
      await rpc('POST', S + '/url', { url: s.url + '/voorproef/?proef=12' }); await js('window.fout = []; addEventListener("error", e => fout.push(e.message)); const w = console.warn; console.warn = (...a) => { fout.push(a.join(" ")); w(...a); }'); await snap('webkit-kaart');
      await click('ga'); await at('wereld'); const gl = await js('return document.getElementById("wereld").classList.contains("aan")'); console.log('       3D in this WebKit:', gl); await sleep(600); await snap('webkit-wereld');
      await click('ga'); await at('kamp'); await sleep(600); await snap('webkit-kamp'); await click('terug'); await at('wereld'); await click('terug'); await at('kaart');
      const f = await js('return fout'); await rpc('POST', S + '/timeouts', { script: 110000 }); await rpc('POST', S + '/url', { url: s.url + '/_kijk' }); await js('return open3d(890, 620, true)'); await js('frame(2)'); await snap('webkit-stilstaand'); for (const t of [1, 1.6, 2]) { const n = await js(`return (${broken})(${t})`); ok(n === 0, `no broken pixels at ${t}`, n); }
 ok(gl, 'WebKitGTK runs the 3D world and camp, there and back'); ok(!f.length, 'no errors or warnings', f.join(' | ')); await rpc('DELETE', S);
    } finally { kids.reverse().forEach(k => k.kill()); s.close(); }
  },
};
const want = process.argv.slice(2);
for (const k of want.length ? want : Object.keys(parts)) { console.log(k); try { await parts[k](); } catch (e) { ok(false, k + ' stopped:', e.message.split('\n')[0]); } }
console.log(bad ? `${bad} failed` : 'all passed'); process.exit(bad ? 1 : 0);

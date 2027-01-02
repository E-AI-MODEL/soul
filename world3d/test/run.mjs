// node test/run.mjs [part ...]   parts: files light places desktop phone touch turned things calm pace nogl speed webkit   (default: all, one after another; build the site first)
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import crypto from 'node:crypto'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { serve, stage } from './server.mjs';
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const root = path.resolve(import.meta.dirname, '../..'), pub = process.env.SITE ? path.resolve(process.env.SITE) : path.join(root, 'dist'), shots = process.env.SHOTS ?? path.join(root, 'world3d/.work/test'); fs.mkdirSync(shots, { recursive: true });
let bad = 0; const ok = (c, what, more = '') => { if (!c) bad++; console.log(c ? '  ok  ' : ' FAIL ', what, more); };
const SOFT = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], sleep = ms => new Promise(r => setTimeout(r, ms));
const gz = f => zlib.gzipSync(fs.readFileSync(f)).length, sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');

async function open(opt, args = SOFT, url = '?proef=10', before) {
  const s = await serve(pub), b = await chromium.launch({ args }), c = await b.newContext(opt), p = await c.newPage(), noise = [], out = []; p.setDefaultTimeout(75000); await before?.(p);
  p.on('console', m => { if (/error|warning/.test(m.type()) && !/ReadPixels/.test(m.text())) noise.push(m.text().slice(0, 300)); }); p.on('pageerror', e => noise.push('pageerror ' + e.message));
  p.on('request', r => { if (!r.url().startsWith(s.url) && !r.url().startsWith('data:')) out.push(r.url()); });
  await p.goto(s.url + '/' + url);
  const at = (n, t = 75000) => p.waitForFunction(n => document.body.dataset.plek === n && !document.body.dataset.reis, n, { timeout: t }), to = id => p.$eval(`#vlinders [data-naar="${id}"]`, e => e.click());
  return { s, b, p, at, to, noise, out, close: async () => { await b.close(); s.close(); } };
}
const PLACES = ['kamp', 'wereld', 'spar', 'koningsboom', 'borealis', 'telios', 'berg-en-dal', 'runevaar', 'moeras', 'grus', 'sculptor', 'eloria', 'tualu', 'vrienden', 'otis', 'uliya', 'lio'];
// values that are no number (or infinite) in the picture before grading: half floats with every exponent bit set; -1 if nothing could be read
const broken = async t => { await frame(t); const m = W.post.main, a = new Uint16Array(m.width * m.height * 4); W.gl.readRenderTargetPixels(m, 0, 0, m.width, m.height, a); let n = 0, some = 0; for (const x of a) { if (x) some++; if ((x & 0x7c00) === 0x7c00) n++; } return some ? n : -1; };
const text = (p, id) => p.$eval('#' + id, e => e.hidden ? null : e.textContent.trim());
async function bare(w, h, low = false, rest = true) { const s = await serve(pub, 0, { '/_kijk': stage }), b = await chromium.launch({ args: SOFT }), p = await b.newPage({ viewport: { width: w, height: h } }); await p.goto(s.url + '/_kijk'); await p.evaluate(async a => { await open3d(...a); window.S3 = SoulWereld.THREE; }, [w, h, low, rest]); return { s, b, p, close: async () => { await b.close(); s.close(); } }; }

/** the book again, after looking round and after coming closer */
async function touchTurned({ t, p, tap, map, check, sleep, home }) {
    for (const [view, l] of [['turned', { yaw: -.22, pitch: -.10, zoom: 0 }], ['turned and closer', { yaw: -.16, pitch: -.12, zoom: .55 }]]) {
      await p.evaluate(l => Object.assign(soulProef.route.look, l), l); await sleep(1200); const q = await map(['boek']); check(q, view); const b = q.boek; if (!b.in) { ok(false, view + ': the book is in view'); continue; }
      const n = b.near[b.near.length >> 1]; ok(await tap(...n) === 'kamp', `${view}: a real tap beside the book does nothing`, n.join(', ')); ok(await tap(...b.in) === 'boek', `${view}: a real tap on the book opens it`, b.in.join(', ')); await home(); }
    ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); await t.close();
}
/** the other things in the camp, what stands in front of them, and the places seen from above */
async function touchRest({ t, p, tap, map, check, sleep }) {
    let hidden = 0; const met = new Set();
    for (const [view, l] of [['to the friends', { yaw: -1.4, pitch: -.06, zoom: 0 }], ['to Otis, closer', { yaw: 1.12, pitch: -.03, zoom: .5 }], ['down to the map', { yaw: 1.5, pitch: -.24, zoom: 0 }]]) {
      await p.evaluate(l => Object.assign(soulProef.route.look, l), l); await sleep(1200); const q = await map(['boek', 'vrienden', 'otis', 'kaart']); check(q, view); await p.screenshot({ path: `${shots}/tik-${view.replace(/\W+/g, '-')}.png` }); for (const [id, r] of Object.entries(q)) { hidden += r.behind; if (r.sure) met.add(id); }
      const [id, r] = Object.entries(q).find(([id, r]) => id !== 'boek' && r.in) ?? []; if (!id) { ok(false, view + ': something to tap is in view'); continue; } ok(await tap(...r.in) === id, `${view}: a real tap on ${id} opens it`, r.in.join(', ')); await p.waitForFunction(() => !document.body.dataset.reis && document.body.dataset.plek !== 'kamp'); await p.goBack(); await t.at('kamp'); await sleep(800); }
    ok(['vrienden', 'otis', 'kaart'].every(x => met.has(x)), 'friends, Otis and map were all tried', [...met].join(', ')); ok(hidden > 0, 'points where something stands in front of a thing were among them', hidden);
    await p.$eval('#vlinders [data-naar="wereld"]', e => e.click()); await t.at('wereld'); await sleep(1500); const sea = await p.evaluate(() => { const out = [], pick = (x, y) => soulProef.route.pick('wereld', x / innerWidth, y / innerHeight); soulProef.draw(); for (let y = 600; y < 715; y += 12) for (let x = 20; x < 380; x += 24) if (document.elementFromPoint(x, y).id === 'wereld') out.push(pick(x, y)); return out; }); ok(sea.length > 50 && sea.every(x => !x), 'seen from above the open sea leads nowhere', sea.length + ' points');
    const land = await p.evaluate(() => { soulProef.draw(); for (let y = 390; y < 480; y += 8) for (let x = 60; x < 300; x += 8) if (document.elementFromPoint(x, y).id === 'wereld' && soulProef.route.pick('wereld', x / innerWidth, y / innerHeight) === 'kamp') return [x, y]; }); ok(land && /kamp/.test(await tap(...land)), 'and a tap on the land of the camp flies there', String(land));
    ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); await t.close();
}

const parts = {
  async files() {
    const v = path.join(pub, 'assets/wereld'), html = fs.readFileSync(path.join(pub, 'index.html'), 'utf8'), js = fs.readFileSync(path.join(v, 'ingang.js'), 'utf8');
    ok(sha(path.join(v, 'kaart.jpg')) === sha(path.join(root, 'references/world-map.jpg')), 'the map in the crate is the supplied illustration, byte for byte');
    for (const f of ['ingang.css', 'wereld.js', 'ingang.js']) { const m = html.match(new RegExp(`/assets/wereld/${f.replace('.', '\\.([a-f0-9]{64})\\.')}`)); ok(m && sha(path.join(pub, m[0])) === m[1], f + ' is linked by the hash of its content'); }
    const kb = f => Math.round((/\.(js|css|html|svg|json)$/.test(f) ? gz(f) : fs.statSync(f).size) / 1024), page = kb(path.join(pub, 'index.html')) + kb(path.join(v, 'ingang.css')) + kb(path.join(v, 'ingang.js'));
    console.log('       KiB: page', page, '| first picture', kb(v + '/beeld/nacht-staand.webp'), 'upright,', kb(v + '/beeld/nacht.webp'), 'wide'); ok(page + kb(v + '/beeld/nacht.webp') < 1024, 'first view below 1 MB');
    ok(!/https?:\/\/(?!www\.w3\.org)/.test(html + js), 'no outside addresses in the page'); ok(!/reader-opening|soul-opening/.test(html), 'the painted torch of the old home page is gone');
  },
  /** the entrance is light and camera in one scene: does the beam reach the reader, and is it gentle? */
  async light() {
    const two = await Promise.all([bare(300, 200, false, false), bare(300, 200, false, false)]), t = two[0], halves = await Promise.all(two.map((x, h) => x.p.evaluate(async h => {
      const V = S3.Vector3, out = [], cv = document.createElement('canvas'); cv.width = 90; cv.height = 60; const g = cv.getContext('2d', { willReadFrequently: true }), lin = x => (x /= 255, x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4);
      // solid things on the straight line from the lamp to the camera (plants are not meshes of their own; the picture shows they stand aside)
      const ray = (a, b) => { const d = b.clone().sub(a), r = new S3.Raycaster(a.clone().addScaledVector(d, .35 / d.length()), d.clone().normalize(), 0, d.length() - .4); const l = []; W.scene.traverseVisible(o => { if (o.isMesh && !o.geometry.isInstancedBufferGeometry && (o.layers.mask & 2) && o.material.side !== undefined) l.push(o); }); return r.intersectObjects(l, false).length; };
      for (let i = h * 47; i <= (h ? 92 : 46); i++) { await frame('in=' + i / 10); g.drawImage(document.getElementById('c'), 0, 0, 90, 60); const d = g.getImageData(0, 0, 90, 60).data; let l = 0, white = 0; const cell = new Array(24).fill(0);
        for (let q = 0; q < d.length; q += 4) { const y = .2126 * lin(d[q]) + .7152 * lin(d[q + 1]) + .0722 * lin(d[q + 2]), n = q / 4; l += y; cell[(n % 90 / 15 | 0) + 6 * (n / 90 / 15 | 0)] += y / 225; if (Math.min(d[q], d[q + 1], d[q + 2]) > 250) white++; }
        const e = W.cam.position, to = e.clone().sub(W.torch.pos).normalize(); out.push({ t: i / 10, l: l / 5400, cell, white: white / 5400, aim: to.dot(W.torch.dir), far: e.distanceTo(W.torch.pos), on: W.torch.on, glare: W.post.lamp.glare.x, block: ray(W.torch.pos, e) }); }
      const pose = t => { E.at(t); return W.pose.pos.clone(); }; let fast = 0, jerk = 0, a = pose(0), v0 = 0; for (let t = 1 / 60; t <= 9.2; t += 1 / 60) { const b = pose(t), v = b.distanceTo(a) * 60; fast = Math.max(fast, v); if (t > .05) jerk = Math.max(jerk, Math.abs(v - v0)); v0 = v; a = b; }
      E.at(9.2); const end = W.pose.pos.distanceTo(R.shot('kamp').pos); return { out, fast, jerk, end };
    }, h))), r = halves[0];
    const o = [...r.out, ...halves[1].out], full = o.filter(x => x.t >= 4.8 && x.t <= 6.6); fs.writeFileSync(path.join(shots, 'licht.json'), JSON.stringify(o.map(({ cell, ...x }) => x)));
    ok(o[0].l < .05, 'starts in the dark', 'mean luminance ' + o[0].l.toFixed(3)); ok(o.filter(x => x.t < 3).every(x => x.aim < .9), 'first the torch looks elsewhere');
    ok(full.every(x => x.on && x.aim > .995), 'then its beam points straight at the camera', 'least cosine ' + Math.min(...full.map(x => x.aim)).toFixed(4)); ok(full.every(x => !x.block), 'nothing in the scene stands in between', full.filter(x => x.block).map(x => x.t + ' s').join()); ok(full.every((x, i) => !i || x.glare >= full[i - 1].glare - .001) && full.at(-1).glare > .5, 'the light on the camera itself grows all the way', `${full[0].glare.toFixed(2)} -> ${full.at(-1).glare.toFixed(2)}`);
    // WCAG 2.3.1: a flash is a pair of opposite changes of 10 % or more while the darker side is below 0.80
    const swings = s => { let n = 0, up = 0, lo = s[0], hi = s[0]; for (const x of s) { hi = Math.max(hi, x); lo = Math.min(lo, x); if (up <= 0 && x - lo >= .1) { n++; up = 1; hi = x; } else if (up >= 0 && hi - x >= .1 && x < .8) { n++; up = -1; lo = x; } } return n; };
    const step = Math.max(...o.slice(1).map((x, i) => Math.abs(x.l - o[i].l))), worst = Math.max(...o.map((_, i) => i + 10 < o.length ? Math.max(...[...Array(24).keys()].map(c => swings(o.slice(i, i + 11).map(x => x.cell[c])))) : 0));
    ok(step < .05, 'brightness grows gently', `largest change in a tenth of a second ${step.toFixed(3)} of 1`); ok(Math.max(...o.map(x => x.white)) < .10, 'never a white screen', `at most ${(Math.max(...o.map(x => x.white)) * 100).toFixed(1)} % of the picture`); ok(worst <= 3, 'no flashes', `at most ${worst} opposite changes within any second, in any part of the picture (limit 6)`);
    ok(r.jerk < .25, 'the camera moves as one movement', `top speed ${r.fast.toFixed(1)} units/s, largest step between frames ${r.jerk.toFixed(3)}`); ok(r.end < .001, 'and ends exactly where the camp begins');
    for (const s of ['in=2.2', 'in=5', 'in=6.4']) { const n = await t.p.evaluate(broken, s); ok(n === 0, 'no broken pixels at ' + s, n); } await Promise.all(two.map(x => x.close()));
  },
  async places() {
    await Promise.all([0, 1].map(async h => { const t = await bare(480, 320); for (const id of PLACES.filter((_, i) => i % 2 === h)) { const n = await t.p.evaluate(broken, 'plek=' + id); ok(n === 0, 'no broken pixels: ' + id, n); } await t.close(); }));
    const t = await bare(1536, 1024), d = await t.p.evaluate(async () => { const c = document.getElementById('c'), cv = document.createElement('canvas'); cv.width = 1536; cv.height = 1024; const g = cv.getContext('2d', { willReadFrequently: true }); await frame('kaart=0'); g.drawImage(c, 0, 0); const a = g.getImageData(0, 0, 1536, 1024).data, im = new Image(); im.src = '/assets/wereld/kaart.jpg'; await im.decode(); g.drawImage(im, 0, 0); const b = g.getImageData(0, 0, 1536, 1024).data; let q = 0; for (let i = 0; i < a.length; i++) if (i % 4 < 3) q += Math.abs(a[i] - b[i]); return q / a.length / .75; });
    ok(d < 2.5, 'the map, unfolded: the 3D land starts exactly on the illustration', `mean difference ${d.toFixed(2)} of 255`); await t.close();
  },
  async desktop() {
    const t = await open({ viewport: { width: 720, height: 450 } }), { p } = t; ok(await p.$eval('#beeld img', e => e.complete && e.naturalWidth > 0), 'the dark camp is on the screen at once'); ok(await text(p, 'verder') === 'Meteen naar binnen' || await p.waitForFunction(() => !document.getElementById('verder').hidden), 'the entrance can be skipped');
    await t.at('kamp'); ok(!p.url().includes('#'), 'the entrance ends in the camp itself, not on a menu'); ok(await p.$$eval('#vlinders a', e => e.length === 5 && e.every(a => a.textContent && a.getBoundingClientRect().height >= 44)), 'five butterflies, each a named link of at least 44 px');
    await p.keyboard.press('Tab'); for (let i = 0; i < 6 && !(await p.evaluate(() => document.activeElement?.dataset?.naar === 'boek')); i++) await p.keyboard.press('Tab'); await p.keyboard.press('Enter'); await t.at('boek'); const f = p.frameLocator('#boek iframe'); await f.locator('#readingNext').click(); await f.locator('#readingCount', { hasText: '2 / 6' }).waitFor(); ok(true, 'the book opens by keyboard, and its pages turn'); await p.screenshot({ path: shots + '/desktop-boek.jpg' });
    await p.goBack(); await t.at('kamp'); ok(true, 'browser Back returns to the camp'); await t.to('wereld'); await t.at('wereld'); ok(p.url().endsWith('#wereld'), 'each place has its own address'); const a = await p.evaluate(() => soulProef.route.look.yaw); await p.keyboard.press('ArrowRight'); ok(await p.evaluate(a => soulProef.route.look.yaw > a, a), 'arrow keys look around');
    await p.click('#stil'); ok(await text(p, 'stil') === 'Ga verder', 'movement can be stopped'); await p.click('#stil'); await p.keyboard.press('Escape'); await t.at('kamp'); ok(true, 'Escape goes back');
    ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); ok(!t.out.length, 'no requests to other hosts', t.out.join(' ')); await t.close();
  },
  async phone() {
    const t = await open({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 }, SOFT, '?proef=4'), { p } = t; await p.waitForFunction(() => !document.getElementById('verder').hidden); const tap = async q => { const r = await p.$eval(q, e => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }); await p.touchscreen.tap(...r); }; // where it is now: butterflies never sit still
    await tap('#verder'); await t.at('kamp'); ok(true, 'skip by touch');
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('button,#vlinders a')].filter(e => e.offsetParent).every(e => e.getBoundingClientRect().height >= 44)), 'no sideways scroll, tap targets at least 44 px');
    const c = await p.context().newCDPSession(p), touch = (type, ...x) => c.send('Input.dispatchTouchEvent', { type, touchPoints: x.map((x, id) => ({ x, y: 430, id })) }), look = () => p.evaluate(() => ({ ...soulProef.route.look }));
    const a = await look(); await touch('touchStart', 300); for (let x = 280; x > 90; x -= 38) await touch('touchMove', x); await touch('touchEnd'); const b = await look(); ok(b.yaw > a.yaw + .05, 'a swipe looks around', (b.yaw - a.yaw).toFixed(2)); ok(await p.evaluate(() => scrollY === 0), 'the page stays put');
    await touch('touchStart', 180, 210); for (let q = 10; q <= 90; q += 20) await touch('touchMove', 180 - q, 210 + q); await touch('touchEnd'); ok((await look()).zoom > .1, 'two fingers bring it closer', (await look()).zoom.toFixed(2));
    await tap('#vlinders [data-naar="wereld"]'); await t.at('wereld'); ok(true, 'a tap on a butterfly flies there'); await p.screenshot({ path: shots + '/telefoon-wereld.jpg' });
    await p.setViewportSize({ width: 844, height: 390 }); await sleep(2500); const r = await p.$eval('#wereld', e => [e.width / e.height, innerWidth / innerHeight]); ok(Math.abs(r[0] - r[1]) < .05, 'turning the phone keeps the proportions', r.map(x => x.toFixed(2)).join(' / '));
    ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); await t.close();
  },
  /** tapping the things themselves. What is right comes from the picture, not from the page's own sums: the points that change when a thing is taken out of the scene are the points where it is seen */
  async touch(part = '') {
    const t = await open({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 }, SOFT, '?proef=4'), { p } = t; await p.waitForFunction(() => !document.getElementById('verder').hidden); await p.$eval('#verder', e => e.click()); await t.at('kamp'); await sleep(2500);
    const c = await p.context().newCDPSession(p), fire = (type, ...q) => c.send('Input.dispatchTouchEvent', { type, touchPoints: q.map(([x, y], id) => ({ x, y, id })) }), tap = async (x, y) => { const on = await p.evaluate(([x, y]) => document.elementFromPoint(x, y)?.id, [x, y]); if (on !== 'wereld') return 'covered by ' + on; await p.touchscreen.tap(x, y); await sleep(900); return p.evaluate(() => document.body.dataset.reis || document.body.dataset.plek); };
    const home = async () => { try { if (await p.evaluate(() => document.body.dataset.plek !== 'kamp' || !!document.body.dataset.reis)) { await p.waitForFunction(() => !document.body.dataset.reis && document.body.dataset.plek !== 'kamp'); await p.goBack(); } await t.at('kamp'); await sleep(1500); if (await p.evaluate(() => document.elementFromPoint(200, 330).id) !== 'wereld') ok(false, 'back from the book the scene takes touches again'); } catch (e) { throw new Error('not back in the camp: ' + await p.evaluate(() => JSON.stringify([document.body.dataset.plek, document.body.dataset.reis, location.hash, document.getElementById('boek').className, soulProef.route.look, document.activeElement?.tagName])) + ' ' + e.message.split('\n')[0]); } };
    const map = ids => p.evaluate(ids => { const S = soulProef, w = S.world, m = w.post.main, W = innerWidth, H = innerHeight, shot = () => { S.draw(); const a = new Uint16Array(m.width * m.height * 4); w.gl.readRenderTargetPixels(m, 0, 0, m.width, m.height, a); return a; }, num = S.S.THREE.DataUtils.fromHalfFloat, out = {};
      for (const id of ids) { const mine = S.things.solid.filter(q => q[0] === id).map(q => q[1]), a = shot(); mine.forEach(o => o.visible = false); const b = shot(); mine.forEach(o => o.visible = true); S.draw(); const pick = (x, y) => S.route.pick('kamp', x / W, y / H), on = new Uint8Array(m.width * m.height);
        for (let i = 0; i < on.length; i++) { let d = 0; for (let k = 0; k < 3; k++) d += Math.abs(num(a[i * 4 + k]) - num(b[i * 4 + k])); on[i] = d > .004 ? 1 : 0; }
        const seen = (x, y) => x >= 0 && y >= 0 && x < W && y < H && on[Math.floor((1 - y / H) * m.height) * m.width + Math.floor(x / W * m.width)] === 1, around = (x, y, r) => { let n = 0; for (let i = 0; i < 16; i++) n += seen(x + r * Math.cos(i * Math.PI / 8), y + r * Math.sin(i * Math.PI / 8)) ? 1 : 0; return n; }, free = (x, y) => document.elementFromPoint(x, y)?.id === 'wereld';
        const r = { in: null, near: [], sure: 0, hit: 0, out: 0, false: 0, behind: 0 }, V = S.S.THREE.Vector3, eye = w.cam.position, ray = new S.S.THREE.Raycaster(), crosses = (x, y) => { const q = new V(x / W * 2 - 1, 1 - y / H * 2, .5).unproject(w.cam); ray.set(eye, q.sub(eye).normalize()); return ray.intersectObjects(mine, false).length > 0; }; let box = [W, H, 0, 0]; for (let y = 3; y < H; y += 6) for (let x = 3; x < W; x += 6) if (seen(x, y)) box = [Math.min(box[0], x), Math.min(box[1], y), Math.max(box[2], x), Math.max(box[3], y)];
        for (let y = 3; y < H; y += 6) for (let x = 3; x < W; x += 6) { const close = x > box[0] - 40 && x < box[2] + 40 && y > box[1] - 40 && y < box[3] + 40; if (!close && (x % 30 !== 3 || y % 30 !== 3)) continue; const s = seen(x, y), n = around(x, y, 5);
          if (s && n === 16) { r.sure++; const ok = pick(x, y) === id; if (ok) r.hit++; if (ok && free(x, y) && (!r.in || around(x, y, 12) > around(...r.in, 12))) r.in = [x, y]; } else if (!s && n === 0 && around(x, y, 3) === 0) { r.out++; if (pick(x, y) === id) r.false++; if (close && crosses(x, y)) r.behind++; if (around(x, y, 14) && free(x, y)) r.near.push([x, y]); } }
        r.box = box; out[id] = r; } return out; }, ids);
    const check = (r, view) => { for (const [id, q] of Object.entries(r)) if (q.sure) ok(q.hit / q.sure > .97 && q.false === 0, `${view}: ${id} answers where it is seen and nowhere else`, `${q.hit} of ${q.sure} points on it, ${q.false} of ${q.out} beside it, ${q.behind} of those with the thing hidden behind something else`); };
    if (part === 'things') return touchRest({ t, p, tap, map, check, sleep }); if (part === 'turned') return touchTurned({ t, p, tap, map, check, sleep, home });
    const r = await map(['boek']); check(r, 'camp at rest'); console.log('       book on the screen', r.boek.box.join(' '));
    ok(await p.evaluate(() => document.elementFromPoint(90, 630).id) === 'wereld' && await tap(90, 630) === 'kamp', 'a real tap on the water at 90, 630 does nothing'); ok(await tap(89, 765) === 'boek', 'a real tap on the book at 89, 765 opens it'); await home();
    for (const q of r.boek.near.filter((_, i, l) => i % Math.ceil(l.length / 4) === 0)) ok(await tap(...q) === 'kamp', 'a real tap just beside the book does nothing', q.join(', '));
    const look = () => p.evaluate(() => ({ ...soulProef.route.look })), book = r.boek.in;
    await fire('touchStart', book); for (let k = 1; k <= 6; k++) await fire('touchMove', [book[0] + k * 14, book[1]]); for (let k = 5; k >= 0; k--) await fire('touchMove', [book[0] + k * 14, book[1]]); await fire('touchEnd'); await sleep(900); ok(await p.evaluate(() => document.body.dataset.plek) === 'kamp', 'a finger that goes round and ends on the book does not open it');
    await fire('touchStart', book, [300, 500]); for (let k = 1; k <= 5; k++) await fire('touchMove', book, [300 + k * 10, 500 - k * 30]); await fire('touchEnd', book); await fire('touchEnd'); await sleep(900); ok(await p.evaluate(() => document.body.dataset.plek) === 'kamp' && (await look()).zoom > .1, 'a pinch with one still finger on the book does not open it', (await look()).zoom.toFixed(2));
    await fire('touchStart', book, [300, 500]); await fire('touchEnd', [300, 500]); await fire('touchEnd'); await sleep(700); ok(await p.evaluate(() => document.body.dataset.plek) === 'kamp', 'two fingers down and up is not a tap');
    ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); await t.close();
  },
  async turned() { await parts.touch('turned'); },
  async things() { await parts.touch('things'); },
  async calm() {
    const t = await open({ viewport: { width: 720, height: 450 }, reducedMotion: 'reduce' }, SOFT, '?proef=1'), { p } = t; let moved = false; p.on('framenavigated', () => {}); await t.at('kamp'); ok(await p.evaluate(() => !soulProef.world.torch.on && soulProef.world.night === 0), 'reduced motion: straight into the camp, no torch'); ok(await p.$eval('#stil', e => e.hidden), 'nothing moves, so no stop button');
    const clock = () => p.evaluate(() => soulProef.world.clock), a = await clock(); await sleep(900); ok(await clock() === a, 'the scene stands still'); await t.to('wereld'); await t.at('wereld', 20000); await t.to('tualu'); await t.at('tualu', 20000); ok(true, 'places change without a flight'); await p.click('#terug'); await t.at('wereld'); ok(!t.noise.length, 'no errors or warnings in the console', t.noise.join(' | ')); await t.close();
    const u = await open({ viewport: { width: 720, height: 450 } }, SOFT, '?proef=10#koningsboom'); await u.at('koningsboom'); ok(true, 'a link to a place opens that place'); await u.close();
  },
  /** who keeps the live scene? The clock of the frames is played here, so the answer does not depend on this machine */
  async pace() {
    await Promise.all([['a fluent device with one pause of four seconds', i => i === 3 ? 4000 : 16, true], ['a slow but steady device', () => 70, true], ['a device at one frame in 1.2 s', () => 1200, false], ['a device at one frame in 0.4 s', () => 400, false]].map(async ([what, step, live]) => {
      const t = await open({ viewport: { width: 150, height: 100 } }, SOFT, '', p => p.addInitScript(f => { const step = eval(f), raf = requestAnimationFrame.bind(window), g = WebGL2RenderingContext.prototype.getParameter; let i = 0, clock = performance.now(); window.frames3d = 0;
        window.requestAnimationFrame = cb => raf(() => { if (document.getElementById('wereld')?.classList.contains('aan')) { clock += step(i++); frames3d = i; } cb(clock); }); WebGL2RenderingContext.prototype.getParameter = function (n) { return n === 37446 ? 'Apple GPU' : g.call(this, n); }; }, String(step))), { p } = t;
      await p.waitForFunction(() => window.frames3d >= 45 || document.getElementById('vlinders').classList.contains('plat')); const [n, flat] = await p.evaluate(() => [frames3d, document.getElementById('vlinders').classList.contains('plat')]); ok(flat !== live, `${what} ${live ? 'keeps the live scene' : 'gets the pictures'}`, `after ${n} frames`);
      if (flat) await t.at('kamp'); await t.close(); }));
  },
  async nogl() {
    for (const [what, args] of [['without WebGL', ['--disable-gpu', '--disable-3d-apis']], ['without a graphics chip', SOFT]]) {
      const t = await open({ viewport: { width: 390, height: 700 } }, args, ''), { p } = t; await t.at('kamp'); for (const id of ['wereld', 'spar', 'uliya']) { await t.to(id); await t.at(id); ok(await p.waitForFunction(() => { const i = document.querySelector('#beeld img'); return i && i.complete && i.naturalWidth > 0; }), `${what}: picture of ${id}`); } await p.screenshot({ path: shots + '/zonder-3d.jpg' });
      await p.click('#terug'); await t.at('spar'); await p.goBack(); ok(true, what + ': and back'); await t.close(); }
    const t = await open({ viewport: { width: 720, height: 450 } }, SOFT, '?proef=10#spar'); await t.at('spar'); await t.p.evaluate(() => document.getElementById('wereld').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()); await t.p.waitForFunction(() => !document.getElementById('wereld').classList.contains('aan')); await t.at('spar'); await t.to('uliya'); await t.at('uliya'); ok(true, 'graphics lost on the way: carries on with pictures'); await t.close();
    const u = await open({ viewport: { width: 720, height: 450 } }, SOFT, '?proef=10', p => p.route(/\.glb$/, r => r.abort())); await u.at('kamp'); await u.to('boek'); await u.at('boek'); ok(await u.p.frameLocator('#boek iframe').locator('#readingNext').isVisible(), 'files of the world missing: pictures, and the book still opens'); await u.close();
  },
  /** what the page asks of a device; times are this machine's, in software, and say nothing about a phone */
  async speed() {
    const s = await serve(pub), b = await chromium.launch({ args: SOFT }), p = await b.newPage({ viewport: { width: 390, height: 844 } }); await p.goto(s.url + '/?proef=10'); const lcp = await p.evaluate(() => new Promise(r => new PerformanceObserver(l => r(Math.round(l.getEntries().at(-1).startTime))).observe({ type: 'largest-contentful-paint', buffered: true })));
    await p.waitForFunction(() => window.soulProef, null, { timeout: 75000 }); const size = l => Math.round(l.reduce((a, [u]) => { const f = path.join(pub, u.endsWith('/') ? u + 'index.html' : u); return a + (/\.(js|css|html|svg|json)$/.test(f) ? gz(f) : fs.statSync(f).size); }, 0) / 1024), one = size(s.log), n = s.log.length;
    await p.waitForFunction(() => document.body.dataset.plek === 'kamp', null, { timeout: 75000 }); await p.evaluate(() => document.querySelector('[data-naar="wereld"]').click()); await p.waitForFunction(() => document.body.dataset.plek === 'wereld', null, { timeout: 75000 }); console.log(`       first picture after ${lcp} ms (local server); entrance and camp ${one} KiB, whole world ${size(s.log.slice(n))} KiB more`); ok(one <= 3072, 'entrance and camp below 3 MB'); await b.close(); s.close();
    await Promise.all([[1280, 800, false, 450, 200, 900], [390, 844, true, 350, 200, 500]].map(async ([w, h, low, tri, calls, dark]) => { const t = await bare(w, h, low); const r = await t.p.evaluate(async list => { const g = W.gl, out = {}; g.info.autoReset = false; for (const a of list) { await frame(a); g.info.reset(); await frame(a); out[a] = [g.info.render.calls, Math.round(W.flock.drawn / 1000), Math.round(g.info.render.triangles / 1000)]; } return out; }, ['in=2.2', 'in=5', ...PLACES.slice(0, 13).map(x => 'plek=' + x)]);
      console.log(`       ${w}x${h}${low ? ' (light version)' : ''} [draw calls, thousand plant triangles, thousand triangles in all]`, JSON.stringify(r)); const m = i => Math.max(...Object.values(r).map(x => x[i])), night = Math.max(r['in=2.2'][2], r['in=5'][2]), over = Object.entries(r).filter(([k, x]) => k.startsWith('plek') && x[2] > tri); ok(!over.length, `places: at most ${tri} thousand triangles`, over.map(([k, x]) => k + ' ' + x[2]).join()); ok(night <= dark, `entrance, drawn twice for the shadows: at most ${dark} thousand`, night); ok(m(0) <= calls, `at most ${calls} draw calls`, m(0)); await t.close(); }));
  },
  /** WebKitGTK through its own driver: the engine family of Safari, not Safari itself */
  async webkit() {
    const s = await serve(pub, 0, { '/_kijk': stage }), port = 4700 + process.pid % 200, D = ':' + (90 + process.pid % 9), env = { ...process.env, DISPLAY: D, LIBGL_ALWAYS_SOFTWARE: '1', WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS: '1', NO_PROXY: '127.0.0.1', no_proxy: '127.0.0.1' }; for (const k of ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy', 'ALL_PROXY']) delete env[k];
    const kids = [spawn('Xvfb', [D, '-screen', '0', '900x700x24'], { stdio: 'ignore' })]; await sleep(800); kids.push(spawn('WebKitWebDriver', ['--port=' + port], { env, stdio: 'ignore' })); await sleep(1200);
    const rpc = async (m, u, b) => { const r = await fetch(`http://127.0.0.1:${port}${u}`, { method: m, body: b && JSON.stringify(b) }), j = await r.json(); if (j.value?.error) throw new Error(j.value.error + ' ' + j.value.message); return j.value; };
    try {
      const n = await rpc('POST', '/session', { capabilities: { alwaysMatch: { 'webkitgtk:browserOptions': { binary: '/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser', args: ['--automation'] } } } }), S = '/session/' + n.sessionId; console.log('      ', n.capabilities.browserName, n.capabilities.browserVersion);
      const js = (script, ...args) => rpc('POST', S + '/execute/sync', { script, args }), snap = async f => fs.writeFileSync(`${shots}/${f}.png`, Buffer.from(await rpc('GET', S + '/screenshot'), 'base64'));
      const at = async (w, t = 90) => { for (let i = 0; i < t * 2; i++) { if (await js('return document.body.dataset.plek === arguments[0] && !document.body.dataset.reis', w)) return; await sleep(500); } throw new Error('webkit never reached ' + w); };
      const to = id => js('document.querySelector(`[data-naar="${arguments[0]}"]`).click()', id);
      await rpc('POST', S + '/url', { url: s.url + '/?proef=12' }); await js('window.fout = []; addEventListener("error", e => fout.push(e.message)); const w = console.warn; console.warn = (...a) => { fout.push(a.join(" ")); w(...a); }');
      await at('kamp'); const gl = await js('return document.getElementById("wereld").classList.contains("aan")'); console.log('       3D in this WebKit:', gl); await sleep(600); await snap('webkit-kamp');
      await to('wereld'); await at('wereld'); await sleep(600); await snap('webkit-wereld'); await to('tualu'); await at('tualu'); await snap('webkit-tualu'); await js('document.getElementById("terug").click()'); await at('wereld');
      const f = await js('return fout'); await rpc('POST', S + '/timeouts', { script: 110000 }); await rpc('POST', S + '/url', { url: s.url + '/_kijk' }); await js('return open3d(890, 620, true).then(() => { window.S3 = SoulWereld.THREE; })'); await js('return frame("in=5")'); await snap('webkit-licht'); for (const t of ['in=2.2', 'in=5', 'plek=kamp', 'plek=wereld', 'plek=sculptor', 'plek=runevaar', 'plek=tualu']) { const n = await js(`return (${broken})(${JSON.stringify(t)})`); ok(n === 0, `no broken pixels at ${t}`, n); }
 ok(gl, 'WebKitGTK runs the entrance, the camp and the world'); ok(!f.length, 'no errors or warnings', f.join(' | ')); await rpc('DELETE', S);
    } finally { kids.reverse().forEach(k => k.kill()); s.close(); }
  },
};
const want = process.argv.slice(2);
for (const k of want.length ? want : Object.keys(parts)) { console.log(k); try { await parts[k](); } catch (e) { ok(false, k + ' stopped:', e.message.split('\n')[0]); } }
console.log(bad ? `${bad} failed` : 'all passed'); process.exit(bad ? 1 : 0);

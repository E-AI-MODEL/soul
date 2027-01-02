/** The reader's side. The world fills the screen; golden butterflies are the only signposts. */
import type { World as WorldClass } from './world';
import type { Entrance as EntranceClass } from './entrance';
import type { Things as ThingsClass } from './things';
import type { Route as RouteClass, Flight, Cue } from './route';
import { spot } from './spots';
import { separate } from './signs';
declare global { interface Window { SoulWereld?: { World: typeof WorldClass; Entrance: typeof EntranceClass; Things: typeof ThingsClass; Route: typeof RouteClass; THREE: typeof import('three') }; soulProef?: unknown } }

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const canvas = $<HTMLCanvasElement>('wereld'), beeld = $('beeld'), tekst = $('tekst'), nav = $('vlinders'), terug = $<HTMLButtonElement>('terug'), stil = $<HTMLButtonElement>('stil'), verder = $<HTMLAnchorElement>('verder'), boek = $('boek'), verhaal = $('verhaal'), opnieuw = $<HTMLAnchorElement>('opnieuw'), film = $<HTMLVideoElement>('introfilm');
const BASE = '/assets/wereld/', KAART = [1.5, 1.5, 9.5]; // the map: look, lean in, rise
const calm = matchMedia('(prefers-reduced-motion: reduce)'), touch = matchMedia('(pointer: coarse)');
const proef = Number(new URLSearchParams(location.search).get('proef')) || 0; // tests only: insists on 3D and sets the pace of time
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)), ease = (x: number) => { x = clamp(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10); }, wait = (ms: number) => new Promise(r => setTimeout(r, ms));
const store = { get: () => { try { return sessionStorage.getItem('soul-binnen-v2'); } catch { return null; } }, set: () => { try { sessionStorage.setItem('soul-binnen-v2', '1'); } catch { /* private window */ } } };
const fromUrl = () => { const id = location.hash.slice(1); return spot(id) ? id : 'kamp'; };

let world: WorldClass | null = null, things: ThingsClass, route: RouteClass, intro: EntranceClass, rest: Promise<void> | null = null;
let flat = false;                       // true: pictures of the same places, with the same butterflies
let lost = false;                       // true: no 3D on this device; otherwise the live scene takes over from the pictures once it is ready
let here = 'nacht', goal = '', trip: { f: Flight; t: number; from: string; night: [number, number]; dusk: [number, number]; plain: [number, number] } | null = null, t0 = -1, sheet = -1; // t0: seconds into the entrance; sheet: seconds into the map
let paused = false, raf = 0, last = 0, hot = '', greeted = false, cues: Cue[] = [];
let filmRunning = false, filmTimer = 0;
let ratio = 1, top = 1, frames: number[] = [], judged = 0, crawl = 0;
const swing = { y: 0, p: 0, to: null as null | { yaw: number; pitch: number } };

// ---- words
function say(id: string) {
  const s = spot(id); if (!s) { tekst.textContent = ''; return; }
  tekst.replaceChildren(); if (!s.say) return;
  if (id === 'kamp' && !greeted) { greeted = true; tekst.textContent = 'Een gouden vlinder wacht op je. Volg hem!'; return; }
  const b = document.createElement('strong'); b.textContent = s.name; tekst.append(b, s.say);
}
function state() {
  const moving = !!trip || t0 >= 0 || sheet >= 0, d = document.body.dataset; d.plek = here; if (moving || goal) d.reis = goal || 'binnen'; else delete d.reis;
  const s = spot(here); terug.hidden = here === 'nacht' || here === 'kamp' || moving; if (s?.up) terug.lastElementChild!.textContent = 'Terug naar ' + (s.up === 'wereld' ? 'de hele wereld' : spot(s.up)!.name);
  stil.hidden = flat || calm.matches || here === 'nacht' || here === 'boek'; opnieuw.hidden = here !== 'kamp' || moving || !!goal; verder.hidden = !(t0 >= 0 || sheet >= 0 || (here === 'nacht' && !goal && !flat)); document.title = s && here !== 'kamp' ? `${s.name} · SOUL` : 'SOUL';
}
/** one link per butterfly; its place follows the butterfly itself */
function signs(id: string) {
  const had = nav.contains(document.activeElement); nav.classList.toggle('plat', flat);
  nav.replaceChildren(...(spot(id)?.to ?? []).map(to => { const a = document.createElement('a'), n = document.createElement('span'); a.href = '#' + to; a.dataset.naar = to; n.textContent = spot(to)!.name; a.setAttribute('aria-label', n.textContent); a.append(n);
    a.onclick = e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); go(to); }; a.onpointerenter = () => { hot = to; run(); }; a.onpointerleave = a.onblur = () => { if (hot === to) hot = ''; run(); };
    a.onfocus = () => { hot = to; if (!flat && a.matches(':focus-visible')) { swing.to = route.toward(to, here); run(); } }; return a; }));
  if (had) verhaal.focus({ preventScroll: true });
}
function place(list: { id: string; x: number; y: number; edge?: number; off?: boolean }[]) {
  const W = innerWidth, H = innerHeight, taken: number[][] = []; if (!tekst.hidden && tekst.textContent) { const r = tekst.getBoundingClientRect(); taken.push([r.left - 6, r.top - 4, r.right + 6, r.bottom]); }
  const order = [...list].sort((a, b) => +(b.id === hot) - +(a.id === hot) || Math.abs(a.edge ?? 0) - Math.abs(b.edge ?? 0) || b.y - a.y);
  for (const c of order) {
    const a = nav.querySelector<HTMLElement>(`[data-naar="${c.id}"]`); if (!a) continue; const hide = !!c.off && document.activeElement !== a; a.style.opacity = hide ? '0' : ''; a.style.pointerEvents = hide ? 'none' : ''; const x = c.x * W, y = c.y * H, n = a.textContent!.length * (W < 600 ? 8.1 : 8.8) + 20;
    a.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; const left = x < n / 2 + 8, right = x > W - n / 2 - 8; a.classList.toggle('links', left); a.classList.toggle('rechts', right); if (hide) continue;
    const x0 = left ? x - 36 : right ? x + 36 - n : x - n / 2, free = [y + 24, y - 50].map(t => [x0, t, x0 + n, t + 26]).findIndex(q => q[1] > 4 && !taken.some(b => q[0] < b[2] && q[2] > b[0] && q[1] < b[3] && q[3] > b[1]));
    a.classList.toggle('stilte', free < 0); a.classList.toggle('boven', free === 1); if (free >= 0) { const t = free ? y - 50 : y + 24; taken.push([x0, t, x0 + n, t + 26]); }
    
  }
}

/** butterflies waiting at one edge: above the whole world only two, elsewhere every way out stays in reach */
const most = () => here === 'wereld' ? 2 : 5;

// ---- getting somewhere
async function go(id: string, push = true) {
  if (id === (goal || here)) return; if (filmRunning) { stopFilm(); enter(id); return; } const s = spot(id)!; if (here === 'nacht' && !world) { enter(id); return; }
  if (push) history.pushState(null, '', id === 'kamp' ? location.pathname + location.search : '#' + id);
  if (t0 >= 0 || sheet >= 0) { end(); if (id === here) { arrive(here); return; } }
  if (here === 'boek') shut(); tekst.textContent = ''; goal = id; state();
  if (s.kind === 'boek') page();
  if (flat) { await picture(id); return; }
  const w = world!; unpause();
  if (s.kind === 'prent' || s.kind === 'kaart') await things.show(id);
  if (!inCamp(id) || s.kind === 'kaart') { const slowly = setTimeout(() => { tekst.textContent = 'De vlinder wacht even…'; document.body.dataset.wacht = ''; }, 500); await further(); clearTimeout(slowly); delete document.body.dataset.wacht; tekst.textContent = ''; }
  if (flat || goal !== id) return; const from = trip ? trip.from : here;
  if (calm.matches) { await jump(s.kind === 'kaart' ? 'wereld' : id); return; }
  const a = trip ? { ...w.pose } : route.turned(route.shot(here)); route.look = { yaw: 0, pitch: 0, zoom: 0 }; swing.y = swing.p = 0; swing.to = null;
  trip = { f: route.flight({ pos: a.pos.clone(), tgt: a.tgt.clone(), fov: a.fov, roll: a.roll }, route.shot(id), from, id), t: 0, from, night: [w.night, s.night ?? 0], dusk: [w.dusk, s.dusk ?? 0], plain: [w.plain, s.plain ?? 0] }; state(); run();
}
const inCamp = (id: string) => id === 'kamp' || spot(id)?.up === 'kamp';
const further = () => rest ??= world!.loadRest().catch(e => { console.warn('SOUL: zonder 3D verder.', e); noWorld(); });
function arrive(id: string) {
  const first = here === 'nacht'; here = id; goal = ''; trip = null; t0 = -1; sheet = -1; store.set(); if (first) greeted = false;
  if (!flat) { const w = world!, s = spot(id)!; w.night = s.night ?? 0; w.dusk = s.dusk ?? 0; w.plain = s.plain ?? 0; w.torch.on = false; w.emerge = 1; w.paper = 0; for (const [k, a] of things.art) a.m.uniforms.uShow.value = k === id && s.kind === 'prent' ? 1 : 0; w.pose = route.shot(id); }
  state(); signs(id); say(id); if (spot(id)!.kind === 'boek') open(); else if (!nav.contains(document.activeElement) && document.activeElement !== document.body && (document.activeElement as HTMLElement)?.hidden) verhaal.focus({ preventScroll: true });
  if (spot(id)!.kind === 'kaart' && !flat) { sheet = 0; world!.sh.uMap.value = things.art.get('kaart')!.m.uniforms.uTex.value; state(); }
  if (!flat) { draw(0); run(); setTimeout(() => further(), first ? 900 : 0); }
}
/** another view without a journey: for readers who prefer less motion, and for links straight to a place */
async function jump(id: string) { const was = canvas.classList.contains('aan'); if (was) { canvas.style.opacity = '0'; await wait(260); } if (flat) return; route.look = { yaw: 0, pitch: 0, zoom: 0 }; arrive(id); canvas.classList.add('aan'); canvas.style.opacity = ''; }
/** ends the entrance or the map right away */
function end() { const id = sheet >= 0 ? 'wereld' : 'kamp'; if (id === 'wereld') history.replaceState(null, '', '#wereld'); arrive(id); }

// ---- the picture book: the book itself opens, on top of the one that lies on the landing stage
function page() {
  if (boek.firstChild) return; const f = document.createElement('iframe'); f.src = '/verhalen/'; f.title = 'Het prentenboek';
  f.onload = () => { const d = f.contentDocument; if (!d) return; const c = d.createElement('style'); c.textContent = 'html,body,.shell,.page{background:none!important}body::before,body::after{display:none!important}.soul-header,.soul-footer,.soul-skip,.reader-intro{display:none!important}.reader-page{min-height:100vh;min-height:100dvh;display:flex;flex-direction:column;justify-content:center;padding-top:max(76px,env(safe-area-inset-top))!important;padding-bottom:20px!important}.picture-book{width:100%}'; d.head.append(c); d.addEventListener('keydown', e => { if (e.key === 'Escape') back(); }); f.dataset.klaar = ''; };
  boek.append(f);
}
function open() { page(); boek.hidden = false; void boek.offsetWidth; boek.classList.add('open'); boek.querySelector('iframe')!.focus(); }
function shut() { boek.classList.remove('open'); if (boek.contains(document.activeElement)) verhaal.focus({ preventScroll: true }); // the arrow keys work again at once
  setTimeout(() => { if (!boek.classList.contains('open')) { boek.hidden = true; boek.replaceChildren(); } }, 450); }

// ---- pictures of the same places, for devices without 3D
let spots: Record<string, Record<string, { id: string; x: number; y: number }[]>> | null = null;
const upright = matchMedia('(max-aspect-ratio: 1/1)');
async function picture(id: string) {
  if (id === 'kaart') spots ??= {}; const s = spot(id)!; spots ??= await fetch(BASE + 'beeld/plekken.json').then(r => r.json()).catch(() => ({}));
  const src = s.kind === 'prent' ? ART[id] : s.kind === 'kaart' ? BASE + 'kaart.jpg' : `${BASE}beeld/${s.kind === 'boek' ? 'kamp' : id}.webp`, img = new Image(), pic = document.createElement('source'); img.alt = s.kind === 'plek' ? '' : s.name;
  if (s.kind === 'plek' || s.kind === 'boek') { pic.media = '(max-aspect-ratio: 1/1)'; pic.srcset = src.replace('.webp', '-staand.webp'); }
  const old = beeld.querySelector('img')!; old.style.opacity = '0'; await wait(calm.matches ? 0 : 260); beeld.classList.toggle('heel', s.kind === 'prent' || s.kind === 'kaart'); beeld.replaceChildren(...(pic.srcset ? [pic] : []), img); img.src = src; canvas.classList.remove('aan'); arrive(id); lay(); live();
}
const ART: Record<string, string> = { vrienden: '/assets/reader/four-friends-landscape-1536.webp', otis: '/assets/camp.webp', uliya: '/assets/owlscene.webp', lio: '/assets/lionstars.webp' };
function lay() {
  if (!flat) return; const k = upright.matches ? 'staand' : 'liggend', [w, h] = upright.matches ? [750, 1400] : [1500, 1000], m = Math.max(innerWidth / w, innerHeight / h), all = spots?.[here]?.[k] ?? [];
  const pins=(spot(here)?.to ?? []).map((id, i) => { const q = all.find(c => c.id === id) ?? { x: .5, y: .2 + i * .12 }; return { id, x: clamp(((q.x - .5) * w * m + innerWidth / 2) / innerWidth, .10, .90), y: clamp(((q.y - .5) * h * m + innerHeight / 2) / innerHeight, .12, .80) }; });
  place(here==='wereld'?separate(pins,innerWidth,innerHeight):pins);
}
/** the reader goes in while the 3D scene is still on its way: pictures at once, the live scene later */
function enter(id = fromUrl()) { if (filmRunning) stopFilm(); if (flat) return; flat = true; goal = id; tekst.textContent = ''; state(); picture(id); }
/** the live scene takes over from its own picture: same place, same view, same butterflies */
async function live() {
  const id = here, fits = () => world && flat && !lost && !goal && here === id && spot(id)?.kind === 'plek'; if (!fits()) return;
  if (!inCamp(id)) await further(); if (!fits()) return; const w = world!, s = spot(id)!;
  w.night = s.night ?? 0; w.dusk = s.dusk ?? 0; w.plain = s.plain ?? 0; w.torch.on = false; w.emerge = 1; w.paper = 0; route.look = { yaw: 0, pitch: 0, zoom: 0 }; fit(); w.pose = route.shot(id);
  if (!keepsUp()) { noWorld(); return; } flat = false; nav.classList.remove('plat'); state(); draw(0); canvas.classList.add('aan'); run(); setTimeout(further, 900);
}
/** can this device draw the scene at all? One picture to prepare everything, then one or two that are timed to the last pixel */
function keepsUp() {
  if (proef) return true; const g = world!.gl.getContext(), px = new Uint8Array(4); let best = 1e9;
  for (let i = 0; i < 3 && best > 250; i++) { const t = performance.now(); draw(0); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); if (i) best = performance.now() - t; }
  return best <= 250;
}
function stopFilm() {
  if (!filmRunning) return; filmRunning = false; clearTimeout(filmTimer);
  film.pause(); film.hidden = true; film.removeAttribute('src'); film.replaceChildren(); film.load(); delete document.body.dataset.film;
}
function finishFilm() { if (!filmRunning) return; stopFilm(); enter('kamp'); }
function playFilm() {
  if (filmRunning || here !== 'nacht' || goal || flat || calm.matches) return;
  filmRunning = true; document.body.dataset.film = ''; t0 = -1; cancelAnimationFrame(raf); raf = 0;
  canvas.classList.remove('aan'); tekst.textContent = ''; film.hidden = false;
  const path = BASE + 'beeld/intro-' + (upright.matches ? 'staand' : 'liggend');
  for (const ext of ['mp4', 'webm']) { const source = document.createElement('source'); source.src = path + '.' + ext; source.type = 'video/' + ext; film.append(source); }
  film.load(); film.playbackRate = proef ? Math.min(proef, 4) : 1;
  film.onended = finishFilm; film.onerror = finishFilm; filmTimer = window.setTimeout(finishFilm, 14000);
  film.play().catch(finishFilm); state();
}
function noWorld() {
  if (lost) return; lost = true; if (filmRunning) { world = null; return; } if (here === 'nacht' && !flat && !goal && !calm.matches) { world = null; playFilm(); return; } if (flat) { world = null; return; } flat = true; cancelAnimationFrame(raf); raf = 0; world = null; trip = null; t0 = sheet = -1; canvas.classList.remove('aan'); canvas.style.opacity = ''; delete document.body.dataset.wacht;
  const id = goal || (here === 'nacht' ? fromUrl() : here); goal = ''; picture(id);
}

// ---- 3D
async function start() {
  const first = fromUrl(), replay = new URLSearchParams(location.search).get('intro') === '1', straight = first !== 'kamp' || (!replay && !!store.get()) || calm.matches; if (replay) { const u = new URL(location.href); u.searchParams.delete('intro'); history.replaceState(null, '', u.pathname + u.search + u.hash); } state();
  if (straight && !proef) enter(calm.matches && first === 'kaart' ? 'wereld' : first); // no entrance this time: nothing to wait for
  else setTimeout(() => { if (here === 'nacht' && !goal && t0 < 0 && !flat && !filmRunning) tekst.textContent = 'Er schittert iets in het donker…'; }, 800);
  if (!straight && !proef) setTimeout(() => { if (!world && !flat && here === 'nacht' && !goal) playFilm(); }, 2800);
  try {
    await new Promise<void>((ok, no) => { const s = document.createElement('script'); s.src = $<HTMLLinkElement>('wereldcode').href; s.onload = () => ok(); s.onerror = () => no(new Error('wereld.js')); document.head.append(s); });
    const S = window.SoulWereld!, low = touch.matches || (navigator.hardwareConcurrency ?? 8) <= 4, gl = new S.THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
    const info = gl.getContext().getExtension('WEBGL_debug_renderer_info'), chip = info ? String(gl.getContext().getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
    if (!proef && /swiftshader|llvmpipe|software|basic render/i.test(chip)) { gl.dispose(); throw new Error('geen grafische kaart'); }
    const w = new S.World(gl, BASE, low); top = Math.min(devicePixelRatio || 1, low ? 1.5 : 1.75); ratio = Math.min(top, low ? 1.25 : 1.5);
    await w.load(() => {}); if (lost) { w.dispose(); return; } things = new S.Things(w); await Promise.all([w.loadCamp(), things.load()]); if (lost) { w.dispose(); return; }
    world = w; route = new S.Route(w, things); intro = new S.Entrance(w); fit(); things.glimpse('vrienden', '/assets/reader/four-friends-landscape-640.webp'); if (proef) window.soulProef = { world: w, route, things, intro, S, pick, draw: () => draw(0), at: (t: number) => { t0 = t; paused = true; draw(0); } };
    if (flat) { live(); return; }
    if (filmRunning) return; // Finish the film, then take over in exactly the camp.
    if (straight) { if (!inCamp(first)) await further(); if (spot(first)!.kind === 'prent') await things.show(first); if (first === 'kaart') await things.show('kaart'); if (!flat) await jump(calm.matches && first === 'kaart' ? 'wereld' : first); return; }
    // the first frame of the entrance is the picture that is already on the screen
    t0 = 0; if (!keepsUp()) throw new Error('te langzaam'); draw(0); tekst.textContent = ''; state(); canvas.classList.add('aan'); await wait(600); run();
  } catch (e) { console.warn('SOUL: zonder 3D verder.', e); noWorld(); }
}
function fit() { if (!world) return; world.resize(innerWidth, innerHeight, ratio); route.shape(innerWidth / innerHeight); intro.shape(); if (!trip && t0 < 0 && here !== 'nacht') world.pose = route.shot(here); }

function draw(dt: number) {
  const w = world; if (!w) return;
  if (t0 >= 0) { intro.at(t0); things.hang(w.torch.dir, w.torch.pos); }
  else if (sheet >= 0) leaf(); else if (trip) { const k = clamp(trip.t / trip.f.time, 0, 1); w.pose = trip.f.at(k); w.night = trip.night[0] + (trip.night[1] - trip.night[0]) * ease(k * 1.25 - .2); w.dusk = trip.dusk[0] + (trip.dusk[1] - trip.dusk[0]) * ease(k * 1.25 - .2); w.plain = trip.plain[0] + (trip.plain[1] - trip.plain[0]) * ease(k * 1.25 - .2);
    for (const id of [trip.from, goal]) if (spot(id)?.kind === 'prent') things.art.get(id)!.m.uniforms.uShow.value = id === goal ? ease(k * 1.5 - .5) : 1 - ease(k * 2); if (goal === 'kaart') things.art.get('kaart')!.m.uniforms.uShow.value = ease(k * 1.5 - .5); things.near(w.pose.pos); }
  else if (here !== 'nacht') { w.pose = route.turned(route.shot(here)); things.near(w.pose.pos); if (w.torch.pos.lengthSq() < .01) { intro.at(7.95); w.torch.on = false; w.night = spot(here)!.night ?? 0; things.hang(w.torch.dir, w.torch.pos); w.pose = route.turned(route.shot(here)); } }
  const c = w.cam, p = w.pose; c.position.copy(p.pos); c.up.set(0, 1, 0); c.lookAt(p.tgt); c.fov = p.fov; c.updateProjectionMatrix(); c.updateMatrixWorld();
  if (t0 < 0 && sheet < 0 && !trip && here !== 'nacht') { cues = route.cues(here); const side: Record<string, number> = {}; for (const q of cues) q.off = !!q.edge && (side[q.edge] = (side[q.edge] ?? 0) + 1) > most(); place(cues); things.butterflies(route.rows(cues.filter(q => !q.off), hot)); }
  else if (trip) things.butterflies(route.lead(w.clock, trip.t / trip.f.time)); else things.butterflies([]);
  w.render(dt);
}
/** the map: first the whole sheet, then closer until it fills the view, then the land rises out of it */
function leaf() {
  const w = world!, [a, b, c] = KAART, m = things.art.get('kaart')!.m.uniforms; m.uShow.value = 1;
  if (sheet < a + b) { const k = ease((sheet - a) / b), p = things.face('kaart', route.aspect, 1), q = things.face('kaart', route.aspect, -1); w.pose = { pos: p.pos.lerp(q.pos, k), tgt: p.tgt, fov: p.fov, roll: 0 }; return; }
  const s = clamp((sheet - a - b) / c, 0, 1), j = w.journey, t = Math.tan(17.5 * Math.PI / 180), close = 2 * Math.atan(Math.min(t, t * 1.5 / j.aspect)) * 180 / Math.PI; w.emerge = s; w.paper = s < .001 ? 1 : 0; w.pose = j.at(s); w.pose.fov = close + (w.pose.fov - close) * ease(s * 1.5);
}
function run() { if (!raf && world && !flat && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } }
function frame(now: number) {
  raf = 0; if (!world || flat) return; const real = last ? (now - last) / 1000 : 0, dt = Math.min(real, .07) * (proef || 1), step = paused ? 0 : proef ? dt : Math.min(real, .16); last = now;
  if (t0 >= 0) { t0 += step; if (t0 >= window.SoulWereld!.Entrance.LENGTH) { route.look = { yaw: 0, pitch: 0, zoom: 0 }; arrive('kamp'); return; } }
  else if (sheet >= 0) { sheet += step; if (sheet >= KAART[0] + KAART[1] + KAART[2]) { end(); return; } }
  else if (trip) { trip.t += step; if (trip.t >= trip.f.time) { arrive(goal); return; } }
  else if (here !== 'nacht') {
    const l = route.look; if (swing.to) { const k = 1 - Math.exp(-dt * 5); l.yaw += (swing.to.yaw - l.yaw) * k; l.pitch += (swing.to.pitch - l.pitch) * k; if (Math.abs(swing.to.yaw - l.yaw) + Math.abs(swing.to.pitch - l.pitch) < .003) swing.to = null; }
    else if (!held.size) { l.yaw += swing.y * dt; l.pitch += swing.p * dt; const k = Math.exp(-dt * 3.2); swing.y *= k; swing.p *= k; bound(); }
  }
  draw(paused || calm.matches ? 0 : dt); tune(real, now);
  const resting = (paused || calm.matches) && !held.size && !swing.to && Math.abs(swing.y) + Math.abs(swing.p) < .002 && (paused || (!trip && t0 < 0)); if (!resting && (here !== 'boek' || trip)) raf = requestAnimationFrame(frame);
}
/** keeps the picture fluent: fewer pixels on a slow device, more on a fast one, and the pictures on one that cannot keep up.
 *  Not every browser tells that it draws without a graphics chip (WebKit never does), so the frames themselves decide, the very slow ones too.
 *  The middle one of a series counts: one long pause, while the scene is being prepared or the page was hidden, says nothing. */
function tune(real: number, now: number) {
  if (real > 0) frames.push(real); const n = frames.length; if (n < 5 || now - judged < 900 || (n < 20 && frames.reduce((a, b) => a + b) < 2.5)) return;
  const ms = frames.sort((a, b) => a - b)[n >> 1] * 1000, was = ratio, least = ratio <= .6; frames = []; judged = now;
  if (ms > 30) ratio = Math.max(.6, ms > 250 ? .6 : ratio * (ms > 55 ? .7 : .85)); else if (ms < 17.5 && !trip && t0 < 0) ratio = Math.min(top, ratio * 1.12); if (Math.abs(was - ratio) > .03) world?.resize(innerWidth, innerHeight, ratio, false);
  crawl = !proef && ratio <= .6 && ms > 110 ? crawl + (ms > 250 && least ? 3 : 1) : 0; if (crawl > 2) noWorld(); // a device that cannot keep up gets the pictures instead of a stutter
}
function unpause() { paused = false; stil.setAttribute('aria-pressed', 'false'); stil.lastElementChild!.textContent = 'Zet stil'; }

// ---- looking around: drag, pinch, wheel, arrows
const held = new Map<number, [number, number]>(); let spread = 0, when = 0, tap: { x: number; y: number; t: number } | null = null; // tap: one finger, down and up on the same spot
const still = () => !trip && t0 < 0 && sheet < 0 && here !== 'nacht' && !flat;
function bound() { const m = route.limits(here), l = route.look; l.yaw = clamp(l.yaw, -m.yaw, m.yaw); l.pitch = clamp(l.pitch, -m.pitch, m.pitch); l.zoom = clamp(l.zoom, 0, 1); }
canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); tap = !held.size && e.button === 0 && still() && Math.abs(swing.y) + Math.abs(swing.p) < .05 ? { x: e.clientX, y: e.clientY, t: e.timeStamp } : null; held.set(e.pointerId, [e.clientX, e.clientY]); when = e.timeStamp; swing.y = swing.p = 0; swing.to = null; spread = 0; run(); });
canvas.addEventListener('pointermove', e => {
  const p = held.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; held.set(e.pointerId, [e.clientX, e.clientY]); if (tap && Math.hypot(e.clientX - tap.x, e.clientY - tap.y) > 10) tap = null; if (!still()) return; const l = route.look;
  if (held.size === 2) { const [a, b] = [...held.values()], s = Math.hypot(a[0] - b[0], a[1] - b[1]); if (spread) l.zoom += (s - spread) / 300; spread = s; }
  else { const k = world!.cam.fov * Math.PI / 180 / innerHeight * 1.15, q = Math.min(1, 16 / Math.max(8, e.timeStamp - when)); l.yaw += -dx * k; l.pitch += dy * k; swing.y = swing.y * .6 - dx * k * 24 * q; swing.p = swing.p * .6 + dy * k * 16 * q; }
  when = e.timeStamp; bound(); run();
});
const pick = (x: number, y: number) => { draw(0); return route.pick(here, x / innerWidth, y / innerHeight); };
const lift = (e: PointerEvent) => {
  if (!held.delete(e.pointerId)) return; spread = 0; if (e.timeStamp - when > 90) swing.y = swing.p = 0;
  // the thing itself is the button too, exactly as far as it is seen; the butterflies are the generous targets
  const t = tap; tap = null; if (t && e.type === 'pointerup' && !held.size && e.timeStamp - t.t < 700 && Math.hypot(e.clientX - t.x, e.clientY - t.y) <= 10 && still()) { const id = pick(t.x, t.y); if (id) go(id); }
};
canvas.addEventListener('pointerup', lift); canvas.addEventListener('pointercancel', lift);
canvas.addEventListener('wheel', e => { e.preventDefault(); if (still()) { route.look.zoom -= e.deltaY * .0012; bound(); run(); } }, { passive: false });
addEventListener('keydown', e => {
  if (e.key === 'Escape') { back(); return; } if (!still() || e.altKey || e.ctrlKey || e.metaKey || here === 'boek') return;
  const d = ({ ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1], '+': [0, 0, 1], '=': [0, 0, 1], '-': [0, 0, -1] } as Record<string, number[]>)[e.key]; if (!d) return;
  e.preventDefault(); const l = route.look; swing.to = null; l.yaw += d[0] * .10; l.pitch += d[1] * .06; l.zoom += (d[2] ?? 0) * .14; bound(); run();
});

// ---- buttons, history, the device
function back() { if (filmRunning) { finishFilm(); return; } if (here === 'nacht' && !world) { enter(); return; } if (t0 >= 0 || sheet >= 0) { end(); return; } const up = spot(goal || here)?.up; if (up) go(up); }
terug.addEventListener('click', back); verder.addEventListener('click', e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); if (filmRunning) finishFilm(); else if (t0 >= 0 || sheet >= 0) end(); else if (here === 'nacht') enter(); });
stil.addEventListener('click', () => { if (paused) unpause(); else { paused = true; stil.setAttribute('aria-pressed', 'true'); stil.lastElementChild!.textContent = 'Ga verder'; } run(); });
addEventListener('popstate', () => go(fromUrl(), false)); addEventListener('hashchange', () => go(fromUrl(), false));
let sized = 0; addEventListener('resize', () => { clearTimeout(sized); sized = window.setTimeout(() => { fit(); if (flat) lay(); else if (world) { draw(0); run(); } }, 60); });
document.addEventListener('visibilitychange', () => { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (canvas.classList.contains('aan')) run(); });
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); noWorld(); }); calm.addEventListener('change', () => { if (calm.matches && filmRunning) finishFilm(); state(); });
start();

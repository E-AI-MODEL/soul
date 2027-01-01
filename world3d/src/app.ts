/** The reader's side: one picture, one action at a time. Places are 0 the map, 1 the world, 2 the camp. */
import type { World as WorldClass } from './world';
declare global { interface Window { SoulWereld?: { World: typeof WorldClass; THREE: typeof import('three') } } }

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const canvas = $<HTMLCanvasElement>('wereld'), still = $('still'), ga = $<HTMLButtonElement>('ga'), gaTekst = $('gaTekst'), terug = $<HTMLButtonElement>('terug'), stil = $<HTMLButtonElement>('stil'), tip = $('tip'), titel = $('titel'), meld = $('meld');
const PLACES = [
  { hash: '', name: 'kaart', title: 'De wereld van SOUL', go: 'Ontdek de wereld', back: '', say: 'De kaart van SOUL.', see: '' },
  { hash: '#wereld', name: 'wereld', title: 'De wereld van SOUL', go: 'Naar Kamp Otterstroom', back: 'Terug naar de kaart', say: 'De wereld van SOUL ligt voor je.', see: 'Een groot land met bossen, bergen, een rivier en de zee.' },
  { hash: '#kamp', name: 'kamp', title: 'Kamp Otterstroom', go: '', back: 'Terug naar de wereld', say: 'Je bent in Kamp Otterstroom.', see: 'Een steiger aan het water, met een waterval, glijbanen en lantaarns tussen de bomen.' }];
const TAU = [0, 9.5, 10.5], BACK = [0, 6.5, 7.5]; // seconds per stretch, there and back
const calm = matchMedia('(prefers-reduced-motion: reduce)'), touch = matchMedia('(pointer: coarse)');
const proef = Number(new URLSearchParams(location.search).get('proef')) || 0; // tests only: insists on 3D and hurries time along
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));

let world: WorldClass | null = null, loading: Promise<void> | null = null, camp: Promise<void> | null = null;
let flat = false;        // true: no 3D here, use pictures of the same scene
let place = 0, goal = 0; // where the reader is, and where they are going
let paused = false, shown = false, last = 0, raf = 0, looked = false;
let ratio = 1, top = 1, slow = 0, count = 0, judged = 0;
const look = { yaw: 0, pitch: 0, zoom: 0, vy: 0, vp: 0 };

// ---- what the page says
function label() {
  const p = PLACES[place], moving = goal !== place;
  document.body.dataset.plek = p.name; document.body.toggleAttribute('data-bezig', moving);
  document.title = p.title + (place === 2 ? ' · SOUL' : ''); titel.textContent = p.title;
  ga.hidden = moving || !p.go; if (!ga.getAttribute('aria-disabled')) gaTekst.textContent = p.go;
  terug.hidden = place === 0 && !moving; terug.textContent = moving ? 'Ga terug' : p.back;
  if (moving && Math.min(place, goal) === 0 && goal === 0) terug.hidden = true;
  stil.hidden = flat || calm.matches || !shown; canvas.tabIndex = shown && !flat ? 0 : -1;
  canvas.setAttribute('aria-label', p.see); tip.hidden = looked || moving || place === 0 || flat;
  tip.textContent = touch.matches ? 'Veeg om rond te kijken' : 'Sleep om rond te kijken';
}
function arrive(p: number) { place = goal = p; label(); meld.textContent = PLACES[p].say; if (document.activeElement === document.body) (ga.hidden ? terug : ga).focus({ preventScroll: true }); }

// ---- pictures of the same scene, for devices without 3D
function picture(p: number) {
  if (p === 0) { still.classList.remove('aan'); return; }
  const n = PLACES[p].name, img = new Image(); img.alt = '';
  const src = document.createElement('source'); src.media = '(max-aspect-ratio: 1/1)'; src.srcset = `beeld/${n}-staand.webp`;
  img.onload = () => still.classList.add('aan'); img.src = `beeld/${n}.webp`; still.replaceChildren(src, img);
}
function noWorld() {
  if (flat) return; flat = true; cancelAnimationFrame(raf); raf = 0; world = null; canvas.classList.remove('aan'); ga.removeAttribute('aria-disabled'); ga.style.removeProperty('--vol');
  arrive(goal); picture(place);
}

// ---- 3D
function load() {
  return loading ??= (async () => {
    await new Promise<void>((ok, no) => { const s = document.createElement('script'); s.src = $<HTMLLinkElement>('wereldcode').href; s.onload = () => ok(); s.onerror = () => no(new Error('wereld.js')); document.head.append(s); });
    const { World, THREE } = window.SoulWereld!, low = touch.matches || (navigator.hardwareConcurrency ?? 8) <= 4;
    const gl = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
    const info = gl.getContext().getExtension('WEBGL_debug_renderer_info'), chip = info ? String(gl.getContext().getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
    if (!proef && /swiftshader|llvmpipe|software|basic render/i.test(chip)) { gl.dispose(); throw new Error('geen grafische kaart'); }
    const w = new World(gl, 'wereld/', $<HTMLImageElement>('kaart'), low);
    top = Math.min(devicePixelRatio || 1, low ? 1.5 : 1.75); ratio = Math.min(top, low ? 1.25 : 1.5);
    await w.load(f => ga.style.setProperty('--vol', String(f)));
    if (flat) { w.dispose(); return; }
    world = w; fit(); w.stage = 0; w.render(0); // compiles the shaders while the picture is still on screen
  })().catch(e => { console.warn('SOUL: zonder 3D verder.', e); noWorld(); });
}
const loadCamp = () => camp ??= world ? world.loadCamp().catch(e => { console.warn('SOUL: zonder 3D verder.', e); noWorld(); }) : null;
function fit() { world?.resize(innerWidth, innerHeight, ratio); }

async function go(to: number, push = true) {
  if (to === goal && to === place) return;
  if (push) history.pushState({ p: to }, '', PLACES[to].hash || location.pathname);
  goal = to;
  if (!flat && !world) {
    ga.setAttribute('aria-disabled', 'true'); gaTekst.textContent = 'De kaart gaat open…'; await load(); ga.removeAttribute('aria-disabled'); ga.style.removeProperty('--vol');
    if (flat) return; // noWorld() has already shown the picture
    to = goal;
  }
  if (flat) { arrive(to); picture(to); return; }
  if (to > 1) { const c = loadCamp(); if (world!.stage >= .98 || calm.matches) await c; if (flat) return; }
  look.vy = look.vp = 0; unpause();
  if (calm.matches) { await jump(goal); return; }
  show(); label(); run();
}
/** no journey, just another picture: for readers who prefer less motion, and for deep links */
async function jump(to: number) {
  canvas.classList.remove('aan'); await new Promise(r => setTimeout(r, shown ? 320 : 0)); if (!world) return;
  look.yaw = look.pitch = look.zoom = 0; world.stage = to; goal = to; draw(0); shown = to > 0; if (shown) canvas.classList.add('aan'); arrive(to); run();
}
function show() { if (shown) return; shown = true; draw(0); canvas.classList.add('aan'); wait = .5; }
let wait = 0, crawl = 0; // the picture first has to have faded into its double

function draw(dt: number) { if (!world) return; world.yaw = look.yaw; world.pitch = look.pitch; world.zoom = look.zoom; world.render(dt); }
function run() { if (!raf && world && !flat && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } }
function frame(now: number) {
  raf = 0; const w = world; if (!w || flat) return;
  const real = last ? (now - last) / 1000 : 0, dt = Math.min(real, .12) * (proef || 1); last = now;
  const moving = w.stage !== goal;
  if (moving && !paused) {
    if (wait > 0) wait -= dt; else {
      const up = goal > w.stage, leg = up ? Math.floor(w.stage + 1e-6) + 1 : Math.ceil(w.stage - 1e-6);
      if (leg === 2 && up && !w.campReady && w.stage >= .9999) { /* wait above the land until the camp is there */ } else w.stage = up ? Math.min(w.stage + dt / TAU[leg], leg, goal) : Math.max(w.stage - dt / BACK[leg], leg - 1, goal);
      if (w.stage > .55) loadCamp();
    }
    const k = Math.exp(-dt * 2.6); look.yaw *= k; look.pitch *= k; look.zoom *= k;
    if (w.stage === goal) { arrive(goal); if (goal === 0) { canvas.classList.remove('aan'); shown = false; label(); return; } }
  } else if (!held.size) { look.yaw += look.vy * dt; look.pitch += look.vp * dt; const k = Math.exp(-dt * 3.4); look.vy *= k; look.vp *= k; bound(); }
  draw(paused || calm.matches ? 0 : dt); tune(real, now);
  const idle = (paused || calm.matches) && !held.size && !keys.size && Math.abs(look.vy) + Math.abs(look.vp) < .002;
  if (!idle) raf = requestAnimationFrame(frame);
}
/** keeps the picture fluent: fewer pixels on a slow phone, more on a fast one */
function tune(real: number, now: number) {
  if (real > 0 && real < 1) { slow += real; count++; }
  if (count < 24 || now - judged < 1200) return;
  const ms = slow / count * 1000; slow = count = 0; judged = now; const was = ratio;
  if (ms > 30) ratio = Math.max(.6, ratio * (ms > 55 ? .7 : .85)); else if (ms < 17.5 && world!.stage === goal) ratio = Math.min(top, ratio * 1.12);
  if (Math.abs(was - ratio) > .03) fit();
  // a device that cannot keep up gets the pictures instead of a stutter
  crawl = !proef && ratio <= .6 && ms > 110 ? crawl + 1 : 0; if (crawl > 1) noWorld();
}
function unpause() { paused = false; stil.setAttribute('aria-pressed', 'false'); stil.setAttribute('aria-label', 'Zet stil'); }

// ---- looking around: drag, pinch, wheel, arrows
const held = new Map<number, [number, number]>(), keys = new Set<string>(); let spread = 0, moved = 0, t0 = 0;
function bound() { const c = place === 2; look.yaw = clamp(look.yaw, c ? -.75 : -1.05, c ? .95 : 1.05); look.pitch = clamp(look.pitch, c ? -.28 : -.16, c ? .42 : .30); look.zoom = clamp(look.zoom, 0, 1); }
function seen() { if (!looked) { looked = true; label(); } }
canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); held.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; t0 = e.timeStamp; look.vy = look.vp = 0; spread = 0; run(); });
canvas.addEventListener('pointermove', e => {
  const p = held.get(e.pointerId);
  if (!p) { canvas.classList.toggle('op-kamp', place === 1 && goal === 1 && !!world?.onCamp(e.clientX / innerWidth, e.clientY / innerHeight, .05)); return; }
  const dx = e.clientX - p[0], dy = e.clientY - p[1]; held.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy);
  if (goal !== place) return;
  if (held.size === 2) { const [a, b] = [...held.values()], s = Math.hypot(a[0] - b[0], a[1] - b[1]); if (spread) look.zoom += (s - spread) / 320; spread = s; }
  else { const k = (place === 2 ? 1.5 : 2.0) / Math.max(innerWidth, 700) * (place === 2 ? 1 : -1); look.yaw += dx * k; look.pitch += dy * k * (place === 2 ? 1 : -1) * .8; const q = Math.min(1, 16 / Math.max(8, e.timeStamp - t0)); look.vy = look.vy * .6 + dx * k * 24 * q; look.vp = look.vp * .6 + dy * k * (place === 2 ? 1 : -1) * 16 * q; }
  t0 = e.timeStamp; bound(); if (moved > 24) seen(); run();
});
const up = (e: PointerEvent) => {
  if (!held.delete(e.pointerId)) return; spread = 0; if (e.timeStamp - t0 > 90) look.vy = look.vp = 0;
  // the camp itself is the button
  if (e.type === 'pointerup' && moved < 10 && place === 1 && goal === 1 && world?.onCamp(e.clientX / innerWidth, e.clientY / innerHeight, .07)) go(2);
};
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
canvas.addEventListener('wheel', e => { e.preventDefault(); if (goal === place) { look.zoom += -e.deltaY * .0012; bound(); run(); } }, { passive: false });
canvas.addEventListener('keydown', e => {
  const d = ({ ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1], '+': [0, 0, 1], '=': [0, 0, 1], '-': [0, 0, -1] } as Record<string, number[]>)[e.key];
  if (!d || goal !== place) return; e.preventDefault(); const s = place === 2 ? -1 : 1; look.yaw += d[0] * .09 * s; look.pitch += d[1] * .05; look.zoom += (d[2] ?? 0) * .12; bound(); seen(); run();
});

// ---- buttons, history, the device
ga.addEventListener('click', () => { if (ga.getAttribute('aria-disabled') !== 'true') go(Math.min(2, place + 1)); });
// while travelling, 'back' turns around on the spot
const back = () => { if (place === 0 && goal === 0) return; const to = goal > place ? place : Math.max(0, goal === place ? place - 1 : goal); if (to !== goal) go(to); };
terug.addEventListener('click', back);
addEventListener('keydown', e => { if (e.key === 'Escape') back(); });
stil.addEventListener('click', () => { if (paused) unpause(); else { paused = true; stil.setAttribute('aria-pressed', 'true'); stil.setAttribute('aria-label', 'Ga verder'); } run(); });
const fromUrl = () => Math.max(0, PLACES.findIndex(p => p.hash === location.hash));
addEventListener('popstate', () => go(fromUrl(), false));
let sized = 0; addEventListener('resize', () => { clearTimeout(sized); sized = setTimeout(() => { fit(); if (shown) { draw(0); run(); } }, 60); });
document.addEventListener('visibilitychange', () => { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (shown) run(); });
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); noWorld(); });
calm.addEventListener('change', label);

// ---- start: the picture is there already, the world comes after it
$('doen').hidden = false; label();
const first = fromUrl(), ready = () => { const save = (navigator as { connection?: { saveData?: boolean } }).connection?.saveData; if (!first && !save) ('requestIdleCallback' in window ? requestIdleCallback(() => load(), { timeout: 2500 }) : setTimeout(load, 900)); };
if (first) { goal = first; ga.setAttribute('aria-disabled', 'true'); gaTekst.textContent = 'De kaart gaat open…'; ga.hidden = false; load().then(async () => { ga.removeAttribute('aria-disabled'); ga.style.removeProperty('--vol'); if (flat) return; if (first === 2) await loadCamp(); if (!flat) await jump(goal); }); }
else if (document.readyState === 'complete') ready(); else addEventListener('load', ready);

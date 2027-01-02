/** The reader's side. The world fills the screen; golden butterflies are the only signposts. */
import type { World as WorldClass } from './world';
import type { Entrance as EntranceClass } from './entrance';
import type { Things as ThingsClass } from './things';
import type { Route as RouteClass, Flight, Cue } from './route';
import { spot,menuPlaces,FRIEND_PREVIEW } from './spots';
const friend=(id:string)=>FRIEND_PREVIEW&&['otis','uliya','lio','stoffel'].includes(id);
import { separate } from './signs';
import { initialRenderScale, measuredSlowScale, tuneRenderScale } from './render-budget';
declare global { interface Window { SoulWereld?: { World: typeof WorldClass; Entrance: typeof EntranceClass; Things: typeof ThingsClass; Route: typeof RouteClass; THREE: typeof import('three') }; soulProef?: unknown } }

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const canvas = $<HTMLCanvasElement>('wereld'), beeld = $('beeld'), tekst = $('tekst'), nav = $('vlinders'), terug = $<HTMLButtonElement>('terug'), stil = $<HTMLButtonElement>('stil'), meer = $<HTMLButtonElement>('meer'), introSkip = $<HTMLAnchorElement>('intro-skip'), boek = $('boek'), verhaal = $('verhaal'), opnieuw = $<HTMLAnchorElement>('opnieuw'), film = $<HTMLVideoElement>('introfilm'), filmStart = $<HTMLButtonElement>('filmstart');
const plekkenMenu = $('plekken-menu'), plekkenLinks = $('plekken-links'), plekkenSluit = $<HTMLButtonElement>('plekken-sluit'), vlinderWissel = $<HTMLButtonElement>('vlinder-wissel');
const BASE = '/assets/wereld/', KAART = [1.5, 1.5, 9.5], OPENING_MAP = [.65, 1.1, 7.2]; // the map: look, lean in, rise
const calm = matchMedia('(prefers-reduced-motion: reduce)'), touch = matchMedia('(pointer: coarse)');
const proef = Number(new URLSearchParams(location.search).get('proef')) || 0;
const perfMode = new URLSearchParams(location.search).get('fps') === '1';
const perfHud = perfMode ? document.createElement('output') : null;
if(perfHud){perfHud.id='perfHud';perfHud.setAttribute('aria-live','off');perfHud.textContent='Frames meten…';document.body.append(perfHud);}
let perfFrames:number[] = [], perfSince=0;
function perfSample(real:number,now:number) {
  if(!perfHud||real<=0||!world||document.hidden)return;
  perfFrames.push(real*1000); if(perfFrames.length>120)perfFrames.shift();
  if(perfFrames.length<5||now-perfSince<1000)return; perfSince=now;
  const sorted=[...perfFrames].sort((a,b)=>a-b),mean=sorted.reduce((a,b)=>a+b)/sorted.length;
  const p95=sorted[Math.ceil(sorted.length*.95)-1];
  perfHud.textContent=`3D · ${(1000/mean).toFixed(0)} fps · p95 ${p95.toFixed(0)} ms · ${world.post.main.width} × ${world.post.main.height}`;
}
 // tests only: insists on 3D and sets the pace of time
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x)), ease = (x: number) => { x = clamp(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10); }, wait = (ms: number) => new Promise(r => setTimeout(r, ms));
const store = { get: () => { try { return sessionStorage.getItem('soul-binnen-v2'); } catch { return null; } }, set: () => { try { sessionStorage.setItem('soul-binnen-v2', '1'); } catch { /* private window */ } } };
const fromUrl = () => { const id = location.hash.slice(1); return spot(id) ? id : 'kamp'; };

let world: WorldClass | null = null, things: ThingsClass, route: RouteClass, intro: EntranceClass, rest: Promise<void> | null = null;
let flat = false;                       // true: pictures of the same places, with the same butterflies
let lost = false;                       // true: no 3D on this device; otherwise the live scene takes over from the pictures once it is ready
let here = 'nacht', goal = '', trip: { f: Flight; t: number; from: string; night: [number, number]; dusk: [number, number]; plain: [number, number] } | null = null, t0 = -1, sheet = -1; // t0: seconds into the entrance; sheet: seconds into the map
let openingTour=false, openingLoad=false, openingGeneration=0;
function brand(t:number){
  const move=ease((t-2.0)/1.1), fade=1-ease((t-3.85)/.95);
  for(let i=0;i<brandNames.length;i++){
    const n=brandNames[i], a=ease((t-.18-i*.28)/.6);
    n.style.opacity=String(a);n.style.setProperty('--brand-alpha',String(fade));n.style.setProperty('--brand-spark',String(4*fade*(1-fade)));
    n.style.transform=`translate(${((-1.4)*(1-move)+(i-1.5)*1.02*move).toFixed(3)}em,${((i-1.5)*.88*(1-move)).toFixed(3)}em)`;
    n.style.setProperty('--tail',String(1-ease((t-1.95)/.55)));
  }
}
let paused = false, raf = 0, last = 0, hot = '', greeted = false, cues: Cue[] = [];
const CUE_LIMIT = 3, CUE_DWELL = 10500, CUE_FADE = 1500;
let cuePage = 0, cueSince = performance.now(), cueFade = 0, cueTimer = 0, cueAlphaKey='';
let cueKey = '',worldCueKey='',worldCueHot=''; const links = new Map<string,HTMLAnchorElement>();
const brandNames = Array.from(document.querySelectorAll<HTMLElement>('.soul-name'));
let mapSeen = false, filmMapOnly = false;
let filmRunning = false, filmTimer = 0, filmGeneration=0, lastProgress = 0, introWatch = 0;
let ratio = 1, top = 1, frames: number[] = [], judged = 0, crawl = 0, slowWindows = 0, fastWindows = 0;
const swing = { y: 0, p: 0, to: null as null | { yaw: number; pitch: number } };

// ---- words
function caption(...parts:(string|Node)[]) {
  tekst.replaceChildren(...parts); if(!parts.length) return;
  const close=document.createElement('button');close.type='button';close.className='caption-close';close.setAttribute('aria-label','Tekst sluiten');close.textContent='×';
  close.onclick=()=>{tekst.replaceChildren();verhaal.focus({preventScroll:true});};tekst.append(close);
}
function say(id: string) {
  const s = spot(id); if (!s) { tekst.textContent = ''; return; }
  tekst.replaceChildren(); if (!s.say) return;
  if (id === 'kamp' && !greeted) { greeted = true; caption('Een gouden vlinder wacht op je. Volg hem!'); return; }
  const b = document.createElement('strong'); b.textContent = s.name; caption(b, s.say);
}
function state() {
  const moving = openingTour || !!trip || t0 >= 0 || sheet >= 0, d = document.body.dataset; d.plek = here; if (moving || goal) d.reis = goal || 'binnen'; else delete d.reis;
  if(perfHud && flat) perfHud.textContent='Beeldmodus · geen 3D-framerate'; else if(perfHud&&filmRunning)perfHud.textContent='Film · 3D-vooraf gerenderd'; else if(perfHud&&!world)perfHud.textContent='Echte 3D laden…';
  const s = spot(here); terug.hidden = here === 'nacht' || here === 'kamp' || moving; if (s?.up) terug.lastElementChild!.textContent = 'Terug naar ' + (s.up === 'wereld' ? 'de hele wereld' : spot(s.up)!.name);
  meer.hidden = moving || !!goal || !s || s.kind==='boek'; if(meer.hidden)closePlaces(false);
  stil.hidden = flat || calm.matches || here === 'nacht' || here === 'boek' || openingTour; opnieuw.hidden = !['kamp','wereld'].includes(here) || moving || !!goal; introSkip.hidden = !(filmRunning || openingTour || t0 >= 0 || sheet >= 0 || (here === 'nacht' && !goal && !flat)); document.title = s && here !== 'kamp' ? `${s.name} · SOUL` : 'SOUL';
}
/** one link per butterfly; its place follows the butterfly itself */
function signs(id: string) {
  const had = nav.contains(document.activeElement); nav.classList.toggle('plat', flat); links.clear(); cueKey = ''; cuePage = 0; hot=''; cueSince=performance.now(); cueFade=0; cueAlphaKey='';
  nav.replaceChildren(...(spot(id)?.to ?? []).map(to => { const a = document.createElement('a'), n = document.createElement('span'); a.href = '#' + to; a.dataset.naar = to; n.textContent = spot(to)!.name; a.setAttribute('aria-label', n.textContent); a.append(n); links.set(to,a);
    a.onclick = e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); go(to); }; a.onpointerenter = () => { hot = to; run(); }; a.onpointerleave = a.onblur = () => { if (hot === to) hot = ''; run(); };
    a.onfocus = () => { hot = to; if (!flat && a.matches(':focus-visible')) { swing.to = route.toward(to, here); run(); } }; return a; }));
  chooseCues(); updateCueOpacity(0);
  if (had) verhaal.focus({ preventScroll: true });
}
/** Only one quiet group of signposts at once. Every place is still a native link,
 * and the same accessible next-group control works in both render modes. */
function chooseCues() {
  const ids = spot(here)?.to ?? [], pages = Math.ceil(ids.length / CUE_LIMIT);
  cuePage = pages ? cuePage % pages : 0;
  const visible = new Set(ids.slice(cuePage * CUE_LIMIT, (cuePage + 1) * CUE_LIMIT));
  for (const [id, a] of links) a.hidden = !visible.has(id);
  meer.dataset.groep=String(cuePage+1);meer.dataset.groepen=String(Math.max(1,pages));
  return visible;
}
function cueStrength(index:number) {
  if(paused || cueFade>=1 || calm.matches || hot || nav.contains(document.activeElement) || meer.matches(':focus-visible')) return 1;
  const stagger=index*.20, p=clamp(cueFade*(1+stagger)-stagger,0,1);
  return ease(p);
}
function updateCueOpacity(fade:number) {
  if(cueFade!==fade)worldCueKey='';
  cueFade=fade; const key=[cuePage,fade,hot,nav.contains(document.activeElement),calm.matches,paused].join('|');if(key===cueAlphaKey)return;cueAlphaKey=key;let index=0;
  for(const a of links.values()) if(!a.hidden){const alpha=cueStrength(index++);a.style.setProperty('--cue-alpha', String(alpha));a.style.setProperty('--cue-spark', String(4*alpha*(1-alpha)));a.style.pointerEvents=alpha<.15?'none':'';}
}
function advanceCues(redraw=true) {cuePage++;cueSince=performance.now();cueFade=0;chooseCues();cueKey='';hot='';updateCueOpacity(paused?1:0);if(flat)lay();else if(redraw){draw(0);run();}}
function closePlaces(restore=true){if(plekkenMenu.hidden)return;const had=plekkenMenu.contains(document.activeElement);plekkenMenu.hidden=true;meer.setAttribute('aria-expanded','false');meer.setAttribute('aria-label','Andere plekken openen');if(restore&&!meer.hidden)meer.focus({preventScroll:true});else if(had)verhaal.focus({preventScroll:true});}
function openPlaces(){
  if(meer.hidden)return;
  vlinderWissel.hidden=(spot(here)?.to.length??0)<=CUE_LIMIT;
  plekkenLinks.replaceChildren(...menuPlaces(here).map(id=>{const a=document.createElement('a');a.href='#'+id;a.dataset.naar=id;a.textContent=spot(id)!.name;
    a.onclick=e=>{if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();closePlaces(false);go(id);};return a;}));
  plekkenMenu.hidden=false;meer.setAttribute('aria-expanded','true');meer.setAttribute('aria-label','Andere plekken sluiten');
  updateCueOpacity(1);if(flat)lay();else{draw(0);run();}
  plekkenLinks.querySelector('a')?.focus({preventScroll:true});
}
meer.onclick=()=>{if(meer.hidden)return;if(plekkenMenu.hidden)openPlaces();else closePlaces();};
plekkenSluit.onclick=()=>closePlaces();
vlinderWissel.onclick=()=>{closePlaces();advanceCues();updateCueOpacity(1);cueSince=performance.now()-CUE_FADE;if(flat)lay();else{draw(0);run();}};
document.addEventListener('pointerdown',e=>{if(!plekkenMenu.hidden&&!plekkenMenu.contains(e.target as Node)&&!meer.contains(e.target as Node))closePlaces(false);});
function tickCues(){
  if(document.hidden||openingTour||trip||goal||t0>=0||sheet>=0||here==='nacht'||here==='boek'||paused)return;
  const now=performance.now(), ids=spot(here)?.to??[], pageable=ids.length>CUE_LIMIT;
  if(calm.matches||hot||nav.contains(document.activeElement)||meer.matches(':focus-visible')||!plekkenMenu.hidden||held.size){cueSince=now-CUE_FADE;cueFade=1;updateCueOpacity(1);return;}
  const age=now-cueSince;
  if(pageable&&age>=CUE_DWELL+CUE_FADE){advanceCues(false);return;}
  const alpha=age<CUE_FADE?age/CUE_FADE:pageable&&age>=CUE_DWELL?1-(age-CUE_DWELL)/CUE_FADE:1;
  updateCueOpacity(alpha);
}

function place(list: { id: string; x: number; y: number; edge?: number; off?: boolean }[]) {
  // The text labels are no longer permanently visible. Do not read layout and
  // rewrite a dozen label rectangles on every water/wing animation frame.
  const W=innerWidth, H=innerHeight, active=document.activeElement;
  for (const c of list) {
    const a=links.get(c.id); if (!a) continue;
    const hide=!!c.off && active!==a, x=c.x*W, y=c.y*H, transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
    const opacity=hide?'0':'', events=hide?'none':(Number(a.style.getPropertyValue('--cue-alpha'))<.15?'none':'');
    if(a.style.opacity!==opacity)a.style.opacity=opacity;
    if(a.style.pointerEvents!==events)a.style.pointerEvents=events;
    if(a.style.transform!==transform)a.style.transform=transform;
    if(active===a && a.matches(':focus-visible')){
      const n=(a.getAttribute('aria-label')?.length??0)*(W<600?8.1:8.8)+20;
      a.classList.toggle('links',x<n/2+8);a.classList.toggle('rechts',x>W-n/2-8);
      a.classList.toggle('boven',y>H*.66);
    }
  }
}

/** butterflies waiting at one edge: above the whole world only two, elsewhere every way out stays in reach */
const most = () => 3;

// ---- getting somewhere
async function go(id: string, push = true) {
  closePlaces(false);
  // During a map film, Back must be able to cancel the flight even when the
  // underlying camp is still the current place. History traversal never pushes.
  if (filmRunning) { if(id===goal)return; stopFilm();filmMapOnly=false;if(push)history.pushState(null,'',id==='kamp'?location.pathname+location.search:'#'+id);if(flat){goal=id;state();await picture(id);}else enter(id);return; }
  if (id === (goal || here)) return;
  if(id==='wereld'&&here==='kamp'&&!mapSeen&&!calm.matches){if(flat){if(push)history.pushState(null,'','#wereld');playFilm(true);return;}id='kaart';}
  const s = spot(id)!; if (here === 'nacht' && !world) { enter(id); return; }
  if (push) history.pushState(null, '', id === 'kamp' ? location.pathname + location.search : '#' + id);
  if (openingTour || t0 >= 0 || sheet >= 0) { end(); if (id === here) { arrive(here); return; } }
  if (here === 'boek') shut(); if(world && FRIEND_PREVIEW && things?.friends.active!==id)things.leaveFriend(); tekst.textContent = ''; goal = id; state();
  if (s.kind === 'boek') page();
  if (flat) { await picture(id); return; }
  const w = world!; const previousPose={pos:w.pose.pos.clone(),tgt:w.pose.tgt.clone(),fov:w.pose.fov,roll:w.pose.roll}; unpause();
  if (s.kind === 'prent' || s.kind === 'kaart') await things.show(id);
  if (!inCamp(id) || s.kind === 'kaart') { const slowly = setTimeout(() => { caption('De vlinder wacht even…'); document.body.dataset.wacht = ''; }, 500); await further(); clearTimeout(slowly); delete document.body.dataset.wacht; tekst.textContent = ''; }
  if (flat || goal !== id) return;
  if(friend(id)){await things.meet(id);if(flat||goal!==id)return;}else if(FRIEND_PREVIEW)things.leaveFriend();
  const from = trip ? trip.from : here;
  if (calm.matches) { await jump(s.kind === 'kaart' ? 'wereld' : id); return; }
  const a = FRIEND_PREVIEW ? previousPose : trip ? { ...w.pose } : route.turned(route.shot(here)); route.look = { yaw: 0, pitch: 0, zoom: 0 }; swing.y = swing.p = 0; swing.to = null;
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
function end() { const id = sheet >= 0 ? 'wereld' : 'kamp'; if(id==='wereld')mapSeen=true; openingTour=false; openingLoad=false; openingGeneration++; if (id === 'wereld') history.replaceState(null, '', '#wereld'); arrive(id); }
/** One continuous first-visit/replay journey: the torch opens the camp,
 *  then the reader approaches the real map and its terrain rises into view.
 *  Never switch a still image into a fake 3D animation on the fallback path. */
async function openMapAfterTorch() {
  const w = world; if (!w || flat || calm.matches) { arrive('kamp'); return; }
  const generation=++openingGeneration;openingTour=true;openingLoad=true;intro.at(window.SoulWereld!.Entrance.LENGTH);things.hang(w.torch.dir,w.torch.pos);
  w.torch.on=false;w.night=0;w.emerge=1;w.paper=0;here='kamp';goal='kaart';t0=-1;sheet=-1;trip=null;nav.replaceChildren();links.clear();tekst.replaceChildren();cueKey='@hidden';things.butterflies([]);route.look={yaw:0,pitch:0,zoom:0};state();draw(0);
  // Keep the finishing shot on screen, but do not render identical heavy
  // frames while textures and distant geometry are being decoded.
  cancelAnimationFrame(raf);raf=0;
  const ready=await Promise.race([Promise.all([things.show('kaart'),further()]).then(()=>true).catch(()=>false),wait(15000).then(()=>false)]);
  if (generation!==openingGeneration || !openingTour || !world || flat) return;
  // The timeout can occur before even the map texture has decoded. Use the
  // real prerecorded journey in that case; only a confirmed missing source
  // after loading completes returns to camp. Do not lose the map on slow Wi-Fi.
  if(!ready){openingTour=false;openingLoad=false;openingGeneration++;flat=true;goal='';playFilm(true);return;}
  if(!things.art.get('kaart')?.m.uniforms.uHas.value){end();return;}
  const from=w.pose; openingLoad=false;trip={f:route.flight({pos:from.pos.clone(),tgt:from.tgt.clone(),fov:from.fov,roll:from.roll},route.shot('kaart'),'kamp','kaart'),t:0,from:'kamp',night:[0,0],dusk:[0,0],plain:[0,0]};state();run();
}

// ---- the picture book: the book itself opens, on top of the one that lies on the landing stage
function page() {
  if (boek.firstChild) return; const f = document.createElement('iframe'); f.src = '/verhalen/'; f.title = 'Het prentenboek';
  f.onload = () => { const d = f.contentDocument; if (!d) return; d.documentElement.classList.add('in-world'); const c = d.createElement('style'); c.textContent = 'html,body,.shell,.reader-page{background:transparent!important}body::before,body::after,.soul-skip{display:none!important}'; d.head.append(c); d.addEventListener('keydown', e => { if (e.key === 'Escape') back(); }); f.dataset.klaar = ''; };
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
const ART: Record<string, string> = { vrienden: '/assets/reader/four-friends-landscape-1536.webp', otis: '/assets/camp.webp', uliya: '/assets/owlscene.webp', lio: '/assets/lionstars.webp', stoffel:'/assets/allfour.webp' };
function lay() {
  if (!flat) return; const k = upright.matches ? 'staand' : 'liggend', [w, h] = upright.matches ? [750, 1400] : [1500, 1000], m = Math.max(innerWidth / w, innerHeight / h), all = spots?.[here]?.[k] ?? [];
  const visible = chooseCues(); const pins=(spot(here)?.to ?? []).filter(id=>visible.has(id)).map((id, i) => { const q = all.find(c => c.id === id) ?? { x: .5, y: .2 + i * .12 }; return { id, x: clamp(((q.x - .5) * w * m + innerWidth / 2) / innerWidth, .10, .90), y: clamp(((q.y - .5) * h * m + innerHeight / 2) / innerHeight, .12, .80) }; });
  place(here==='wereld'?separate(pins,innerWidth,innerHeight):pins);
}
/** the reader goes in while the 3D scene is still on its way: pictures at once, the live scene later */
function enter(id = fromUrl()) { if (filmRunning) stopFilm(); if (flat) return; flat = true; goal = id; tekst.textContent = ''; state(); picture(id); }
/** the live scene takes over from its own picture: same place, same view, same butterflies */
async function live() {
  const id = here, fits = () => world && flat && !lost && !goal && here === id && (spot(id)?.kind === 'plek'||friend(id)); if (!fits()) return;
  if (!inCamp(id)) await further(); if (!fits()) return; if(friend(id)){await things.show(id);const ok=await things.meet(id);if(!ok||!fits())return;} const w = world!, s = spot(id)!;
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
  if (!filmRunning) return; filmRunning = false; filmGeneration++; clearTimeout(filmTimer);
  // A canceled film can still deliver a promise rejection or media event.
  // Detach old handlers before aborting the decoder; never affect the next trip.
  film.onended=null;film.onerror=null;film.onplaying=null;film.ontimeupdate=null;film.onloadedmetadata=null;filmStart.onclick=null;
  film.pause(); film.hidden = true; filmStart.hidden=true;film.classList.remove('kaartfilm');film.removeAttribute('src'); film.replaceChildren(); film.load(); delete document.body.dataset.film;
}
function finishFilm(completed=false) { if (!filmRunning) return; const only=filmMapOnly;stopFilm();filmMapOnly=false;if(completed)mapSeen=true;const id=completed||only?'wereld':'kamp';if(id==='wereld')history.replaceState(null,'','#wereld');if(flat){goal=id;state();void picture(id);}else enter(id); }
function playFilm(mapOnly=false) {
  if(filmRunning||calm.matches||(!mapOnly&&(here!=='nacht'||goal||flat))||(mapOnly&&!flat))return;
  filmMapOnly=mapOnly;if(mapOnly)goal='wereld';filmRunning = true; const generation=++filmGeneration,active=()=>filmRunning&&generation===filmGeneration;
  document.body.dataset.film = ''; t0 = -1; cancelAnimationFrame(raf); raf = 0;
  canvas.classList.remove('aan'); tekst.textContent = ''; film.hidden = false;
  // Sequential, smaller map clip: WebKit may need byte ranges to seek into
  // the full film, and the asynchronous seek loses the reader's gesture.
  const path = BASE + 'beeld/' + (mapOnly?'kaart-':'intro-') + (upright.matches ? 'staand' : 'liggend');
  for (const ext of ['mp4', 'webm']) { const source = document.createElement('source'); source.src = path + '.' + ext; source.type = 'video/' + ext; film.append(source); }
  if(mapOnly){film.classList.add('kaartfilm');brand(9.3);}
  film.onended = ()=>{if(active())finishFilm(true);}; film.onerror = ()=>{if(active())finishFilm();};
  film.ontimeupdate=()=>{if(!active())return;if(!mapOnly)brand(film.currentTime);film.classList.toggle('kaartfilm',mapOnly||film.currentTime>=9.3);};
  film.onplaying=()=>{if(!active())return;filmStart.hidden=true;clearTimeout(filmTimer);const duration=Number.isFinite(film.duration)?film.duration:mapOnly?9:21;filmTimer=window.setTimeout(()=>{if(active())finishFilm();},Math.max(8000,(duration-film.currentTime)/film.playbackRate*1000+5500));};
  film.load();film.playbackRate = proef ? Math.min(proef, 4) : 1;
  const play=()=>film.play().catch(()=>{if(active()){clearTimeout(filmTimer);filmStart.hidden=false;filmStart.focus({preventScroll:true});}});
  filmStart.onclick=()=>{if(active())void play();};
  if(mapOnly)filmTimer=window.setTimeout(()=>{if(active())finishFilm();},15000);
  // Start directly within the same tap where possible, not in a metadata callback.
  void play();state();
}
function noWorld() {
  const interruptedOpening=openingTour;
  if(openingTour){openingTour=false;openingLoad=false;openingGeneration++;goal='wereld';}
  if (lost) return; lost = true; if (filmRunning) { world = null; return; } if (here === 'nacht' && !flat && !goal && !calm.matches) { world = null; playFilm(); return; } if (flat) { world = null; return; } flat = true; cancelAnimationFrame(raf); raf = 0; world = null; trip = null; t0 = sheet = -1; canvas.classList.remove('aan'); canvas.style.opacity = ''; delete document.body.dataset.wacht;
  const id = goal || (here === 'nacht' ? fromUrl() : here); goal = ''; if(interruptedOpening&&!calm.matches){playFilm(true);return;}picture(id);
}

// ---- 3D
async function start() {
  const first = fromUrl(), replay = new URLSearchParams(location.search).get('intro') === '1', straight = first !== 'kamp' || (!replay && !!store.get()) || calm.matches; if (replay) { const u = new URL(location.href); u.searchParams.delete('intro'); history.replaceState(null, '', u.pathname + u.search + u.hash); } state();
  if (straight && !proef) enter(calm.matches && first === 'kaart' ? 'wereld' : first); // no entrance this time: nothing to wait for
  else setTimeout(() => { if (here === 'nacht' && !goal && t0 < 0 && !flat && !filmRunning) caption('Er schittert iets in het donker…'); }, 800);
  // Cold networking is not a GPU failure. Only abandon real 3D after verified
  // renderer/load failure or sustained lack of progress, never a 2.8s load deadline.
  const progress=()=>{lastProgress=performance.now();};progress();
  if(!straight&&!proef){introWatch=window.setInterval(()=>{if(world||flat||here!=='nacht'||goal||lost){clearInterval(introWatch);return;}if(performance.now()-lastProgress>20000){clearInterval(introWatch);noWorld();}},1000);}
  try {
    await new Promise<void>((ok, no) => { const s = document.createElement('script'); s.src = $<HTMLLinkElement>('wereldcode').href; s.onload = () => ok(); s.onerror = () => no(new Error('wereld.js')); document.head.append(s); });progress();
    const S = window.SoulWereld!, low = touch.matches || (navigator.hardwareConcurrency ?? 8) <= 4, gl = new S.THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
    const info = gl.getContext().getExtension('WEBGL_debug_renderer_info'), chip = info ? String(gl.getContext().getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
    if (!proef && /swiftshader|llvmpipe|software|basic render/i.test(chip)) { gl.dispose(); throw new Error('geen grafische kaart'); }
    const w = new S.World(gl, BASE, low); ({top,ratio}=initialRenderScale(innerWidth,innerHeight,devicePixelRatio||1,low));
    await w.load(progress); progress(); if (lost) { w.dispose(); return; } things = new S.Things(w); await Promise.all([w.loadCamp().then(progress), things.load().then(progress)]); if (lost) { w.dispose(); return; }
    clearInterval(introWatch); world = w; route = new S.Route(w, things); intro = new S.Entrance(w); fit(); things.glimpse('vrienden', '/assets/reader/four-friends-landscape-640.webp'); if (proef) window.soulProef = { world: w, route, things, intro, S, pick, draw: () => draw(0), at: (t: number) => { t0 = t; paused = true; draw(0); } };
    if (flat) { live(); return; }
    if (filmRunning) return; // Finish the film, then take over in exactly the camp.
    if (straight) { if (!inCamp(first)) await further(); if (spot(first)!.kind === 'prent') {await things.show(first);if(friend(first))await things.meet(first);} if (first === 'kaart') await things.show('kaart'); if (!flat) await jump(calm.matches && first === 'kaart' ? 'wereld' : first); return; }
    // the first frame of the entrance is the picture that is already on the screen
    t0 = 0; if (!keepsUp()) throw new Error('te langzaam'); draw(0); tekst.textContent = ''; state(); canvas.classList.add('aan'); void things.show('kaart').catch(()=>{}); await wait(600); run();
  } catch (e) { clearInterval(introWatch); console.warn('SOUL: zonder 3D verder.', e); noWorld(); }
}
function fit() { if (!world) return; world.resize(innerWidth, innerHeight, ratio); route.shape(innerWidth / innerHeight); intro.shape(); if (!openingTour && !trip && t0 < 0 && sheet < 0 && here !== 'nacht') world.pose = route.shot(here); }

function draw(dt: number) {
  const w = world; if (!w) return;
  w.mapFocus=false;
  if (t0 >= 0) { brand(t0); intro.at(t0); things.hang(w.torch.dir, w.torch.pos); }
  else if (openingLoad) { /* hold the exact final torch shot while the map assets arrive */ }
  else if (sheet >= 0) leaf(); else if (trip) { const k = clamp(trip.t / trip.f.time, 0, 1); w.pose = trip.f.at(k); w.night = trip.night[0] + (trip.night[1] - trip.night[0]) * ease(k * 1.25 - .2); w.dusk = trip.dusk[0] + (trip.dusk[1] - trip.dusk[0]) * ease(k * 1.25 - .2); w.plain = trip.plain[0] + (trip.plain[1] - trip.plain[0]) * ease(k * 1.25 - .2);
    for (const id of [trip.from, goal]) if (spot(id)?.kind === 'prent') things.art.get(id)!.m.uniforms.uShow.value = id === goal ? ease(k * 1.5 - .5) : 1 - ease(k * 2); if (goal === 'kaart') things.art.get('kaart')!.m.uniforms.uShow.value = ease(k * 1.5 - .5); things.near(w.pose.pos); }
  else if (here !== 'nacht') { w.pose = route.turned(route.shot(here)); things.near(w.pose.pos); if (w.torch.pos.lengthSq() < .01) { intro.at(7.95); w.torch.on = false; w.night = spot(here)!.night ?? 0; things.hang(w.torch.dir, w.torch.pos); w.pose = route.turned(route.shot(here)); } }
  const c = w.cam, p = w.pose; c.position.copy(p.pos); c.up.set(0, 1, 0); c.lookAt(p.tgt); c.fov = p.fov; c.updateProjectionMatrix(); c.updateMatrixWorld();
  if (!openingLoad && t0 < 0 && sheet < 0 && !trip && here !== 'nacht') {
    // At rest the animated wing shader uses world clock, not new coordinates.
    // Reproject only after a camera, viewport, place or pointer-focus change.
    const key=[here,hot,innerWidth,innerHeight,p.pos.x,p.pos.y,p.pos.z,p.tgt.x,p.tgt.y,p.tgt.z,p.fov].join('|');
    if(key!==cueKey){cueKey=key;const visible=chooseCues();cues=route.cues(here).filter(q=>visible.has(q.id));const side:Record<string,number>={};for(const q of cues)q.off=!!q.edge&&(side[q.edge]=(side[q.edge]??0)+1)>most();place(cues);}
    if(cueFade!==1 || cueTimer!==cuePage || cueKey!==worldCueKey || hot!==worldCueHot){const rows=route.rows(cues.filter(q=>!q.off),hot);rows.forEach((row,i)=>row[6]=cueStrength(i));things.butterflies(rows);cueTimer=cuePage;worldCueKey=cueKey;worldCueHot=hot;}
  } else if (trip) { cueKey=''; things.butterflies(route.lead(w.clock, trip.t / trip.f.time)); } else if(cueKey!=='@hidden') {cueKey='@hidden';things.butterflies([]);}
  w.render(dt);
}
/** the map: first the whole sheet, then closer until it fills the view, then the land rises out of it */
function leaf() {
  const w = world!, [a, b, c] = openingTour?OPENING_MAP:KAART, m = things.art.get('kaart')!.m.uniforms; m.uShow.value = 1;
  if (sheet < a + b) { w.mapFocus=openingTour; const k = ease((sheet - a) / b), p = things.face('kaart', route.aspect, 1), q = things.face('kaart', route.aspect, -1); w.pose = { pos: p.pos.lerp(q.pos, k), tgt: p.tgt, fov: p.fov, roll: 0 }; return; }
  const s = clamp((sheet - a - b) / c, 0, 1), j = w.journey, t = Math.tan(17.5 * Math.PI / 180), close = 2 * Math.atan(Math.min(t, t * 1.5 / j.aspect)) * 180 / Math.PI; w.emerge = s; w.paper = s < .001 ? 1 : 0; w.pose = j.at(s); w.pose.fov = close + (w.pose.fov - close) * ease(s * 1.5);
}
function run() { if (!raf && world && !flat && !openingLoad && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } }
function frame(now: number) {
  if(!flat)tickCues();
  raf = 0; if (!world || flat) return; const real = last ? (now - last) / 1000 : 0, dt = Math.min(real, .07) * (proef || 1), step = paused ? 0 : proef ? dt : Math.min(real, .16); last = now;
  if (t0 >= 0) { t0 += step; if (t0>=5.2 && !rest && !calm.matches) void further(); if (t0 >= window.SoulWereld!.Entrance.LENGTH) { route.look = { yaw: 0, pitch: 0, zoom: 0 }; void openMapAfterTorch(); return; } }
  else if (sheet >= 0) { sheet += step; const duration=openingTour?OPENING_MAP:KAART;if (sheet >= duration[0] + duration[1] + duration[2]) { end(); return; } }
  else if (trip) { trip.t += step; if (trip.t >= trip.f.time) { arrive(goal); return; } }
  else if (here !== 'nacht') {
    const l = route.look; if (swing.to) { const k = 1 - Math.exp(-dt * 5); l.yaw += (swing.to.yaw - l.yaw) * k; l.pitch += (swing.to.pitch - l.pitch) * k; if (Math.abs(swing.to.yaw - l.yaw) + Math.abs(swing.to.pitch - l.pitch) < .003) swing.to = null; }
    else if (!held.size) { l.yaw += swing.y * dt; l.pitch += swing.p * dt; const k = Math.exp(-dt * 3.2); swing.y *= k; swing.p *= k; bound(); }
  }
  draw(paused || calm.matches ? 0 : dt); if(!paused)perfSample(real,now); tune(real, now);
  const resting = (paused || calm.matches) && !held.size && !swing.to && Math.abs(swing.y) + Math.abs(swing.p) < .002 && (paused || (!trip && t0 < 0)); if (!resting && (here !== 'boek' || trip)) raf = requestAnimationFrame(frame);
}
/** keeps the picture fluent: fewer pixels on a slow device, more on a fast one, and the pictures on one that cannot keep up.
 *  Not every browser tells that it draws without a graphics chip (WebKit never does), so the frames themselves decide, the very slow ones too.
 *  The middle one of a series counts: one long pause, while the scene is being prepared or the page was hidden, says nothing. */
function tune(real: number, now: number) {
  if (real > 0) frames.push(real); const n = frames.length; if (n < 5 || now - judged < 900 || (n < 20 && frames.reduce((a, b) => a + b) < 2.5)) return;
  const ms = frames.sort((a, b) => a - b)[n >> 1] * 1000, was = ratio, least = ratio <= .6; frames = []; judged = now;
  const q = tuneRenderScale(ratio,top,ms,openingTour || !!trip || t0>=0 || sheet>=0 || held.size>0,slowWindows,fastWindows);
  ratio=q.ratio;slowWindows=q.slow;fastWindows=q.fast;
  if(ms>55) ratio=measuredSlowScale(innerWidth,innerHeight,ratio,touch.matches||(navigator.hardwareConcurrency??8)<=4);
  if (Math.abs(was - ratio) > .03) world?.resize(innerWidth, innerHeight, ratio, false);
  crawl = !proef && ratio <= .6 && ms > 110 ? crawl + (ms > 250 && least ? 3 : 1) : 0; if (crawl > 2) noWorld(); // a device that cannot keep up gets the pictures instead of a stutter
}
function unpause() { paused = false; stil.setAttribute('aria-pressed', 'false'); stil.lastElementChild!.textContent = 'Zet stil'; }

// ---- looking around: drag, pinch, wheel, arrows
const held = new Map<number, [number, number]>(); let spread = 0, when = 0, tap: { x: number; y: number; t: number } | null = null; // tap: one finger, down and up on the same spot
const still = () => !openingTour && !trip && t0 < 0 && sheet < 0 && here !== 'nacht' && !flat;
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
  if (e.key === 'Escape') { if(!plekkenMenu.hidden){closePlaces();return;} back(); return; } if (!plekkenMenu.hidden || !still() || e.altKey || e.ctrlKey || e.metaKey || here === 'boek') return;
  const d = ({ ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1], '+': [0, 0, 1], '=': [0, 0, 1], '-': [0, 0, -1] } as Record<string, number[]>)[e.key]; if (!d) return;
  e.preventDefault(); const l = route.look; swing.to = null; l.yaw += d[0] * .10; l.pitch += d[1] * .06; l.zoom += (d[2] ?? 0) * .14; bound(); run();
});

// ---- buttons, history, the device
function back() { if (filmRunning) { finishFilm(); return; } if (here === 'nacht' && !world) { enter(); return; } if (openingTour || t0 >= 0 || sheet >= 0) { end(); return; } const up = spot(goal || here)?.up; if (up) go(up); }
terug.addEventListener('click', back); introSkip.addEventListener('click', e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); if (filmRunning) finishFilm(); else if (openingTour || t0 >= 0 || sheet >= 0) end(); else if (here === 'nacht') enter(); });
stil.addEventListener('click', () => { if (paused) unpause(); else { paused = true;updateCueOpacity(1); stil.setAttribute('aria-pressed', 'true'); stil.lastElementChild!.textContent = 'Ga verder'; } run(); });
addEventListener('popstate', () => go(fromUrl(), false)); addEventListener('hashchange', () => go(fromUrl(), false));
let sized = 0; addEventListener('resize', () => { clearTimeout(sized); sized = window.setTimeout(() => { fit(); if (flat) lay(); else if (world) { draw(0); run(); } }, 60); });
document.addEventListener('visibilitychange', () => { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (canvas.classList.contains('aan')) run(); });
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); noWorld(); }); calm.addEventListener('change', () => { if (calm.matches && filmRunning) finishFilm(); else if(calm.matches&&(openingTour||t0>=0))end();state(); });
setInterval(()=>{if(flat)tickCues();},120);
start();

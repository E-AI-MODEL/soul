import {quietSkip,keyboardSkip} from './intro-skip.mjs';
// The entrance: one 3D scene from the first dark frame to the camp. Real browsers, the built site, real files.
import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';

// A new page must never be paired with an old cached script or stylesheet.
const builtHome=await fs.readFile('dist/index.html','utf8');
for(const [name,extension] of [['ingang','css'],['ingang','js'],['wereld','js']]){
 const found=builtHome.match(new RegExp('/assets/wereld/'+name+'[.]([a-f0-9]{64})[.]'+extension));
 assert(found,'versioned '+name+'.'+extension);
 const asset=await fs.readFile('dist'+found[0]);
 assert.equal(createHash('sha256').update(asset).digest('hex'),found[1],'exact content hash '+name);
 console.log('ENTRANCE_VERSIONED '+found[0]);
}
assert(!/soul-opening|reader-opening/.test(builtHome),'no painted torch over a still picture');

const root='http://127.0.0.1:8125',old='http://127.0.0.1:8126',LONG=150000;
// GitHub's machines have no graphics chip. ?proef=N makes the page draw in 3D anyway, N times faster than life.
const software=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'];
await fs.mkdir('entrance-frames',{recursive:true});
const only=process.env.SOUL_ENGINES?.split(',');
const shown=[];
async function fresh(browser,settings,prepare){
 const ctx=await browser.newContext(settings),p=await ctx.newPage(),errors=[];
 p.setDefaultTimeout(LONG);p.on('pageerror',e=>errors.push(String(e)));await prepare?.(p);
 return {ctx,p,errors};
}
const at=(p,place)=>p.waitForFunction(x=>document.body.dataset.plek===x&&!document.body.dataset.reis,place);
const real=p=>p.evaluate(()=>document.getElementById('wereld').classList.contains('aan'));
const picture=p=>p.waitForFunction(()=>{const i=document.querySelector('#beeld img');return i?.complete&&i.naturalWidth>0;});

for(const [n,engine,settings,launch] of [
 // The CPU-only runner renders the same 8:5 camera in a compact surface.
 // This keeps the actual geometry, textures, shader passes and interaction
 // checks intact; full-resolution images remain in the reader/visual suite.
 // Never infer phone/desktop framerate from this artificially forced GPU.
 ['chromium-desktop',chromium,{viewport:{width:640,height:400},deviceScaleFactor:.75},{args:software,...(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{})}],
 ['webkit-phone',webkit,{viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true},{}]
]){
 if(only&&!only.includes(n.split('-')[0]))continue;
 const phone=n==='webkit-phone',browser=await engine.launch(launch),press=(p,s)=>phone?p.locator(s).tap():p.locator(s).click();

 // 1. Light and camera: the lamp, the reader's eye and the picture, at chosen moments of the entrance.
 const a=await fresh(browser,settings);
 await a.p.goto(root+'/?proef=6');await picture(a.p);
 await a.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-first.jpg'});
 await a.p.waitForFunction(()=>window.soulProef||document.body.dataset.plek==='kamp');
 const three=await a.p.evaluate(()=>!!window.soulProef);
 if(!phone)assert(three,'Chromium draws the entrance in 3D');
 console.log('ENTRANCE_3D '+n+' '+three);
 if(three){
  const light=[];
  for(const t of [.8,2.2,4.5,5.6,6.6,7.8]){
   light.push(await a.p.evaluate(t=>{const s=window.soulProef;s.at(t);const w=s.world,to=w.cam.position.clone().sub(w.torch.pos).normalize();
    const q=w.torch.pos.clone().project(w.cam);return {t,aim:to.dot(w.torch.dir),onEye:w.post.lamp.on?w.post.lamp.glare.x:0,night:w.night,center:[q.x,q.y]};},t));
   await a.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-'+t+'.jpg'});shown.push([n,t]);
  }
  console.log('ENTRANCE_LIGHT '+n+' '+JSON.stringify(light));
  assert(light[0].aim<.9&&light[0].night===1,'the torch first looks elsewhere, in the dark');
  assert(light[3].aim>.995&&light[4].aim>.995,'the torch points at the camera itself');
  assert(light[4].onEye>light[3].onEye&&light[3].onEye>light[2].onEye,'its light on the camera grows');
  for(const v of [light[3],light[4]]) assert(Math.hypot(...v.center)<.03,'bright torch stays in the optical center '+JSON.stringify(v));
  const sweep=await a.p.evaluate(()=>{const s=window.soulProef,w=s.world;let last=null,max=0;for(let i=0;i<=36;i++){const t=6.4+i*.05;s.intro.at(t);const v=w.pose.tgt.clone().sub(w.pose.pos).normalize();if(last)max=Math.max(max,last.angleTo(v)*180/Math.PI/.05);last=v;}return max;});
  assert(sweep<30,'no sudden camera yaw as the reader passes the torch: '+sweep);
  assert(light[5].night<.2,'day has come');
 }
 assert.deepEqual(a.errors,[]);await a.ctx.close();

 // 2. The real first entrance unfolds the original map into the world. The film fallback includes the original map and the same genuine terrain emergence.
 const b=await fresh(browser,settings,p=>p.addInitScript(()=>{
  window.openingTrace=[];const track=()=>{const q=window.soulProef,w=q?.world,d=document.body?.dataset;
   if(w&&d){const x={place:d.plek,journey:d.reis||'',mapFocus:w.mapFocus,emerge:w.emerge,foliage:w.flock.group.visible,source:q.things.art.get('kaart').m.uniforms.uHas.value};if(JSON.stringify(x)!==JSON.stringify(window.openingTrace.at(-1)))window.openingTrace.push(x);}
   requestAnimationFrame(track);};requestAnimationFrame(track);
 }));
 await b.p.goto(root+'/?proef=10');
 if(three){
  // Capture the real app's transitions on its own animation frames rather than
  // race separate polling calls against software-rendered browser animation.
  await b.p.waitForFunction(()=>['wereld','kamp'].includes(document.body.dataset.plek)&&!document.body.dataset.reis).catch(async e=>{throw new Error('Opening trace timeout '+JSON.stringify(await b.p.evaluate(()=>({state:document.body.dataset.plek,journey:document.body.dataset.reis,trace:window.openingTrace}))),{cause:e});});
  const trace=await b.p.evaluate(()=>window.openingTrace);console.log('OPENING_TRACE '+n+' '+JSON.stringify(trace));console.log('CINEMATIC_SURFACE '+n+' '+JSON.stringify(await b.p.evaluate(()=>({css:[innerWidth,innerHeight],pixels:[window.soulProef.world.post.main.width,window.soulProef.world.post.main.height],dpr:devicePixelRatio}))));
  assert(trace.some(x=>x.place==='kaart'&&x.mapFocus&&!x.foliage&&x.source===1),'original map with all foliage clear');
  const phases=trace.filter(x=>x.place==='kaart'&&x.emerge>0&&x.emerge<1&&x.foliage).map(x=>x.emerge);
  assert(phases.length>=5&&phases.every((x,i)=>i===0||x>=phases[i-1])&&phases.some(x=>x<.25)&&phases.some(x=>x>.75),'actual terrain rises monotonically through multiple real rendered phases and all foliage returns '+JSON.stringify(phases));
  await at(b.p,'wereld');assert.equal(await b.p.locator('#vlinders a').count(),12);assert(b.p.url().endsWith('#wereld'));assert(await real(b.p));
  await b.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-opening-world.jpg'});
  await press(b.p,'#terug');
 }
 if(!three){await at(b.p,'wereld');await press(b.p,'#terug');}
 await at(b.p,'kamp');
 assert.equal(await b.p.locator('#vlinders a').count(),5);
 assert.equal(await b.p.locator('.soul-header,.soul-footer,.soul-nav').count(),0,'no web page around the world');
 assert(await b.p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight+1),'the scene fills the screen');
 for(const box of await b.p.locator('#vlinders a:visible').evaluateAll(e=>e.map(x=>x.getBoundingClientRect().toJSON())))assert(box.width>=44&&box.height>=44,'generous tap target');
 await b.p.waitForTimeout(500);await b.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-kamp.jpg'});
 // A second visit in the same tab goes straight to the camp.
 await b.p.goto(root+'/404.html');await b.p.goto(root+'/?proef=6');
 await b.p.waitForFunction(()=>document.body.dataset.plek==='kamp'||document.body.dataset.plek==='nacht'&&document.getElementById('wereld').classList.contains('aan')); // the camp, or an entrance that has really begun
 assert.equal(await b.p.evaluate(()=>document.body.dataset.plek),'kamp','no entrance on return');
 assert.deepEqual(b.errors,[]);await b.ctx.close();

 // 3. The opening is clean; keyboard and assistive technology still have a skip route.
 if(three){
  const c=await fresh(browser,settings);await c.p.goto(root+'/?proef=1');await c.p.waitForFunction(()=>document.getElementById('wereld').classList.contains('aan')&&document.body.dataset.plek==='nacht');await quietSkip(c.p);
  if(phone)await keyboardSkip(c.p);else await c.p.keyboard.press('Escape');
  await at(c.p,'kamp');await c.ctx.close();
  // A missing source illustration must never produce a blank/fake map rise.
  const missingMap=await fresh(browser,settings,p=>p.route('**/assets/wereld/kaart.jpg',r=>r.abort()));
  await missingMap.p.goto(root+'/?proef=6');await at(missingMap.p,'kamp');assert(await real(missingMap.p));assert.equal(await missingMap.p.locator('#vlinders a').count(),5);assert.deepEqual(missingMap.errors,[]);await missingMap.ctx.close();
 }

 // 4. Less motion, no JavaScript, no 3D, missing files: the same places, and the book, stay within reach.
 const d=await fresh(browser,{...settings,reducedMotion:'reduce'});
 await d.p.goto(root+'/?proef=1');await at(d.p,'kamp');assert(await d.p.locator('#intro-skip').isHidden());await d.ctx.close();
 const e=await fresh(browser,{...settings,javaScriptEnabled:false});
 await e.p.goto(root+'/');await press(e.p,'#vlinders a[href="/verhalen/"]');await e.p.waitForURL(root+'/verhalen/');await e.ctx.close();
 for(const [what,prepare] of [['no 3D here',p=>p.addInitScript(()=>{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...r){return /webgl/.test(k)?null:g.call(this,k,...r);};})],['world files missing',p=>p.route(/\.glb$/,r=>r.abort())]]){
  const f=await fresh(browser,settings,prepare);await f.p.goto(root+'/?proef=6');await at(f.p,'wereld');await press(f.p,'#terug');await at(f.p,'kamp');assert.equal(await real(f.p),false,what+': pictures');await picture(f.p);
  await press(f.p,'[data-naar="boek"]');await at(f.p,'boek');
  await f.p.frameLocator('#boek iframe').locator('#readingNext').click();
  await f.p.frameLocator('#boek iframe').locator('#readingCount',{hasText:'2 / 7'}).waitFor();
  await f.ctx.close();
 }
 // 5. A finger on the things themselves, at 390 x 844: the book opens where it lies, the water beside it does nothing.
 if(three){
  const h=await fresh(browser,{viewport:{width:390,height:844},deviceScaleFactor:.75,isMobile:true,hasTouch:true});
  await h.p.addInitScript(()=>sessionStorage.setItem('soul-binnen-v2','1'));await h.p.goto(root+'/?proef=6');await at(h.p,'kamp');assert(await real(h.p),'the live scene');await h.p.waitForTimeout(1500);
  const finger=async(x,y)=>{assert.equal(await h.p.evaluate(([x,y])=>document.elementFromPoint(x,y).id,[x,y]),'wereld','the scene itself is touched at '+x+', '+y);await h.p.touchscreen.tap(x,y);};
  await finger(90,630);await h.p.waitForTimeout(2500);
  assert.deepEqual(await h.p.evaluate(()=>[document.body.dataset.plek,document.body.dataset.reis??'',location.hash]),['kamp','',''],'open water opens nothing');
  await finger(89,765);await at(h.p,'boek');
  await h.p.frameLocator('#boek iframe').locator('#readingNext').tap();
  await h.p.frameLocator('#boek iframe').locator('#readingCount',{hasText:'2 / 7'}).waitFor();
  await h.p.goBack();await at(h.p,'kamp');await h.p.waitForTimeout(1500);
  // Swipe and pinch after the book. Playwright has no touch moves for WebKit, so these are pointer events made by the test; the Chromium part in world3d/test uses real touch input.
  const hands=await h.p.evaluate(()=>{const c=document.getElementById('wereld'),l=()=>({...window.soulProef.route.look}),keep=c.setPointerCapture;c.setPointerCapture=()=>{};const f=(type,id,x,y)=>c.dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',isPrimary:id===71,button:type==='pointermove'?-1:0,buttons:1,clientX:x,clientY:y,bubbles:true}));
   const a=l();f('pointerdown',71,300,430);for(let x=280;x>90;x-=38)f('pointermove',71,x,430);f('pointerup',71,110,430);const b=l();
   f('pointerdown',71,180,430);f('pointerdown',72,210,430);for(let q=10;q<=90;q+=20){f('pointermove',71,180-q,430);f('pointermove',72,210+q,430);}f('pointerup',71,90,430);f('pointerup',72,300,430);const z=l();c.setPointerCapture=keep;Object.assign(window.soulProef.route.look,a);return {yaw:b.yaw-a.yaw,zoom:z.zoom-b.zoom};});
  assert(Math.abs(hands.yaw)>.05&&hands.zoom>.1,'swipe and pinch work after the book '+JSON.stringify(hands));await h.p.waitForTimeout(900);
  const spot=await h.p.locator('#vlinders [data-naar="wereld"]').evaluate(e=>{const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return {x,y,free:e.contains(document.elementFromPoint(x,y))};});
  assert(spot.free,'the closed book lets go of the scene');await h.p.touchscreen.tap(spot.x,spot.y);await at(h.p,'wereld');
  assert.deepEqual(h.errors,[]);await h.ctx.close();
  console.log('ENTRANCE_TOUCH '+n+': water 90,630 nothing; book 89,765 opens; swipe '+hands.yaw.toFixed(2)+' and pinch '+hands.zoom.toFixed(2)+' after it; butterfly after the book');
 }
 // 6. Cold start. What the reader can do first must not wait for the 3D scene, whatever happens to its files.
 const camp=p=>at(p,'kamp').then(()=>p.evaluate(()=>Math.round(performance.now())));
 // The accessible skip is present from the cold start, but never overlays the film.
 const usable=p=>p.waitForFunction(()=>{const b=document.getElementById('intro-skip');if(!b||b.hidden)return false;const r=b.getBoundingClientRect();return r.width<=1&&r.height<=1&&getComputedStyle(b).pointerEvents==='none'&&!!document.querySelector('#beeld img')?.complete&&performance.now();},null,{polling:'raf'}).then(h=>h.jsonValue()).then(Math.round);
 const late=ms=>p=>p.route(/\.glb$/,async r=>{await new Promise(k=>setTimeout(k,ms));await r.continue().catch(()=>{});});
 const cold={};
 if(three){ // slow, but everything arrives: the choice, the camp, the book; then the live scene takes over in the same place
  const s=await fresh(browser,settings,late(9000));await s.p.goto(root+'/?proef=6',{waitUntil:'commit'});
  cold.slow={choice:await usable(s.p)};const t=await s.p.evaluate(()=>performance.now());await keyboardSkip(s.p);cold.slow.camp=Math.round(await camp(s.p)-t);
  assert.equal(await real(s.p),false,'the camp is there before the 3D scene is');assert.equal(await s.p.locator('#vlinders a').count(),5);await picture(s.p);
  await press(s.p,'[data-naar="boek"]');await at(s.p,'boek');await s.p.frameLocator('#boek iframe').locator('#readingNext').click();await s.p.frameLocator('#boek iframe').locator('#readingCount',{hasText:'2 / 7'}).waitFor();
  await s.p.waitForFunction(()=>window.soulProef);assert.equal(await s.p.evaluate(()=>document.body.dataset.plek),'boek','an open book is left alone');
  await s.p.goBack();await at(s.p,'kamp');await s.p.waitForFunction(()=>document.getElementById('wereld').classList.contains('aan'));cold.slow.live=await s.p.evaluate(()=>Math.round(performance.now()));
  assert.equal(await s.p.locator('#vlinders a').count(),5);await press(s.p,'[data-naar="wereld"]');await at(s.p,'wereld');assert(await real(s.p),'a live journey after the change');
  assert.deepEqual(s.errors,[]);await s.ctx.close();
  // the same wait, but the reader stays: the torch tells its whole story
  // The same proof-clock as the successful full entrance: the software
  // renderer's frame time is not the user's elapsed-time benchmark.
  const w=await fresh(browser,settings,async p=>{await late(1500)(p);await p.addInitScript(()=>{window.coldTrace=[];const track=()=>{const q=window.soulProef,d=document.body?.dataset,v=document.querySelector('#introfilm');if(q&&d){const x={place:d.plek,journey:d.reis||'',mapFocus:q.world.mapFocus,emerge:q.world.emerge,source:q.things.art.get('kaart').m.uniforms.uHas.value,film:!v?.hidden&&v?.currentTime>=(v?.currentSrc.includes('/kaart-') ? .9 : 10.2)};if(JSON.stringify(x)!==JSON.stringify(window.coldTrace.at(-1)))window.coldTrace.push(x);}requestAnimationFrame(track);};requestAnimationFrame(track);});});await w.p.goto(root+'/?proef=10',{waitUntil:'commit'});
  await w.p.locator('#tekst',{hasText:'Er schittert iets in het donker'}).waitFor();await w.p.waitForFunction(()=>document.getElementById('wereld').classList.contains('aan')&&document.body.dataset.plek==='nacht');
  cold.story={begins:await w.p.evaluate(()=>Math.round(performance.now()))};assert(await w.p.evaluate(()=>window.soulProef.world.night===1&&window.soulProef.world.torch.on),'it begins in the dark with the torch');
  cold.story.world=await at(w.p,'wereld').then(()=>w.p.evaluate(()=>Math.round(performance.now()))).catch(async e=>{throw new Error('Delayed entrance trace '+JSON.stringify(await w.p.evaluate(()=>window.coldTrace)),{cause:e});});
  const data=await w.p.evaluate(()=>window.coldTrace);console.log('DELAYED_OPENING_TRACE '+n+' '+JSON.stringify(data));
  assert(data.some(x=>x.place==='kaart'&&x.mapFocus&&x.source===1)&&data.some(x=>x.place==='kaart'&&x.emerge>0&&x.emerge<1)||data.some(x=>x.film),'the delayed entrance shows the original map and actual terrain or the genuine recorded map journey');
  await w.p.waitForFunction(()=>document.getElementById('wereld').classList.contains('aan'));assert(await real(w.p),'live world takes over after delayed assets');assert.deepEqual(w.errors,[]);await w.ctx.close();
 }
 for(const [what,prepare,path] of [
  ['stalled',p=>p.route(/terrain\.glb$/,()=>{}),'/?proef=6'],
  ['missing',p=>p.route(/terrain\.glb$/,async r=>{await new Promise(k=>setTimeout(k,2500));await r.fulfill({status:404,body:''});}),'/?proef=6'],
  ['no3d',p=>p.addInitScript(()=>{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...r){return /webgl/.test(k)?null:g.call(this,k,...r);};}),'/']]){
  const s=await fresh(browser,settings,prepare);await s.p.goto(root+path,{waitUntil:'commit'});cold[what]={};
  if(what!=='no3d'){cold[what].choice=await usable(s.p);const t=await s.p.evaluate(()=>performance.now());await keyboardSkip(s.p);cold[what].camp=Math.round(await camp(s.p)-t);if(what==='missing')await s.p.waitForTimeout(3500);}
  else {cold[what].camp=await at(s.p,'wereld').then(()=>s.p.evaluate(()=>Math.round(performance.now())));await press(s.p,'#terug');await at(s.p,'kamp');}
  assert.equal(await real(s.p),false,what+': pictures');await picture(s.p);await press(s.p,'[data-naar="wereld"]');await at(s.p,'wereld');assert.equal(await s.p.locator('#vlinders a').count(),12);
  assert.deepEqual(s.errors,[]);await s.ctx.close();
 }
 // No graphics chip, and a browser that does not tell (WebKit never does): one timed frame shows it, and nobody has to choose.
 const k=await fresh(browser,settings,phone?undefined:p=>p.addInitScript(()=>{const g=WebGL2RenderingContext.prototype.getParameter;WebGL2RenderingContext.prototype.getParameter=function(n){return n===37446?'Apple GPU':g.call(this,n);};}));
 k.p.setDefaultTimeout(60000);await k.p.goto(root+'/',{waitUntil:'commit'});cold.hiddenchip={choice:await usable(k.p),camp:await at(k.p,'wereld').then(()=>k.p.evaluate(()=>Math.round(performance.now())))};await press(k.p,'#terug');await at(k.p,'kamp');
 assert(await k.p.evaluate(()=>document.getElementById('vlinders').classList.contains('plat')),'pictures');await picture(k.p);
 await press(k.p,'[data-naar="wereld"]');await at(k.p,'wereld');assert.deepEqual(k.errors,[]);await k.ctx.close();
 console.log('COLD_START '+n+' ms '+JSON.stringify(cold));
 for(const [what,c] of Object.entries(cold)){if(c.choice!==undefined)assert(c.choice<3000,what+': a way in within three seconds');if(c.choice!==undefined&&what!=='hiddenchip')assert(c.camp<3000,what+': the camp within three seconds of the choice');}
 // For comparison: the entrance this one replaces.
 if(!process.env.SOUL_NO_BEFORE){const g=await fresh(browser,settings);await g.p.goto(old+'/');await g.p.waitForTimeout(600);await g.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-before.jpg'});await g.ctx.close();}
 await browser.close();
 console.log('ENTRANCE_VERIFIED '+n+': light on the camera, camp, return, skip, less motion, no script, no 3D, missing files, cold start');
}

// One sheet with the frames as the browsers showed them.
const review=await chromium.launch(),sheet=await review.newPage({viewport:{width:1540,height:600}});
let cells='';
for(const [n,t] of shown)cells+='<figure><img src="data:image/jpeg;base64,'+(await fs.readFile('entrance-frames/'+n+'-'+t+'.jpg')).toString('base64')+'"><figcaption>'+n+' '+t+' s</figcaption></figure>';
await sheet.setContent('<!doctype html><meta charset="utf-8"><style>body{margin:0;padding:12px;background:#04141c;color:#ecd5a4;font:13px system-ui;display:grid;grid-template-columns:repeat(6,1fr);gap:8px}figure{margin:0;text-align:center}img{width:100%;display:block}</style>'+cells);
await sheet.locator('img').evaluateAll(i=>Promise.all(i.map(x=>x.decode())));
await sheet.screenshot({path:'entrance-frames/intro-contact-sheet.jpg',type:'jpeg',quality:85,fullPage:true});
await review.close();

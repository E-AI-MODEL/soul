import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
// The production build must never pair a new scene with an old cached script
// or stylesheet. Verify the actual generated home entrypoint bytes.
const builtHome=await fs.readFile('dist/index.html','utf8');
for(const [name,extension] of [['reader-shell','css'],['reader-opening','js'],['site','css'],['site','js']]){
 const re=new RegExp('/assets/'+name+'[.]([a-f0-9]{64})[.]'+extension);
 const found=builtHome.match(re);assert(found,'versioned '+name+'.'+extension);
 const asset=await fs.readFile('dist'+found[0]);
 assert.equal(createHash('sha256').update(asset).digest('hex'),found[1],'exact content hash '+name);
 console.log('ENTRANCE_VERSIONED '+found[0]);
}

const root='http://127.0.0.1:8125',old='http://127.0.0.1:8126';
await fs.mkdir('entrance-frames',{recursive:true});
const monitor=()=>{
 window.__entranceEvents=[];
 for(const n of ['soul:entrance-start','soul:entrance-complete']){
  window.addEventListener(n,e=>window.__entranceEvents.push({name:n,at:performance.now(),
    heroComplete:!!document.querySelector('.soul-start img')?.complete,
    heroNatural:document.querySelector('.soul-start img')?.naturalWidth||0,detail:e.detail}));
 }
};
const events=p=>p.evaluate(()=>window.__entranceEvents);
const samples={};
async function shot(p,n){
 const actual=await p.evaluate(()=>({time:Number(document.getElementById('soul-opening')?.dataset.elapsed)||0,
   state:document.getElementById('soul-opening')?.hidden?'home':'opening',
   art:document.getElementById('soul-opening')?.dataset.art||'none'}));
 const bytes=await p.screenshot({type:'jpeg',quality:42,path:'entrance-frames/'+n+'.jpg'});
 samples[n]=actual;console.log('ENTRANCE_CAPTURE '+n+' '+JSON.stringify(actual));
 const b=bytes.toString('base64');
 for(let i=0;i<b.length;i+=8000)console.log('ENTRANCE_FRAME '+n+' '+i+' '+b.slice(i,i+8000));
}
async function fresh(browser,settings){
 const ctx=await browser.newContext(settings);await ctx.addInitScript(monitor);
 const p=await ctx.newPage();return {ctx,p};
}
async function finished(p){
 await p.locator('#soul-opening').waitFor({state:'hidden',timeout:3300});
 const e=(await events(p)).find(e=>e.name==='soul:entrance-complete');
 assert(e,'completion event');return e.detail;
}
for(const [n,engine,settings] of [
 ['chromium-desktop',chromium,{viewport:{width:1440,height:900}}],
 ['webkit-phone',webkit,{viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true}]
]){
 const browser=await engine.launch();
 // BEFORE: actually warm the original release, keep HTTP cache, reset only
 // its first-visit session marker to exercise the old fast-start behavior.
 const before=await fresh(browser,settings);
 await before.p.goto(old+'/');await before.p.locator('#soul-opening').waitFor({state:'hidden',timeout:4000});
 await before.p.evaluate(()=>sessionStorage.removeItem('soul.opened'));
 await before.p.goto(old+'/404.html');await before.p.goto(old+'/',{waitUntil:'domcontentloaded'});
 await before.p.waitForTimeout(500);await shot(before.p,n+'-before-500ms');
 await before.p.waitForTimeout(650);await shot(before.p,n+'-before-1150ms');
 await before.ctx.close();
 // AFTER: same real warmed cache, new context first-visit marker reset.
 const after=await fresh(browser,settings);
 await after.p.goto(root+'/');await finished(after.p);
 await after.p.evaluate(()=>sessionStorage.removeItem('soul.entrance.v2'));
 await after.p.goto(root+'/404.html');await after.p.goto(root+'/',{waitUntil:'domcontentloaded'});
 await after.p.locator('#soul-opening').waitFor({state:'visible',timeout:1000});
 const start=(await events(after.p)).find(e=>e.name==='soul:entrance-start');
 assert(start,'illustrated narrative starts even on warmed connection');
 console.log('CACHE_START '+n+' '+JSON.stringify(start));
 for(const time of [180,620,1120,1660]){
   await after.p.waitForFunction(t=>Number(document.getElementById('soul-opening').dataset.elapsed)>=t,time,{timeout:2450});
   assert(!(await after.p.locator('#soul-opening').isHidden()),'opening disappeared before '+time);
   await shot(after.p,n+'-after-'+time+'ms');
 }
 const end=await finished(after.p);
 assert(end.reason==='narrative-complete'||end.reason==='deadline');
 assert(end.elapsedMs>=1500&&end.elapsedMs<=2500,'bounded deliberate entrance');
 assert.equal(end.mode,'illustration');assert.equal(end.worldReady,false);
 await shot(after.p,n+'-after-world');
 assert(await after.p.locator('#soul-world-surface').isVisible());
 assert.equal(await after.p.locator('.soul-scene-destinations a').count(),3);
 assert.equal(await after.p.locator('.soul-header,.soul-footer,.soul-land-entry').count(),0,'no editorial homepage underneath');
 const surface=await after.p.locator('#soul-world-surface').boundingBox();assert(surface.width>=settings.viewport.width-1&&surface.height>=settings.viewport.height-1,'full viewport scene');
 const frame=await after.p.locator('.soul-source-frame').boundingBox(),hit=await after.p.locator('.soul-butterfly-portal').boundingBox();
 const mobile=n.startsWith('webkit'),sx=mobile?.5:.474,sy=mobile?.43:.788;
 assert(Math.abs(frame.width/frame.height-(mobile?9/16:16/9))<.007,'actual source aspect ratio');
 assert(Math.abs(hit.x+hit.width/2-(frame.x+frame.width*sx))<1.5,'source-locked x');
 assert(Math.abs(hit.y+hit.height/2-(frame.y+frame.height*sy))<1.5,'source-locked y');
 assert(hit.width>=43.5&&hit.width<=96.5&&hit.height>=43.5&&hit.height<=96.5,'bounded hit target');
 assert.equal(await after.p.evaluate(({x,y})=>document.elementFromPoint(x,y)?.closest('.soul-butterfly-portal')?.getAttribute('href'),{x:hit.x+hit.width/2,y:hit.y+hit.height/2}),'/wereld/');
 assert.equal(await after.p.evaluate(({x,y})=>!!document.elementFromPoint(x,y)?.closest('.soul-butterfly-portal'),{x:Math.min(frame.x+frame.width-1,hit.x+hit.width+15),y:hit.y+hit.height/2}),false,'no giant false hit');
 // Repeat visit stays fast even with the cached illustration.
 await after.p.goto(root+'/404.html');await after.p.goto(root+'/',{waitUntil:'domcontentloaded'});
 assert(await after.p.locator('#soul-opening').isHidden());
 assert.equal((await events(after.p)).find(e=>e.name==='soul:entrance-complete').detail.reason,'returning');
 const landmark=after.p.getByRole('link',{name:'Volg de gouden vlinder naar de wereld'});
 if(n.startsWith('webkit'))await landmark.tap();else {await landmark.focus();await after.p.keyboard.press('Enter');}
 await after.p.waitForURL(root+'/wereld/');
 await after.p.locator('.soul-brand').click();await after.p.waitForURL(root+'/');
 await after.p.locator('.soul-nav a[href="/wereld/"]').click();await after.p.waitForURL(root+'/wereld/');
 await after.ctx.close();
 // Deliberate first visit can be dismissed by an actual keyboard or touch.
 const skip=await fresh(browser,settings);
 await skip.p.goto(root+'/',{waitUntil:'domcontentloaded'});
 await skip.p.locator('#soul-opening').waitFor({state:'visible',timeout:1000});
 if(n.startsWith('webkit'))await skip.p.locator('.soul-opening-skip').tap();
 else await skip.p.keyboard.press('Escape');
 assert.equal((await finished(skip.p)).reason,'skip');await skip.ctx.close();
 const fail=await fresh(browser,settings);
 await fail.p.route('**/assets/reader/*',route=>route.abort());
 await fail.p.goto(root+'/',{waitUntil:'domcontentloaded'});await finished(fail.p);
 await fail.p.locator('.soul-nav a[href="/dieren/"]').click();await fail.p.waitForURL(root+'/dieren/');
 await fail.ctx.close();
 const slow=await fresh(browser,settings);
 await slow.p.route('**/assets/reader/*',async r=>{
  if(r.request().url().includes('-320.webp')||r.request().url().includes('-270.webp'))await r.continue();
  else{await new Promise(resolve=>setTimeout(resolve,3000));await r.abort();}
 });
 await slow.p.goto(root+'/',{waitUntil:'domcontentloaded'});
 const bounded=await finished(slow.p);assert(bounded.elapsedMs<=2500);
 assert(await slow.p.locator('.soul-nav a').first().isVisible());await slow.ctx.close();
 const reduced=await fresh(browser,{...settings,reducedMotion:'reduce'});await reduced.p.goto(root+'/');
 assert(await reduced.p.locator('#soul-opening').isHidden());
 assert.equal((await events(reduced.p)).find(e=>e.name==='soul:entrance-complete').detail.reason,'reduced-motion');
 await reduced.ctx.close();
 const nojs=await browser.newContext({...settings,javaScriptEnabled:false});const no=await nojs.newPage();await no.goto(root+'/');
 assert(await no.locator('#soul-opening').isHidden());await no.locator('.soul-nav a[href="/verhalen/"]').click();await no.waitForURL(root+'/verhalen/');await nojs.close();
 // Real handoff contract, deterministic DOM fixture only, NOT a renderer.
 const contract=await fresh(browser,settings);
 await contract.ctx.addInitScript(()=>{
  window.addEventListener('soul:entrance-start',()=>{
   const element=document.createElement('div');element.dataset.soulWorldReady='true';element.style.cssText='position:absolute;width:1px;height:1px;left:-2px;top:0';
   document.getElementById('soul-world-surface').append(element);element.addEventListener('soul:world-enter',e=>window.__worldEnter=e.detail);
   window.dispatchEvent(new CustomEvent('soul:world-ready',{detail:{ready:true,root:element}}));
  });
 });
 await contract.p.goto(root+'/',{waitUntil:'domcontentloaded'});
 const handed=await finished(contract.p);assert(handed.worldReady&&handed.mode==='world');
 assert.equal(await contract.p.evaluate(()=>window.__worldEnter.version),2);
 await contract.ctx.close();
 await browser.close();
 console.log('ENTRANCE_VERIFIED '+n+' bounded cached narrative, original images, before and after screenshots, repeat, user skip, failed/slow network, reduced motion, noJS and real event contract');
}

// Contact sheets are composed solely from the real captured browser frames,
// not from reconstructed visuals or interpolated illustration states.
const review=await chromium.launch();
const sheet=await review.newPage({viewport:{width:1540,height:710},deviceScaleFactor:1});
let rows='';
for(const name of ['chromium-desktop','webkit-phone']){
 const captures=['180ms','620ms','1120ms','1660ms','world'];
 let cells='';
 for(const c of captures){
  const n=name+'-after-'+c;
  const bytes=await fs.readFile('entrance-frames/'+n+'.jpg');
  const label=c==='world'?'Immersive scene':'Actual '+samples[n].time+' ms';
  cells+='<figure><img src="data:image/jpeg;base64,'+bytes.toString('base64')+'"><figcaption>'+label+'</figcaption></figure>';
 }
 rows+='<section class="'+name+'"><h2>'+name+'</h2><div>'+cells+'</div></section>';
}
await sheet.setContent('<!doctype html><meta charset="utf-8"><style>body{margin:0;padding:16px;background:#061621;color:#ecd5a4;font-family:system-ui}h1{font-size:20px;margin:0 0 10px}h2{font-size:14px;font-weight:600;margin:12px 0 8px}section div{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}figure{margin:0;text-align:center}img{width:100%;height:auto;object-fit:contain;display:block}.webkit-phone img{height:360px}.chromium-desktop img{height:172px}figcaption{font-size:13px;margin:4px}</style><h1>SOUL · actual captured browser entrance</h1>'+rows);
await sheet.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(img=>img.decode())));
await sheet.screenshot({path:'entrance-frames/intro-contact-sheet.jpg',type:'jpeg',quality:90,fullPage:true});
await review.close();
console.log('Contact sheet: source browser frames collected without interpolation');

// Actual WebGL zenith, original source film and the reader-facing three-cue lifecycle.
import assert from 'node:assert/strict';import path from 'node:path';import {createRequire} from 'node:module';import fs from 'node:fs/promises';import {serve,stage} from '../world3d/test/server.mjs';
const require=process.env.PLAYWRIGHT_FROM?createRequire(process.env.PLAYWRIGHT_FROM):createRequire(import.meta.url);const {chromium,webkit}=require('playwright');
const s=await serve(path.resolve(process.env.SITE??'dist'),0,{'/_kijk':stage});await fs.mkdir('reader-screenshots',{recursive:true});
const allowed=process.env.SOUL_ENGINES?.split(',');
try {
 for(const [name,engine,settings] of [['chromium',chromium,{viewport:{width:1024,height:700}}],['webkit',webkit,{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1}]]){
  if(allowed&&!allowed.includes(name))continue;
  const b=await engine.launch(name==='chromium'?{...(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{}),args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}:{});
  try {
   const p=await b.newPage(settings);p.setDefaultTimeout(45000);const errors=[];p.on('pageerror',e=>errors.push(String(e)));
   await p.addInitScript(()=>{const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return /webgl/.test(k)?null:orig.call(this,k,...a)}});
   await p.goto(s.url+'/');await p.locator('#introfilm').waitFor({state:'visible'});
   await p.waitForFunction(()=>document.querySelector('#introfilm').currentTime>1.3);assert.equal(await p.locator('.soul-name b').allTextContents().then(x=>x.join('')),'SOUL');
   assert.equal(await p.locator('.soul-name i').allTextContents().then(x=>x.join(',')),'toffel,tis,liya,io');
   await p.waitForFunction(()=>document.querySelector('#introfilm').currentTime>3.25);await p.screenshot({path:`reader-screenshots/polish-${name}-soul.png`});
   await p.waitForFunction(()=>document.querySelector('#introfilm').currentTime>10.2&&document.querySelector('#introfilm').classList.contains('kaartfilm'));await p.screenshot({path:`reader-screenshots/polish-${name}-map.png`});
   await p.waitForFunction(()=>document.body.dataset.plek==='wereld'&&!document.body.dataset.reis);
   const links=()=>p.locator('#vlinders a:visible').evaluateAll(a=>a.map(e=>({id:e.dataset.naar,alpha:Number(e.style.getPropertyValue('--cue-alpha'))})));
   const start=await links();assert(start.length===3&&start.some(x=>x.alpha<.5),'staggered emergence');
   await p.waitForFunction(()=>[...document.querySelectorAll('#vlinders a:not([hidden])')].every(e=>+e.style.getPropertyValue('--cue-alpha')===1));
   let fading=false,initial= (await links()).map(x=>x.id).join(',');
   for(let i=0;i<80;i++){const a=await links();assert(a.length<=3);if(a.some(x=>x.alpha>.05&&x.alpha<.8))fading=true;if(a.map(x=>x.id).join(',')!==initial)break;await p.waitForTimeout(170);}
   assert(fading,'the actual page reveals and dissolves a cue group');assert.notEqual((await links()).map(x=>x.id).join(','),initial,'another group follows automatically');
   const groups=new Set();for(let i=0;i<5;i++){for(const a of await links())groups.add(a.id);await p.locator('#meer').click();assert.equal(await p.locator('#plekken-links a:visible').count(),20);await p.locator('#vlinder-wissel').click();}assert.equal(groups.size,13,'all places reachable');
   await p.screenshot({path:`reader-screenshots/polish-${name}-three.png`});assert.deepEqual(errors,[]);await p.close();
   // First map-only excursion is a genuine history entry, even in the image/film route.
   const h=await b.newPage(settings);h.setDefaultTimeout(45000);await h.addInitScript(()=>{sessionStorage.setItem('soul-binnen-v2','1');const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return /webgl/.test(k)?null:orig.call(this,k,...a)}});
   // Return directly to camp. This is the history case, independent of how
   // quickly the first film is skipped; use actual map-only playback speed.
   await h.goto(s.url+'/',{waitUntil:'commit'});await h.waitForFunction(()=>document.body.dataset.plek==='kamp'&&!document.body.dataset.reis);
   const campUrl=h.url();await h.locator('[data-naar="wereld"]').click();await h.waitForFunction(()=>!document.querySelector('#introfilm').hidden&&document.querySelector('#introfilm').classList.contains('kaartfilm'));assert(h.url().endsWith('#wereld'));
   await h.goBack();await h.waitForFunction(()=>document.body.dataset.plek==='kamp'&&!document.body.dataset.reis&&document.querySelector('#introfilm').hidden);assert.equal(h.url(),campUrl);
   await h.locator('[data-naar="wereld"]').click();
   await h.waitForFunction(()=>{const v=document.querySelector('#introfilm');return !v.hidden&&(v.currentTime>.9||!document.querySelector('#filmstart').hidden);});
   if(await h.locator('#filmstart').isVisible())await h.locator('#filmstart').click();
   await h.waitForFunction(()=>{const v=document.querySelector('#introfilm');return v.currentTime>.9&&v.currentSrc.includes('/kaart-')&&v.classList.contains('kaartfilm');}).catch(async e=>{throw new Error('MAP_ONLY '+JSON.stringify(await h.evaluate(()=>{const v=document.querySelector('#introfilm');return {state:document.body.dataset.plek,journey:document.body.dataset.reis,src:v.currentSrc,time:v.currentTime,ready:v.readyState,network:v.networkState,paused:v.paused,error:v.error?.message,button:!document.querySelector('#filmstart').hidden};})),{cause:e});});await h.waitForFunction(()=>document.body.dataset.plek==='wereld'&&!document.body.dataset.reis);await h.goBack();await h.waitForFunction(()=>document.body.dataset.plek==='kamp'&&!document.body.dataset.reis);assert.equal(h.url(),campUrl);await h.close();
  }finally{await b.close();}
  console.log('WORLD_POLISH',name,'SOUL names, complete film, three cues, sparkle fade, thirteen destinations pass');
 }
 if(!allowed||allowed.includes('chromium')){
  const b=await chromium.launch({...(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{}),args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  try{const c=await b.newPage({viewport:{width:640,height:540}});await c.addInitScript(()=>sessionStorage.setItem('soul-binnen-v2','1'));await c.goto(s.url+'/?proef=10');await c.waitForFunction(()=>document.body.dataset.plek==='kamp'&&document.querySelector('#wereld').classList.contains('aan'));await c.locator('#stil').click();assert.equal(await c.locator('#stil').getAttribute('aria-pressed'),'true');
   const campCues=()=>c.locator('#vlinders a:not([hidden])').evaluateAll(a=>a.map(e=>({id:e.dataset.naar,alpha:+e.style.getPropertyValue('--cue-alpha'),events:e.style.pointerEvents})));
   const initial=(await campCues()).map(x=>x.id);await c.locator('#meer').click();assert.equal(await c.locator('#plekken-links a:visible').count(),20);await c.locator('#vlinder-wissel').click();const selected=await campCues();const ids=selected.map(x=>x.id);
   // Slow GPU initialization can already have rotated to group two before
   // pause; check both disjoint exact groups, not a race against the timer.
   assert.deepEqual([...initial,...ids].sort(),['boek','kaart','otis','vrienden','wereld']);assert(initial.length+ids.length===5&&Math.max(initial.length,ids.length)===3&&Math.min(initial.length,ids.length)===2);
   assert(selected.every(x=>x.alpha===1&&x.events!=='none'),'manual cue group remains active during pause '+JSON.stringify(selected));await c.close();
   const p=await b.newPage({viewport:{width:640,height:540}});await p.goto(s.url+'/_kijk');await p.evaluate(()=>open3d(640,540));const stats=await p.evaluate(async()=>{
   window.noFlies=true;const data=await shot('plek=borealis,0,1.45','image/png');const im=new Image();im.src=data;await im.decode();const w=640,h=300,cv=document.createElement('canvas');cv.width=w;cv.height=h;const c=cv.getContext('2d');c.drawImage(im,0,0);const a=c.getImageData(0,0,w,h).data,mask=new Uint8Array(w*h);for(let i=0;i<mask.length;i++)mask[i]=(a[i*4]+a[i*4+1]+a[i*4+2])/3>140?1:0;
   let span=0,stars=0;for(let i=0;i<mask.length;i++)if(mask[i]){stars++;mask[i]=0;const q=[i];let minX=i%w,maxX=minX,minY=Math.floor(i/w),maxY=minY;while(q.length){const j=q.pop(),x=j%w,y=Math.floor(j/w);minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y);for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const xx=x+dx,yy=y+dy,k=yy*w+xx;if(xx>=0&&xx<w&&yy>=0&&yy<h&&mask[k]){mask[k]=0;q.push(k);}}}span=Math.max(span,maxX-minX,maxY-minY);}
   const pitch=Math.asin(W.pose.tgt.clone().sub(W.pose.pos).normalize().y);return {span,stars,pitch};});
   assert(stats.pitch>1.35&&stats.stars>20&&stats.span<16,JSON.stringify(stats));await p.screenshot({path:'reader-screenshots/polish-zenith.png'});console.log('SKY_ZENITH',JSON.stringify(stats));
  }finally{await b.close();}
 }
}finally{s.close()}

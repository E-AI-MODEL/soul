import assert from 'node:assert/strict';
import path from 'node:path';
import fs from 'node:fs/promises';
import {createRequire} from 'node:module';
import {serve} from '../world3d/test/server.mjs';
const require=createRequire(process.env.PLAYWRIGHT_FROM??import.meta.url),{chromium,webkit}=require('playwright');
const s=await serve(path.resolve(process.env.SITE??'dist'),0);
const only=process.env.SOUL_ENGINES?.split(',');
const phone={viewport:{width:390,height:844},screen:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1,reducedMotion:'reduce'};
const noGL=()=>{const get=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return /webgl/.test(k)?null:get.call(this,k,...a)}};
await fs.mkdir('reader-screenshots',{recursive:true});
const ready=(p,id)=>p.waitForFunction(id=>document.body.dataset.plek===id&&!document.body.dataset.reis,id,{timeout:30000});
const visible=p=>p.locator('#draaitip').waitFor({state:'visible',timeout:15000});
const hidden=p=>p.locator('#draaitip').waitFor({state:'hidden',timeout:15000});
const fresh=async(b,o)=>{const p=await b.newPage(o);await p.addInitScript(noGL);return p;};
async function contained(p){assert(await p.evaluate(()=>{const t=document.querySelector('#draaitip'),r=t.getBoundingClientRect(),c=document.querySelector('#draaitip-sluit'),q=c.getBoundingClientRect();return r.x>=0&&r.right<=innerWidth&&r.y>=0&&r.bottom<innerHeight&&q.width>=44&&q.height>=44&&c.contains(document.elementFromPoint(q.x+q.width/2,q.y+q.height/2));}),'hint and real close target fit');}
async function clearOfControls(p){assert(await p.evaluate(()=>{const r=document.querySelector('#draaitip').getBoundingClientRect();return [...document.querySelectorAll('#terug,#meer,#stil,#opnieuw,#tekst:not(:empty),#vlinders a:not([hidden])')].every(e=>{const b=e.getBoundingClientRect();return getComputedStyle(e).display==='none'||getComputedStyle(e).visibility==='hidden'||!b.width||!b.height||r.right<=b.left||r.left>=b.right||r.bottom<=b.top||r.top>=b.bottom;})}),'hint does not overlap world controls');}
try{for(const[name,e]of[['chromium',chromium],['webkit',webkit]]){if(only&&!only.includes(name))continue;
 const b=await e.launch(name==='chromium'?{...(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{}),args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}:{});
 try{
  const p=await fresh(b,phone),errors=[];p.on('pageerror',err=>errors.push(String(err)));await p.goto(s.url+'/#kamp');await ready(p,'kamp');await visible(p);await contained(p);await clearOfControls(p);assert.equal(await p.locator('#draaitip').evaluate(e=>getComputedStyle(e).animationName),'none');
  await p.screenshot({path:`reader-screenshots/${name}-draaitip-portrait.png`});
  await p.locator('#meer').tap();await p.locator('#plekken-menu').waitFor({state:'visible'});await hidden(p);await p.locator('#plekken-sluit').tap();await visible(p);
  await p.setViewportSize({width:844,height:390});await hidden(p);await p.screenshot({path:`reader-screenshots/${name}-draaitip-landscape.png`});
  await p.setViewportSize({width:390,height:844});await visible(p);await p.locator('#draaitip-sluit').tap();await hidden(p);await p.reload();await ready(p,'kamp');await p.waitForTimeout(1200);assert(await p.locator('#draaitip').isHidden());
  await p.setViewportSize({width:844,height:390});await p.setViewportSize({width:390,height:844});await p.waitForTimeout(1200);assert(await p.locator('#draaitip').isHidden());assert.deepEqual(errors,[]);await p.close();
  const tiny=await fresh(b,{...phone,viewport:{width:320,height:568},screen:{width:320,height:568}});await tiny.goto(s.url+'/#heelal');await ready(tiny,'heelal');await visible(tiny);await contained(tiny);await clearOfControls(tiny);await tiny.screenshot({path:`reader-screenshots/${name}-draaitip-tiny.png`});await tiny.close();
  const book=await fresh(b,phone);await book.goto(s.url+'/#boek');await ready(book,'boek');await book.locator('#boek').waitFor({state:'visible'});await book.waitForTimeout(1200);assert(await book.locator('#draaitip').isHidden());await book.close();
  const intro=await fresh(b,{...phone,reducedMotion:'no-preference'});await intro.goto(s.url+'/?intro=1');await intro.waitForFunction(()=>document.body.dataset.plek==='nacht'||document.body.hasAttribute('data-film'));assert(await intro.locator('#draaitip').isHidden());await intro.close();
  for(const [label,o]of[['desktop-portrait',{viewport:{width:390,height:844},screen:{width:1440,height:900},hasTouch:false}],['tablet-portrait',{...phone,viewport:{width:768,height:1024},screen:{width:768,height:1024}}],['tablet-narrow-window',{...phone,viewport:{width:390,height:844},screen:{width:768,height:1024}}],['phone-landscape',{...phone,viewport:{width:844,height:390}}]]){const q=await fresh(b,{...o,reducedMotion:'reduce'});await q.goto(s.url+'/#kamp');await ready(q,'kamp');await q.waitForTimeout(1200);assert(await q.locator('#draaitip').isHidden(),label);await q.close();}
  const nojs=await b.newPage({...phone,javaScriptEnabled:false});await nojs.goto(s.url+'/');assert(await nojs.locator('#draaitip').isHidden());await nojs.close();
  if(name==='chromium'){
   // Force the actual renderer on this software-GPU test runner; never infer device FPS.
   const live=await b.newPage(phone);await live.goto(s.url+'/?proef=10#heelal');await ready(live,'heelal');
   await live.waitForFunction(()=>document.querySelector('#wereld').classList.contains('aan')&&!document.querySelector('#vlinders').classList.contains('plat'),null,{timeout:60000});
   await visible(live);await contained(live);await clearOfControls(live);await live.screenshot({path:'reader-screenshots/chromium-draaitip-live-3d.png'});
   await live.locator('#draaitip-sluit').tap();await hidden(live);await live.close();console.log('ROTATE_HINT_3D',name,'actual live canvas, unobstructed tip and close pass');
  }
  console.log('ROTATE_HINT',name,'phone portrait, 44px close, nonoverlap, menu, book, intro, landscape/resize, session dismissal, tablet, desktop, no JS pass');
 }finally{await b.close();}
}}finally{s.close();}

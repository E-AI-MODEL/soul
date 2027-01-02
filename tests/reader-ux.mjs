import {quietSkip,keyboardSkip} from './intro-skip.mjs';
// Regression for the actual reader-facing routes: no persistent labels, film fallback, replay,
// accessible targets, and a single monotonic world-flight altitude.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';import {createRequire} from 'node:module';
import path from 'node:path'; import {serve,stage} from '../world3d/test/server.mjs';
const req=createRequire(import.meta.url);
const {chromium,webkit}=process.env.PLAYWRIGHT_FROM?createRequire(process.env.PLAYWRIGHT_FROM)('playwright'):req('playwright');
const s=await serve(path.resolve('dist'),0,{'/_kijk':stage});
const out=path.resolve('reader-screenshots');await fs.mkdir(out,{recursive:true});
try {
 for(const [name,engine,settings] of [['chromium',chromium,{viewport:{width:1024,height:700}}],['webkit',webkit,{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1}]]){
  if(process.env.SOUL_ENGINES&&!process.env.SOUL_ENGINES.split(',').includes(name))continue;
  const launch=name==='chromium'?{...(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{}),args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}:{};
  const b=await engine.launch(launch);const ctx=await b.newContext(settings),p=await ctx.newPage();p.setDefaultTimeout(45000);
  const errors=[];p.on('pageerror',e=>errors.push(String(e)));
  const at=id=>p.waitForFunction(id=>document.body.dataset.plek===id&&!document.body.dataset.reis,id);
  await p.addInitScript(()=>{const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(kind,...args){return /webgl/.test(kind)?null:orig.call(this,kind,...args)};});
  await p.goto(s.url+'/');
  await p.locator('#introfilm').waitFor({state:'visible'});
  await p.waitForFunction(()=>document.querySelector('#introfilm').currentTime>.25);await quietSkip(p);
  await p.screenshot({path:out+'/ux-'+name+'-intro.jpg',type:'jpeg'});
  await p.waitForFunction(()=>document.querySelector('#introfilm').currentTime>10.2&&document.querySelector('#introfilm').classList.contains('kaartfilm'));
  await at('wereld'); assert(await p.locator('#introfilm').isHidden());
  assert(await p.locator('#opnieuw').isVisible());
  const signs=await p.locator('#vlinders a:visible').evaluateAll(a=>a.map(e=>({label:e.getAttribute('aria-label'),opacity:getComputedStyle(e.querySelector('span')).opacity,rect:e.getBoundingClientRect().width})));
  assert.equal(signs.length,3); assert.equal(await p.locator('#vlinders a').count(),12);
  const destinations=new Set();for(let i=0;i<4;i++){const links=await p.locator('#vlinders a:visible').evaluateAll(x=>x.map(e=>e.dataset.naar));assert(links.length<=3);links.forEach(x=>destinations.add(x));await p.locator('#meer').click();}assert.equal(destinations.size,12,'all twelve places remain accessible');assert(signs.every(x=>x.label&&x.opacity==='0'&&x.rect>=44),JSON.stringify(signs));
  const controls=await p.evaluate(()=>{const a=document.querySelector('#terug').getBoundingClientRect(),b=document.querySelector('#opnieuw').getBoundingClientRect();return {backEnd:a.right,replayStart:b.left}});assert(controls.backEnd<=controls.replayStart,'Back and replay must never overlap '+JSON.stringify(controls));
  await p.waitForTimeout(700); await p.screenshot({path:out+'/ux-'+name+'-wereld.jpg',type:'jpeg'});
  await p.locator('#terug').click();await at('kamp');await p.locator('#opnieuw').click();
  await p.locator('#introfilm').waitFor({state:'visible'});await keyboardSkip(p);await at('kamp');assert(await p.locator('#introfilm').isHidden());
  await p.locator('#vlinders [data-naar="boek"]').click();await at('boek');const f=p.frameLocator('#boek iframe');await f.locator('#readingText').filter({hasText:'Het vuur knisperde'}).waitFor();await f.locator('#readingNext').click();await f.locator('#readingCount',{hasText:'2 / 7'}).waitFor();
  assert.deepEqual(errors,[]);await ctx.close();
  if(name==='chromium'){
   const q=await b.newPage({viewport:{width:390,height:844}});await q.goto(s.url+'/_kijk');await q.evaluate(()=>open3d(390,844,true,false));
   const metrics=await q.evaluate(()=>{const ids=['kamp','spar','koningsboom','borealis','telios','berg-en-dal','runevaar','moeras','grus','sculptor','eloria','tualu'];const out=[];for(const id of ids)for(const [a,b] of [['wereld',id],[id,'wereld']]){const one=R.shot(a),two=R.shot(b),f=R.flight(one,two,a,b);const shots=Array.from({length:121},(_,i)=>f.at(i/120));let inversions=0;const sign=Math.sign(two.pos.y-one.pos.y);for(let i=1;i<shots.length;i++) if((shots[i].pos.y-shots[i-1].pos.y)*sign < -1e-6)inversions++;out.push({a,b,inversions,end:shots.at(-1).pos.distanceTo(two.pos),roll:Math.max(...shots.map(s=>Math.abs(s.roll)))});}return out;});
   assert(metrics.every(x=>x.inversions===0&&x.end<1e-6&&x.roll===0),JSON.stringify(metrics));console.log('WORLD FLIGHTS: 24 monotonic altitude paths, exact endpoints, no roll');await q.close();
  }
  await b.close();console.log('READER UX',name,'intro film/replay, skip, butterflies, book pass');
 }
} finally {s.close()}

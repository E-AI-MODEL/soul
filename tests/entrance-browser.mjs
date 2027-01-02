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
 ['chromium-desktop',chromium,{viewport:{width:960,height:600}},{args:software}],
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
    return {t,aim:to.dot(w.torch.dir),onEye:w.post.lamp.on?w.post.lamp.glare.x:0,night:w.night};},t));
   await a.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-'+t+'.jpg'});shown.push([n,t]);
  }
  console.log('ENTRANCE_LIGHT '+n+' '+JSON.stringify(light));
  assert(light[0].aim<.9&&light[0].night===1,'the torch first looks elsewhere, in the dark');
  assert(light[3].aim>.995&&light[4].aim>.995,'the torch points at the camera itself');
  assert(light[4].onEye>light[3].onEye&&light[3].onEye>light[2].onEye,'its light on the camera grows');
  assert(light[5].night<.2,'day has come');
 }
 assert.deepEqual(a.errors,[]);await a.ctx.close();

 // 2. Left alone, the entrance ends in the camp: five named butterflies, no menu, no page underneath.
 const b=await fresh(browser,settings);
 await b.p.goto(root+'/?proef=6');await at(b.p,'kamp');
 assert.equal(await b.p.locator('#vlinders a').count(),5);
 assert.equal(await b.p.locator('.soul-header,.soul-footer,.soul-nav').count(),0,'no web page around the world');
 assert(await b.p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight+1),'the scene fills the screen');
 for(const box of await b.p.locator('#vlinders a').evaluateAll(e=>e.map(x=>x.getBoundingClientRect().toJSON())))assert(box.width>=44&&box.height>=44,'generous tap target');
 await b.p.waitForTimeout(500);await b.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-kamp.jpg'});
 // A second visit in the same tab goes straight to the camp.
 await b.p.goto(root+'/404.html');await b.p.goto(root+'/?proef=6');
 await b.p.waitForFunction(()=>document.body.dataset.plek==='kamp'||!document.getElementById('verder').hidden);
 assert.equal(await b.p.evaluate(()=>document.body.dataset.plek),'kamp','no entrance on return');
 assert.deepEqual(b.errors,[]);await b.ctx.close();

 // 3. It can be skipped, by touch and by keyboard.
 if(three){
  const c=await fresh(browser,settings);await c.p.goto(root+'/?proef=1');await c.p.locator('#verder').waitFor({state:'visible'});
  if(phone)await c.p.locator('#verder').tap();else await c.p.keyboard.press('Escape');
  await at(c.p,'kamp');await c.ctx.close();
 }

 // 4. Less motion, no JavaScript, no 3D, missing files: the same places, and the book, stay within reach.
 const d=await fresh(browser,{...settings,reducedMotion:'reduce'});
 await d.p.goto(root+'/?proef=1');await at(d.p,'kamp');assert(await d.p.locator('#verder').isHidden());await d.ctx.close();
 const e=await fresh(browser,{...settings,javaScriptEnabled:false});
 await e.p.goto(root+'/');await press(e.p,'#vlinders a[href="/verhalen/"]');await e.p.waitForURL(root+'/verhalen/');await e.ctx.close();
 for(const [what,prepare] of [['no 3D here',p=>p.addInitScript(()=>{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...r){return /webgl/.test(k)?null:g.call(this,k,...r);};})],['world files missing',p=>p.route(/\.glb$/,r=>r.abort())]]){
  const f=await fresh(browser,settings,prepare);await f.p.goto(root+'/?proef=6');await at(f.p,'kamp');assert.equal(await real(f.p),false,what+': pictures');await picture(f.p);
  await press(f.p,'[data-naar="boek"]');await at(f.p,'boek');
  await f.p.frameLocator('#boek iframe').locator('#readingNext').click();
  await f.p.frameLocator('#boek iframe').locator('#readingCount',{hasText:'2 / 6'}).waitFor();
  await f.ctx.close();
 }
 // 5. A finger on the things themselves, at 390 x 844: the book opens where it lies, the water beside it does nothing.
 if(three){
  const h=await fresh(browser,{viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});
  await h.p.goto(root+'/?proef=6');await at(h.p,'kamp');assert(await real(h.p),'the live scene');await h.p.waitForTimeout(1500);
  const finger=async(x,y)=>{assert.equal(await h.p.evaluate(([x,y])=>document.elementFromPoint(x,y).id,[x,y]),'wereld','the scene itself is touched at '+x+', '+y);await h.p.touchscreen.tap(x,y);};
  await finger(90,630);await h.p.waitForTimeout(2500);
  assert.deepEqual(await h.p.evaluate(()=>[document.body.dataset.plek,document.body.dataset.reis??'',location.hash]),['kamp','',''],'open water opens nothing');
  await finger(89,765);await at(h.p,'boek');
  await h.p.frameLocator('#boek iframe').locator('#readingNext').tap();
  await h.p.frameLocator('#boek iframe').locator('#readingCount',{hasText:'2 / 6'}).waitFor();
  await h.p.goBack();await at(h.p,'kamp');await h.p.waitForTimeout(1500);
  const spot=await h.p.locator('#vlinders [data-naar="wereld"]').evaluate(e=>{const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return {x,y,free:e.contains(document.elementFromPoint(x,y))};});
  assert(spot.free,'the closed book lets go of the scene');await h.p.touchscreen.tap(spot.x,spot.y);await at(h.p,'wereld');
  assert.deepEqual(h.errors,[]);await h.ctx.close();
  console.log('ENTRANCE_TOUCH '+n+': water 90,630 nothing; book 89,765 opens; butterfly after the book');
 }
 // 6. No graphics chip, and a browser that does not tell (WebKit never does): the frames show it, and pictures take over.
 const k=await fresh(browser,settings,phone?undefined:p=>p.addInitScript(()=>{const g=WebGL2RenderingContext.prototype.getParameter;WebGL2RenderingContext.prototype.getParameter=function(n){return n===37446?'Apple GPU':g.call(this,n);};}));
 k.p.setDefaultTimeout(60000);await k.p.goto(root+'/');
 const began=await k.p.waitForFunction(()=>document.getElementById('wereld').classList.contains('aan')&&performance.now()).then(h=>h.jsonValue());
 await k.p.waitForFunction(()=>document.getElementById('vlinders').classList.contains('plat'));await at(k.p,'kamp');await picture(k.p);
 const spent=Math.round((await k.p.evaluate(()=>performance.now())-began)/100)/10;
 await press(k.p,'[data-naar="wereld"]');await at(k.p,'wereld');
 assert.deepEqual(k.errors,[]);await k.ctx.close();
 console.log('ENTRANCE_SLOW '+n+': pictures '+spent+' s after the scene began');
 // For comparison: the entrance this one replaces.
 if(!process.env.SOUL_NO_BEFORE){const g=await fresh(browser,settings);await g.p.goto(old+'/');await g.p.waitForTimeout(600);await g.p.screenshot({type:'jpeg',quality:60,path:'entrance-frames/'+n+'-before.jpg'});await g.ctx.close();}
 await browser.close();
 console.log('ENTRANCE_VERIFIED '+n+': light on the camera, camp, return, skip, less motion, no script, no 3D, missing files');
}

// One sheet with the frames as the browsers showed them.
const review=await chromium.launch(),sheet=await review.newPage({viewport:{width:1540,height:600}});
let cells='';
for(const [n,t] of shown)cells+='<figure><img src="data:image/jpeg;base64,'+(await fs.readFile('entrance-frames/'+n+'-'+t+'.jpg')).toString('base64')+'"><figcaption>'+n+' '+t+' s</figcaption></figure>';
await sheet.setContent('<!doctype html><meta charset="utf-8"><style>body{margin:0;padding:12px;background:#04141c;color:#ecd5a4;font:13px system-ui;display:grid;grid-template-columns:repeat(6,1fr);gap:8px}figure{margin:0;text-align:center}img{width:100%;display:block}</style>'+cells);
await sheet.locator('img').evaluateAll(i=>Promise.all(i.map(x=>x.decode())));
await sheet.screenshot({path:'entrance-frames/intro-contact-sheet.jpg',type:'jpeg',quality:85,fullPage:true});
await review.close();

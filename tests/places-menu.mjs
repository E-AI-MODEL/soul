import assert from 'node:assert/strict';import path from 'node:path';import fs from 'node:fs/promises';import {createRequire} from 'node:module';import {serve} from '../world3d/test/server.mjs';
const req=process.env.PLAYWRIGHT_FROM?createRequire(process.env.PLAYWRIGHT_FROM):createRequire(import.meta.url);const {chromium,webkit}=req('playwright');const s=await serve(path.resolve(process.env.SITE??'dist'),0);
await fs.mkdir('reader-screenshots',{recursive:true});
try {for(const [name,engine]of [['chromium',chromium],['webkit',webkit]]){if(process.env.SOUL_ENGINES&&!process.env.SOUL_ENGINES.split(',').includes(name))continue;
 const b=await engine.launch(name==='chromium'&&process.env.CHROMIUM?{executablePath:process.env.CHROMIUM,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}:{}); 
 try {for(const flat of name==='chromium'?[true,false]:[true]){
 const p=await b.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1});p.setDefaultTimeout(60000);
 await p.addInitScript(flat=>{sessionStorage.setItem('soul-binnen-v2','1');if(flat){const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return /webgl/.test(k)?null:orig.call(this,k,...a)}}},flat);const errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(s.url+(flat?'/?proef=1#wereld':'/?proef=10#wereld'));const at=id=>p.waitForFunction(id=>document.body.dataset.plek===id&&!document.body.dataset.reis,id);await at('wereld');if(!flat)await p.waitForFunction(()=>document.querySelector('#wereld').classList.contains('aan')&&!document.querySelector('#vlinders').classList.contains('plat'));else assert(await p.locator('#vlinders').evaluate(e=>e.classList.contains('plat')));
 const btn=p.locator('#meer'),menu=p.locator('#plekken-menu');assert(await menu.isHidden());await btn.tap();assert(await menu.isVisible());assert.equal(await btn.getAttribute('aria-expanded'),'true');assert.equal(await p.locator('#plekken-links a').count(),20);
 assert(await p.locator('#plekken-links [data-naar="tualu"]').isVisible(),'last route can be scrolled into view');
 assert(await p.evaluate(()=>{const r=document.getElementById('plekken-menu').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight+1;}),'panel stays inside mobile viewport');
 await p.screenshot({path:`reader-screenshots/menu-${name}-${flat?'fallback':'3d'}.jpg`,type:'jpeg'});await p.keyboard.press('Escape');assert(await menu.isHidden());await at('wereld');await btn.tap();await p.locator('#plekken-sluit').tap();assert(await menu.isHidden());await btn.tap();await p.locator('#plekken-links [data-naar="kamp"]').tap();await at('kamp');assert(await menu.isHidden());
 await btn.tap();assert.equal(await p.locator('#plekken-links a').count(),20);await p.locator('#vlinder-wissel').tap();assert(await menu.isHidden());assert(await p.locator('#vlinders a:not([hidden])').count()<=3);await btn.tap();await p.locator('#plekken-links [data-naar="boek"]').tap();await at('boek');assert(await menu.isHidden());assert.deepEqual(errors,[]);
 console.log('PLACES_MENU',name,flat?'fallback':'real 3D','touch, 20/20 destinations, Escape, close, direct route and book pass');await p.close();
 }}finally{await b.close()}
}}finally{s.close()}

// Real reader routes with seven illustrated story spreads and unobtrusive page corners.
import assert from 'node:assert/strict';
import path from 'node:path';import fs from 'node:fs/promises';import {createRequire} from 'node:module';
import {serve} from '../world3d/test/server.mjs';
const require=process.env.PLAYWRIGHT_FROM?createRequire(process.env.PLAYWRIGHT_FROM):createRequire(import.meta.url);
const {chromium,webkit}=require('playwright');
const server=await serve(path.resolve('dist'),0);const out=path.resolve('book-story-screenshots');await fs.mkdir(out,{recursive:true});
const scenarios=[['desktop',1280,800,false],['phone',390,844,true],['smallphone',320,568,true]];
try{for(const[name,engine]of [['chromium',chromium],['webkit',webkit]]){
 if(process.env.SOUL_ENGINES&&!process.env.SOUL_ENGINES.split(',').includes(name))continue;
 const browser=await engine.launch(name==='chromium'&&process.env.CHROMIUM?{executablePath:process.env.CHROMIUM,args:['--no-sandbox']}:{});
 try{for(const[device,width,height,mobile]of scenarios){const p=await browser.newPage({viewport:{width,height},isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1,reducedMotion:'reduce'});const errors=[];p.on('pageerror',e=>errors.push(String(e)));await p.goto(server.url+'/verhalen/');
  const titles=[];for(let i=1;i<=7;i++){await p.waitForFunction(i=>document.querySelector('#readingCount').textContent===i+' / 7'&&!document.querySelector('.paper-leaf.is-turning'),i);await p.locator('#readingImage').evaluate(e=>e.decode());
   const check=await p.evaluate(()=>{const q=s=>document.querySelector(s),rect=s=>q(s).getBoundingClientRect();const a=rect('.reading-stage'),b=rect('.reading-copy'),t=rect('#readingText'),h=rect('#readingTitle'),n=rect('#readingNext');return {title:q('#readingTitle').textContent,words:q('#readingText').textContent.split(/\s+/).length,source:q('#readingImage').getAttribute('src'),contained:t.bottom<=b.bottom&&h.top>=b.top&&t.right<=b.right&&t.left>=b.left,artFit:getComputedStyle(q('#readingImage')).objectFit,corner:n.width>=44&&n.height>=44,buttonVisibleText:getComputedStyle(q('#readingNext')).color,legacy:!!q('.soul-header,.soul-footer,.reader-intro'),width:document.documentElement.scrollWidth,inner:innerWidth}});assert(check.contained,JSON.stringify(check));assert.equal(check.artFit,'contain');assert.equal(check.legacy,false);assert.equal(check.buttonVisibleText,'rgba(0, 0, 0, 0)');assert(check.corner);assert(check.words>=44);assert(check.width<=check.inner);titles.push(check.title);if(i===1||i===7)await p.screenshot({path:out+`/${name}-${device}-${i}.png`,fullPage:true});if(i<7)await p.locator('#readingNext').click();}
  assert.equal(new Set(titles).size,7);assert(await p.locator('#readingNext').isDisabled());await p.keyboard.press('ArrowLeft');await p.waitForFunction(()=>document.querySelector('#readingCount').textContent==='6 / 7');assert.deepEqual(errors,[]);console.log(name,device,'7 spreads, fit, corners, no legacy chrome, keyboard PASS');await p.close();}
 }finally{await browser.close()}
}}finally{server.close()}

"use strict";
const {chromium,webkit}=require('playwright');const cp=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),out=path.join(root,'book-browser-results');fs.mkdirSync(out,{recursive:true});
const server=cp.spawn('python3',['-m','http.server','8743','--directory',path.join(root,'dist'),'--bind','127.0.0.1'],{stdio:'ignore'});const url='http://127.0.0.1:8743/verhalen/';const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function inspect(p,index){await p.waitForFunction(i=>document.getElementById('readingCount')?.textContent===i+' / 7'&&!document.querySelector('.paper-leaf.is-turning'),index,{timeout:15000});assert.equal(await p.locator('#readingImage').evaluate(e=>e.complete&&e.naturalWidth>0&&getComputedStyle(e).objectFit==='contain'),true);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);}
async function idle(p,index){await inspect(p,index);const state=await p.evaluate(()=>{const leaf=document.getElementById("readingLeaf"),spread=document.getElementById("readingSpread");return {busy:spread.hasAttribute("aria-busy"),progress:leaf.hasAttribute("data-progress"),ratio:leaf.hasAttribute("data-drag-ratio"),visible:getComputedStyle(leaf).display!=="none"};});assert.deepEqual(state,{busy:false,progress:false,ratio:false,visible:false});}
// A full-page screenshot can temporarily resize the browser viewport. A held
// leaf now correctly cancels on resize, so capture the visible viewport instead.
async function shot(p,n){const holding=await p.locator('.paper-leaf.is-turning').count()>0;await p.screenshot({path:path.join(out,n+'.png'),fullPage:!holding});}
async function waitProgress(p,t){await p.waitForFunction(v=>Math.abs(Number(document.getElementById('readingLeaf').dataset.dragRatio)-v)<.04,t,{timeout:3000});return Number(await p.locator('#readingLeaf').getAttribute('data-progress'));}
async function cadence(p){await p.evaluate(()=>{const leaf=document.getElementById('readingLeaf');window.cadence=new Promise((resolve,reject)=>{let frames=[];const timer=setTimeout(()=>{ob.disconnect();reject(Error('cadence timeout '+JSON.stringify({frames:frames.length,visibility:document.visibilityState,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,turning:leaf.classList.contains('is-turning'),progress:leaf.dataset.progress,size:[leaf.width,leaf.height]})));},5000);const ob=new MutationObserver(()=>{const val=leaf.dataset.progress;if(val!==undefined)frames.push({t:performance.now(),progress:Number(val)});else if(frames.length){clearTimeout(timer);ob.disconnect();resolve(frames);}});ob.observe(leaf,{attributes:true,attributeFilter:['data-progress']});});window.cadence.catch(()=>{});});await p.getByRole('button',{name:'Volgende bladzijde'}).click();await inspect(p,2);const f=await p.evaluate(()=>window.cadence),g=f.slice(1).map((v,i)=>v.t-f[i].t).sort((a,b)=>a-b);assert.ok(new Set(f.filter(v=>v.progress>0&&v.progress<1).map(v=>v.progress)).size>=2);return {count:f.length,medianGapMs:g[Math.floor(g.length/2)],maxGapMs:g.at(-1),frames:f};}
async function scenario(engine,name,width,height,reduced=false){const b=await engine.launch({headless:true,...(name.startsWith('chromium')&&process.env.CHROMIUM?{executablePath:process.env.CHROMIUM,args:['--no-sandbox']}: {})}),p=await b.newPage({viewport:{width,height},deviceScaleFactor:1,hasTouch:width<500,isMobile:width<500,reducedMotion:reduced?'reduce':'no-preference'});try{const errors=[];p.on('pageerror',e=>errors.push(String(e)));await p.goto(url);await p.bringToFront();await inspect(p,1);await p.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));});if(!reduced){assert.equal(await p.evaluate(()=>document.visibilityState),'visible','cadence must run in a foreground page');const timing=await cadence(p);fs.writeFileSync(path.join(out,name+'-cadence.json'),JSON.stringify(timing,null,2));console.log(name+' cadence '+JSON.stringify({...timing,frames:undefined}));await p.reload();await inspect(p,1);}await shot(p,name+'-start');
const a=await p.locator('#readingSpread').boundingBox(),w=width<500?a.width:a.width/2,y=a.y+Math.min(a.height*.3,125),x=a.x+a.width*.88;
if(!reduced){await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x-w*.22,y,{steps:5});await waitProgress(p,.22);await shot(p,name+'-drag22');await p.mouse.move(x-w*.57,y,{steps:5});await waitProgress(p,.57);await shot(p,name+'-drag57');await p.mouse.move(x-w*.31,y,{steps:5});await waitProgress(p,.31);await shot(p,name+'-reverse31');if(width>500){await p.mouse.move(x-w*1.35,y,{steps:5});await waitProgress(p,1.35);await shot(p,name+"-backside135");}else{await p.mouse.move(x-w*.60,y,{steps:5});await waitProgress(p,.60);}await p.mouse.up();await inspect(p,2);await shot(p,name+'-settled');
// Mobile: Chromium injects actual emulated touch events; WebKit exposes no CDP
// touch stream in Playwright, so test its touch PointerEvent path explicitly.
if(width<500){
  const moveX=x-w*.44;
  if(name.startsWith('chromium')){
    const cdp=await p.context().newCDPSession(p);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-w*.18,y}]});await waitProgress(p,.18);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:moveX,y}]});await waitProgress(p,.44);await shot(p,name+'-touch44');
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await inspect(p,3);await cdp.detach();
  }else{
    const event=async(type,at)=>p.locator('#readingSpread').dispatchEvent(type,{pointerId:42,pointerType:'touch',isPrimary:true,button:0,buttons:type==='pointerup'?0:1,clientX:at,clientY:y});
    await event('pointerdown',x);await event('pointermove',x-w*.18);await waitProgress(p,.18);await event('pointermove',moveX);await waitProgress(p,.44);await shot(p,name+'-touch44');await event('pointerup',moveX);await inspect(p,3);
  }
  await p.keyboard.press('ArrowLeft');await inspect(p,2);
}
// Backward small slow gesture must return to the same page.
const x2=a.x+a.width*.12;await p.mouse.move(x2,y);await p.mouse.down();await p.mouse.move(x2+w*.16,y,{steps:4});await waitProgress(p,.16);await pause(150);await p.mouse.up();await inspect(p,2);
// Cancel a horizontal gesture, even if it has passed the commit threshold.
await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x-w*.55,y,{steps:5});await waitProgress(p,.55);await p.locator('#readingSpread').dispatchEvent('pointercancel',{pointerId:1,isPrimary:true});await p.mouse.up();await inspect(p,2);
// A real viewport resize during a held turn past its release threshold cancels
// the gesture, clears the canvas/aria-busy and leaves the current page unchanged.
await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x-w*.55,y,{steps:5});await waitProgress(p,.55);
await p.setViewportSize({width:width>500?390:460,height});await idle(p,2);await p.mouse.up();await p.setViewportSize({width,height});await idle(p,2);
// Exercise the real visibilitychange handler under a controlled hidden state.
// Headless engines do not reliably background tabs across platforms, so no claim
// is made of device-level tab switching; the browser DOM event and state are real.
const rect=await p.locator('#readingSpread').boundingBox(),hx=rect.x+rect.width*.88,hy=rect.y+Math.min(rect.height*.3,125),hw=width<500?rect.width:rect.width/2;
await p.mouse.move(hx,hy);await p.mouse.down();await p.mouse.move(hx-hw*.55,hy,{steps:5});await waitProgress(p,.55);
await p.evaluate(()=>{const original=Object.getOwnPropertyDescriptor(document,'hidden');Object.defineProperty(document,'hidden',{configurable:true,value:true});try{document.dispatchEvent(new Event('visibilitychange'));}finally{if(original)Object.defineProperty(document,'hidden',original);else delete document.hidden;}});await idle(p,2);await p.mouse.up();
// A subsequent ordinary turn verifies that the internal active flag was released.
await p.getByRole('button',{name:'Volgende bladzijde'}).click();await idle(p,3);await p.getByRole('button',{name:'Vorige bladzijde'}).click();await idle(p,2);
// Vertical scroll intent does not start a leaf.
await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x-4,y+60,{steps:5});assert.equal(await p.locator('#readingLeaf').getAttribute('data-progress'),null);await p.mouse.up();
await p.keyboard.press('ArrowLeft');await inspect(p,1);
}else{await p.getByRole('button',{name:'Volgende bladzijde'}).click();await inspect(p,2);assert.equal(await p.locator('#readingLeaf').getAttribute('data-progress'),null);await p.keyboard.press('ArrowLeft');await inspect(p,1);}
await p.evaluate(()=>{const n=document.getElementById('readingNext'),v=document.getElementById('readingPrev');n.click();n.click();n.click();v.click();});await inspect(p,3);await p.getByRole('button',{name:'Vorige bladzijde'}).click();await inspect(p,2);assert.deepEqual(errors,[]);console.log(name+' PASS');}catch(e){await shot(p,name+'-failure').catch(()=>{});throw e;}finally{await b.close();}}
(async()=>{try{for(let i=0;i<50;i++){try{if((await fetch(url)).ok)break;}catch{}await pause(100);}for(const [e,n] of [[chromium,'chromium'],[webkit,'webkit']]){if(process.env.SOUL_ENGINES&&!process.env.SOUL_ENGINES.split(',').includes(n))continue;await scenario(e,n+'-desktop',1366,900);await scenario(e,n+'-phone',390,844);await scenario(e,n+'-reduced',390,844,true);}}finally{server.kill();}})().catch(e=>{console.error(e);process.exit(1)});

"use strict";
// Real engine acceptance. Install the pinned Playwright from the workflow first.
const {chromium,webkit}=require("playwright");
const cp=require("node:child_process"), fs=require("node:fs"), path=require("node:path"), assert=require("node:assert/strict");
const root=path.resolve(__dirname,".."),out=path.join(root,"book-browser-results");
fs.mkdirSync(out,{recursive:true});
const server=cp.spawn("python3",["-m","http.server","8743","--directory",path.join(root,"dist"),"--bind","127.0.0.1"],{stdio:"ignore"});
const address="http://127.0.0.1:8743/verhalen/";
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function start() {
  for(let i=0;i<50;i++) {try{if((await fetch(address)).ok)return;}catch{}await pause(100);}
  throw Error("Local server did not start");
}
async function inspect(page,expected) {
  await page.waitForFunction(value=>document.getElementById("readingCount")?.textContent===value+" / 6" && !document.querySelector(".paper-leaf.is-turning"),expected,{timeout:15000});
  const state=await page.evaluate(()=>{
    const art=document.getElementById("readingArt"),image=document.getElementById("readingImage"),b=image.getBoundingClientRect(),r=art.getBoundingClientRect();
    return {imageReady:image.complete&&image.naturalWidth>0,fit:getComputedStyle(image).objectFit,
      visible:b.width>0&&b.height>0&&b.left>=r.left-.01&&b.right<=r.right+.01&&b.top>=r.top-.01&&b.bottom<=r.bottom+.01,
      noOverflow:document.documentElement.scrollWidth<=window.innerWidth,leafParts:document.querySelectorAll(".paper-leaf.is-turning").length};
  });
  assert.deepEqual(state,{imageReady:true,fit:"contain",visible:true,noOverflow:true,leafParts:0});
}
async function scenario(engine,name,viewport,reduced=false) {
  const b=await engine.launch({headless:true}); const p=await b.newPage({viewport,reducedMotion:reduced?"reduce":"no-preference",
    hasTouch:viewport.width<500,isMobile:viewport.width<500,deviceScaleFactor:1});
  console.log(name+": started");
  try {
  const errors=[]; p.on("pageerror",e=>errors.push(String(e)));
  await p.goto(address,{waitUntil:"load"});await inspect(p,1);
  if(!reduced) {
    // Separate production cadence run: no capture, canvas copy or PNG encode.
    await p.evaluate(()=>{
      const leaf=document.getElementById("readingLeaf");
      window.__bookCadence=new Promise((resolve,reject)=>{
        const frames=[];const timeout=setTimeout(()=>{observer.disconnect();reject(Error("Cadence probe timeout"));},5000);
        const observer=new MutationObserver(()=>{
          const val=leaf.dataset.progress;
          if(val!==undefined)frames.push({t:performance.now(),progress:Number(val)});
          else if(frames.length){clearTimeout(timeout);observer.disconnect();resolve(frames);}
        });
        observer.observe(leaf,{attributes:true,attributeFilter:["data-progress"]});
      });window.__bookCadence.catch(()=>{});
    });
    await p.getByRole("button",{name:"Volgende bladzijde"}).click();
    await inspect(p,2);
    const frames=await p.evaluate(()=>window.__bookCadence);
    const distinct=frames.filter(f=>f.progress>0&&f.progress<1);
    assert.ok(new Set(distinct.map(f=>f.progress)).size>=2,"Fewer than two actual production intermediate frames");
    const gaps=frames.slice(1).map((f,i)=>f.t-frames[i].t).sort((a,b)=>a-b);
    const timing={frames,intermediate:distinct.length,medianGapMs:gaps[Math.floor(gaps.length/2)]??0,maxGapMs:gaps.at(-1)??0,
      durationMs:frames.at(-1).t-frames[0].t};
    fs.writeFileSync(path.join(out,name+"-production-cadence.json"),JSON.stringify(timing,null,2));
    console.log(name+": production cadence "+JSON.stringify({...timing,frames:undefined}));
    // Fresh document so adaptive low-motion state from the independent probe
    // cannot influence the screenshot scenario.
    await p.reload({waitUntil:"load"});await inspect(p,1);
  }
  await p.screenshot({path:path.join(out,name+"-01-start.png"),fullPage:true});
  if(!reduced) {
    // Arm an in-page observer before user input. This cannot miss the short
    // animation due to WebKit command latency or full-page screenshot resizing.
    await p.evaluate(()=>{
      const leaf=document.getElementById("readingLeaf"),stage=document.getElementById("readingArt"),image=document.getElementById("readingImage");
      window.__bookFrames=new Promise((resolve,reject)=>{
        const samples=[];let next=.18;
        const timeout=setTimeout(()=>{observer.disconnect();reject(Error("Missed motion frames: "+samples.map(s=>s.progress).join(",")));},5000);
        const observer=new MutationObserver(()=>{
          try{
            const t=Number(leaf.dataset.progress);
            if(!Number.isFinite(t)||t<next||!leaf.classList.contains("is-turning")||!image.complete||!image.naturalWidth)return;
            const r=stage.getBoundingClientRect(),b=image.getBoundingClientRect(),s=Math.min(b.width/image.naturalWidth,b.height/image.naturalHeight);
            const canvas=document.createElement("canvas");canvas.width=leaf.width;canvas.height=leaf.height;
            const ctx=canvas.getContext("2d");ctx.scale(canvas.width/r.width,canvas.height/r.height);
            ctx.fillStyle="#f5e7cc";ctx.fillRect(0,0,r.width,r.height);
            ctx.drawImage(image,b.left-r.left+(b.width-image.naturalWidth*s)/2,b.top-r.top+(b.height-image.naturalHeight*s)/2,image.naturalWidth*s,image.naturalHeight*s);
            ctx.drawImage(leaf,0,0,r.width,r.height);
            samples.push({progress:t,segments:Number(leaf.dataset.segmentCount),canvas});
            next=.39;
            if(samples.length===2){clearTimeout(timeout);observer.disconnect();resolve(samples);}
          }catch(e){clearTimeout(timeout);observer.disconnect();reject(e);}
        });
        observer.observe(leaf,{attributes:true,attributeFilter:["data-progress"]});
      });
      window.__bookFrames.catch(()=>{});
    });
  }
  await p.getByRole("button",{name:"Volgende bladzijde"}).click();
  if(!reduced) {
    // Finish the user-visible turn first, then encode retained canvases. No
    // synchronous PNG work is allowed during animation.
    await inspect(p,2);
    const samples=await p.evaluate(async()=>{const data=await window.__bookFrames;return data.map(({canvas,...meta})=>({...meta,frame:canvas.toDataURL("image/png")}));});
    assert.equal(samples.length,2);
    for(let i=0;i<samples.length;i++){
      assert.ok(samples[i].segments>=32 && samples[i].progress<.85);
      fs.writeFileSync(path.join(out,name+"-exact-turn-"+i+".png"),Buffer.from(samples[i].frame.split(",")[1],"base64"));
    }
    console.log(name+": exact render progress "+samples.map(s=>s.progress).join(", "));
    await p.screenshot({path:path.join(out,name+"-02-turn.png"),fullPage:true});
  } else {
    assert.equal(await p.locator(".paper-leaf").evaluate(e=>getComputedStyle(e).display),"none");
  }
  await inspect(p,2);
  await p.screenshot({path:path.join(out,name+"-03-settled.png"),fullPage:true});
  // Real click, then keyboard; these work without tapping tiny hit areas.
  await p.getByRole("button",{name:"Vorige bladzijde"}).click();await inspect(p,1);
  assert.equal(await p.getByRole("button",{name:"Vorige bladzijde"}).isDisabled(),true);
  await p.keyboard.press("ArrowRight");await inspect(p,2);
  // Synchronous rapid intents while the first animation is still pending.
  await p.evaluate(()=>{const n=document.getElementById("readingNext"),v=document.getElementById("readingPrev"); n.click();n.click();n.click();v.click();});
  await inspect(p,4);
  // Horizontal pointer gesture on the image; no content crop.
  await p.locator("#readingArt").scrollIntoViewIfNeeded();
  const a=await p.locator("#readingArt").boundingBox(),y=a.y+a.height*.5;
  await p.mouse.move(a.x+a.width*.75,y);await p.mouse.down();await p.mouse.move(a.x+a.width*.25,y,{steps:8});await p.mouse.up();
  await inspect(p,5);
  // A vertical movement or tap must not turn.
  await p.mouse.move(a.x+a.width*.5,y);await p.mouse.down();await p.mouse.move(a.x+a.width*.5,y+65,{steps:6});await p.mouse.up();
  await pause(100);await inspect(p,5);
  await p.getByRole("button",{name:"Volgende bladzijde"}).click();await inspect(p,6);
  assert.equal(await p.getByRole("button",{name:"Volgende bladzijde"}).isDisabled(),true);
  await p.screenshot({path:path.join(out,name+"-04-last.png"),fullPage:true});
  assert.deepEqual(errors,[]);
  console.log(name+": PASS (buttons, keyboard, rapid intent, horizontal pointer gesture, bounds, geometry, aspect and overflow)");
  } catch(e) {
    console.error(name+": FAIL",e);
    await p.screenshot({path:path.join(out,name+"-failure.png"),fullPage:true,timeout:5000}).catch(()=>{});
    throw e;
  } finally { await b.close(); }
}
(async()=>{try{
  await start();
  for(const [engine,n] of [[chromium,"chromium"],[webkit,"webkit"]]) {
    await scenario(engine,n+"-desktop",{width:1366,height:900});
    await scenario(engine,n+"-phone",{width:390,height:844});
    await scenario(engine,n+"-reduced",{width:390,height:844},true);
  }
}finally{server.kill();}})().catch(e=>{console.error(e);process.exit(1);});

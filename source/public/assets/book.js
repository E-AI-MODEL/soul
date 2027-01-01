"use strict";
(() => {
  const PAGES = [
    ["campfire","Rond het vuur","Verschillende dieren zitten dicht bij elkaar, onder de sterren. Welke dieren herken je?","Dieren rond een kampvuur onder de sterren"],
    ["water","Een onverwachte ontmoeting","Boven het water verschijnt iets bijzonders. Kijk goed naar Lio en het blauwe licht.","Lio kijkt naar een blauw licht boven het water"],
    ["lionstars","Onder de sterren","Samen kijken ze naar de nachtelijke hemel.","Lio en een grote leeuw kijken naar de sterren"],
    ["allfour","De vier vrienden","In de grot schitteren lichtjes rond het water. Stoffel, Otis, Uliya en Lio zijn samen.","De vier vrienden in een grot met fonkelend licht"],
    ["camp","Kamp Otterstroom","Otis springt het water in. Zijn vrienden kijken vanaf het platform.","Otis en zijn vrienden bij de watervallen"],
    ["owlscene","In de boom","Tussen de takken, bloemen en garen is er tijd om even samen te zijn.","Uliya tussen de takken en bloemen"]
  ];
  const clamp = (x,lo,hi) => Math.max(lo,Math.min(hi,x));
  const ease = t => t*t*(3-2*t);
  const advanceElapsed=(elapsed,delta,duration=650)=>Math.min(duration,elapsed+clamp(delta,0,95));
  // A queued intent, not an overlapping stack of leaves. It can reverse safely.
  class PageQueue {
    constructor(count) { this.count=count; this.index=0; this.desired=0; }
    add(delta) { this.desired=clamp(this.desired+delta,0,this.count-1); }
    next() { return this.index+Math.sign(this.desired-this.index); }
    commit(i) { if(Math.abs(i-this.index)>1 || i<0 || i>=this.count) throw new RangeError("Non-adjacent page"); this.index=i; }
    reset() { this.desired=this.index; }
  }

  // Chain the midpoints of equal-width strips along a flexible, cylindrical leaf.
  // Cumulative x/z keeps neighbours attached; direction mirrors the same paper geometry.
  function curveSheet(width, count, progress, direction=1) {
    const t=Math.pow(ease(clamp(progress,0,1)),1.28), bend=.95*Math.sin(Math.PI*t), step=width/count;
    const pieces=[]; let x=direction===1?0:width,z=0;
    for(let i=0;i<count;i++) {
      const along=(i+.5)/count;
      const theta=Math.PI*t+bend*(along-.25);
      const dx=direction*step*Math.cos(theta),dz=step*Math.sin(theta);
      pieces.push({x:x+dx/2,z:z+dz/2,angle:-direction*theta,shade:clamp(.19*(1-Math.abs(Math.cos(theta)))+.08*along*Math.sin(Math.PI*t),0,.29),sourceIndex:direction===1?i:count-1-i,step});
      x+=dx; z+=dz;
    }
    return pieces;
  }

  function projectSheet(width,height,count,progress,direction=1) {
    const distance=2.6*width,cx=width/2,cy=height/2;
    const project=(x,y,z)=>{const k=distance/(distance-z);return [cx+(x-cx)*k,cy+(y-cy)*k];};
    return curveSheet(width,count,progress,direction).map(s=>{
      const dx=s.step*.5*Math.cos(s.angle),dz=-s.step*.5*Math.sin(s.angle);
      const points=[project(s.x-dx,0,s.z-dz),project(s.x+dx,0,s.z+dz),project(s.x+dx,height,s.z+dz),project(s.x-dx,height,s.z-dz)];
      return {...s,points,front:points[1][0]>points[0][0]};
    }).sort((a,b)=>a.z-b.z);
  }
  // Every output column is owned by one depth-sorted physical panel.
  // Single-pass rasterization replaces anti-aliased polygon edges: no strip
  // gaps, no double translucent shading at a shared edge. Use logical pixel
  // density only while turning; the resting print remains its original art.
  function rasterLeaf(panels,width,height,texture,frame) {
    const {width:tw,height:th,data:tex}=texture,{width:fw,height:fh,data:out}=frame;
    out.fill(0);
    const xScale=fw/width,yScale=fh/height,columns=new Array(fw);
    for(const panel of panels) {
      const [a,b,c,d]=panel.points,span=b[0]-a[0];
      if(Math.abs(span)<1e-8)continue;
      const lo=Math.max(0,Math.ceil(Math.min(a[0],b[0])*xScale-.5));
      const hi=Math.min(fw-1,Math.floor(Math.max(a[0],b[0])*xScale-.5));
      for(let x=lo;x<=hi;x++) {
        const t=clamp(((x+.5)/xScale-a[0])/span,0,1);
        const top=(a[1]+(b[1]-a[1])*t)*yScale,bot=(d[1]+(c[1]-d[1])*t)*yScale;
        if(bot<=top)continue;
        const srcX=clamp((panel.sourceIndex+t)*panel.step/width*tw-.5,0,tw-1),sx=Math.floor(srcX),mix=srcX-sx;
        columns[x]={top,bot,sx,mix,front:panel.front,shade:panel.shade};
      }
    }
    for(let x=0;x<fw;x++) {
      const col=columns[x];if(!col)continue;
      const {top,bot,sx,mix,front,shade}=col,ys=Math.max(0,Math.ceil(top-.5)),ye=Math.min(fh-1,Math.floor(bot-.5));
      const step=th/(bot-top),gain=1-shade*.75,rr=72*(1-gain),gg=40*(1-gain),bb=18*(1-gain);
      let sourceY=(ys+.5-top)*step-.5;
      for(let y=ys;y<=ye;y++,sourceY+=step) {
        const k=(y*fw+x)*4;let r,g,b;
        if(front) {
          const sy=clamp(Math.round(sourceY),0,th-1),j=(sy*tw+sx)*4,l=sx+1<tw?j+4:j;
          r=tex[j]+(tex[l]-tex[j])*mix;g=tex[j+1]+(tex[l+1]-tex[j+1])*mix;b=tex[j+2]+(tex[l+2]-tex[j+2])*mix;
        } else {
          const t=clamp((y+.5-top)/(bot-top),0,1);r=250-18*t;g=236-20*t;b=210-28*t;
        }
        out[k]=r*gain+rr;out[k+1]=g*gain+gg;out[k+2]=b*gain+bb;out[k+3]=255;
      }
    }
    return out;
  }
  function contain(w,h,sw,sh) {
    const scale=Math.min(w/sw,h/sh);
    return {width:sw*scale,height:sh*scale,x:(w-sw*scale)/2,y:(h-sh*scale)/2};
  }
  function swipeDirection(dx,dy) { return Math.abs(dx)>=42 && Math.abs(dx)>Math.abs(dy)*1.3 ? (dx<0?1:-1) : 0; }

  if(typeof module!=="undefined" && module.exports) {
    module.exports={PageQueue,curveSheet,projectSheet,rasterLeaf,advanceElapsed,contain,swipeDirection,PAGES};
    return;
  }
  const $=id=>document.getElementById(id);
  const stage=$("readingArt");
  if(!stage) return;
  const image=$("readingImage"),leaf=$("readingLeaf"),title=$("readingTitle"),copy=$("readingText");
  const prev=$("readingPrev"),next=$("readingNext"),count=$("readingCount"),status=$("readingStatus"),progress=$("readingProgress");
  const shadow=stage.querySelector(".reading-shadow");
  const reduced=matchMedia("(prefers-reduced-motion: reduce)");
  const queue=new PageQueue(PAGES.length), cache=new Map();
  let active=false, finishTurn=null, pointer=null, slowDevice=false;
  const srcFor=i=>"/assets/"+PAGES[i][0]+".webp";

  function fetchImage(i) {
    if(i<0||i>=PAGES.length) return Promise.resolve(null);
    if(cache.has(i)) return cache.get(i);
    const p=new Promise((resolve,reject)=>{
      const img=new Image();
      const timer=setTimeout(()=>reject(new Error("Kijkplaat laden duurt te lang")),12000);
      img.onload=()=>{const ready=()=>{clearTimeout(timer);resolve(img);};if(img.decode)img.decode().then(ready,ready);else ready();};
      img.onerror=()=>{clearTimeout(timer);reject(new Error("Kijkplaat niet beschikbaar"));};
      img.src=srcFor(i);
    });
    cache.set(i,p);
    p.catch(()=>cache.delete(i));
    return p;
  }
  function prefetchAround(i) {
    for(const j of [i-1,i+1]) if(j>=0&&j<PAGES.length) fetchImage(j).catch(()=>{});
  }
  function controls() { prev.disabled=queue.desired===0; next.disabled=queue.desired===PAGES.length-1; }
  function showCopy(i,announce=true) {
    const p=PAGES[i]; image.alt=p[3]; title.textContent=p[1]; copy.textContent=p[2];
    count.textContent=(i+1)+" / "+PAGES.length;
    progress.style.width=((i+1)/PAGES.length*100)+"%";
    if(announce) status.textContent="Bladzijde "+(i+1)+" van "+PAGES.length+": "+p[1];
    controls();
  }
  function request(delta) { queue.add(delta); controls(); pump(); }
  function applyImage(i) { image.src=srcFor(i); image.alt=PAGES[i][3]; }

  function animateLeaf(oldImage,newIndex,direction) {
    if(reduced.matches || document.hidden || slowDevice) { applyImage(newIndex); return Promise.resolve(); }
    const rect=stage.getBoundingClientRect(),slot=image.getBoundingClientRect(),w=rect.width,h=rect.height;
    if(w<30||h<30) { applyImage(newIndex); return Promise.resolve(); }
    // Fit the printed image within the exact DOM image slot, including any margins.
    const fit=contain(slot.width,slot.height,oldImage.naturalWidth,oldImage.naturalHeight);
    const fitX=slot.left-rect.left+fit.x,fitY=slot.top-rect.top+fit.y;
    const n=clamp(Math.round(w/14),32,64),dpr=Math.min(window.devicePixelRatio||1,1.5,Math.sqrt(225000/(w*h)));
    const ctx=leaf.getContext("2d");
    if(!ctx){applyImage(newIndex);return Promise.resolve();}
    leaf.width=Math.round(w*dpr); leaf.height=Math.round(h*dpr);
    const texture=document.createElement("canvas");texture.width=leaf.width;texture.height=leaf.height;
    const tex=texture.getContext("2d",{willReadFrequently:true});tex.setTransform(texture.width/w,0,0,texture.height/h,0,0);
    tex.fillStyle="#f5e7cc";tex.fillRect(0,0,w,h);tex.drawImage(oldImage,fitX,fitY,fit.width,fit.height);
    const pixels=tex.getImageData(0,0,texture.width,texture.height),frameData=ctx.createImageData(leaf.width,leaf.height);
    leaf.classList.add("is-turning");leaf.dataset.segmentCount=String(n);
    shadow.classList.toggle("back",direction<0);
    return new Promise(resolve=>{
      let done=false, frame=0,timer=0,previous=null,elapsed=0,slowFrames=0;
      function finish() {
        if(done) return;done=true;
        cancelAnimationFrame(frame);clearTimeout(timer);
        leaf.classList.remove("is-turning");ctx.clearRect(0,0,leaf.width,leaf.height);delete leaf.dataset.progress;shadow.style.opacity="0";
        finishTurn=null;resolve();
      }
      function paint(t) {
        rasterLeaf(projectSheet(w,h,n,t,direction),w,h,pixels,frameData);
        ctx.putImageData(frameData,0,0);
        leaf.dataset.progress=t.toFixed(4);
        shadow.style.opacity=String(.72*Math.sin(Math.PI*t));
      }
      function tick(now) {
        const delta=previous===null?0:now-previous;previous=now;
        // A throttled frame must not jump over the folded sheet. Bound each
        // visible phase step and skip later animation if this device is slow.
        if(delta>120&&++slowFrames>=2)slowDevice=true;
        elapsed=advanceElapsed(elapsed,delta);
        const t=elapsed/650;paint(t);
        if(t===1)finish();else frame=requestAnimationFrame(tick);
      }
      finishTurn=finish;paint(0);
      // The next image is already decoded and sits beneath the physical leaf.
      applyImage(newIndex);
      frame=requestAnimationFrame(tick);
      timer=setTimeout(finish,1800);
    });
  }
  async function pump() {
    if(active || queue.index===queue.desired) return;
    active=true;
    const from=queue.index, target=queue.next();
    try {
      const [oldImage]=await Promise.all([fetchImage(from),fetchImage(target)]);
      // Intent changed while loading. Do not execute an obsolete turn.
      if(queue.index!==queue.desired && queue.next()===target) {
        await animateLeaf(oldImage,target,Math.sign(target-from));
        queue.commit(target); showCopy(target); prefetchAround(target);
      }
    } catch(e) {
      queue.reset();applyImage(queue.index);showCopy(queue.index,false);
      status.textContent="Deze bladzijde kon niet worden geladen. Probeer het nog een keer.";
    } finally { active=false;controls();if(queue.desired!==queue.index)pump(); }
  }
  prev.addEventListener("click",()=>request(-1));next.addEventListener("click",()=>request(1));
  stage.addEventListener("pointerdown",e=>{
    if(!e.isPrimary||e.button!==0) return;
    pointer={id:e.pointerId,x:e.clientX,y:e.clientY};
    try {stage.setPointerCapture(e.pointerId);} catch {}
  });
  stage.addEventListener("pointerup",e=>{
    if(!pointer||pointer.id!==e.pointerId)return;
    const delta=swipeDirection(e.clientX-pointer.x,e.clientY-pointer.y);pointer=null;
    if(delta)request(delta);
  });
  stage.addEventListener("pointercancel",()=>{pointer=null;});
  stage.addEventListener("lostpointercapture",()=>{pointer=null;});
  document.addEventListener("keydown",e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||e.defaultPrevented) return;
    if(!["ArrowLeft","ArrowRight"].includes(e.key))return;
    if(e.target.closest?.("input,textarea,select,[contenteditable=true],.nav,.menu"))return;
    e.preventDefault();request(e.key==="ArrowLeft"?-1:1);
  });
  function settle() { if(finishTurn)finishTurn(); }
  window.addEventListener("resize",settle,{passive:true});
  document.addEventListener("visibilitychange",()=>{if(document.hidden)settle();});
  if(reduced.addEventListener)reduced.addEventListener("change",()=>{if(reduced.matches)settle();});
  showCopy(0,false);prefetchAround(0);
})();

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
    const t=ease(clamp(progress,0,1)), bend=.95*Math.sin(Math.PI*t), step=width/count;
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

  function contain(w,h,sw,sh) {
    const scale=Math.min(w/sw,h/sh);
    return {width:sw*scale,height:sh*scale,x:(w-sw*scale)/2,y:(h-sh*scale)/2};
  }
  function swipeDirection(dx,dy) { return Math.abs(dx)>=42 && Math.abs(dx)>Math.abs(dy)*1.3 ? (dx<0?1:-1) : 0; }

  if(typeof module!=="undefined" && module.exports) {
    module.exports={PageQueue,curveSheet,contain,swipeDirection,PAGES};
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
  let active=false, finishTurn=null, pointer=null;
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
    if(reduced.matches || document.hidden) { applyImage(newIndex); return Promise.resolve(); }
    const rect=stage.getBoundingClientRect(),slot=image.getBoundingClientRect(),w=rect.width,h=rect.height;
    if(w<30||h<30) { applyImage(newIndex); return Promise.resolve(); }
    // Fit the printed image within the exact DOM image slot, including any margins.
    const fit=contain(slot.width,slot.height,oldImage.naturalWidth,oldImage.naturalHeight);
    const fitX=slot.left-rect.left+fit.x,fitY=slot.top-rect.top+fit.y;
    const n=clamp(Math.round(w/18),24,52),step=w/n,texture=oldImage.src;
    const strips=[];
    const frag=document.createDocumentFragment();
    for(let i=0;i<n;i++) {
      const strip=document.createElement("span"),front=document.createElement("span"),back=document.createElement("span");
      strip.className="paper-strip";front.className="paper-face paper-front";back.className="paper-face paper-back";
      const sourceIndex=direction===1?i:n-1-i; const x0=sourceIndex*step;
      strip.style.width=(step+.15)+"px";
      front.style.backgroundImage='url("'+texture+'")';
      front.style.backgroundSize=fit.width+"px "+fit.height+"px";
      front.style.backgroundPosition=(fitX-x0)+"px "+fitY+"px";
      strip.append(front,back);frag.append(strip);strips.push(strip);
    }
    leaf.append(frag);leaf.classList.add("is-turning");shadow.classList.toggle("back",direction<0);
    return new Promise(resolve=>{
      let done=false, frame=0,timer=0,start=null;
      function finish() {
        if(done) return;done=true;
        cancelAnimationFrame(frame);clearTimeout(timer);
        leaf.classList.remove("is-turning");leaf.replaceChildren();shadow.style.opacity="0";
        finishTurn=null;resolve();
      }
      function paint(t) {
        const pieces=curveSheet(w,n,t,direction);
        for(let i=0;i<n;i++) {
          const s=pieces[i], strip=strips[i];
          strip.style.transform="translate3d("+(s.x-step/2)+"px,0,"+s.z+"px) rotateY("+s.angle+"rad)";
          strip.style.setProperty("--strip-shade",s.shade.toFixed(3));
        }
        shadow.style.opacity=String(.72*Math.sin(Math.PI*t));
      }
      function tick(now) {
        if(start===null)start=now;
        const t=Math.min(1,(now-start)/650);
        paint(t);
        if(t===1)finish();else frame=requestAnimationFrame(tick);
      }
      finishTurn=finish;paint(0);
      // The next image is already decoded and sits beneath the physical leaf.
      applyImage(newIndex);
      frame=requestAnimationFrame(tick);
      timer=setTimeout(finish,850);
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

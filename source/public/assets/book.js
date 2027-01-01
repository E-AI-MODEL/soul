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

  function projectSheet(width,height,count,progress,direction=1) {
    const distance=2.6*width,cx=width/2,cy=height/2;
    const project=(x,y,z)=>{const k=distance/(distance-z);return [cx+(x-cx)*k,cy+(y-cy)*k];};
    return curveSheet(width,count,progress,direction).map(s=>{
      const dx=s.step*.5*Math.cos(s.angle),dz=-s.step*.5*Math.sin(s.angle);
      const points=[project(s.x-dx,0,s.z-dz),project(s.x+dx,0,s.z+dz),project(s.x+dx,height,s.z+dz),project(s.x-dx,height,s.z-dz)];
      return {...s,points,front:points[1][0]>points[0][0]};
    }).sort((a,b)=>a.z-b.z);
  }
  // Affine texture warp per triangle, with very small anti-alias overlap.
  function texturedTriangle(ctx,texture,source,dest,x0,x1,w,h) {
    const [s0,s1,s2]=source,[d0,d1,d2]=dest;
    const u=s1[0]-s0[0],v=s1[1]-s0[1],q=s2[0]-s0[0],r=s2[1]-s0[1];
    const det=u*r-v*q;if(Math.abs(det)<1e-8)return;
    const a=((d1[0]-d0[0])*r-(d2[0]-d0[0])*v)/det;
    const c=((d2[0]-d0[0])*u-(d1[0]-d0[0])*q)/det;
    const b=((d1[1]-d0[1])*r-(d2[1]-d0[1])*v)/det;
    const d=((d2[1]-d0[1])*u-(d1[1]-d0[1])*q)/det;
    const e=d0[0]-a*s0[0]-c*s0[1],f=d0[1]-b*s0[0]-d*s0[1];
    if(Math.abs(a*d-b*c)<1e-5)return;
    const mx=(d0[0]+d1[0]+d2[0])/3,my=(d0[1]+d1[1]+d2[1])/3;
    ctx.save();ctx.beginPath();
    dest.forEach(([x,y],j)=>{const length=Math.hypot(x-mx,y-my)||1;
      const xx=x+(x-mx)*.72/length,yy=y+(y-my)*.72/length;
      if(j===0)ctx.moveTo(xx,yy);else ctx.lineTo(xx,yy);});
    ctx.closePath();ctx.clip();ctx.transform(a,b,c,d,e,f);
    const lo=Math.max(0,x0-1),hi=Math.min(w,x1+1);
    ctx.drawImage(texture,lo/w*texture.width,0,(hi-lo)/w*texture.width,texture.height,lo,0,hi-lo,h);
    ctx.restore();
  }
  function contain(w,h,sw,sh) {
    const scale=Math.min(w/sw,h/sh);
    return {width:sw*scale,height:sh*scale,x:(w-sw*scale)/2,y:(h-sh*scale)/2};
  }
  function swipeDirection(dx,dy) { return Math.abs(dx)>=42 && Math.abs(dx)>Math.abs(dy)*1.3 ? (dx<0?1:-1) : 0; }

  if(typeof module!=="undefined" && module.exports) {
    module.exports={PageQueue,curveSheet,projectSheet,contain,swipeDirection,PAGES};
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
    const n=clamp(Math.round(w/14),32,64),step=w/n,dpr=Math.min(window.devicePixelRatio||1,2);
    const ctx=leaf.getContext("2d");
    if(!ctx){applyImage(newIndex);return Promise.resolve();}
    leaf.width=Math.round(w*dpr); leaf.height=Math.round(h*dpr);
    const texture=document.createElement("canvas");texture.width=leaf.width;texture.height=leaf.height;
    const tex=texture.getContext("2d");tex.setTransform(dpr,0,0,dpr,0,0);
    tex.fillStyle="#f5e7cc";tex.fillRect(0,0,w,h);tex.drawImage(oldImage,fitX,fitY,fit.width,fit.height);
    leaf.classList.add("is-turning");leaf.dataset.segmentCount=String(n);
    shadow.classList.toggle("back",direction<0);
    return new Promise(resolve=>{
      let done=false, frame=0,timer=0,start=null;
      function finish() {
        if(done) return;done=true;
        cancelAnimationFrame(frame);clearTimeout(timer);
        leaf.classList.remove("is-turning");ctx.clearRect(0,0,leaf.width,leaf.height);delete leaf.dataset.progress;shadow.style.opacity="0";
        finishTurn=null;resolve();
      }
      function paint(t) {
        ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
        ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality="high";
        const panels=projectSheet(w,h,n,t,direction);
        for(const s of panels) {
          const points=s.points,x0=s.sourceIndex*step,x1=x0+step;
          const [,b,c]=points, [a,,,d]=points;
          if(Math.abs(b[0]-a[0])<.08)continue;
          if(s.front) {
            texturedTriangle(ctx,texture,[[x0,0],[x1,0],[x0,h]],[a,b,d],x0,x1,w,h);
            texturedTriangle(ctx,texture,[[x1,0],[x1,h],[x0,h]],[b,c,d],x0,x1,w,h);
          }
          // Opaque reverse and the same lighting on each curved panel. Two
          // triangles sample one print; no CSS backface/strip stacking quirks.
          ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();
          if(!s.front) {const g=ctx.createLinearGradient(0,0,0,h);g.addColorStop(0,"#faecd2");g.addColorStop(1,"#e8d2ac");ctx.fillStyle=g;ctx.fill();ctx.strokeStyle=g;ctx.lineWidth=1.5;ctx.stroke();}
          ctx.fillStyle="rgba(72,40,18,"+s.shade.toFixed(3)+")";ctx.fill();if(!s.front){ctx.strokeStyle=ctx.fillStyle;ctx.lineWidth=1.2;ctx.stroke();}
        }
        leaf.dataset.progress=t.toFixed(4);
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

"use strict";
(() => {
  const PAGES = [
    [
      "campfire",
      "Een licht in de nacht",
      "Het vuur knisperde. Lio schoof wat dichter naar de dieren toe. Iemand vertelde dat er die nacht een blauw licht over de rivier danste. Lio wilde het graag zien. Hij keek op naar de sterren en toen naar het donkere pad. “Ik ben zo terug,” fluisterde hij.",
      "Dieren rond een kampvuur onder de sterren"
    ],
    [
      "water",
      "Aan de waterkant",
      "Aan de rivier lichtte het water ineens op. Uit de golven verhief zich een schitterende blauwe gestalte. Lio deed een stap achteruit. Het dier naast hem stak nieuwsgierig een poot uit. Het licht danste verder, zonder hen kwaad te doen. Lio haalde diep adem. Misschien hoefde hij niet voor alles wat hij niet kende bang te zijn.",
      "Lio en een dier ontmoeten een blauwe gestalte boven het water"
    ],
    [
      "lionstars",
      "Een nacht vol sterren",
      "Boven de vlakte zaten Lio en een grote leeuw onder de sterren. “Ik wilde het licht meenemen,” zei Lio zacht. De leeuw wees met zijn blik naar de hemel. Daar fonkelden duizenden lichtjes. Lio dacht aan zijn vrienden. Misschien was het veel mooier om het wonder samen te zien dan het helemaal voor zichzelf te houden.",
      "Lio zit naast een grote leeuw onder de sterren"
    ],
    [
      "allfour",
      "Samen verder",
      "De volgende keer ging Lio niet alleen. Stoffel, Otis en Uliya gingen met hem mee. In een grot glinsterde het water en wachtte een bijzonder gevleugeld wezen. Stoffel keek naar zijn schild. Uliya luisterde. Otis zag iets bewegen in het water. En Lio? Die durfde als eerste dichterbij te komen.",
      "De vier vrienden bij een gevleugeld wezen in een grot met fonkelend water"
    ],
    [
      "camp",
      "Een sprong vol moed",
      "Bij Kamp Otterstroom plonsde Otis met een grote boog in het water. Lio en Uliya juichten vanaf het houten platform. Tussen de spetters vielen kleine regenbogen. Geen magisch licht deze keer, maar zonnestralen! Lio lachte. Wie had gedacht dat water zoveel geheimen kon bewaren? Zijn zoektocht was nog lang niet voorbij.",
      "Otis duikt in het water terwijl Lio en Uliya op het platform kijken"
    ],
    [
      "owlscene",
      "Even stil",
      "Onder de takken van de grote spar nestelde Uliya zich tussen de zachte kussens. Naast haar zat een uil die al veel nachten had meegemaakt. Terwijl Uliya het avontuur vertelde, ritselden de bladeren. Ze ontdekte dat zelfs een heel zacht geluid iets bijzonders kan zijn, als je maar even de tijd neemt om te luisteren.",
      "Uliya zit met een andere uil tussen takken, bloemen en kussens"
    ],
    [
      "reader/four-friends-landscape-1536",
      "Voor iedereen",
      "Die avond kwamen de vier vrienden weer bij elkaar. Onder hun poten glansde het water en tussen de bloemen fladderde een gouden vlinder. Lio keek naar Stoffel, Otis en Uliya. “We hebben het licht niet meegenomen,” zei hij. “Maar kijk eens hoeveel we samen hebben gevonden!” Ze bleven nog heel lang zitten. En de sterren? Die schenen voor iedereen.",
      "Stoffel, Otis, Uliya en Lio samen aan het glinsterende water"
    ]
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
  function curveSheet(width, count, progress, direction=1,physical=false) {
    const t=physical?clamp(progress,0,1):Math.pow(ease(clamp(progress,0,1)),1.28), bend=.95*Math.sin(Math.PI*t), step=width/count;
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

  function projectSheet(width,height,count,progress,direction=1,spread=false,physical=false) {
    const distance=2.6*width,cx=spread?(direction===1?0:width):width/2,cy=height/2;
    const project=(x,y,z)=>{const k=distance/(distance-z*(physical?Math.sin(Math.PI*progress):1));return [cx+(x-cx)*k+(spread&&direction===1?width:0),cy+(y-cy)*k];};
    return curveSheet(width,count,progress,direction,physical).map(s=>{
      const dx=s.step*.5*Math.cos(s.angle),dz=-s.step*.5*Math.sin(s.angle);
      const points=[project(s.x-dx,0,s.z-dz),project(s.x+dx,0,s.z+dz),project(s.x+dx,height,s.z+dz),project(s.x-dx,height,s.z-dz)];
      return {...s,points,front:points[1][0]>points[0][0]};
    }).sort((a,b)=>a.z-b.z);
  }
  function projectedFreeEdge(paper,height,count,phase,direction,spread){
    const outer=projectSheet(paper,height,count,phase,direction,spread,true).find(x=>x.sourceIndex===(direction>0?count-1:0));
    const edge=direction>0?outer.points[1][0]:outer.points[0][0];
    return direction*((direction>0?paper*(spread?2:1):0)-edge);
  }
  function dragPhase(paper,height,count,ratio,direction,spread){
    if(ratio<=0)return 0;const target=paper*clamp(ratio,0,spread?2:1);let lo=0,hi=spread?1:.6;
    for(let j=0;j<14;j++){const mid=(lo+hi)/2;if(projectedFreeEdge(paper,height,count,mid,direction,spread)<target)lo=mid;else hi=mid;}
    return (lo+hi)/2;
  }
  // Every output column is owned by one depth-sorted physical panel.
  // Single-pass rasterization replaces anti-aliased polygon edges: no strip
  // gaps, no double translucent shading at a shared edge. Use logical pixel
  // density only while turning; the resting print remains its original art.
  function rasterLeaf(panels,width,height,texture,frame,backTexture=null,paperWidth=width) {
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
        const frontX=(panel.sourceIndex+t)*panel.step/paperWidth*tw-.5,srcX=clamp(!panel.front&&backTexture?tw-1-frontX:frontX,0,tw-1),sx=Math.floor(srcX),mix=srcX-sx;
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
        if(front||backTexture) {
          const pixels=front?tex:backTexture.data;
          const sy=clamp(Math.round(sourceY),0,th-1),j=(sy*tw+sx)*4,l=sx+1<tw?j+4:j;
          r=pixels[j]+(pixels[l]-pixels[j])*mix;g=pixels[j+1]+(pixels[l+1]-pixels[j+1])*mix;b=pixels[j+2]+(pixels[l+2]-pixels[j+2])*mix;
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
    module.exports={PageQueue,curveSheet,projectSheet,rasterLeaf,advanceElapsed,contain,swipeDirection,dragPhase,projectedFreeEdge,PAGES};
    return;
  }
  const $=id=>document.getElementById(id);
  const stage=$("readingArt");
  if(!stage) return;
  const image=$("readingImage"),leaf=$("readingLeaf"),title=$("readingTitle"),copy=$("readingText");
  const prev=$("readingPrev"),next=$("readingNext"),count=$("readingCount"),status=$("readingStatus"),progress=$("readingProgress");
  const shadow=$("readingShadow");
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

  const spread=$("readingSpread"),cover=spread.querySelector(".book-cover"),copyPage=spread.querySelector(".reading-copy");
  function setWords(i){title.textContent=PAGES[i][1];copy.textContent=PAGES[i][2];}
  function texturePage(w,h,dpr,i,img,type){
    const canvas=document.createElement("canvas");canvas.width=Math.max(1,Math.round(w*dpr));canvas.height=Math.max(1,Math.round(h*dpr));
    const c=canvas.getContext("2d",{willReadFrequently:true});c.scale(canvas.width/w,canvas.height/h);
    const art=stage.getBoundingClientRect(),box=image.getBoundingClientRect(),cp=copyPage.getBoundingClientRect(),computed=getComputedStyle(copyPage);
    c.fillStyle="#f5e7cc";c.fillRect(0,0,w,h);
    if(type!=="words"){
      const slotW=box.width,slotH=box.height,fit=contain(slotW,slotH,img.naturalWidth,img.naturalHeight);
      c.drawImage(img,box.left-art.left+fit.x,box.top-art.top+fit.y,fit.width,fit.height);
    }
    if(type!=="art"){
      const y0=type==="full"?art.height:0,ph=type==="full"?h-y0:h;
      const grad=c.createRadialGradient(w*.68,y0+ph*.30,0,w*.68,y0+ph*.30,Math.hypot(w,ph));grad.addColorStop(0,"#fff5dc");grad.addColorStop(1,"#edd8b3");c.fillStyle=grad;c.fillRect(0,y0,w,ph);
      const left=parseFloat(computed.paddingLeft),right=parseFloat(computed.paddingRight),available=w-left-right;
      const wrap=(value,style)=>{c.font=`${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;const lines=[];let line="";for(const word of value.split(/\s+/)){const trial=line?line+" "+word:word;if(line&&c.measureText(trial).width>available){lines.push(line);line=word;}else line=trial;}if(line)lines.push(line);return lines;};
      const kicker=getComputedStyle(copyPage.querySelector(".reading-kicker")),heading=getComputedStyle(title),body=getComputedStyle(copy);
      const hLines=wrap(PAGES[i][1],heading),bLines=wrap(PAGES[i][2],body),kH=parseFloat(kicker.lineHeight)||14,hH=parseFloat(heading.lineHeight),bH=parseFloat(body.lineHeight),mt=parseFloat(heading.marginTop),mb=parseFloat(heading.marginBottom);
      const total=kH+mt+hLines.length*hH+mb+bLines.length*bH;let y=y0+Math.max(parseFloat(computed.paddingTop),(ph-total)/2);c.textBaseline="top";
      c.fillStyle=kicker.color;c.font=`${kicker.fontWeight} ${kicker.fontSize} ${kicker.fontFamily}`;c.fillText(copyPage.querySelector(".reading-kicker").textContent.toLocaleUpperCase("nl"),left,y);y+=kH+mt;
      c.fillStyle=heading.color;c.font=`${heading.fontWeight} ${heading.fontSize} ${heading.fontFamily}`;for(const line of hLines){c.fillText(line,left,y);y+=hH;}y+=mb;
      c.fillStyle=body.color;c.font=`${body.fontWeight} ${body.fontSize} ${body.fontFamily}`;for(const line of bLines){c.fillText(line,left,y);y+=bH;}
    }
    return c.getImageData(0,0,canvas.width,canvas.height);
  }
  function beginLeaf(oldImage,newImage,newIndex,direction){
    const from=queue.index,mobile=matchMedia("(max-width:850px)").matches,w=spread.clientWidth,h=spread.clientHeight,paper=mobile?w:w/2;
    if(w<30||h<30)return null;
    const pad=Math.min(48,h*.12),renderH=h+2*pad,renderW=mobile?w:Math.min(w,paper*1.08+4),dpr=Math.min(window.devicePixelRatio||1,1.3,Math.sqrt(225000/(renderW*renderH))),n=clamp(Math.round(paper/10),32,64),ctx=leaf.getContext("2d");if(!ctx)return null;
    leaf.width=Math.round(renderW*dpr);leaf.height=Math.round(renderH*dpr);leaf.style.top=-pad+"px";leaf.style.height=renderH+"px";leaf.style.width=renderW+"px";
    const front=texturePage(paper,h,dpr,from,oldImage,mobile?"full":direction>0?"words":"art"),back=texturePage(paper,h,dpr,newIndex,newImage,mobile?"full":direction>0?"art":"words"),frame=ctx.createImageData(leaf.width,leaf.height);
    leaf.classList.add("is-turning");spread.setAttribute("aria-busy","true");leaf.dataset.segmentCount=String(n);
    if(mobile){applyImage(newIndex);setWords(newIndex);}else if(direction>0)setWords(newIndex);else applyImage(newIndex);
    let progress=0;
    function paint(t){progress=clamp(t,0,1);const panels=projectSheet(paper,h,n,progress,direction,!mobile,true);let minX=w;for(const p of panels)for(const pt of p.points)minX=Math.min(minX,pt[0]);const offset=clamp(minX-2,0,w-renderW);for(const p of panels)for(const pt of p.points){pt[0]-=offset;pt[1]+=pad;}leaf.style.transform=`translate3d(${offset}px,0,0)`;rasterLeaf(panels,renderW,renderH,front,frame,back,paper);ctx.putImageData(frame,0,0);leaf.dataset.progress=progress.toFixed(4);shadow.style.opacity=String(Math.sin(Math.PI*progress)*.64);}
    function end(commit){const index=commit?newIndex:from;applyImage(index);setWords(index);leaf.classList.remove("is-turning");leaf.style.transform="";spread.removeAttribute("aria-busy");ctx.clearRect(0,0,leaf.width,leaf.height);delete leaf.dataset.progress;delete leaf.dataset.dragRatio;shadow.style.opacity="0";finishTurn=null;}
    paint(0);
    function drag(ratio){
      // Invert the projected free edge rather than force an unrelated timer.
      // Use physical page coordinates; on a phone the remaining turn continues after release.
      paint(dragPhase(paper,h,n,ratio,direction,!mobile));leaf.dataset.dragRatio=ratio.toFixed(4);
    }
    return {paint,drag,end,get progress(){return progress;},direction,newIndex};
  }
  function settleLeaf(turn,commit){
    return new Promise(resolve=>{let done=false,frame=0,timer=0,previous=null,elapsed=0,slowFrames=0;const start=turn.progress,end=commit?1:0,duration=clamp(650*Math.abs(end-start),110,650);
      function finish(){if(done)return;done=true;cancelAnimationFrame(frame);clearTimeout(timer);turn.end(commit);resolve();}
      function tick(now){const delta=previous===null?0:now-previous;previous=now;if(delta>120&&++slowFrames>=2)slowDevice=true;elapsed=advanceElapsed(elapsed,delta,duration);const t=elapsed/duration;turn.paint(start+(end-start)*ease(t));if(t===1)finish();else frame=requestAnimationFrame(tick);}
      finishTurn=finish;frame=requestAnimationFrame(tick);timer=setTimeout(finish,1600);
    });
  }
  async function animateLeaf(oldImage,newImage,newIndex,direction){
    if(reduced.matches||document.hidden||slowDevice){applyImage(newIndex);return;}
    const turn=beginLeaf(oldImage,newImage,newIndex,direction);if(!turn){applyImage(newIndex);return;}await settleLeaf(turn,true);
  }
  async function pump() {
    if(active || queue.index===queue.desired) return;
    active=true;
    const from=queue.index, target=queue.next();
    try {
      const [oldImage,newImage]=await Promise.all([fetchImage(from),fetchImage(target)]);
      // Intent changed while loading. Do not execute an obsolete turn.
      if(queue.index!==queue.desired && queue.next()===target) {
        await animateLeaf(oldImage,newImage,target,Math.sign(target-from));
        queue.commit(target); showCopy(target); prefetchAround(target);
      }
    } catch(e) {
      queue.reset();applyImage(queue.index);showCopy(queue.index,false);
      status.textContent="Deze bladzijde kon niet worden geladen. Probeer het nog een keer.";
    } finally { active=false;controls();if(queue.desired!==queue.index)pump(); }
  }
  prev.addEventListener("click",()=>request(-1));next.addEventListener("click",()=>request(1));
  const isSingle=()=>matchMedia("(max-width:850px)").matches;
  const dragWidth=()=>Math.max(1,spread.clientWidth/(isSingle()?1:2));
  const maxDrag=()=>isSingle()?1:2;
  spread.addEventListener("pointerdown",e=>{
    if(!e.isPrimary||e.button!==0||active)return;
    pointer={id:e.pointerId,x:e.clientX,y:e.clientY,lastX:e.clientX,lastT:performance.now(),velocity:0,token:{},latest:0,direction:0,released:false};
    try{spread.setPointerCapture(e.pointerId);}catch{}
  });
  spread.addEventListener("pointermove",e=>{
    const p=pointer;if(!p||p.id!==e.pointerId||p.released)return;
    const dx=e.clientX-p.x,dy=e.clientY-p.y,now=performance.now();
    p.velocity=(e.clientX-p.lastX)/Math.max(1,now-p.lastT);p.lastX=e.clientX;p.lastT=now;
    if(!p.direction){
      if(Math.abs(dy)>12&&Math.abs(dy)>Math.abs(dx)*1.3){pointer=null;return;}
      if(Math.abs(dx)<9||Math.abs(dx)<Math.abs(dy)*1.3)return;
      p.direction=dx<0?1:-1;const target=queue.index+p.direction;if(target<0||target>=PAGES.length){pointer=null;return;}
      if(reduced.matches||slowDevice){p.latest=clamp(-p.direction*dx/dragWidth(),0,maxDrag());return;}
      active=true;p.loading=Promise.all([fetchImage(queue.index),fetchImage(target)]).then(([oldImg,newImg])=>{
        if(p.released&&p.cancel){active=false;controls();pump();return;}
        p.turn=beginLeaf(oldImg,newImg,target,p.direction);if(p.turn)p.turn.drag(p.latest);if(p.released)completeDrag(p);
      }).catch(()=>{active=false;pointer=null;controls();pump();});
    }
    p.latest=clamp(-p.direction*dx/dragWidth(),0,maxDrag());if(p.turn)p.turn.drag(p.latest);
  });
  async function completeDrag(p){
    if(p.completed)return;p.completed=true;
    const commit=!p.cancel&&(p.latest>=.36||(p.latest>=.10&&-p.direction*p.velocity>.45&&performance.now()-p.lastT<120));
    if(p.turn){await settleLeaf(p.turn,commit);if(commit){const previous=queue.index,requested=queue.desired;queue.commit(p.turn.newIndex);if(requested===previous)queue.desired=queue.index;showCopy(queue.index);prefetchAround(queue.index);}}
    else if(commit){queue.add(p.direction);}
    active=false;controls();pump();
  }
  function release(e,cancel=false){const p=pointer;if(!p||p.id!==e.pointerId)return;pointer=null;p.released=true;p.cancel=cancel;if(p.direction&&(p.turn||!p.loading))completeDrag(p);}
  spread.addEventListener("pointerup",e=>release(e));
  spread.addEventListener("pointercancel",e=>release(e,true));
  spread.addEventListener("lostpointercapture",e=>release(e,true));
  document.addEventListener("keydown",e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||e.defaultPrevented) return;
    if(!["ArrowLeft","ArrowRight"].includes(e.key))return;
    if(e.target.closest?.("input,textarea,select,[contenteditable=true],.nav,.menu,.soul-nav,.soul-header"))return;
    e.preventDefault();request(e.key==="ArrowLeft"?-1:1);
  });
  function settle() { if(pointer)release({pointerId:pointer.id},true); if(finishTurn)finishTurn(); }
  window.addEventListener("resize",settle,{passive:true});
  document.addEventListener("visibilitychange",()=>{if(document.hidden)settle();});
  if(reduced.addEventListener)reduced.addEventListener("change",()=>{if(reduced.matches)settle();});
  showCopy(0,false);prefetchAround(0);
})();

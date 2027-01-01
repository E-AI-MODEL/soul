/* SOUL first-visit entrance v2. A short intentional story beat, never a fake
 * loader. Original illustrated pixels are composited with a soft beam only;
 * there is no 3D geometry in this layer. */
(() => {
  const opening=document.getElementById('soul-opening');
  const hero=document.querySelector('.soul-start .soul-art img');
  if(!opening||!hero)return;
  const VERSION=2, DURATION=2100, FADE=220;
  const canvas=opening.querySelector('canvas'), tiny=opening.querySelector('img');
  const skip=opening.querySelector('button'), shell=document.querySelector('.shell');
  const jump=document.querySelector('.soul-skip');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let world=null, complete=false;
  // A real renderer can advertise a fully rendered, connected root. It receives
  // a scoped enter event only when this narrative has actually completed.
  const surface=document.getElementById('soul-world-surface');
  const validRoot=root=>root instanceof HTMLElement&&root.isConnected&&surface?.contains(root)&&!root.hidden&&root.getClientRects().length>0&&root.dataset.soulWorldReady==='true';
  const worldEvent=e=>{if(!complete&&e.detail?.ready===true&&validRoot(e.detail.root))world=e.detail.root;};
  window.addEventListener('soul:world-ready',worldEvent);
  const known=document.querySelector('[data-soul-world-ready="true"]');
  if(validRoot(known))world=known;
  function handoff(reason,elapsed){
    if(complete)return;
    complete=true;
    window.removeEventListener('soul:world-ready',worldEvent);
    const target=validRoot(world)?world:null;
    const detail={version:VERSION,reason,elapsedMs:Math.round(elapsed),worldReady:!!target,mode:target?'world':'illustration'};
    opening.dataset.result=reason;
    if(target)target.dispatchEvent(new CustomEvent('soul:world-enter',{detail}));
    window.dispatchEvent(new CustomEvent('soul:entrance-complete',{detail}));
  }
  if(reduced.matches){handoff('reduced-motion',0);return;}
  try {
    if(sessionStorage.getItem('soul.entrance.v2')){handoff('returning',0);return;}
    sessionStorage.setItem('soul.entrance.v2','1');
  } catch {}
  const ctx=canvas.getContext('2d',{alpha:false});
  const mask=document.createElement('canvas'), mx=mask.getContext('2d');
  if(!ctx||!mx){handoff('canvas-unavailable',0);return;}
  const clamp=(n,a=0,b=1)=>Math.max(a,Math.min(b,n));
  const mix=(a,b,t)=>a+(b-a)*t;
  const smooth=t=>{t=clamp(t);return t*t*(3-2*t);};
  // Cone path in normalized illuminated frame coordinates, not percentages in
  // the user interface. Pool widens and intensity gently increases as the
  // lamp turns toward the reader, without a white flash.
  const shots=[
    [0,.08,1.08,.14,.76,.13,.69],
    [.23,.13,1.07,.42,.67,.22,.82],
    [.50,.29,1.07,.76,.48,.22,.88],
    [.70,.44,1.06,.59,.44,.30,.90],
    [.86,.49,1.06,.51,.51,.53,.98],
    [1,.50,1.09,.50,.50,1.06,1]
  ];
  const sample=t=>{
    let i=1;while(i<shots.length-1&&t>shots[i][0])i++;
    const a=shots[i-1],b=shots[i],u=smooth((t-a[0])/(b[0]-a[0]));
    return a.slice(1).map((v,n)=>mix(v,b[n+1],u));
  };
  // Small stable motes, explicitly cosmetic, limited to the cone volume.
  let seed=147;
  const rand=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;};
  const motes=Array.from({length:44},()=>({x:rand(),y:rand(),r:.5+rand()*1.7,phase:rand()*Math.PI*2}));
  let w=0,h=0,dpr=1,raf=0,ended=false,deadline;
  let start=performance.now(), source=null, fallback=null;
  const fit=img=>{
    const k=Math.min(w/img.naturalWidth,h/img.naturalHeight);
    const iw=img.naturalWidth*k,ih=img.naturalHeight*k;
    return {x:(w-iw)/2,y:(h-ih)/2,w:iw,h:ih};
  };
  const measure=()=>{
    w=Math.max(1,opening.clientWidth);h=Math.max(1,opening.clientHeight);
    dpr=Math.min(devicePixelRatio||1,1.5);
    canvas.width=mask.width=Math.round(w*dpr);canvas.height=mask.height=Math.round(h*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);mx.setTransform(dpr,0,0,dpr,0,0);
  };
  const good=img=>img?.complete&&img.naturalWidth>0;
  let tinyFailed=false, heroFailed=false;
  const tinyLoad=()=>{fallback=tiny;};
  const tinyError=()=>{tinyFailed=true;if(heroFailed)finish('image-unavailable');};
  const heroError=()=>{heroFailed=true;if(tinyFailed)finish('image-unavailable');};
  tiny.addEventListener('load',tinyLoad,{once:true});tiny.addEventListener('error',tinyError,{once:true});
  hero.addEventListener('error',heroError,{once:true});
  // Pick exactly the same original responsive artwork as the homepage.
  // Tiny derivative is a fast safety net; full decoded artwork replaces it.
  tiny.src=matchMedia('(max-width:700px)').matches?tiny.dataset.mobile:tiny.dataset.src;
  if(good(tiny))tinyLoad();
  if(good(hero))source=hero;
  function pool(x,y,r,stretch,strength) {
    mx.save();mx.translate(x,y);mx.scale(1,stretch);
    const g=mx.createRadialGradient(0,0,0,0,0,Math.max(1,r));
    g.addColorStop(0,'rgba(0,0,0,'+strength+')');
    g.addColorStop(.36,'rgba(0,0,0,'+(strength*.93)+')');
    g.addColorStop(.68,'rgba(0,0,0,'+(strength*.42)+')');
    g.addColorStop(1,'rgba(0,0,0,0)');
    mx.fillStyle=g;mx.fillRect(-r,-r,r*2,r*2);mx.restore();
  }
  function cone(ox,oy,x,y,r,t,strength){
    const dx=x-ox,dy=y-oy,len=Math.hypot(dx,dy)||1;
    const nx=-dy/len,ny=dx/len;
    // Broad soft edge; a pointed origin and widening pool make the light
    // read as a beam in depth, not a moving circular CSS spotlight.
    const wedge=(c,width)=>{
      c.beginPath();c.moveTo(ox+nx*1.5,oy+ny*1.5);
      c.lineTo(x+nx*width,y+ny*width);c.lineTo(x-nx*width,y-ny*width);
      c.lineTo(ox-nx*1.5,oy-ny*1.5);c.closePath();c.fill();
    };
    // Nested translucent feather bands approximate the lamp's penumbra; no
    // polygon boundary is individually bright. The pool remains genuinely soft.
    mx.save();mx.shadowColor='rgba(0,0,0,.2)';mx.shadowBlur=9;
    for(let i=0;i<8;i++){
      const g=mx.createLinearGradient(ox,oy,x,y);
      const alpha=strength*(.036+i*.012);
      g.addColorStop(0,'rgba(0,0,0,0)');
      g.addColorStop(.24,'rgba(0,0,0,'+(alpha*.38)+')');
      g.addColorStop(.80,'rgba(0,0,0,'+alpha+')');
      g.addColorStop(1,'rgba(0,0,0,0)');
      mx.fillStyle=g;wedge(mx,r*(.96-i*.095));
    }
    mx.restore();
    return {dx,dy,len,nx,ny};
  }
  // Light scattered in the air is in front of the darkened scene. Its
  // brightness is intentionally restrained and diminishes at the final turn.
  function scatter(ox,oy,x,y,r,ray,t){
    const {nx,ny}=ray;
    ctx.save();ctx.globalCompositeOperation='screen';
    for(let i=0;i<7;i++){
      const glow=ctx.createLinearGradient(ox,oy,x,y),a=(.013+i*.0035)*(1-smooth((t-.72)/.28));
      glow.addColorStop(0,'rgba(255,215,145,0)');glow.addColorStop(.28,'rgba(255,218,156,'+(a*.65)+')');
      glow.addColorStop(.73,'rgba(255,229,182,'+a+')');glow.addColorStop(1,'rgba(255,229,182,0)');
      ctx.fillStyle=glow;
      const rw=r*(.84-i*.095);
      ctx.beginPath();ctx.moveTo(ox,oy);ctx.lineTo(x+nx*rw,y+ny*rw);ctx.lineTo(x-nx*rw,y-ny*rw);ctx.closePath();ctx.fill();
    }
    ctx.restore();
  }
  function draw(nu) {
    if(ended)return;
    const elapsed=nu-start,t=clamp(elapsed/DURATION);
    opening.dataset.elapsed=String(Math.round(elapsed));
    if(good(hero))source=hero;
    const img=source||fallback;
    ctx.fillStyle='#06121d';ctx.fillRect(0,0,w,h);
    const backdrop=ctx.createRadialGradient(w*.5,h*.48,0,w*.5,h*.48,Math.hypot(w,h)*.6);
    backdrop.addColorStop(0,'#133331');backdrop.addColorStop(1,'#020a13');ctx.fillStyle=backdrop;ctx.fillRect(0,0,w,h);
    const rect=img?fit(img):{x:0,y:0,w,h};
    if(img){
      ctx.drawImage(img,rect.x,rect.y,rect.w,rect.h);
      opening.dataset.art=source?'full':'tiny';
    }
    const [ex,ey,lx,ly,rr,strength]=sample(t);
    const originX=rect.x+ex*rect.w,originY=rect.y+ey*rect.h;
    const x=rect.x+lx*rect.w,y=rect.y+ly*rect.h,r=Math.max(2,rr*Math.min(rect.w,rect.h));
    const dim=mix(.93,.02,smooth((t-.68)/.32));
    mx.clearRect(0,0,w,h);mx.globalCompositeOperation='source-over';mx.fillStyle='rgba(1,11,21,'+dim+')';mx.fillRect(0,0,w,h);
    mx.globalCompositeOperation='destination-out';
    // The soft cone is drawn into the darkness mask first; the brighter pool
    // follows the actual artwork and expands into the source composition.
    const ray=cone(originX,originY,x,y,r,t,strength);
    pool(x,y,r,1.13,strength);mx.globalCompositeOperation='source-over';
    ctx.drawImage(mask,0,0,w,h);
    if(img)scatter(originX,originY,x,y,r,ray,t);
    // Motes stay behind the reader controls and inside the illuminated cone.
    // These are tiny warm flecks, not images of new characters or real stars.
    if(img){
      ctx.save();ctx.globalCompositeOperation='screen';
      for(const m of motes){
        const px=rect.x+m.x*rect.w,py=rect.y+m.y*rect.h+Math.sin(t*2+m.phase)*5;
        const vx=px-originX,vy=py-originY,u=(vx*ray.dx+vy*ray.dy)/(ray.len*ray.len);
        const perp=Math.abs(vx*ray.nx+vy*ray.ny);
        if(u<=0||u>=1||perp>r*u*.65)continue;
        const edge=1-perp/(r*u*.65);
        ctx.fillStyle='rgba(255,218,155,'+(edge*.24*Math.sin(Math.PI*u)*(1-t*.7))+')';
        ctx.beginPath();ctx.arc(px,py,m.r,0,Math.PI*2);ctx.fill();
      }
      ctx.restore();
    }
    if(t>=1){finish('narrative-complete');return;}
    raf=requestAnimationFrame(draw);
  }
  function finish(reason) {
    if(ended)return;
    ended=true;
    cancelAnimationFrame(raf);clearTimeout(deadline);
    opening.inert=true;shell&&(shell.inert=false);jump&&(jump.inert=false);
    opening.dataset.fading='';
    document.removeEventListener('keydown',key);document.removeEventListener('visibilitychange',visibility);
    removeEventListener('resize',measure);reduced.removeEventListener?.('change',motion);
    if(document.activeElement===skip)document.querySelector('.soul-brand')?.focus({preventScroll:true});
    const elapsed=performance.now()-start;
    handoff(reason,elapsed);
    setTimeout(()=>{opening.hidden=true;},reduced.matches?0:FADE);
  }
  const key=e=>{if(e.key==='Escape')finish('skip');};
  const motion=e=>{if(e.matches)finish('reduced-motion');};
  const visibility=()=>{if(document.hidden)finish('background');};
  opening.hidden=false;opening.inert=false;shell&&(shell.inert=true);jump&&(jump.inert=true);
  measure();start=performance.now();
  skip.addEventListener('click',()=>finish('skip'),{once:true});
  document.addEventListener('keydown',key);
  document.addEventListener('visibilitychange',visibility);addEventListener('resize',measure);
  reduced.addEventListener?.('change',motion);
  window.dispatchEvent(new CustomEvent('soul:entrance-start',{detail:{version:VERSION,durationMs:DURATION,deadlineMs:DURATION+FADE}}));
  deadline=setTimeout(()=>finish('deadline'),DURATION+45);
  draw(start);
})();

/* The illustrated opening is entirely optional. It ends on actual hero readiness,
 * and never prevents reading if loading fails. No telemetry or audio. */
(() => {
  const opening=document.getElementById('soul-opening');
  const hero=document.querySelector('.soul-start .soul-art img');
  if(!opening||!hero||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  try { if(sessionStorage.getItem('soul.opened'))return; sessionStorage.setItem('soul.opened','1'); } catch {}
  const art=opening.querySelector('img');
  const skip=opening.querySelector('button');
  let ended=false, fallback;
  const finish=()=>{
    if(ended)return;
    ended=true;
    clearTimeout(fallback);
    document.removeEventListener('keydown',key);
    opening.setAttribute('data-fading','');
    // Keep an intentional skip focused in the document after the opening closes.
    if(document.activeElement===skip)document.querySelector('.soul-brand')?.focus();
    opening.inert=true;
    setTimeout(()=>{opening.hidden=true;},450);
  };
  const key=(event)=>{if(event.key==='Escape')finish();};
  const visible=()=>{if(!ended)opening.setAttribute('data-art','');};
  // Cached/very fast hero: no separate splash. The opening is never timed for spectacle.
  if(hero.complete&&hero.naturalWidth)return;
  opening.hidden=false;
  opening.inert=false;
  skip.addEventListener('click',finish,{once:true});
  document.addEventListener('keydown',key);
  art.addEventListener('load',visible,{once:true});
  art.addEventListener('error',finish,{once:true});
  hero.addEventListener('load',finish,{once:true});
  hero.addEventListener('error',finish,{once:true});
  art.src=matchMedia('(max-width:700px)').matches?art.dataset.mobile:art.dataset.src;
  if(art.complete&&art.naturalWidth)visible();
  fallback=setTimeout(finish,2600);
  // Integration hook for a future scene only; home still works independently.
  window.addEventListener('soul:ready',finish,{once:true});
  if(hero.complete)finish();
})();

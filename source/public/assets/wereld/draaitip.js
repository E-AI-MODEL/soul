/* An optional, local-only orientation hint. The world remains fully usable. */
(()=>{
  const tip=document.getElementById('draaitip'),close=document.getElementById('draaitip-sluit');
  const menu=document.getElementById('plekken-menu'),book=document.getElementById('boek');
  const phone=matchMedia('(orientation: portrait) and (pointer: coarse) and (max-width: 600px)');
  const key='soul-draaitip-gezien-v1';
  let done=false,showTimer=0,expiry=0;
  try{done=sessionStorage.getItem(key)==='1';}catch{}
  const remember=()=>{done=true;try{sessionStorage.setItem(key,'1');}catch{}};
  const hide=()=>{clearTimeout(showTimer);showTimer=0;clearTimeout(expiry);expiry=0;tip.hidden=true;};
  const finish=()=>{const focused=tip.contains(document.activeElement);remember();hide();if(focused)document.getElementById('verhaal').focus({preventScroll:true});};
  const eligible=()=>!done&&phone.matches&&navigator.maxTouchPoints>0&&Math.min(screen.width,screen.height)<=600&&!document.hidden;
  const settled=()=>{const {plek,reis,film}=document.body.dataset;return !!plek&&plek!=='nacht'&&plek!=='boek'&&reis===undefined&&film===undefined&&menu.hidden&&book.hidden;};
  // Avoid the existing buttons, caption and presently visible butterflies.
  // On unexpectedly small screens with no clear space, show nothing.
  const place=()=>{
    const w=innerWidth,h=innerHeight,r=tip.getBoundingClientRect();
    const obstacles=[...document.querySelectorAll('#terug,#meer,#stil,#opnieuw,#tekst:not(:empty),#vlinders a:not([hidden]),#perfHud')].map(e=>{if(getComputedStyle(e).visibility==='hidden'||getComputedStyle(e).display==='none')return null;const b=e.getBoundingClientRect();return b.width&&b.height?b:null;}).filter(Boolean);
    const top=Math.max(76,document.getElementById('meer').getBoundingClientRect().bottom+12,document.getElementById('terug').getBoundingClientRect().bottom+12,document.getElementById('opnieuw').getBoundingClientRect().bottom+12);
    for(const y of [top,top+56,top+112,top+168]){
      if(y+r.height>=h*.48)continue;
      if(!obstacles.some(b=>r.left<b.right+8&&r.right>b.left-8&&y<b.bottom+8&&y+r.height>b.top-8)){tip.style.top=`${y}px`;return true;}
    }return false;
  };
  function sync(){
    if(!eligible()||!settled()){hide();return;}
    if(!tip.hidden){if(!place())hide();return;}
    if(showTimer)return;
    showTimer=setTimeout(()=>{showTimer=0;if(!eligible()||!settled())return;tip.hidden=false;if(!place()){hide();return;}expiry=setTimeout(finish,8500);},900);
  }
  close.addEventListener('click',finish);
  // Hide during travel, books and menus; no new renderer/frame loop, no network.
  const observer=new MutationObserver(sync);
  observer.observe(document.body,{attributes:true,attributeFilter:['data-plek','data-reis','data-film']});
  observer.observe(menu,{attributes:true,attributeFilter:['hidden']});observer.observe(book,{attributes:true,attributeFilter:['hidden']});
  phone.addEventListener('change',sync);addEventListener('resize',sync);document.addEventListener('visibilitychange',sync);
  // An intentional world gesture should never have a hint in its way.
  document.getElementById('wereld').addEventListener('pointerdown',()=>{if(!tip.hidden)finish();},{passive:true});
  sync();
})();

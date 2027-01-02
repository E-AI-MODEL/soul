// Verify that an ordinary reader sees no hardcoded control while the accessible link remains usable.
import assert from 'node:assert/strict';
export async function quietSkip(p){
 const a=await p.locator('#intro-skip').evaluate(e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return {w:r.width,h:r.height,pointer:c.pointerEvents,clip:c.clipPath,href:e.getAttribute('href'),text:e.textContent};});
 assert(a.w<=1&&a.h<=1&&a.pointer==='none'&&a.clip!=='none'&&a.href==='/wereld/kamp-otterstroom/'&&a.text==='Sla de opening over',JSON.stringify(a));
 assert.equal(await p.getByText('Meteen naar binnen',{exact:true}).count(),0);
}
export async function keyboardSkip(p){
 await quietSkip(p);
 // Tab establishes real keyboard modality. WebKit keyboard focus may reach the caption first.
 await p.keyboard.press('Tab');
 await p.locator('#intro-skip').focus();
 await p.waitForFunction(()=>{const e=document.getElementById('intro-skip'),r=e.getBoundingClientRect();return e.matches(':focus-visible')&&r.width>=44&&r.height>=44;});
 await p.keyboard.press('Enter');
}

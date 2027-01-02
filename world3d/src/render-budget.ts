/** Preserve the original quality on fast hardware. The separate pixel budget
 * is only a target for a device that has measured sustained slow frames. */
export function initialRenderScale(_width:number,_height:number,dpr:number,low:boolean) {
 const top=Math.min(dpr||1,low?1.5:1.75);
 return {top,ratio:Math.min(top,low?1.25:1.5)};
}
export function measuredSlowScale(width:number,height:number,ratio:number,low:boolean) {
 const budget=low?560_000:1_600_000;
 return Math.min(ratio,Math.max(.6,Math.sqrt(budget/Math.max(1,width*height))));
}
/** Discrete changes and hysteresis prevent resolution oscillation while moving.
 * The hard slow-device thresholds are kept; moderate slowness needs two
 * successive windows, upgrades need three steady fast ones. */
export function tuneRenderScale(ratio:number,top:number,ms:number,moving:boolean,slow:number,fast:number) {
  let next=ratio;
  if(ms>55){next=Math.max(.6,ms>250?.6:ratio*.7);slow=0;fast=0;}
  else if(ms>23){slow++;fast=0;if(slow>=2){next=Math.max(.6,ratio*.9);slow=0;}}
  else if(ms<17.5&&!moving){fast++;slow=0;if(fast>=3){next=Math.min(top,ratio*1.1);fast=0;}}
  else{slow=0;fast=0;}
  return {ratio:next,slow,fast};
}

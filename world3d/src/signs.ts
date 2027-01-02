/** Keep touch targets distinct without turning the landscape into a list of labels.
 *  Work in screen coordinates, shifting only overlapping points and at most
 *  around the local landmark. The camera and landmarks themselves never move. */
export function separate<T extends {x:number;y:number}>(points:T[],width:number,height:number) {
  const anchors=points.map(p=>({x:p.x*width,y:p.y*height})),q=anchors.map(p=>({...p}));
  const min=46, pad=23, clamp=(n:number,a:number,b:number)=>Math.max(a,Math.min(b,n));
  for(let n=0;n<12;n++){
    for(let i=0;i<q.length;i++)for(let j=i+1;j<q.length;j++){
      const a=q[i],b=q[j],dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy);
      if(d>=min)continue;
      const x=d>.001?dx/d:0,y=d>.001?dy/d:1,k=(min-d)*.5;
      a.x-=x*k;a.y-=y*k;b.x+=x*k;b.y+=y*k;
    }
    for(const a of q){a.x=clamp(a.x,pad,Math.max(pad,width-pad));a.y=clamp(a.y,pad,Math.max(pad,height-pad));}
  }
  return points.map((p,i)=>({...p,x:q[i].x/width,y:q[i].y/height}));
}

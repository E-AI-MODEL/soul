"use strict";
const test=require("node:test");
const assert=require("node:assert/strict");
const {PageQueue,curveSheet,projectSheet,rasterLeaf,advanceElapsed,contain,swipeDirection,dragPhase,projectedFreeEdge,PAGES}=require("../source/public/assets/book.js");

test("all six existing source illustrations plus the original four-friends landscape, uniquely",()=>{
  assert.deepEqual(PAGES.map(x=>x[0]),["campfire","water","lionstars","allfour","camp","owlscene","reader/four-friends-landscape-1536"]); assert.equal(new Set(PAGES.map(x=>x[0])).size,7);assert.ok(PAGES.every(x=>x[2].split(/\s+/).length>=44));
});
test("rapid input is accumulated, clamped and executed as consecutive turns",()=>{
  const q=new PageQueue(6);
  for(let i=0;i<20;i++)q.add(1);
  assert.equal(q.desired,5);
  for(let i=1;i<=5;i++){ assert.equal(q.next(),i);q.commit(i); }
  assert.equal(q.next(),5);
  q.add(-1); q.add(-1); q.add(1);
  assert.equal(q.next(),4);q.commit(4);assert.equal(q.next(),4);
});
test("back while next is loading cancels obsolete target",()=>{
  const q=new PageQueue(6);q.add(1);const target=q.next();q.add(-1);
  assert.equal(target,1);assert.equal(q.next(),0);assert.equal(q.index,q.desired);
});
test("bounds, error reset and non-adjacent commit",()=>{
  const q=new PageQueue(6);q.add(-1);assert.equal(q.desired,0);q.add(1);q.reset();
  assert.equal(q.desired,0);assert.throws(()=>q.commit(4),RangeError);
});
test("portrait and landscape images fit without cropping or stretching",()=>{
  for(const [w,h,sw,sh] of [[400,280,1600,902],[800,500,1536,1024],[390,844,864,1536]]) {
    const f=contain(w,h,sw,sh);
    assert.ok(f.width<=w+1e-10 && f.height<=h+1e-10);
    assert.ok(Math.abs(f.width/f.height-sw/sh)<1e-10);
    assert.ok(Math.abs(f.x*2+f.width-w)<1e-10 && Math.abs(f.y*2+f.height-h)<1e-10);
  }
});
test("the leaf begins flat, bends towards the viewer and exits about its hinge",()=>{
  const w=780,n=40;
  const flat=curveSheet(w,n,0,1), mid=curveSheet(w,n,.53,1), end=curveSheet(w,n,1,1);
  assert.ok(flat.every((s,i)=>Math.abs(s.x-(i+.5)*w/n)<1e-9 && Math.abs(s.z)<1e-9));
  assert.ok(mid.some(s=>s.z>100));
  assert.ok(new Set(mid.map(s=>s.angle.toFixed(5))).size>10);
  assert.ok(end.every(s=>s.x<0 && Math.abs(s.z)<1e-9));
});
test("strips share physical edges throughout the turn; backward mirrors forward",()=>{
  const w=720,n=36;
  for(let k=0;k<=20;k++) {
    const f=curveSheet(w,n,k/20,1),b=curveSheet(w,n,k/20,-1);
    for(let i=0;i<n;i++) {
      const s=f[i],r=b[i];
      assert.ok(Math.abs(s.x+r.x-w)<1e-8 && Math.abs(s.z-r.z)<1e-8);
      assert.equal(r.sourceIndex,n-1-i);
      if(i+1<n) {
        const t=f[i+1],half=s.step/2;
        const ex=s.x+half*Math.cos(s.angle),ez=s.z-half*Math.sin(s.angle);
        const sx=t.x-half*Math.cos(t.angle),sz=t.z+half*Math.sin(t.angle);
        assert.ok(Math.hypot(ex-sx,ez-sz)<1e-8);
      }
    }
  }
});
test("horizontal swipe only; vertical scroll and tap do not change page",()=>{
  assert.equal(swipeDirection(-70,4),1);assert.equal(swipeDirection(90,10),-1);
  assert.equal(swipeDirection(10,4),0);assert.equal(swipeDirection(70,80),0);assert.equal(swipeDirection(50,41),0);
});

test("projected leaf has true perspective and contiguous projected shared edges",()=>{
 const w=780,h=520,n=40;
 const a=projectSheet(w,h,n,0,1).sort((a,b)=>a.sourceIndex-b.sourceIndex);
 assert.ok(a.every(s=>s.front));assert.deepEqual(a[0].points[0],[0,0]);
 const b=projectSheet(w,h,n,.35,1).sort((a,b)=>a.sourceIndex-b.sourceIndex);
 assert.ok(b.some(s=>s.points[0][1]<-10));assert.ok(b.some(s=>s.points[3][1]>h+10));
 for(let i=0;i<n-1;i++){assert.ok(Math.hypot(...b[i].points[1].map((x,j)=>x-b[i+1].points[0][j]))<1e-8);}
});

test("rasterized flat print contains no inter-panel seams and preserves every pixel",()=>{
 const w=120,h=80,tex={width:w,height:h,data:new Uint8ClampedArray(w*h*4)},frame={width:w,height:h,data:new Uint8ClampedArray(w*h*4)};
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){let k=(y*w+x)*4;tex.data[k]=50+x;tex.data[k+1]=90+y;tex.data[k+2]=110;tex.data[k+3]=255;}
 rasterLeaf(projectSheet(w,h,32,0,1),w,h,tex,frame);
 assert.deepEqual(frame.data,tex.data);
 rasterLeaf(projectSheet(w,h,32,.4,1),w,h,tex,frame);
 for(let y=0;y<h;y++){const p=[];for(let x=0;x<w;x++)if(frame.data[(y*w+x)*4+3])p.push(x);if(p.length>1)assert.equal(p.at(-1)-p[0]+1,p.length);}
});

test("a throttled browser never leaps across a page-turn phase",()=>{
 let elapsed=0;for(let i=0;i<6;i++)elapsed=advanceElapsed(elapsed,450);
 assert.equal(elapsed,570);assert.equal(advanceElapsed(elapsed,450),650);
 assert.equal(advanceElapsed(220,-40),220);
});

test("double-sided spread places paper from right page onto left and back again",()=>{
 const w=120,h=80,make=(r,g,b)=>{let data=new Uint8ClampedArray(w*h*4);for(let i=0;i<data.length;i+=4){data[i]=r;data[i+1]=g;data[i+2]=b;data[i+3]=255;}return {width:w,height:h,data};};
 const front=make(200,20,20),back=make(20,20,200),frame={width:w*2,height:h,data:new Uint8ClampedArray(w*h*8)};
 const pixel=(x,y)=>Array.from(frame.data.slice((y*w*2+x)*4,(y*w*2+x)*4+4));
 rasterLeaf(projectSheet(w,h,40,0,1,true),w*2,h,front,frame,back,w);assert.deepEqual(pixel(180,40),[200,20,20,255]);assert.equal(pixel(60,40)[3],0);
 rasterLeaf(projectSheet(w,h,40,1,1,true),w*2,h,front,frame,back,w);assert.deepEqual(pixel(60,40),[20,20,200,255]);assert.equal(pixel(180,40)[3],0);
 rasterLeaf(projectSheet(w,h,40,0,-1,true),w*2,h,front,frame,back,w);assert.deepEqual(pixel(60,40),[200,20,20,255]);
 rasterLeaf(projectSheet(w,h,40,1,-1,true),w*2,h,front,frame,back,w);assert.deepEqual(pixel(180,40),[20,20,200,255]);
});

 test("drag tracks the projected free edge to subpixel precision, returning to a flat resting page",()=>{
 for(const spread of [false,true])for(const direction of [1,-1]){let previous=0;
 for(const ratio of [...[0,.03,.10,.22,.35,.60,.85,1],...(spread?[1.2,1.5,1.8,1.95]:[])]){const phase=dragPhase(500,350,48,ratio,direction,spread);assert.ok(phase>=previous);assert.ok(Math.abs(projectedFreeEdge(500,350,48,phase,direction,spread)-ratio*500)<.15);previous=phase;}
 assert.equal(dragPhase(500,350,48,0,direction,spread),0);
 }
 });

 test("one moving compositor surface covers the complete curved leaf across both pages",()=>{
 const paper=500,h=350,w=1000,surface=paper*1.08+4;
 for(const direction of [1,-1])for(let i=0;i<=100;i++){const panels=projectSheet(paper,h,48,i/100,direction,true,true),xs=panels.flatMap(p=>p.points.map(q=>q[0]));const min=Math.min(...xs),max=Math.max(...xs),offset=Math.max(0,Math.min(w-surface,min-2));assert.ok(min>=offset-1e-8);assert.ok(max<=offset+surface+1e-8);}
 });

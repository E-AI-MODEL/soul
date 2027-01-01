const MODELS=@@MODELS@@;
const VERTEX_OBJ=`
attribute vec3 p;attribute vec3 n;attribute vec3 col;attribute vec4 origin;
uniform vec4 rot;uniform vec4 cam;uniform vec2 shift;uniform float progress;uniform float isWorld;uniform float time;
varying vec3 vCol;varying vec3 vNormal;varying vec3 vPos;varying float vVis;
void main(){
 float g=isWorld>.5?smoothstep(origin.w,origin.w+.23,progress):1.0;vVis=g;
 vec3 aa=origin.xyz;vec3 pos=aa+(p-aa)*g;
 if(isWorld>.5)pos.y+=aa.y*(cam.z-1.0); 
 float vx=rot.x*pos.x+rot.y*pos.z;float qz=-rot.y*pos.x+rot.x*pos.z;
 float vy=-rot.z*qz+rot.w*pos.y;float depth=rot.w*qz+rot.z*pos.y;float w=1.0-depth/cam.w;
 gl_Position=vec4(vx*cam.x+shift.x*w,vy*cam.y+shift.y*w,-depth/6.0,w);
 vCol=col;vNormal=n;vPos=pos;
}`;
const FRAG_OBJ=`
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec3 vCol;varying vec3 vNormal;varying vec3 vPos;varying float vVis;uniform float isWorld;
void main(){if(vVis<.035)discard;vec3 n=normalize(vNormal);float dif=max(0.0,dot(n,normalize(vec3(-.6,.95,.65))));float rim=pow(max(0.,dot(n,normalize(vec3(.8,.3,-.6)))),3.0)*.15;
 float spec=pow(max(0.,dot(n,normalize(vec3(-.35,.8,.44)))),20.0)*.12;
 float grain=fract(sin(dot(vPos*71.,vec3(12.9898,78.233,37.719)))*43758.5453)-.5;
 vec3 rgb=vCol*(.39+.65*dif)+rim*vec3(.42,.56,.58)+spec*vec3(1.,.88,.65)+grain*.033;
 gl_FragColor=vec4(clamp(rgb,0.,1.),1.);}
`;
function rotPoint(v,r){let [x,y,z]=v,[a,b,c]=r;let yy=Math.cos(a)*y-Math.sin(a)*z,zz=Math.sin(a)*y+Math.cos(a)*z;y=yy;z=zz;let xx=Math.cos(b)*x+Math.sin(b)*z;zz=-Math.sin(b)*x+Math.cos(b)*z;x=xx;z=zz;xx=Math.cos(c)*x-Math.sin(c)*y;yy=Math.sin(c)*x+Math.cos(c)*y;return [xx,yy,z]}
function norm(v){let l=Math.hypot(...v)||1;return v.map(x=>x/l)}
function colOf(h){return [parseInt(h.slice(1,3),16)/255,parseInt(h.slice(3,5),16)/255,parseInt(h.slice(5,7),16)/255]}
function primitiveMesh(k,quality){
 let a=[];
 function tri(p1,n1,p2,n2,p3,n3){a.push([p1,n1],[p2,n2],[p3,n3])}
 if(k==='sphere'){let nLat=quality?14:5,nLon=quality?20:8;
  function pt(t,p){return [Math.sin(t)*Math.cos(p),Math.cos(t),Math.sin(t)*Math.sin(p)]}
  for(let i=0;i<nLat;i++)for(let j=0;j<nLon;j++){let v1=pt(i*Math.PI/nLat,j*2*Math.PI/nLon),v2=pt((i+1)*Math.PI/nLat,j*2*Math.PI/nLon),v3=pt((i+1)*Math.PI/nLat,(j+1)*2*Math.PI/nLon),v4=pt(i*Math.PI/nLat,(j+1)*2*Math.PI/nLon);tri(v1,v1,v2,v2,v3,v3);tri(v1,v1,v3,v3,v4,v4)}
 }else if(k==='torus'){let U=quality?30:14,V=quality?8:5;
 function pos(a,b){return [(1+.10*Math.cos(b))*Math.cos(a),.10*Math.sin(b),(1+.10*Math.cos(b))*Math.sin(a)]}
 function nn(a,b){return [Math.cos(b)*Math.cos(a),Math.sin(b),Math.cos(b)*Math.sin(a)]}
 for(let i=0;i<U;i++)for(let j=0;j<V;j++){let u=i*2*Math.PI/U,v=j*2*Math.PI/V,un=(i+1)*2*Math.PI/U,vn=(j+1)*2*Math.PI/V;tri(pos(u,v),nn(u,v),pos(un,v),nn(un,v),pos(un,vn),nn(un,vn));tri(pos(u,v),nn(u,v),pos(un,vn),nn(un,vn),pos(u,vn),nn(u,vn))}
 }else if(k==='box'){
 let faces=[[[1,0,0],[[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,1]]],[[-1,0,0],[[-1,-1,1],[-1,1,1],[-1,1,-1],[-1,-1,-1]]],[[0,1,0],[[-1,1,-1],[-1,1,1],[1,1,1],[1,1,-1]]],[[0,-1,0],[[-1,-1,1],[-1,-1,-1],[1,-1,-1],[1,-1,1]]],[[0,0,1],[[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]]],[[0,0,-1],[[1,-1,-1],[-1,-1,-1],[-1,1,-1],[1,1,-1]]]];
 for(let [n,v] of faces){tri(v[0],n,v[1],n,v[2],n);tri(v[0],n,v[2],n,v[3],n)}
 }else{
 let N=quality?18:12,top=k==='cone'?0:k==='crater'?.47:1;
 for(let j=0;j<N;j++){let a=j*2*Math.PI/N,b=(j+1)*2*Math.PI/N,p1=[Math.cos(a),-1,Math.sin(a)],p2=[Math.cos(b),-1,Math.sin(b)],q1=[top*Math.cos(a),1,top*Math.sin(a)],q2=[top*Math.cos(b),1,top*Math.sin(b)],n1=norm([Math.cos(a),(1-top)/2,Math.sin(a)]),n2=norm([Math.cos(b),(1-top)/2,Math.sin(b)]);tri(p1,n1,q1,n1,q2,n2);tri(p1,n1,q2,n2,p2,n2);tri([0,-1,0],[0,-1,0],p2,[0,-1,0],p1,[0,-1,0]);if(top)tri([0,1,0],[0,1,0],q1,[0,1,0],q2,[0,1,0])}
 }
 return a
}
const primCache=new Map();
function makeObjectMesh(parts,highQuality=false){
 let out=[];
 for(const part of parts){let k=part.k||'sphere';if(k==='waterStrip'){let color=colOf(part.c);for(let t of part.tris){for(let q of t.v){out.push(...q.p,0,1,0,...color,...q.a,t.d)}}continue}let key=k+highQuality;let prim=primCache.get(key);if(!prim){prim=primitiveMesh(k,highQuality);primCache.set(key,prim)}
 let s=part.s.slice();if(k==='torus')s[1]=s[0]*.88;let color=colOf(part.c),p=part.p,r=part.r||[0,0,0],anchor=part.a||p,delay=part.d||0;
 for(let [q,n] of prim){let v=rotPoint(q.map((x,i)=>x*s[i]),r),normal=norm(rotPoint(n.map((x,i)=>x/Math.max(.0001,s[i])),r));out.push(v[0]+p[0],v[1]+p[1],v[2]+p[2],...normal,...color,...anchor,delay)}
 }
 return new Float32Array(out)
}
function program(gl,vs,fs){function sh(t,s){let x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x}let p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,vs));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p}
function createObjectRenderer(gl,parts,high,presetWorld){
 let prog=program(gl,VERTEX_OBJ,FRAG_OBJ),vertices=makeObjectMesh(parts,high),buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STATIC_DRAW);
 let attr=[['p',3,0],['n',3,3],['col',3,6],['origin',4,9]].map(([n,k,o])=>[gl.getAttribLocation(prog,n),k,o]),uni=Object.fromEntries(['rot','cam','shift','progress','isWorld'].map(n=>[n,gl.getUniformLocation(prog,n)]));
 return {count:vertices.length/13,render(c,progress,world=presetWorld){gl.useProgram(prog);gl.bindBuffer(gl.ARRAY_BUFFER,buf);for(let [n,k,o] of attr)if(n>=0){gl.enableVertexAttribArray(n);gl.vertexAttribPointer(n,k,gl.FLOAT,false,52,o*4)}
 gl.uniform4f(uni.rot,c.cY,c.sY,c.ct,c.st);gl.uniform4f(uni.cam,c.sx,c.sy,c.a,c.dist);gl.uniform2f(uni.shift,c.shiftX,c.shiftY);gl.uniform1f(uni.progress,progress);gl.uniform1f(uni.isWorld,world?1:0);gl.drawArrays(gl.TRIANGLES,0,vertices.length/13)},dispose(){gl.deleteBuffer(buf);gl.deleteProgram(prog)}}
}
function ground(u,v){return [(u-.5)*3,relief(u,v),(v-.5)*2]}
function worldParts(){
 let out=[],seed=98233;function rnd(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}
 function obj(k,p,s,c,d,r=[0,0,0],a=p){out.push({k,p,s,c,d,r,a})}
 function local(u,v,k,dy,s,c,d,r=[0,0,0]){let a=ground(u,v);obj(k,[a[0],a[1]+dy,a[2]],s,c,d,r,a)}
 function tree(u,v,sz,d){const a=ground(u,v),x=a[0],y=a[1],z=a[2];obj('cylinder',[x,y+sz*.23,z],[sz*.10,sz*.23,sz*.10],'#725239',d,[0,0,0],a);if(rnd()<.18){for(let j=0;j<4;j++){let t=j*2*Math.PI/4;obj('sphere',[x+Math.cos(t)*sz*.16,y+sz*.64+sz*.1*Math.sin(t),z+Math.sin(t)*sz*.16],[sz*.29,sz*.22,sz*.27],j%2?'#668243':'#486e3d',d+.04*j,[0,0,0],a)}}else for(let k=0;k<3;k++)obj('cone',[x,y+sz*(.42+.21*k),z],[sz*(.32-.058*k),sz*.28,sz*(.32-.058*k)],['#32543c','#477346','#659551'][k],d+.04*k,[0,rnd()*Math.PI,0],a)}
 const zones=[{u:.31,v:.48,rx:.16,ry:.17,n:150},{u:.51,v:.695,rx:.28,ry:.095,n:220},{u:.24,v:.115,rx:.17,ry:.09,n:105},{u:.38,v:.30,rx:.06,ry:.10,n:25},{u:.91,v:.39,rx:.05,ry:.10,n:25}];
 for(let zone of zones)for(let i=0;i<zone.n;i++){let a=rnd()*2*Math.PI,r=Math.sqrt(rnd()),u=zone.u+Math.cos(a)*zone.rx*r,v=zone.v+Math.sin(a)*zone.ry*r;if(u>.08&&u<.95&&v>.06&&v<.87&&relief(u,v)<.23)tree(u,v,.035+rnd()*.066,.43+rnd()*.14)}
 // Rock spurs on the mountain ridges, partly embedded, as separate low formations.
 for(let [u,v,h,w] of [[.13,.25,.06,.037],[.16,.22,.07,.038],[.235,.185,.07,.045],[.265,.215,.05,.035],[.83,.18,.06,.034],[.916,.22,.06,.032],[.78,.24,.05,.034]]){
  local(u,v,'sphere',-.003,[w,h*.77,w*.62],u<.35?'#a9a69a':'#827965',.22,[.2,rnd()*3,.45])
 }
 // A solid diorama base, visible as the camera descends, rather than a sheet of paper.
 obj('box',[0,-.055,0],[1.502,.047,1.002],'#28464a',.19,[0,0,0],[0,-.055,0])
 // Runevaar mesas, layered blocks, not merely the map texture
 for(let [u,v,h,w] of [[.55,.155,.10,.10],[.60,.14,.12,.075],[.66,.18,.08,.065]]){
  for(let i=0;i<3;i++)local(u,v,'crater',h*(i+.15)/4,[w*(1-i*.18),h/9,w*.72*(1-i*.18)],['#924c2d','#ba653d','#ce8050'][i],.23+i*.035,[0,.2,0])
 }
 // A little mist sits over the northern woods and a plume rises over Telios.
 for(let j=0;j<7;j++){let u=.145+j*.019, v=.125+(j%3)*.016;local(u,v,'sphere',.125+.008*(j%3),[.048,.021,.028],j%2?'#c3c6b7':'#d7d7c6',.79+j*.018,[0,0,0])}
 for(let j=0;j<6;j++){let u=.857+j*.006,v=.535-j*.006;local(u,v,'sphere',.10+j*.027,[.025+j*.004,.021+j*.006,.026+j*.004],j%2?'#99948c':'#b8b2a1',.70+j*.035);}
 // Tualu: palms standing in real 3D
 for(let [u,v] of [[.092,.797],[.112,.802],[.119,.815],[.083,.813]]){
   let a=ground(u,v);obj('cylinder',[a[0],a[1]+.045,a[2]],[.008,.045,.009],'#865d39',.56,[0,0,.13],a);
   for(let j=0;j<6;j++){let a0=j*Math.PI/3;obj('sphere',[a[0]+.026*Math.cos(a0),a[1]+.088,a[2]+.026*Math.sin(a0)],[.044,.009,.014],'#527d42',.61,[0,-a0,-.17],a)}
 }
 // stone arch of Grus: twelve distinct blocks rising along its vertical curve
 let arch=ground(.249,.281);for(let i=0;i<13;i++){let a=i*Math.PI/12;obj('box',[arch[0]+.073*Math.cos(a),arch[1]+.073*Math.sin(a)+.022,arch[2]],[.016,.021,.022],i%2?'#a79371':'#c6af82',.63+i*.007,[0,0,a-Math.PI/2],arch)}for(let sx of [-1,1])obj('box',[arch[0]+sx*.073,arch[1]+.025,arch[2]],[.021,.031,.028],'#a89168',.60,[0,0,0],arch)
 // Koningsboom: branching trunk and broad canopy
 let a=ground(.574,.431);obj('cylinder',[a[0],a[1]+.055,a[2]],[.020,.055,.020],'#775135',.59,[0,0,0],a);for(let j=0;j<10;j++){let ang=j*2*Math.PI/10;obj('sphere',[a[0]+Math.cos(ang)*.050,a[1]+.113+.014*Math.sin(j),a[2]+Math.sin(ang)*.036],[.055,.035,.040],j%2?'#8a9b45':'#597b3c',.66,[0,0,0],a)}obj('sphere',[a[0],a[1]+.155,a[2]],[.055,.03,.046],'#89a04e',.70,[0,0,0],a);
 // Camp Otterstroom: timber platform with supports and bright pool
 a=ground(.306,.594);for(let x of [-.04,.04])for(let z of [-.035,.035])obj('box',[a[0]+x,a[1]+.045,a[2]+z],[.009,.047,.009],'#785135',.65,[0,0,0],a);obj('box',[a[0],a[1]+.091,a[2]],[.066,.009,.055],'#c38b4c',.69,[0,0,0],a);for(let i=0;i<2;i++)obj('box',[a[0]+(i?1:-1)*.025,a[1]+.151,a[2]],[.035,.011,.061],'#995737',.73,[0,0,(i?1:-1)*.55],a);local(.315,.626,'sphere',.009,[.069,.012,.040],'#52b9bc',.35);
 // Telios: independent conical crater, glowing lava pool, red fissures.
 local(.854,.535,'crater',.010,[.068,.022,.061],'#51453e',.25)
 local(.854,.535,'cylinder',.030,[.038,.006,.034],'#a7401f',.36)
 local(.854,.535,'sphere',.037,[.031,.006,.028],'#ed8532',.43)
 for(let i=0;i<4;i++){let ang=i*Math.PI/2;let u=.854+.019*Math.cos(ang),v=.535+.024*Math.sin(ang);local(u,v,'sphere',.012,[.012,.003,.045],'#d15e24',.45,[0,ang,0])}
 // Build the river as a continuous real mesh ribbon, sampled against the elevation surface.
 let path=[];for(let i=0;i<RIVER.length-1;i++){let p=RIVER[i],q=RIVER[i+1];for(let j=0;j<5;j++){let t=j/5;path.push([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t])}}path.push(RIVER.at(-1))
 let edges=path.map((pt,i)=>{let a=path[Math.max(0,i-1)],b=path[Math.min(path.length-1,i+1)],dx=(b[0]-a[0])*3,dz=(b[1]-a[1])*2,n=Math.hypot(dx,dz)||1,ux=-dz/n*.010/3,vy=dx/n*.010/2;
  return [-1,1].map(s=>{let u=pt[0]+s*ux,v=pt[1]+s*vy,p=ground(u,v);return {p:[p[0],p[1]+.016,p[2]],a:ground(...pt)}})});
 let tris=[];for(let i=0;i<edges.length-1;i++){let a=edges[i],b=edges[i+1],d=.29+i/edges.length*.10;tris.push({v:[a[0],a[1],b[1]],d},{v:[a[0],b[1],b[0]],d})}out.push({k:'waterStrip',c:'#4aadc2',tris});
 // lakes in Berg en Dal
 local(.855,.243,'sphere',.012,[.087,.014,.052],'#419da9',.33)
 local(.922,.17,'sphere',.010,[.045,.009,.03],'#53a6af',.33)
 return out
}
const WORLD_PARTS=worldParts();
let animalPaused=false,animalRenderer=null,animalFrame=0,animalAngle=-.40,animalTilt=1.40,animalZoom=1,animalTarget=null,animalDrag=null,animalGl=null,animalCanvas=null,animalViewId=null,animalTime=0;
function closeAnimal(){if(animalFrame)cancelAnimationFrame(animalFrame);animalFrame=0;if(animalRenderer)animalRenderer.dispose();animalRenderer=null;animalGl=null;animalCanvas=null;animalViewId=null}
function startAnimal(id){closeAnimal();let c=$('animalCanvas');animalCanvas=c;let gl;try{gl=c.getContext('webgl',{alpha:true,antialias:true});if(!gl)throw Error('WebGL');animalRenderer=createObjectRenderer(gl,MODELS[id],true,false);animalGl=gl;gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.clearColor(0,0,0,0)}catch(e){c.hidden=true;$('animalFallback').hidden=false;$('animalHotspot').hidden=true;return}
 $('animalFallback').hidden=true;c.hidden=false;animalAngle=-.36;animalTilt=1.40;animalZoom=1;animalTarget=null;animalPaused=false;animalViewId=id;animalTime=0;
 let ptr=null; c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);ptr={x:e.clientX,y:e.clientY};animalTarget=null};c.onpointermove=e=>{if(!ptr)return;animalAngle+=(e.clientX-ptr.x)*.012;animalTilt=Math.max(.56,Math.min(1.70,animalTilt+(e.clientY-ptr.y)*.006));ptr={x:e.clientX,y:e.clientY};};c.onpointerup=c.onpointercancel=()=>{ptr=null};c.onwheel=e=>{e.preventDefault();animalZoom=Math.max(.72,Math.min(1.7,animalZoom*Math.exp(-e.deltaY*.001)))};
 function draw(ts){if(!animalGl||!c.isConnected){closeAnimal();return}let box=c.getBoundingClientRect(),w=box.width||400,h=box.height||360,dpr=Math.min(devicePixelRatio||1,2),W=Math.round(w*dpr),H=Math.round(h*dpr);if(c.width!==W||c.height!==H){c.width=W;c.height=H}if(animalTarget){animalAngle+=(animalTarget.yaw-animalAngle)*.10;animalTilt+=(animalTarget.tilt-animalTilt)*.10;if(Math.abs(animalTarget.yaw-animalAngle)<.003&&Math.abs(animalTarget.tilt-animalTilt)<.003)animalTarget=null}else if(!ptr&&!reduced&&!animalPaused)animalAngle+=.0012;
 let py=Math.min(w/3.15,h/2.95)*animalZoom;let cam={w,h,sx:2*py/w,sy:2*py/h,cY:Math.cos(animalAngle),sY:Math.sin(animalAngle),ct:Math.cos(animalTilt),st:Math.sin(animalTilt),a:1,dist:9,shiftX:0,shiftY:-.65};let center=id==='stoffel'?.74:1.04;cam.shiftY=-(2*py/h)*Math.sin(animalTilt)*center;
 gl.viewport(0,0,W,H);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);animalRenderer.render(cam,1,false);
 let q={stoffel:[0,1.57,-.22],otis:[0,.97,.76],uliya:[.49,1.82,.38],lio:[.26,.15,.57]}[id], vx=cam.cY*q[0]+cam.sY*q[2],qz=-cam.sY*q[0]+cam.cY*q[2],vy=-cam.ct*qz+cam.st*q[1],dp=cam.st*qz+cam.ct*q[1],ww=1-dp/cam.dist,xx=(vx*cam.sx/ww+cam.shiftX+1)*w/2,yy=(1-vy*cam.sy/ww-cam.shiftY)*h/2;
 let hot=$('animalHotspot');if(hot){hot.style.left=xx+'px';hot.style.top=yy+'px';hot.hidden=xx<18||xx>w-18||yy<18||yy>h-18}
 animalFrame=requestAnimationFrame(draw)}
 animalFrame=requestAnimationFrame(draw)
}
function setAnimalView(v){animalPaused=true;const view={front:{yaw:0,tilt:1.40},side:{yaw:Math.PI/2,tilt:1.40},back:{yaw:Math.PI,tilt:1.40},top:{yaw:0,tilt:.15},detail:{yaw:0,tilt:1.25}}[v];if(!view)return;let y=view.yaw;while(y-animalAngle>Math.PI)y-=Math.PI*2;while(animalAngle-y>Math.PI)y+=Math.PI*2;animalTarget={yaw:y,tilt:view.tilt};animalZoom=v==='detail'?1.3:1}

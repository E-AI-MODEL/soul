'use strict';
/* Stoffels sterrenwereld — zelfstandige WebGL-module voor SOUL.
   Melkwegtechniek hergebruikt uit de EAI Melkwegatlas
   (website/tools/science-observatory/labs/melkweg): geseede stochastische
   sterverdeling, exponentiële schijf, logaritmische spiraalarmen met
   pitchhoek, verdikking/balk/halo/stof, camera met yaw/elevatie/zoom,
   begrensde pixelratio en prefers-reduced-motion. Zie bronnen.html. */

/* ---------- gegevens (volgorde en feiten kloppen; schaal schematisch) ---------- */
const PLANETEN = [
  { naam:'Mercurius', kleur:[0.62,0.55,0.48], kleur2:[0.42,0.36,0.31], type:1, baan:14, grootte:1.3,  snelheid:0.90,
    feit:'Mercurius is de kleinste planeet en staat het dichtst bij de zon. Overdag is het er gloeiend heet, in de nacht ijskoud.' },
  { naam:'Venus',     kleur:[0.95,0.76,0.45], kleur2:[0.85,0.58,0.30], type:2, baan:20, grootte:2.1,  snelheid:0.66,
    feit:'Venus schittert als een heldere ster aan de avondhemel. Onder haar dikke wolken is het heter dan in een oven.' },
  { naam:'Aarde',     kleur:[0.25,0.55,0.90], kleur2:[0.30,0.70,0.40], type:3, baan:27, grootte:2.2,  snelheid:0.50,
    feit:'Onze aarde! De enige planeet waarvan we weten dat er leven is. Kijk: blauwe zeeën, groen land en witte wolken.' },
  { naam:'Mars',      kleur:[0.85,0.42,0.25], kleur2:[0.62,0.28,0.16], type:4, baan:34, grootte:1.7,  snelheid:0.40,
    feit:'Mars is rood door roestig stof. Er staat de grootste vulkaan van het zonnestelsel: Olympus Mons, drie keer zo hoog als de Mount Everest.' },
  { naam:'Jupiter',   kleur:[0.88,0.72,0.52], kleur2:[0.72,0.50,0.34], type:5, baan:46, grootte:5.6,  snelheid:0.22,
    feit:'Jupiter is de grootste planeet: er passen meer dan duizend aardes in. De rode vlek is een storm die al honderden jaren raast.' },
  { naam:'Saturnus',  kleur:[0.92,0.80,0.58], kleur2:[0.78,0.64,0.42], type:5, baan:60, grootte:4.9,  snelheid:0.16, ring:true,
    feit:'Saturnus draagt ringen van ijs en steen. Ze zijn heel breed, maar op sommige plekken maar zo dun als een huis hoog is.' },
  { naam:'Uranus',    kleur:[0.55,0.85,0.85], kleur2:[0.40,0.72,0.78], type:6, baan:72, grootte:3.3,  snelheid:0.11,
    feit:'Uranus is een ijsreus die op zijn zij rolt. Zijn ringen staan daardoor bijna rechtop, als een hoepel om een bal.' },
  { naam:'Neptunus',  kleur:[0.30,0.45,0.95], kleur2:[0.20,0.32,0.78], type:6, baan:83, grootte:3.2,  snelheid:0.09,
    feit:'Neptunus is het verst van de zon. Nergens waait het harder: de wind raast er sneller dan een vliegtuig.' },
];

/* ---------- kleine wiskunde ---------- */
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,t)=>a+(b-a)*t;
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
/* geseede generator, zoals in de Melkwegatlas (xorshift) */
function randgen(seed){let x=seed|0||1;return()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return((x>>>0)/4294967296)}}
function mat4(){return new Float32Array(16)}
function ident(m){m.fill(0);m[0]=m[5]=m[10]=m[15]=1;return m}
function mul(a,b){const o=mat4();for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s}return o}
function persp(fov,asp,n,f){const m=mat4(),t=1/Math.tan(fov/2);m[0]=t/asp;m[5]=t;m[10]=(f+n)/(n-f);m[11]=-1;m[14]=2*f*n/(n-f);return m}
function look(e,c,up){const z=norm(sub(e,c)),x=norm(cross(up,z)),y=cross(z,x),m=ident(mat4());
  m[0]=x[0];m[4]=x[1];m[8]=x[2];m[1]=y[0];m[5]=y[1];m[9]=y[2];m[2]=z[0];m[6]=z[1];m[10]=z[2];
  m[12]=-dot(x,e);m[13]=-dot(y,e);m[14]=-dot(z,e);return m}
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
const scale=(a,s)=>[a[0]*s,a[1]*s,a[2]*s];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm=a=>{const l=Math.hypot(...a)||1;return[a[0]/l,a[1]/l,a[2]/l]};
function model(pos,rotY=0,rotX=0,rotZ=0,s=[1,1,1]){
  const cy=Math.cos(rotY),sy=Math.sin(rotY),cx=Math.cos(rotX),sx=Math.sin(rotX),cz=Math.cos(rotZ),sz=Math.sin(rotZ);
  const ry=ident(mat4());ry[0]=cy;ry[8]=sy;ry[2]=-sy;ry[10]=cy;
  const rx=ident(mat4());rx[5]=cx;rx[9]=sx;rx[6]=-sx;rx[10]=cx;
  const rz=ident(mat4());rz[0]=cz;rz[4]=sz;rz[1]=-sz;rz[5]=cz;
  const sc=ident(mat4());sc[0]=s[0];sc[5]=s[1];sc[10]=s[2];
  const tr=ident(mat4());tr[12]=pos[0];tr[13]=pos[1];tr[14]=pos[2];
  return mul(tr,mul(ry,mul(rx,mul(rz,sc))));
}

/* ---------- Melkwegmodel (vereenvoudigd uit de Melkwegatlas) ---------- */
function maakMelkweg(aantal,seed=20270101){
  const rand=randgen(seed);
  const normaal=()=>{let u=0,v=0;while(!u)u=rand();while(!v)v=rand();
    return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)};
  const exponentieel=s=>-Math.log(1-rand())*s;
  const pitch=12*Math.PI/180, pos=[],kleur=[],grootte=[];
  const palet=[[0.55,0.75,1],[1,0.82,0.58],[1,0.62,0.42],[0.85,0.90,1]];
  const zet=(x,y,z,c,a,s)=>{pos.push(x,y,z);kleur.push(c[0],c[1],c[2],a);grootte.push(s)};
  for(let i=0;i<aantal;i++){
    const deel=rand();
    if(deel<0.72){ /* schijf + spiraalarmen: exponentieel profiel, logaritmische armen */
      const arm=i%10<6, r=clamp(exponentieel(38)+exponentieel(38),6,270), idx=i%4;
      const theta=arm?idx*Math.PI/2+Math.log(Math.max(4,r)/30)/Math.tan(pitch)+normaal()*(0.16+0.1*r/300)
                     :rand()*2*Math.PI;
      const jong=arm&&rand()<0.39, dik=rand()<0.12;
      const h=dik?13:jong?2:4.2, z=exponentieel(h)*(rand()<0.5?-1:1);
      zet(r*Math.cos(theta),z,r*Math.sin(theta),palet[jong?0:dik?2:rand()<0.5?1:3],
          0.25+rand()*0.75,rand()<0.03?2.6:rand()<0.22?1.7:1.1);
    }else if(deel<0.82){ /* centrale verdikking */
      zet(normaal()*16,normaal()*9,normaal()*13,palet[rand()<0.75?1:3],0.3+rand()*0.7,rand()<0.08?2.2:1.2);
    }else if(deel<0.88){ /* balk */
      const x=normaal()*32,y=normaal()*7,z=normaal()*5,t=0.46;
      zet(x*Math.cos(t)-z*Math.sin(t),y,x*Math.sin(t)+z*Math.cos(t),palet[rand()<0.6?1:3],0.35+rand()*0.6,1.4);
    }else if(deel<0.95){ /* halo */
      const r=34+Math.sqrt(rand())*300,th=rand()*2*Math.PI,y=(rand()*2-1)*r*0.7;
      const rr=Math.sqrt(Math.max(0,r*r-y*y));
      zet(rr*Math.cos(th),y,rr*Math.sin(th),palet[rand()<0.5?1:3],0.10+rand()*0.3,1.0);
    }else{ /* stof: donkere, zachte punten langs de armen */
      const r=clamp(exponentieel(60)+exponentieel(55),8,260),arm=i%4;
      const theta=arm*Math.PI/2+Math.log(Math.max(4,r)/30)/Math.tan(pitch)+normaal()*0.19;
      zet(r*Math.cos(theta),normaal()*1.4,r*Math.sin(theta),[0.16,0.13,0.20],0.05+rand()*0.13,2.5+rand()*3);
    }
  }
  return{pos:new Float32Array(pos),kleur:new Float32Array(kleur),grootte:new Float32Array(grootte),aantal};
}

/* ---------- WebGL ---------- */
const canvas=document.getElementById('ruimte');
const gl=canvas.getContext('webgl',{antialias:true,alpha:false});
const verminderBeweging=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(!gl){document.getElementById('terugval').hidden=false;throw new Error('geen WebGL')}

function programma(vs,fs){
  const maak=(type,src)=>{const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s};
  const p=gl.createProgram();gl.attachShader(p,maak(gl.VERTEX_SHADER,vs));
  gl.attachShader(p,maak(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);
  if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const u={};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);
  for(let i=0;i<n;i++){const info=gl.getActiveUniform(p,i);u[info.name]=gl.getUniformLocation(p,info.name)}
  return{p,u};
}
const bolProg=programma(`
attribute vec3 pos;attribute vec3 nor;attribute vec2 uv;
uniform mat4 mvp;uniform mat4 model;
varying vec3 vNor;varying vec3 vPos;varying vec2 vUv;
void main(){vec4 wp=model*vec4(pos,1.0);vPos=wp.xyz;vNor=normalize(mat3(model[0].xyz,model[1].xyz,model[2].xyz)*nor);
vUv=uv;gl_Position=mvp*vec4(pos,1.0);}`,`
precision highp float;
uniform vec3 kleur;uniform vec3 kleur2;uniform vec3 zonPos;uniform vec3 oog;
uniform float type;uniform float tijd;uniform float licht;
varying vec3 vNor;varying vec3 vPos;varying vec2 vUv;
float hash(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float ruis(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return ruis(p)*0.55+ruis(p*2.3)*0.3+ruis(p*5.1)*0.15;}
void main(){
 vec3 d=normalize(vNor);vec3 basis=kleur;
 if(type>0.5&&type<1.5){basis=mix(kleur2,kleur,fbm(d*7.0));basis*=0.85+0.3*step(0.86,ruis(d*26.0));}
 else if(type>1.5&&type<2.5){float w=fbm(d*3.0+vec3(tijd*0.01,0.0,0.0));basis=mix(kleur2,kleur,smoothstep(0.25,0.8,w));}
 else if(type>2.5&&type<3.5){float land=smoothstep(0.52,0.56,fbm(d*3.4+7.0));
   vec3 zee=mix(vec3(0.08,0.30,0.72),kleur,fbm(d*5.0));
   vec3 grond=mix(kleur2,vec3(0.76,0.66,0.38),smoothstep(0.4,0.75,fbm(d*6.0+3.0)));
   basis=mix(zee,grond,land);
   float wolk=smoothstep(0.62,0.85,fbm(d*4.2+vec3(tijd*0.008,0.0,0.0)));
   basis=mix(basis,vec3(1.0),wolk*0.55);
   basis=mix(basis,vec3(0.97),smoothstep(0.86,0.97,abs(d.y)));}
 else if(type>3.5&&type<4.5){basis=mix(kleur2,kleur,fbm(d*5.0));
   basis=mix(basis,vec3(0.95,0.88,0.80),smoothstep(0.90,0.99,abs(d.y)));}
 else if(type>4.5&&type<5.5){float band=0.5+0.5*sin(d.y*22.0+fbm(d*4.0)*3.0);
   basis=mix(kleur2,kleur,band);
   if(kleur.r>0.86&&kleur.g<0.76){float vlek=smoothstep(0.16,0.05,length((d-vec3(0.55,-0.28,0.79))*vec3(1.0,1.7,1.0)));
     basis=mix(basis,vec3(0.82,0.32,0.18),vlek*0.85);}}
 else if(type>5.5){float band=0.5+0.5*sin(d.y*9.0+fbm(d*3.0)*1.6);basis=mix(kleur2,kleur,0.35+0.4*band);}
 vec3 L=normalize(zonPos-vPos);vec3 V=normalize(oog-vPos);
 float diff=max(dot(d,L),0.0);
 float rand=pow(1.0-max(dot(d,V),0.0),3.0);
 vec3 uit=basis*(0.16+licht*(0.25+0.95*diff));
 uit+=kleur*rand*0.35*licht;
 gl_FragColor=vec4(uit,1.0);}`);
const puntProg=programma(`
attribute vec3 pos;attribute vec4 kleur;attribute float grootte;
uniform mat4 mvp;uniform float schaal;uniform float tijd;uniform float twinkel;
varying vec4 vKleur;
void main(){vec4 mv=mvp*vec4(pos,1.0);gl_Position=mv;
 float tw=1.0-twinkel*0.35*(0.5+0.5*sin(tijd*2.0+pos.x*1.7+pos.y*2.3));
 gl_PointSize=clamp(grootte*schaal/max(60.0,-mv.z),1.0,9.0);
 vKleur=vec4(kleur.rgb,kleur.a*tw);}`,`
precision highp float;varying vec4 vKleur;
void main(){vec2 c=gl_PointCoord-0.5;float d=length(c);
 float a=smoothstep(0.5,0.05,d)*vKleur.a;if(a<0.004)discard;
 gl_FragColor=vec4(vKleur.rgb,a);}`);
const vlakProg=programma(`
attribute vec3 pos;attribute vec2 uv;uniform mat4 mvp;varying vec2 vUv;varying vec3 vPos;
void main(){vUv=uv;vPos=pos;gl_Position=mvp*vec4(pos,1.0);}`,`
precision highp float;uniform vec3 kleur;uniform float alpha;uniform float ring;
varying vec2 vUv;varying vec3 vPos;
void main(){float a=alpha;
 if(ring>0.5){float r=length(vPos.xz);a*=0.35+0.65*abs(sin(r*7.0));a*=smoothstep(1.0,0.82,r)*smoothstep(0.52,0.62,r);}
 gl_FragColor=vec4(kleur,a);}`);

function buffer(data){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
  gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);return b}
function bolGeometrie(seg=40,ringen=28){
  const pos=[],nor=[],uv=[],idx=[];
  for(let j=0;j<=ringen;j++){const phi=j/ringen*Math.PI;
    for(let i=0;i<=seg;i++){const th=i/seg*2*Math.PI;
      const x=Math.sin(phi)*Math.cos(th),y=Math.cos(phi),z=Math.sin(phi)*Math.sin(th);
      pos.push(x,y,z);nor.push(x,y,z);uv.push(i/seg,j/ringen)}}
  for(let j=0;j<ringen;j++)for(let i=0;i<seg;i++){
    const a=j*(seg+1)+i,b=a+seg+1;idx.push(a,b,a+1,b,b+1,a+1)}
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(idx),gl.STATIC_DRAW);
  return{pos:buffer(new Float32Array(pos)),nor:buffer(new Float32Array(nor)),
         uv:buffer(new Float32Array(uv)),idx:ib,aantal:idx.length};
}
function schijfGeometrie(seg=72){
  const pos=[0,0,0],uv=[0.5,0.5],idx=[];
  for(let i=0;i<=seg;i++){const t=i/seg*2*Math.PI;
    pos.push(Math.cos(t),0,Math.sin(t));uv.push(0.5+Math.cos(t)/2,0.5+Math.sin(t)/2)}
  for(let i=1;i<=seg;i++)idx.push(0,i,i+1);
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(idx),gl.STATIC_DRAW);
  return{pos:buffer(new Float32Array(pos)),uv:buffer(new Float32Array(uv)),idx:ib,aantal:idx.length};
}
function puntenBuffer(data){
  return{pos:buffer(data.pos),kleur:buffer(data.kleur),grootte:buffer(data.grootte),aantal:data.aantal};
}
const bol=bolGeometrie(), schijf=schijfGeometrie();

/* achtergrondsterren + vuurvliegjes bij Stoffel */
function strooi(aantal,straal,seed,yMin,yMax){
  const rand=randgen(seed),pos=[],kleur=[],grootte=[];
  for(let i=0;i<aantal;i++){const th=rand()*2*Math.PI,ph=Math.acos(2*rand()-1);
    const r=straal*(0.75+rand()*0.25);
    pos.push(r*Math.sin(ph)*Math.cos(th),clamp(r*Math.cos(ph),yMin,yMax),r*Math.sin(ph)*Math.sin(th));
    const warm=rand()<0.3;kleur.push(warm?1:0.8,warm?0.82:0.88,1,0.35+rand()*0.65);
    grootte.push(rand()<0.04?3:1.4)}
  return puntenBuffer({pos:new Float32Array(pos),kleur:new Float32Array(kleur),
    grootte:new Float32Array(grootte),aantal});
}
const hemel=strooi(1600,1500,777,-200,1400);
const melkwegData=maakMelkweg(innerWidth<700?5200:9500);
const melkweg=puntenBuffer(melkwegData);

/* ---------- wereldopbouw ---------- */
const ZON=[0,26,-300], MELKWEG=[0,30,-1150];
const staat={scene:'stoffel',planeet:-1,tijd:0,baanTijd:0,
  oog:[0,7.5,26],doel:[0,3.2,0],yaw:0.35,elev:0.42,afstand:150,
  vlucht:null,spin:0,labels:[]};
PLANETEN.forEach((p,i)=>{p.hoek=i*2.4+0.6;p.pos=[0,0,0];p.spin=randgen(100+i)()*6});
const hint=document.getElementById('hint'),kaart=document.getElementById('kaart'),
  kaartNaam=document.getElementById('kaartNaam'),kaartTekst=document.getElementById('kaartTekst'),
  kaartSchaal=document.getElementById('kaartSchaal'),status=document.getElementById('status'),
  knopVerder=document.getElementById('knopVerder'),knopTerug=document.getElementById('knopTerug'),
  knopPlaneten=document.getElementById('knopPlaneten');
PLANETEN.forEach(p=>{const el=document.createElement('div');el.textContent=p.naam;
  el.style.cssText='position:absolute;transform:translate(-50%,0);color:#ffe9bd;font-weight:700;'+
   'font-size:15px;text-shadow:0 1px 8px #000;pointer-events:none;display:none';
  document.getElementById('wereld').appendChild(el);p.label=el});

function vliegNaar(oog,doel,duur=2600,daarna){
  if(verminderBeweging)duur=60;
  staat.vlucht={vanOog:[...staat.oog],vanDoel:[...staat.doel],oog,doel,
    start:performance.now(),duur,daarna};
}
function zetUI(){
  const ill=document.getElementById('illustratie');
  if(ill&&staat.scene!=='stoffel')ill.classList.add('reis');
  const s=staat.scene;
  knopVerder.hidden=!(s==='zonnestelsel'||s==='planeet');
  knopTerug.hidden=s==='stoffel';
  knopPlaneten.hidden=s!=='planeet';
  kaart.hidden=!(s==='planeet'||s==='melkweg');
  hint.textContent=s==='stoffel'?'Tik op Stoffels schild'
    :s==='zonnestelsel'?'Sleep om rond te kijken · tik op een planeet'
    :s==='planeet'?'Sleep om de planeet te draaien'
    :'Dit is ons sterrenstelsel: de Melkweg';
  status.textContent=hint.textContent;
}
let naarZonnestelsel=function(){
  staat.scene='zonnestelsel';staat.planeet=-1;staat.afstand=138;staat.yaw=0.35;staat.elev=0.34;
  vliegNaar(baanOog(),ZON,3000);zetUI();
}
function naarMelkweg(){
  staat.scene='melkweg';staat.planeet=-1;staat.afstand=620;staat.yaw=0.5;staat.elev=0.62;
  kaartNaam.textContent='De Melkweg';
  kaartTekst.textContent='Onze zon is maar één van honderden miljarden sterren. Kijk: daar woont de zon, in een spiraalarm.';
  kaartSchaal.textContent='Een model van de Melkweg — geen foto. Sleep om eromheen te vliegen.';
  vliegNaar(baanOog(),MELKWEG,3600);zetUI();
}
let naarStoffel=function(){
  staat.scene='stoffel';staat.planeet=-1;
  vliegNaar([0,7.5,26],[0,3.2,0],3200);zetUI();
}
function kiesPlaneet(i){
  staat.scene='planeet';staat.planeet=i;staat.spin=0;
  const p=PLANETEN[i];
  kaartNaam.textContent=p.naam;kaartTekst.textContent=p.feit;
  kaartSchaal.textContent='Planeet '+(i+1)+' van 8 vanaf de zon. Groottes en afstanden zijn verkleind om alles te kunnen zien.';
  zetUI();
}
function baanOog(){
  const c=staat.scene==='melkweg'?MELKWEG:ZON;
  return[c[0]+staat.afstand*Math.cos(staat.elev)*Math.sin(staat.yaw),
         c[1]+staat.afstand*Math.sin(staat.elev),
         c[2]+staat.afstand*Math.cos(staat.elev)*Math.cos(staat.yaw)];
}
const illustratie=document.getElementById('illustratie');
document.getElementById('schildKnop').onclick=()=>naarZonnestelsel();
const _naarZonnestelsel=naarZonnestelsel;
naarZonnestelsel=function(){illustratie.classList.add('reis');_naarZonnestelsel()};
const _naarStoffel=naarStoffel;
naarStoffel=function(){_naarStoffel();
  setTimeout(()=>illustratie.classList.remove('reis'),verminderBeweging?60:1400)};
knopVerder.onclick=naarMelkweg;
knopTerug.onclick=naarStoffel;
knopPlaneten.onclick=naarZonnestelsel;

/* ---------- tekenen ---------- */
let breedte=0,hoogte=0;
function maat(){
  const dpr=Math.min(devicePixelRatio||1,1.7);
  breedte=innerWidth;hoogte=innerHeight;
  canvas.width=Math.round(breedte*dpr);canvas.height=Math.round(hoogte*dpr);
  gl.viewport(0,0,canvas.width,canvas.height);
}
addEventListener('resize',maat);maat();

function tekenBol(mvp,modelM,kleur,kleur2,type,zonPos,licht=1){
  gl.useProgram(bolProg.p);
  const aPos=gl.getAttribLocation(bolProg.p,'pos'),aNor=gl.getAttribLocation(bolProg.p,'nor'),
        aUv=gl.getAttribLocation(bolProg.p,'uv');
  gl.bindBuffer(gl.ARRAY_BUFFER,bol.pos);gl.enableVertexAttribArray(aPos);gl.vertexAttribPointer(aPos,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,bol.nor);gl.enableVertexAttribArray(aNor);gl.vertexAttribPointer(aNor,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,bol.uv);gl.enableVertexAttribArray(aUv);gl.vertexAttribPointer(aUv,2,gl.FLOAT,false,0,0);
  gl.uniformMatrix4fv(bolProg.u.mvp,false,mul(mvp,modelM));
  gl.uniformMatrix4fv(bolProg.u.model,false,modelM);
  gl.uniform3fv(bolProg.u.kleur,kleur);gl.uniform3fv(bolProg.u.kleur2,kleur2);
  gl.uniform3fv(bolProg.u.zonPos,zonPos);gl.uniform3fv(bolProg.u.oog,staat.oog);
  gl.uniform1f(bolProg.u.type,type);gl.uniform1f(bolProg.u.tijd,staat.tijd);
  gl.uniform1f(bolProg.u.licht,licht);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,bol.idx);
  gl.drawElements(gl.TRIANGLES,bol.aantal,gl.UNSIGNED_SHORT,0);
}
function tekenPunten(mvp,data,schaal,twinkel=0.5){
  gl.useProgram(puntProg.p);
  const aPos=gl.getAttribLocation(puntProg.p,'pos'),aK=gl.getAttribLocation(puntProg.p,'kleur'),
        aG=gl.getAttribLocation(puntProg.p,'grootte');
  gl.bindBuffer(gl.ARRAY_BUFFER,data.pos);gl.enableVertexAttribArray(aPos);gl.vertexAttribPointer(aPos,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,data.kleur);gl.enableVertexAttribArray(aK);gl.vertexAttribPointer(aK,4,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,data.grootte);gl.enableVertexAttribArray(aG);gl.vertexAttribPointer(aG,1,gl.FLOAT,false,0,0);
  gl.uniformMatrix4fv(puntProg.u.mvp,false,mvp);
  gl.uniform1f(puntProg.u.schaal,schaal);gl.uniform1f(puntProg.u.tijd,staat.tijd);
  gl.uniform1f(puntProg.u.twinkel,verminderBeweging?0:twinkel);
  gl.drawArrays(gl.POINTS,0,data.aantal);
}
function tekenVlak(mvp,modelM,kleur,alpha,ring=0){
  gl.useProgram(vlakProg.p);
  const aPos=gl.getAttribLocation(vlakProg.p,'pos'),aUv=gl.getAttribLocation(vlakProg.p,'uv');
  gl.bindBuffer(gl.ARRAY_BUFFER,schijf.pos);gl.enableVertexAttribArray(aPos);gl.vertexAttribPointer(aPos,3,gl.FLOAT,false,0,0);
  gl.bindBuffer(gl.ARRAY_BUFFER,schijf.uv);gl.enableVertexAttribArray(aUv);gl.vertexAttribPointer(aUv,2,gl.FLOAT,false,0,0);
  gl.uniformMatrix4fv(vlakProg.u.mvp,false,mul(mvp,modelM));
  gl.uniform3fv(vlakProg.u.kleur,kleur);gl.uniform1f(vlakProg.u.alpha,alpha);
  gl.uniform1f(vlakProg.u.ring,ring);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,schijf.idx);
  gl.drawElements(gl.TRIANGLES,schijf.aantal,gl.UNSIGNED_SHORT,0);
}

let baanBuffer=null;
function tekenBaan(vp,straal){
  if(!baanBuffer){const pts=[];for(let i=0;i<=128;i++){const a=i/128*2*Math.PI;
    pts.push(Math.cos(a),0,Math.sin(a))}baanBuffer=buffer(new Float32Array(pts))}
  gl.useProgram(vlakProg.p);
  const aPos=gl.getAttribLocation(vlakProg.p,'pos');
  gl.bindBuffer(gl.ARRAY_BUFFER,baanBuffer);gl.enableVertexAttribArray(aPos);
  gl.vertexAttribPointer(aPos,3,gl.FLOAT,false,0,0);
  gl.uniformMatrix4fv(vlakProg.u.mvp,false,mul(vp,model(ZON,0,0,0,[straal,1,straal])));
  gl.uniform3fv(vlakProg.u.kleur,[0.65,0.75,1]);gl.uniform1f(vlakProg.u.alpha,0.28);
  gl.uniform1f(vlakProg.u.ring,0);
  gl.drawArrays(gl.LINE_STRIP,0,129);
}
function planeetPos(p){
  const a=p.hoek+staat.baanTijd*p.snelheid*0.14;
  return[ZON[0]+Math.cos(a)*p.baan,ZON[1],ZON[2]+Math.sin(a)*p.baan];
}
function tekenZonnestelsel(vp){
  /* zon met warme gloed */
  tekenBol(vp,model(ZON,staat.tijd*0.02,0,0,[7,7,7]),[1,0.72,0.25],[0.98,0.5,0.1],2,ZON,2.2);
  gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE);gl.depthMask(false);
  tekenBol(vp,model(ZON,0,0,0,[8.6,8.6,8.6]),[1,0.62,0.18],[1,0.5,0.1],0,ZON,0.35);
  gl.depthMask(true);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
  for(const p of PLANETEN){
    tekenBaan(vp,p.baan);
    p.pos=planeetPos(p);
    const spin=p.spin+staat.tijd*0.25+(staat.planeet===PLANETEN.indexOf(p)?staat.spin:0);
    tekenBol(vp,model(p.pos,spin,0.18,0,[p.grootte,p.grootte,p.grootte]),
      p.kleur,p.kleur2,p.type,ZON,1.15);
    if(p.ring)tekenVlak(vp,model(p.pos,0,0.42,0.18,[p.grootte*2.5,1,p.grootte*2.5]),
      [0.92,0.82,0.62],0.85,1);
    if(p.naam==='Aarde'){ /* maan */
      const ma=staat.tijd*0.9;
      tekenBol(vp,model(add(p.pos,[Math.cos(ma)*3.4,0.7,Math.sin(ma)*3.4]),0,0,0,[0.45,0.45,0.45]),
        [0.82,0.82,0.8],[0.6,0.6,0.58],1,ZON,1.1);
    }
  }
}
function tekenMelkweg(vp){
  const draai=verminderBeweging?0.4:0.4+staat.tijd*0.008;
  const m=model(MELKWEG,draai,0,0,[1,1,1]);
  gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE);gl.depthMask(false);
  tekenPunten(mul(vp,m),melkweg,520,0.25);
  /* warme kern */
  tekenBol(vp,model(MELKWEG,0,0,0,[15,7,15]),[1,0.8,0.52],[0.95,0.62,0.3],0,MELKWEG,0.28);
  /* onze zon in een spiraalarm */
  const zonInMelkweg=add(MELKWEG,[Math.cos(2.2)*128,4,Math.sin(2.2)*128]);
  tekenBol(vp,model(zonInMelkweg,0,0,0,[3.2,3.2,3.2]),[1,0.85,0.4],[1,0.7,0.2],0,zonInMelkweg,2.4);
  staat.zonInMelkweg=zonInMelkweg;
  gl.depthMask(true);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
}
function projecteer(punt,vp){
  const m=vp,x=punt[0],y=punt[1],z=punt[2];
  const cx=m[0]*x+m[4]*y+m[8]*z+m[12],cy=m[1]*x+m[5]*y+m[9]*z+m[13],
        cz=m[2]*x+m[6]*y+m[10]*z+m[14],cw=m[3]*x+m[7]*y+m[11]*z+m[15];
  if(cw<=0)return null;
  return{x:(cx/cw*0.5+0.5)*breedte,y:(0.5-cy/cw*0.5)*hoogte,diepte:cz/cw};
}
let vorig=performance.now();
function frame(nu){
  const dt=Math.min(0.05,(nu-vorig)/1000);vorig=nu;
  if(!verminderBeweging){staat.tijd+=dt;staat.baanTijd+=dt*(staat.scene==='planeet'?0.25:1)}
  if(staat.vlucht){
    const v=staat.vlucht,t=clamp((nu-v.start)/v.duur,0,1),e=ease(t);
    staat.oog=v.vanOog.map((a,i)=>lerp(a,v.oog[i],e));
    staat.doel=v.vanDoel.map((a,i)=>lerp(a,v.doel[i],e));
    if(t>=1){staat.vlucht=null;if(v.daarna)v.daarna()}
  }else if(staat.scene==='zonnestelsel'||staat.scene==='melkweg'){
    staat.oog=baanOog();staat.doel=staat.scene==='melkweg'?MELKWEG:ZON;
  }else if(staat.scene==='planeet'){
    const p=PLANETEN[staat.planeet];p.pos=planeetPos(p);
    const afstand=p.grootte*5.2+4;
    staat.doel=p.pos;
    staat.oog=add(p.pos,[Math.sin(staat.yaw)*Math.cos(staat.elev)*afstand,
      Math.sin(staat.elev)*afstand+1.2,Math.cos(staat.yaw)*Math.cos(staat.elev)*afstand]);
  }
  gl.clearColor(0.03,0.06,0.16,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
  const vp=mul(persp(0.92,breedte/hoogte,0.1,4200),look(staat.oog,staat.doel,[0,1,0]));
  staat.vp=vp;
  gl.depthMask(false);tekenPunten(vp,hemel,1500,0.6);gl.depthMask(true);
  if(staat.scene!=='melkweg')tekenZonnestelsel(vp);else tekenMelkweg(vp);
  /* labels alleen in het overzicht */
  for(const p of PLANETEN){
    if(staat.scene!=='zonnestelsel'){p.label.style.display='none';continue}
    const s=projecteer(add(p.pos,[0,p.grootte+1.6,0]),vp);
    if(!s||s.x<0||s.x>breedte||s.y<0||s.y>hoogte){p.label.style.display='none';continue}
    p.label.style.display='block';p.label.style.left=s.x+'px';p.label.style.top=s.y+'px';
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);zetUI();

/* ---------- bediening: tikken, slepen, knijpen ---------- */
const pointers=new Map();let sleepStart=null,knijpAfstand=0;
canvas.addEventListener('pointerdown',e=>{
  canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  sleepStart={x:e.clientX,y:e.clientY,t:performance.now()};
  if(pointers.size===2){const p=[...pointers.values()];
    knijpAfstand=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y)}
});
canvas.addEventListener('pointermove',e=>{
  if(!pointers.has(e.pointerId))return;
  const vorigP=pointers.get(e.pointerId);
  const dx=e.clientX-vorigP.x,dy=e.clientY-vorigP.y;
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(pointers.size===2){
    const p=[...pointers.values()],d=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
    if(knijpAfstand>0)zoom(knijpAfstand/d);knijpAfstand=d;return;
  }
  if(staat.scene==='zonnestelsel'||staat.scene==='melkweg'||staat.scene==='planeet'){
    staat.yaw-=dx*0.005;staat.elev=clamp(staat.elev+dy*0.004,-0.15,1.25);
    if(staat.scene==='planeet')staat.spin+=dx*0.01;
  }
});
function zoom(factor){
  if(staat.scene==='zonnestelsel')staat.afstand=clamp(staat.afstand*factor,55,260);
  if(staat.scene==='melkweg')staat.afstand=clamp(staat.afstand*factor,300,1100);
}
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(e.deltaY>0?1.09:0.92)},{passive:false});
canvas.addEventListener('pointerup',e=>{
  pointers.delete(e.pointerId);
  if(!sleepStart)return;
  const bewogen=Math.hypot(e.clientX-sleepStart.x,e.clientY-sleepStart.y);
  const duur=performance.now()-sleepStart.t;sleepStart=null;
  if(bewogen>14||duur>600)return; /* het was slepen, geen tik */
  tik(e.clientX,e.clientY);
});
canvas.addEventListener('pointercancel',e=>{pointers.delete(e.pointerId);sleepStart=null});
function tik(x,y){
  if(staat.scene==='stoffel'){naarZonnestelsel();return}
  if(staat.scene==='zonnestelsel'&&staat.vp){
    let beste=-1,besteAfstand=1e9;
    PLANETEN.forEach((p,i)=>{const s=projecteer(p.pos,staat.vp);if(!s)return;
      const d=Math.hypot(s.x-x,s.y-y),drempel=Math.max(44,p.grootte*14);
      if(d<drempel&&d<besteAfstand){beste=i;besteAfstand=d}});
    if(beste>=0)kiesPlaneet(beste);
  }
}
addEventListener('keydown',e=>{
  if(e.key==='Escape')naarStoffel();
  if(e.key==='ArrowRight'&&staat.scene==='planeet')kiesPlaneet((staat.planeet+1)%8);
  if(e.key==='ArrowLeft'&&staat.scene==='planeet')kiesPlaneet((staat.planeet+7)%8);
});

/* ---------- testhaken + startscene via URL ---------- */
window.__sterren={staat,PLANETEN,melkwegAantal:melkwegData.aantal,
  naarZonnestelsel,naarMelkweg,naarStoffel,kiesPlaneet,tik,maakMelkweg};
const q=new URLSearchParams(location.search);
if(q.get('scene'))document.getElementById('illustratie').classList.add('direct');
if(q.get('scene')==='zonnestelsel'){naarZonnestelsel();staat.vlucht=null;staat.oog=baanOog();staat.doel=ZON}
if(q.get('scene')==='melkweg'){naarMelkweg();staat.vlucht=null;staat.oog=baanOog();staat.doel=MELKWEG}
if(q.get('scene')==='planeet')kiesPlaneet(clamp(parseInt(q.get('planeet')||'2',10),0,7));
if(q.has('test')){
  const uit=[];
  uit.push('planeten='+PLANETEN.map(p=>p.naam).join(','));
  uit.push('melkwegpunten='+melkwegData.aantal);
  naarZonnestelsel();uit.push('scene='+staat.scene);
  kiesPlaneet(5);uit.push('planeet='+PLANETEN[staat.planeet].naam);
  naarMelkweg();uit.push('scene='+staat.scene);
  naarStoffel();uit.push('scene='+staat.scene);
  status.textContent='TEST '+uit.join(' | ');
  document.title='TEST '+uit.join(' | ');
}
if(typeof module!=='undefined'&&module.exports)
  module.exports={PLANETEN,maakMelkweg,randgen,ease};

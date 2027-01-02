'use strict';
/* Stoffels sterrenwereld — zelfstandige Three.js-module voor SOUL.
   Melkwegtechniek hergebruikt uit de EAI Melkwegatlas
   (website/tools/science-observatory/labs/melkweg): geseede stochastische
   sterverdeling, exponentiële schijf, logaritmische spiraalarmen met
   pitchhoek, verdikking/balk/halo/stof, camera met yaw/elevatie/zoom,
   begrensde pixelratio en prefers-reduced-motion. Zie bronnen.html. */

/* ---------- gegevens (volgorde en feiten kloppen; schaal schematisch) ---------- */
const PLANETEN = [
  { naam:'Mercurius', kleur:[0.66,0.58,0.50], kleur2:[0.46,0.40,0.34], type:1, baan:14, grootte:1.3,  snelheid:0.90,
    feit:'Mercurius is de kleinste planeet en staat het dichtst bij de zon. Overdag is het er gloeiend heet, in de nacht ijskoud.' },
  { naam:'Venus',     kleur:[0.93,0.76,0.50], kleur2:[0.82,0.60,0.36], type:2, baan:20, grootte:2.1,  snelheid:0.66,
    feit:'Venus schittert als een heldere ster aan de avondhemel. Onder haar dikke wolken is het heter dan in een oven.' },
  { naam:'Aarde',     kleur:[0.32,0.56,0.86], kleur2:[0.36,0.66,0.42], type:3, baan:27, grootte:2.2,  snelheid:0.50,
    feit:'Onze aarde! De enige planeet waarvan we weten dat er leven is. Kijk: blauwe zeeën, groen land en witte wolken.' },
  { naam:'Mars',      kleur:[0.82,0.46,0.30], kleur2:[0.60,0.32,0.20], type:4, baan:34, grootte:1.7,  snelheid:0.40,
    feit:'Mars is rood door roestig stof. Er staat de grootste vulkaan van het zonnestelsel: Olympus Mons, drie keer zo hoog als de Mount Everest.' },
  { naam:'Jupiter',   kleur:[0.87,0.73,0.55], kleur2:[0.71,0.53,0.38], type:5, baan:46, grootte:5.6,  snelheid:0.22,
    feit:'Jupiter is de grootste planeet: er passen meer dan duizend aardes in. De rode vlek is een storm die al honderden jaren raast.' },
  { naam:'Saturnus',  kleur:[0.90,0.79,0.60], kleur2:[0.76,0.64,0.45], type:5, baan:60, grootte:4.9,  snelheid:0.16, ring:true,
    feit:'Saturnus draagt ringen van ijs en steen. Ze zijn heel breed, maar op sommige plekken maar zo dun als een huis hoog is.' },
  { naam:'Uranus',    kleur:[0.58,0.82,0.81], kleur2:[0.44,0.70,0.75], type:6, baan:72, grootte:3.3,  snelheid:0.11,
    feit:'Uranus is een ijsreus die op zijn zij rolt. Zijn ringen staan daardoor bijna rechtop, als een hoepel om een bal.' },
  { naam:'Neptunus',  kleur:[0.36,0.48,0.90], kleur2:[0.25,0.35,0.74], type:6, baan:83, grootte:3.2,  snelheid:0.09,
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
  const palet=[[0.62,0.72,1],[1,0.84,0.62],[0.98,0.68,0.50],[0.88,0.88,1]];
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
      zet(r*Math.cos(theta),normaal()*1.4,r*Math.sin(theta),[0.20,0.16,0.28],0.05+rand()*0.13,2.5+rand()*3);
    }
  }
  return{pos:new Float32Array(pos),kleur:new Float32Array(kleur),grootte:new Float32Array(grootte),aantal};
}


/* ---------- Stoffel in 3D, gevouwen volgens de bronbestanden ----------
   Vorm, maten en onderdelen volgen research/v2/models.py (init('stoffel')):
   lichaam, gouden buikpantser, bruin schild met oranje rand en randplaten,
   plaatnaden, drie baanringen, centrale zon en precies acht planeetcirkels
   op het gebogen schildoppervlak, vier poten met drie tenen per voet,
   nek/kop/gezicht, warme bruine ogen met vanglicht, neusgaten, glimlach,
   staart. Kernkenmerken en kleurenpalet: references/stoffel-reference.jpg
   (huid licht #a6b423, huid donker #6f7c08, buikpantser #fdd02c,
   schild basis #944816, schild rand #ea7406, zon #fca301,
   planeetcirkels #fea106, tenen #fde0b5; hoogte:lengte circa 13:20).
   Waar models.py en het palet iets verschilden is naar het palet
   bijgestuurd; de onderdeelcoordinaten zijn ongewijzigd overgenomen. */
const hexRGB=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
function bouwStoffel(){
  const delen=[];
  const bal=(label,x,y,z,sx,sy,sz,c,r=[0,0,0])=>delen.push({label,p:[x,y,z],s:[sx,sy,sz],c,k:'bol',r});
  const staaf=(label,a,b,r,c)=>{
    const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],L=Math.hypot(...d);
    delen.push({label,p:[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2],s:[r,L/2,r],c,k:'staaf',
      r:[Math.atan2(d[2],Math.hypot(d[0],d[1])),0,Math.atan2(-d[0],d[1])]});
  };
  bal('lichaam',0,.66,-.16,.71,.44,.89,'#94b743');
  bal('buikpantser',0,.48,-.17,.73,.265,.88,'#e8b93a');
  bal('schildrand-onder',0,.78,-.21,.85,.27,1.01,'#c96a24');
  bal('schild',0,.99,-.22,.81,.55,.99,'#8f4c20');
  for(let i=0;i<24;i++){const a=i*2*Math.PI/24;
    bal('randplaat',.79*Math.cos(a),.83,-.22+.97*Math.sin(a),.097,.08,.105,'#dd8433');}
  for(let j=0;j<10;j++){const a=j*2*Math.PI/10,pts=[];
    for(let i=0;i<6;i++){const r=.38+.56*i/5;
      pts.push([.80*r*Math.cos(a),.99+.55*Math.sqrt(Math.max(.01,1-r*r))+.006,-.22+.98*r*Math.sin(a)]);}
    for(let i=0;i<5;i++)staaf('plaatnaad',pts[i],pts[i+1],.008,'#6e3a1f');}
  [.17,.235,.30].forEach((r,n)=>delen.push({label:'baanring',p:[0,1.55-.025*n,-.22],
    s:[r,.018,r],c:'#b06a28',k:'ring',r:[0,0,0]}));
  bal('zon',0,1.53,-.22,.18,.065,.18,'#fca301');
  bal('zonkern',0,1.565,-.22,.11,.04,.11,'#ffb835');
  const planeetKleuren=['#f2a83e','#f6bd45','#e08a2d','#ffb648','#e69a30','#ecb452','#df8d2f','#f7a43c'];
  for(let i=0;i<8;i++){const a=i*2*Math.PI/8,x=.53*Math.cos(a),z=-.22+.69*Math.sin(a);
    const y=.99+.55*Math.sqrt(Math.max(.05,1-(x/.77)**2-((z+.22)/.95)**2));
    bal('planeetcirkel '+(i+1),x,y+.035,z,.107,.064,.107,planeetKleuren[i]);
    bal('planeetkern',x,y+.085,z,.067,.022,.067,'#ffc056');}
  for(const sx of[-1,1])for(const z of[-.63,.37]){
    bal('poot',sx*.55,.36,z,.235,.32,.26,'#86ac38',[0,0,-sx*.15]);
    bal('voet',sx*.57,.17,z+.1,.255,.17,.28,'#a9bf4a');
    for(const j of[-1,0,1])bal('teen',sx*.57+j*.125,.105,z+.32,.070,.080,.067,'#f0d9a8');}
  bal('nek',0,.86,.54,.31,.38,.37,'#a3bc40');
  bal('kop',0,1.19,.88,.47,.46,.44,'#aac94a');
  bal('gezicht',0,1.12,1.12,.36,.25,.27,'#bcd657');
  for(const sign of[-1,1]){const X=sign*.213,y=1.31,z=1.205;
    bal('oogkas',X,y,z-.045,.202,.23,.075,'#b7ce4d');
    bal('oogwit',X,y,z+.005,.173,.198,.080,'#fff3db');
    bal('iris',X-sign*.015,y-.008,z+.070,.116,.143,.035,'#7c4a18');
    bal('pupil',X-sign*.015,y-.005,z+.099,.082,.112,.018,'#25160e');
    bal('vanglicht',X-sign*.045-.024,y+.058,z+.113,.029,.032,.009,'#fffdf1');
    bal('glinstering',X+.028,y-.044,z+.116,.012,.012,.007,'#ffe9bd');
    bal('wenkbrauw',X,y+.205,z-.035,.13,.025,.033,'#7d9632',[0,0,sign*.15]);}
  for(const sign of[-1,1])for(let j=0;j<3;j++) /* lange wimpers, oog-detail */
    staaf('wimper',[sign*(.27+j*.03),1.455+j*.01,1.26],[sign*(.345+j*.035),1.525+j*.015,1.23],.008,'#3d2a16');
  for(const y of[.36,.48,.60]){ /* segmenten in het buikpantser, onderaanzicht */
    const pts=[-.45,-.225,0,.225,.45].map(x=>[x,y,
      -.17+.88*Math.sqrt(Math.max(.02,1-(x/.73)**2-((y-.48)/.265)**2))+.005]);
    for(let i=0;i<4;i++)staaf('buiksegment',pts[i],pts[i+1],.009,'#c98f1f');}
  bal('snuit',0,1.085,1.323,.185,.10,.063,'#aac94a');
  for(const side of[-1,1])bal('neusgat',side*.054,1.11,1.378,.015,.013,.008,'#6f8d31');
  const lach=[-1,-.75,-.5,-.25,0,.25,.5,.75,1].map(t=>[.19*t,1.00+.055*t*t,1.345-.025*t*t]);
  for(let i=0;i<lach.length-1;i++)staaf('glimlach',lach[i],lach[i+1],.012,'#6e4c2a');
  bal('staart',0,.48,-1.12,.13,.12,.27,'#8eaf3c');
  return delen;
}
const STOFFEL=bouwStoffel();
const SCHILD_ZON_BRON=[0,1.53,-0.22]; /* centrale zon op het schild */

/* ---------- WebGL ---------- */
/* ---------- Three.js-wereld ----------
   Techniek geleend van openbare repos (zie docs/sterrenwereld.md):
   three.js (MIT, vendored in vendor/three.bundle.js, versie 0.188.0) met
   MeshPhysicalMaterial (sheen/clearcoat/diffuseRoughness) voor de klei-look,
   ACES-filmic tone mapping, PCFSoft schaduwen en RoomEnvironment-licht.
   Stoffel zelf is een SDF (smooth-min, Inigo Quilez MIT; aanpak van
   fournarin/claymation MIT) gebakken tot mesh met surface nets.
   Post: pmndrs/postprocessing (Zlib) + N8AO (CC0) + SMAA + bloom. */
import * as THREE from './vendor/three.bundle.js';

const canvas = document.getElementById('ruimte');
const verminderBeweging = matchMedia('(prefers-reduced-motion: reduce)').matches;
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
} catch (e) {
  document.getElementById('terugval').hidden = false;
  throw e;
}
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const camera = new THREE.PerspectiveCamera(46, innerWidth / innerHeight, 0.1, 5000);
const pmrem = new THREE.PMREMGenerator(renderer);
const omgeving = pmrem.fromScene(new THREE.RoomEnvironment(), 0.04).texture;

const sceneStoffel = new THREE.Scene();
const sceneRuimte = new THREE.Scene();
for (const s of [sceneStoffel, sceneRuimte]) {
  s.background = new THREE.Color(0x060f2b);
  s.environment = omgeving;
  s.environmentIntensity = 0.16;
}
sceneStoffel.fog = new THREE.FogExp2(0x07122e, 0.0075);

/* ---------- procedurele textures (palet uit het definitieve ontwerp) ---------- */
function maakCanvas(w, h, teken) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  teken(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
const gloedTexture = maakCanvas(256, 256, (g) => {
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, 'rgba(255,255,255,1)');
  r.addColorStop(0.25, 'rgba(255,240,200,0.55)');
  r.addColorStop(0.6, 'rgba(255,210,130,0.14)');
  r.addColorStop(1, 'rgba(255,200,110,0)');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256);
});
/* schildbovenzijde: bruine platen, naden, oranje rand, baanringen.
   De zon en acht planeetcirkels zijn verhoogde 3D-schijven erbovenop. */
const schildTexture = maakCanvas(1024, 1024, (g) => {
  const cx = 512, cy = 512;
  const basis = g.createRadialGradient(cx, cy, 60, cx, cy, 512);
  basis.addColorStop(0, '#a85a20'); basis.addColorStop(0.55, '#944816');
  basis.addColorStop(0.85, '#7c3a12'); basis.addColorStop(1, '#5f2c0d');
  g.fillStyle = basis; g.fillRect(0, 0, 1024, 1024);
  const rand = randgen(20270101);
  for (let i = 0; i < 2600; i++) { /* zachte korrel, geen harde pixels */
    const a = rand() * Math.PI * 2, r = Math.sqrt(rand()) * 500;
    g.fillStyle = `rgba(${rand() < 0.5 ? '255,190,110' : '40,18,4'},${0.03 + rand() * 0.05})`;
    g.beginPath(); g.arc(cx + Math.cos(a) * r, cy + Math.sin(a) * r, 2 + rand() * 9, 0, 7); g.fill();
  }
  /* platen: afwisselend iets lichter/donkerder, als gesculpte segmenten */
  for (let i = 0; i < 12; i++) {
    g.fillStyle = i % 2 ? 'rgba(255,190,110,0.07)' : 'rgba(30,12,2,0.10)';
    g.beginPath(); g.moveTo(cx, cy);
    g.arc(cx, cy, 448, i * Math.PI / 6 + 0.13, (i + 1) * Math.PI / 6 + 0.13);
    g.closePath(); g.fill();
  }
  /* plaatnaden: concentrische cirkels + radiale lijnen, ingegraveerd */
  const naad = (teken) => {
    g.strokeStyle = 'rgba(34,14,2,0.92)'; g.lineWidth = 13; teken();
    g.strokeStyle = 'rgba(255,205,135,0.38)'; g.lineWidth = 4; teken();
  };
  for (const r of [150, 235, 330, 425]) naad(() => { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.stroke(); });
  for (let i = 0; i < 12; i++) {
    const a = i * Math.PI / 6 + 0.13;
    naad(() => { g.beginPath();
      g.moveTo(cx + Math.cos(a) * 150, cy + Math.sin(a) * 150);
      g.lineTo(cx + Math.cos(a) * 435, cy + Math.sin(a) * 435); g.stroke(); });
  }
  /* baanringen om de zon, als in het ontwerp */
  for (const r of [140, 215, 282]) {
    g.strokeStyle = 'rgba(252,163,1,0.98)'; g.lineWidth = r === 282 ? 17 : 12;
    g.beginPath(); g.arc(cx, cy, r, 0, 7); g.stroke();
    g.strokeStyle = 'rgba(255,220,150,0.5)'; g.lineWidth = 3;
    g.beginPath(); g.arc(cx, cy, r - 5, 0, 7); g.stroke();
  }
  /* oranje rand met segmenten */
  g.strokeStyle = '#ea7406'; g.lineWidth = 64;
  g.beginPath(); g.arc(cx, cy, 478, 0, 7); g.stroke();
  g.strokeStyle = 'rgba(255,205,130,0.55)'; g.lineWidth = 10;
  g.beginPath(); g.arc(cx, cy, 452, 0, 7); g.stroke();
  g.strokeStyle = 'rgba(90,40,4,0.65)'; g.lineWidth = 6;
  for (let i = 0; i < 24; i++) {
    const a = i * Math.PI / 12;
    g.beginPath();
    g.moveTo(cx + Math.cos(a) * 448, cy + Math.sin(a) * 448);
    g.lineTo(cx + Math.cos(a) * 510, cy + Math.sin(a) * 510); g.stroke();
  }
});
const buikTexture = maakCanvas(512, 512, (g) => {
  const basis = g.createLinearGradient(0, 0, 0, 512);
  basis.addColorStop(0, '#fdd02c'); basis.addColorStop(1, '#eda91c');
  g.fillStyle = basis; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = 'rgba(146,90,8,0.75)'; g.lineWidth = 9;
  for (const y of [128, 256, 384]) { g.beginPath(); g.moveTo(30, y); g.lineTo(482, y); g.stroke(); }
  g.beginPath(); g.moveTo(256, 20); g.lineTo(256, 492); g.stroke();
  g.strokeStyle = 'rgba(255,244,190,0.5)'; g.lineWidth = 3;
  for (const y of [121, 249, 377]) { g.beginPath(); g.moveTo(30, y); g.lineTo(482, y); g.stroke(); }
});
const grondTexture = maakCanvas(1024, 1024, (g) => {
  const r = g.createRadialGradient(512, 512, 40, 512, 512, 512);
  r.addColorStop(0, 'rgba(30,84,74,1)');
  r.addColorStop(0.45, 'rgba(17,54,58,0.96)');
  r.addColorStop(0.78, 'rgba(14,44,62,0.55)');
  r.addColorStop(1, 'rgba(8,24,48,0)');
  g.fillStyle = r; g.fillRect(0, 0, 1024, 1024);
  const rand = randgen(777);
  for (let i = 0; i < 900; i++) {
    const a = rand() * Math.PI * 2, d = Math.sqrt(rand()) * 470;
    g.fillStyle = `rgba(${rand() < 0.4 ? '255,214,140' : '120,220,190'},${0.02 + rand() * 0.05})`;
    g.beginPath(); g.arc(512 + Math.cos(a) * d, 512 + Math.sin(a) * d, 1.5 + rand() * 4, 0, 7); g.fill();
  }
});
function planeetTexture(p, seed) {
  return maakCanvas(512, 256, (g) => {
    const rand = randgen(seed);
    const c1 = `rgb(${p.kleur.map(v => Math.round(v * 255)).join(',')})`;
    const c2 = `rgb(${p.kleur2.map(v => Math.round(v * 255)).join(',')})`;
    g.fillStyle = c1; g.fillRect(0, 0, 512, 256);
    if (p.type === 5) { /* gasreus: zachte banden */
      for (let y = 0; y < 256; y += 4) {
        const band = 0.5 + 0.5 * Math.sin(y * 0.11 + Math.sin(y * 0.021) * 2.4);
        g.fillStyle = band > 0.5 ? c2 : c1; g.globalAlpha = 0.35 + band * 0.4;
        g.fillRect(0, y, 512, 4);
      }
      g.globalAlpha = 1;
      if (p.naam === 'Jupiter') {
        const vlek = g.createRadialGradient(350, 158, 4, 350, 158, 44);
        vlek.addColorStop(0, 'rgba(214,84,44,0.95)'); vlek.addColorStop(1, 'rgba(214,84,44,0)');
        g.fillStyle = vlek; g.beginPath(); g.ellipse(350, 158, 52, 30, 0, 0, 7); g.fill();
      }
    } else if (p.type === 3) { /* aarde: zee, land, wolken, poolkappen */
      g.fillStyle = '#1d5fb8'; g.fillRect(0, 0, 512, 256);
      for (let i = 0; i < 46; i++) {
        const x = rand() * 512, y = 38 + rand() * 180, r = 14 + rand() * 46;
        g.fillStyle = rand() < 0.72 ? '#3f9e4d' : '#c9b06a';
        for (let j = 0; j < 7; j++) {
          g.beginPath();
          g.arc(x + (rand() - 0.5) * r * 1.5, y + (rand() - 0.5) * r * 0.8, r * (0.3 + rand() * 0.5), 0, 7);
          g.fill();
        }
      }
      g.fillStyle = 'rgba(255,255,255,0.92)';
      g.fillRect(0, 0, 512, 17); g.fillRect(0, 239, 512, 17);
      for (let i = 0; i < 90; i++) {
        g.fillStyle = `rgba(255,255,255,${0.25 + rand() * 0.5})`;
        g.beginPath(); g.ellipse(rand() * 512, rand() * 256, 18 + rand() * 42, 4 + rand() * 8, 0, 0, 7); g.fill();
      }
    } else { /* rots/ijs: zachte vlekken en kraters */
      for (let i = 0; i < 420; i++) {
        g.fillStyle = rand() < 0.5 ? c2 : c1; g.globalAlpha = 0.10 + rand() * 0.28;
        g.beginPath(); g.arc(rand() * 512, rand() * 256, 3 + rand() * 26, 0, 7); g.fill();
      }
      g.globalAlpha = 1;
      if (p.type === 1 || p.type === 4) for (let i = 0; i < 60; i++) {
        const x = rand() * 512, y = rand() * 256, r = 2 + rand() * 7;
        g.strokeStyle = 'rgba(0,0,0,0.28)'; g.lineWidth = 2;
        g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke();
      }
      if (p.type === 4) { g.fillStyle = 'rgba(255,244,230,0.95)'; g.fillRect(0, 0, 512, 13); g.fillRect(0, 243, 512, 13); }
    }
  });
}
const ringTexture = maakCanvas(512, 64, (g) => {
  const rand = randgen(99);
  for (let x = 0; x < 512; x += 2) {
    const t = x / 512, a = Math.sin(t * Math.PI) * (0.35 + rand() * 0.6);
    g.fillStyle = `rgba(238,214,170,${a.toFixed(3)})`; g.fillRect(x, 0, 2, 64);
  }
});
ringTexture.wrapS = THREE.RepeatWrapping;

/* ---------- materialen: zachte klei-look ---------- */
const klei = (kleur, extra = {}) => new THREE.MeshPhysicalMaterial({
  color: kleur, roughness: 0.52, metalness: 0,
  sheen: 0.55, sheenRoughness: 0.6, sheenColor: new THREE.Color(0xfff2cc),
  clearcoat: 0.22, clearcoatRoughness: 0.55, envMapIntensity: 0.5, ...extra,
});
const MAT = {
  huid: klei(0xa9c93e),
  huidLicht: klei(0xbcd657),
  buik: klei(0xffffff, { map: buikTexture, roughness: 0.46 }),
  schild: klei(0xffffff, { map: schildTexture, roughness: 0.42, clearcoat: 0.4 }),
  oranje: klei(0xea7406, { roughness: 0.44, clearcoat: 0.38 }),
  zonSchijf: klei(0xfca301, { roughness: 0.38, clearcoat: 0.5, emissive: 0x8a4d00, emissiveIntensity: 0.35 }),
  planeetSchijf: klei(0xfea106, { roughness: 0.4, clearcoat: 0.45, emissive: 0x7a4200, emissiveIntensity: 0.28 }),
  teen: klei(0xfde0b5, { roughness: 0.5 }),
  oogwit: klei(0xfff6e6, { roughness: 0.16, clearcoat: 0.9, clearcoatRoughness: 0.12 }),
  iris: klei(0x8a521c, { roughness: 0.14, clearcoat: 1, emissive: 0x2a1400, emissiveIntensity: 0.5 }),
  pupil: klei(0x1c0f06, { roughness: 0.1, clearcoat: 1 }),
  donker: klei(0x4a2c10, { roughness: 0.6 }),
};

/* ---------- Stoffel als SDF, gebakken tot één zachte mesh ----------
   Aanpak geleend van fournarin/claymation (MIT): vormen zijn signed distance
   functions (ellipsoïde, capsule, bol) samengevoegd met smooth-min zodat
   naden smelten als aangedrukte klei; daarna gemesht met surface nets en
   ambient occlusion uit hetzelfde veld in vertex colors gebakken.
   SDF-primitieven/smooth-min: Inigo Quilez (MIT). Eigen implementatie;
   vorm, maten en palet uit references/stoffel-reference.jpg (definitief
   ontwerp) en research/v2/models.py als maatvoering. */
const stoffel = new THREE.Group();
sceneStoffel.add(stoffel);

const KLEUR = {
  groen: new THREE.Color(0xa9c93e), licht: new THREE.Color(0xbcd657),
  lichtst: new THREE.Color(0xcde06a), donker: new THREE.Color(0x8fb233),
  goud: new THREE.Color(0xf2b92e), bruin: new THREE.Color(0x8a4a1c),
  teen: new THREE.Color(0xfde0b5),
};
const DELEN = [];
const ell = (x, y, z, rx, ry, rz, kleur, k = 0.14) =>
  DELEN.push({ soort: 'ell', c: [x, y, z], r: [rx, ry, rz], kleur, k });
const cap = (ax, ay, az, bx, by, bz, r, kleur, k = 0.14) =>
  DELEN.push({ soort: 'cap', a: [ax, ay, az], b: [bx, by, bz], r, kleur, k });
const bolDeel = (x, y, z, r, kleur, k = 0.05) =>
  DELEN.push({ soort: 'bol', c: [x, y, z], r, kleur, k });

ell(0, 0.62, -0.25, 0.78, 0.48, 0.95, KLEUR.donker, 0.18);        /* romp */
ell(0, 0.82, -0.24, 0.99, 0.50, 1.19, KLEUR.bruin, 0.07);         /* schildbasis */
ell(0, 0.46, 0.30, 0.52, 0.42, 0.60, KLEUR.goud, 0.12);           /* buikpantser */
cap(0, 0.85, 0.52, 0, 1.16, 0.86, 0.30, KLEUR.groen, 0.16);       /* nek */
ell(0, 1.34, 1.02, 0.46, 0.44, 0.42, KLEUR.licht, 0.14);          /* kop */
ell(-0.30, 1.22, 1.18, 0.24, 0.22, 0.24, KLEUR.licht, 0.12);      /* wangen */
ell(0.30, 1.22, 1.18, 0.24, 0.22, 0.24, KLEUR.licht, 0.12);
ell(0, 1.20, 1.38, 0.27, 0.20, 0.20, KLEUR.lichtst, 0.10);        /* snuit */
for (const sx of [-1, 1]) for (const voor of [true, false]) {
  const z = voor ? 0.42 : -0.86;
  cap(sx * 0.58, 0.44, z, sx * 0.60, 0.17, z + 0.05, 0.205, KLEUR.groen, 0.13); /* poot */
  ell(sx * 0.60, 0.145, z + 0.17, 0.24, 0.15, 0.30, KLEUR.licht, 0.09);        /* voet */
  for (const j of [-1, 0, 1])
    bolDeel(sx * 0.60 + j * 0.13, 0.09, z + 0.46, 0.066, KLEUR.teen, 0.035);   /* 3 tenen */
}
cap(0, 0.50, -1.02, 0, 0.37, -1.34, 0.11, KLEUR.donker, 0.08);    /* staart */

function deelAfstand(d, x, y, z) {
  if (d.soort === 'bol') return Math.hypot(x - d.c[0], y - d.c[1], z - d.c[2]) - d.r;
  if (d.soort === 'cap') {
    const bax = d.b[0] - d.a[0], bay = d.b[1] - d.a[1], baz = d.b[2] - d.a[2];
    const pax = x - d.a[0], pay = y - d.a[1], paz = z - d.a[2];
    const h = clamp((pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz), 0, 1);
    return Math.hypot(pax - bax * h, pay - bay * h, paz - baz * h) - d.r;
  }
  const px = (x - d.c[0]) / d.r[0], py = (y - d.c[1]) / d.r[1], pz = (z - d.c[2]) / d.r[2];
  const k0 = Math.hypot(px, py, pz);
  const qx = px / d.r[0], qy = py / d.r[1], qz = pz / d.r[2];
  const k1 = Math.hypot(qx, qy, qz);
  return k1 === 0 ? -Math.min(...d.r) : k0 * (k0 - 1) / k1;
}
/* smooth-min met kleurversmelting: de klei-naad */
function stoffelVeld(x, y, z, kleurUit) {
  let d = 1e9, r = 0, g = 0, b = 0;
  for (const deel of DELEN) {
    const dd = deelAfstand(deel, x, y, z);
    if (d > 1e8) { d = dd; r = deel.kleur.r; g = deel.kleur.g; b = deel.kleur.b; continue; }
    const k = deel.k;
    const h = clamp(0.5 + 0.5 * (d - dd) / k, 0, 1);
    d = dd * h + d * (1 - h) - k * h * (1 - h);
    r = deel.kleur.r * h + r * (1 - h);
    g = deel.kleur.g * h + g * (1 - h);
    b = deel.kleur.b * h + b * (1 - h);
  }
  if (kleurUit) { kleurUit[0] = r; kleurUit[1] = g; kleurUit[2] = b; }
  return d;
}
function bakStoffel() {
  const min = [-1.28, -0.04, -1.62], max = [1.28, 1.98, 1.78], h = 0.031;
  const nx = Math.ceil((max[0] - min[0]) / h) + 1;
  const ny = Math.ceil((max[1] - min[1]) / h) + 1;
  const nz = Math.ceil((max[2] - min[2]) / h) + 1;
  const veld = new Float32Array(nx * ny * nz);
  const idx3 = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++)
    veld[idx3(i, j, k)] = stoffelVeld(min[0] + i * h, min[1] + j * h, min[2] + k * h, null);
  /* surface nets: één vertex per cel die het oppervlak snijdt */
  const celVertex = new Int32Array((nx - 1) * (ny - 1) * (nz - 1)).fill(-1);
  const pos = [], nor = [], kleur = [], idx = [];
  const hoeken = [[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]];
  const randen = [[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  const kleurTmp = [0, 0, 0];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const waarden = hoeken.map(([di, dj, dk]) => veld[idx3(i + di, j + dj, k + dk)]);
    if (waarden.every(v => v > 0) || waarden.every(v => v <= 0)) continue;
    let sx = 0, sy = 0, sz = 0, n = 0;
    for (const [a, b] of randen) {
      const va = waarden[a], vb = waarden[b];
      if ((va > 0) === (vb > 0)) continue;
      const t = va / (va - vb);
      sx += (hoeken[a][0] + (hoeken[b][0] - hoeken[a][0]) * t);
      sy += (hoeken[a][1] + (hoeken[b][1] - hoeken[a][1]) * t);
      sz += (hoeken[a][2] + (hoeken[b][2] - hoeken[a][2]) * t);
      n++;
    }
    const x = min[0] + (i + sx / n) * h, y = min[1] + (j + sy / n) * h, z = min[2] + (k + sz / n) * h;
    celVertex[i + (nx - 1) * (j + (ny - 1) * k)] = pos.length / 3;
    pos.push(x, y, z);
    const e = 0.014;
    let gx = stoffelVeld(x + e, y, z, null) - stoffelVeld(x - e, y, z, null);
    let gy = stoffelVeld(x, y + e, z, null) - stoffelVeld(x, y - e, z, null);
    let gz = stoffelVeld(x, y, z + e, null) - stoffelVeld(x, y, z - e, null);
    const gl2 = Math.hypot(gx, gy, gz) || 1; gx /= gl2; gy /= gl2; gz /= gl2;
    nor.push(gx, gy, gz);
    stoffelVeld(x, y, z, kleurTmp);
    /* gebakken AO: hoe dicht zit er klei boven dit punt langs de normaal */
    let ao = 1;
    for (const [t, w] of [[0.05, 0.30], [0.12, 0.22], [0.24, 0.14]]) {
      const dd = stoffelVeld(x + gx * t, y + gy * t, z + gz * t, null);
      ao -= w * clamp(1 - dd / t, 0, 1);
    }
    /* buiksegmenten als zachte groeven in de kleur */
    let segment = 1;
    if (kleurTmp[0] > 0.8 && kleurTmp[1] > 0.55 && z > 0.35)
      for (const sy2 of [0.32, 0.52, 0.72]) segment -= 0.22 * Math.exp(-((y - sy2) ** 2) / 0.0012);
    const f = clamp(ao, 0.35, 1) * segment;
    kleur.push(kleurTmp[0] * f, kleurTmp[1] * f, kleurTmp[2] * f);
  }
  const cel = (i, j, k) => (i < 0 || j < 0 || k < 0 || i >= nx - 1 || j >= ny - 1 || k >= nz - 1)
    ? -1 : celVertex[i + (nx - 1) * (j + (ny - 1) * k)];
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const v = veld[idx3(i, j, k)];
    const quad = (a, b, c, d, omdraai) => {
      if (a < 0 || b < 0 || c < 0 || d < 0) return;
      if (omdraai) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c);
    };
    if (i + 1 < nx && (v > 0) !== (veld[idx3(i + 1, j, k)] > 0))
      quad(cel(i, j - 1, k - 1), cel(i, j, k - 1), cel(i, j - 1, k), cel(i, j, k), v > 0);
    if (j + 1 < ny && (v > 0) !== (veld[idx3(i, j + 1, k)] > 0))
      quad(cel(i - 1, j, k - 1), cel(i, j, k - 1), cel(i - 1, j, k), cel(i, j, k), v <= 0);
    if (k + 1 < nz && (v > 0) !== (veld[idx3(i, j, k + 1)] > 0))
      quad(cel(i - 1, j - 1, k), cel(i, j - 1, k), cel(i - 1, j, k), cel(i, j, k), v > 0);
  }
  const geo = new THREE.BufferGeometry();
  geo.setIndex(idx);
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(kleur, 3));
  const mat = new THREE.MeshPhysicalMaterial({
    vertexColors: true, roughness: 0.58, metalness: 0,
    sheen: 0.7, sheenRoughness: 0.5, sheenColor: new THREE.Color(0xeaf2b0),
    clearcoat: 0.18, clearcoatRoughness: 0.6, envMapIntensity: 0.5,
  });
  if ('diffuseRoughness' in mat) mat.diffuseRoughness = 0.65; /* klei, r188 */
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}
const lichaam = bakStoffel();
stoffel.add(lichaam);

/* schildkoepel met planaire UV zodat het motief klopt zoals in het ontwerp */
function schildKoepel() {
  const ringen = 44, segmenten = 110, pos = [], uv = [], idx = [];
  for (let j = 0; j <= ringen; j++) {
    const r = j / ringen;
    for (let i = 0; i <= segmenten; i++) {
      const a = i / segmenten * Math.PI * 2;
      const x = Math.cos(a) * r, z = Math.sin(a) * r;
      const y = 0.66 * Math.sqrt(Math.max(0, 1 - r * r * 0.94));
      pos.push(x, y, z); uv.push(0.5 + x / 2, 0.5 + z / 2);
    }
  }
  for (let j = 0; j < ringen; j++) for (let i = 0; i < segmenten; i++) {
    const a = j * (segmenten + 1) + i, b = a + segmenten + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setIndex(idx);
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, MAT.schild);
  mesh.scale.set(1.02, 1, 1.22);
  mesh.position.set(0, 0.80, -0.24);
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}
stoffel.add(schildKoepel());
const schildRand = new THREE.Mesh(new THREE.TorusGeometry(0.985, 0.085, 26, 110), MAT.oranje);
schildRand.rotation.x = Math.PI / 2;
schildRand.scale.set(1.02, 1.22, 1);
schildRand.position.set(0, 0.86, -0.24);
schildRand.castShadow = true; schildRand.receiveShadow = true;
stoffel.add(schildRand);


/* schildzijde: oranje/bruine plaatsegmenten zoals in het zijaanzicht */
const zijTexture = maakCanvas(1024, 256, (g) => {
  const basis = g.createLinearGradient(0, 0, 0, 256);
  basis.addColorStop(0, '#c96a24'); basis.addColorStop(0.55, '#a8541c'); basis.addColorStop(1, '#7c3a12');
  g.fillStyle = basis; g.fillRect(0, 0, 1024, 256);
  for (let i = 0; i < 16; i++) {
    g.fillStyle = i % 2 ? 'rgba(255,190,110,0.10)' : 'rgba(30,12,2,0.12)';
    g.fillRect(i * 64, 0, 64, 256);
    g.strokeStyle = 'rgba(34,14,2,0.85)'; g.lineWidth = 7;
    g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 256); g.stroke();
    g.strokeStyle = 'rgba(255,205,135,0.35)'; g.lineWidth = 3;
    g.beginPath(); g.moveTo(i * 64 + 6, 0); g.lineTo(i * 64 + 6, 256); g.stroke();
  }
  g.strokeStyle = 'rgba(34,14,2,0.7)'; g.lineWidth = 8;
  g.beginPath(); g.moveTo(0, 128); g.lineTo(1024, 128); g.stroke();
});
zijTexture.wrapS = THREE.RepeatWrapping;
const schildZijde = new THREE.Mesh(
  new THREE.CylinderGeometry(1.0, 0.93, 0.36, 110, 1, true),
  klei(0xffffff, { map: zijTexture, roughness: 0.48, side: THREE.DoubleSide }));
schildZijde.scale.set(1.02, 1, 1.22);
schildZijde.position.set(0, 0.68, -0.24);
schildZijde.castShadow = true; schildZijde.receiveShadow = true;
stoffel.add(schildZijde);

/* verhoogde zon- en planeetschijven met afgerond profiel (lathe) */
function schijfMesh(straal, hoogte, mat) {
  const punten = [
    new THREE.Vector2(0, hoogte), new THREE.Vector2(straal * 0.60, hoogte),
    new THREE.Vector2(straal * 0.86, hoogte * 0.84), new THREE.Vector2(straal, hoogte * 0.40),
    new THREE.Vector2(straal * 0.97, 0), new THREE.Vector2(0, 0),
  ];
  const m = new THREE.Mesh(new THREE.LatheGeometry(punten, 56), mat);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}
const koepelY = (r) => 0.80 + 0.66 * Math.sqrt(Math.max(0, 1 - r * r * 0.94));
const SCHILD_ZON = new THREE.Vector3(0, koepelY(0) + 0.10, -0.24);
const zonSchijf = schijfMesh(0.265, 0.11, MAT.zonSchijf);
zonSchijf.position.set(0, koepelY(0) - 0.015, -0.24);
stoffel.add(zonSchijf);
const zonRing = new THREE.Mesh(new THREE.TorusGeometry(0.325, 0.03, 18, 80), MAT.oranje);
zonRing.rotation.x = Math.PI / 2;
zonRing.position.set(0, koepelY(0.24) + 0.008, -0.24);
stoffel.add(zonRing);
for (let i = 0; i < 8; i++) {
  const a = i * Math.PI / 4 + Math.PI / 8;
  const schijf = schijfMesh(0.158, 0.082, MAT.planeetSchijf);
  schijf.position.set(Math.cos(a) * 0.56, koepelY(0.55) + 0.018, -0.24 + Math.sin(a) * 0.67);
  schijf.rotation.set(Math.sin(a) * 0.30, 0, -Math.cos(a) * 0.30);
  stoffel.add(schijf);
  const kern = schijfMesh(0.088, 0.045, klei(0xffc056, { roughness: 0.36, clearcoat: 0.55, emissive: 0x9a5a00, emissiveIntensity: 0.4 }));
  kern.position.copy(schijf.position); kern.position.y += 0.075;
  kern.rotation.copy(schijf.rotation);
  stoffel.add(kern);
}

/* gezicht: grote warme bruine ogen, glimlach, neusgaten, wimpers, blosjes */
const kop = new THREE.Group();
stoffel.add(kop);
for (const sx of [-1, 1]) {
  const oog = new THREE.Group();
  const wit = new THREE.Mesh(new THREE.SphereGeometry(0.145, 56, 38), MAT.oogwit);
  wit.scale.set(1, 1.18, 0.72);
  const iris = new THREE.Mesh(new THREE.SphereGeometry(0.108, 44, 30), MAT.iris);
  iris.position.set(-sx * 0.010, -0.006, 0.078); iris.scale.set(1, 1.12, 0.55);
  const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.060, 36, 26), MAT.pupil);
  pupil.position.set(-sx * 0.010, -0.004, 0.122); pupil.scale.set(1, 1.15, 0.5);
  const vang = new THREE.Mesh(new THREE.SphereGeometry(0.029, 20, 14),
    new THREE.MeshBasicMaterial({ color: 0xffffff }));
  vang.position.set(-sx * 0.046, 0.056, 0.152);
  const glinster = new THREE.Mesh(new THREE.SphereGeometry(0.013, 14, 10),
    new THREE.MeshBasicMaterial({ color: 0xffe9bd }));
  glinster.position.set(sx * 0.036, -0.05, 0.154);
  oog.add(wit, iris, pupil, vang, glinster);
  oog.position.set(sx * 0.20, 1.50, 1.28);
  oog.rotation.y = sx * 0.34;
  kop.add(oog);
  for (let j = 0; j < 3; j++) {
    const wimper = new THREE.Mesh(new THREE.CapsuleGeometry(0.009, 0.058, 4, 10), MAT.donker);
    wimper.position.set(sx * (0.315 + j * 0.036), 1.675 + j * 0.012, 1.37);
    wimper.rotation.z = sx * (0.7 + j * 0.22);
    wimper.rotation.x = -0.35;
    kop.add(wimper);
  }
  const neusgat = new THREE.Mesh(new THREE.SphereGeometry(0.018, 16, 12), MAT.donker);
  neusgat.position.set(sx * 0.056, 1.275, 1.565);
  kop.add(neusgat);
  const blos = new THREE.Mesh(new THREE.SphereGeometry(0.088, 28, 20),
    klei(0xf2a65e, { roughness: 0.7, transparent: true, opacity: 0.5 }));
  blos.scale.set(1, 0.62, 0.4);
  blos.position.set(sx * 0.38, 1.30, 1.33);
  kop.add(blos);
}
const lachPunten = [];
for (let i = 0; i <= 24; i++) {
  const t = i / 24 * 2 - 1;
  lachPunten.push(new THREE.Vector3(0.24 * t, 1.15 + 0.085 * t * t, 1.565 - 0.055 * t * t));
}
kop.add(new THREE.Mesh(
  new THREE.TubeGeometry(new THREE.CatmullRomCurve3(lachPunten), 56, 0.017, 12), MAT.donker));

/* ---------- Stoffels plek: grond, sterren, vuurvliegjes ---------- */
const grond = new THREE.Mesh(new THREE.CircleGeometry(16, 80),
  new THREE.MeshStandardMaterial({ map: grondTexture, transparent: true, roughness: 0.95, depthWrite: false }));
grond.rotation.x = -Math.PI / 2;
grond.receiveShadow = true;
sceneStoffel.add(grond);
const schaduwVlak = new THREE.Mesh(new THREE.CircleGeometry(9, 48),
  new THREE.ShadowMaterial({ opacity: 0.36 }));
schaduwVlak.rotation.x = -Math.PI / 2;
schaduwVlak.position.y = 0.012;
schaduwVlak.receiveShadow = true;
sceneStoffel.add(schaduwVlak);
function sterrenVeld(aantal, straal, seed, grootte = 2.4, plat = false) {
  const rand = randgen(seed), pos = new Float32Array(aantal * 3), kleur = new Float32Array(aantal * 3);
  const c = new THREE.Color();
  for (let i = 0; i < aantal; i++) {
    const th = rand() * Math.PI * 2, ph = Math.acos(2 * rand() - 1), r = straal * (0.8 + rand() * 0.2);
    pos.set([r * Math.sin(ph) * Math.cos(th),
             plat ? Math.abs(r * Math.cos(ph)) * 0.9 - straal * 0.08 : r * Math.cos(ph),
             r * Math.sin(ph) * Math.sin(th)], i * 3);
    c.setHSL(rand() < 0.35 ? 0.1 : 0.62, 0.55, 0.72 + rand() * 0.26);
    kleur.set([c.r, c.g, c.b], i * 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(kleur, 3));
  return new THREE.Points(geo, new THREE.PointsMaterial({
    size: grootte, map: gloedTexture, vertexColors: true, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true,
  }));
}
sceneStoffel.add(sterrenVeld(1500, 95, 777, 1.6, true));
const vuurvliegjes = (() => {
  const rand = randgen(4242), pos = new Float32Array(46 * 3);
  for (let i = 0; i < 46; i++) {
    const a = rand() * Math.PI * 2, r = 2.6 + rand() * 4.4;
    pos.set([Math.cos(a) * r, 0.35 + rand() * 2.6, Math.sin(a) * r], i * 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({
    size: 0.07, map: gloedTexture, color: 0xffd98a, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.65,
  }));
  sceneStoffel.add(p);
  return p;
})();
{
  const rand = randgen(31337);
  const bloemen = new THREE.InstancedMesh(new THREE.SphereGeometry(0.045, 16, 12),
    new THREE.MeshStandardMaterial({ emissive: 0xffb84d, emissiveIntensity: 1.15, color: 0x664411 }), 90);
  const m = new THREE.Matrix4();
  for (let i = 0; i < 90; i++) {
    const a = rand() * Math.PI * 2, r = 2 + rand() * 4.8;
    m.makeTranslation(Math.cos(a) * r, 0.06 + rand() * 0.16, Math.sin(a) * r);
    bloemen.setMatrixAt(i, m);
  }
  sceneStoffel.add(bloemen);
}
sceneStoffel.add(new THREE.HemisphereLight(0x7ea2e8, 0x16332c, 0.32));
const zonLicht = new THREE.DirectionalLight(0xffd9a0, 2.9);
zonLicht.position.set(5, 8, 6);
zonLicht.castShadow = true;
zonLicht.shadow.mapSize.set(2048, 2048);
zonLicht.shadow.camera.left = -4; zonLicht.shadow.camera.right = 4;
zonLicht.shadow.camera.top = 4; zonLicht.shadow.camera.bottom = -4;
zonLicht.shadow.radius = 7; zonLicht.shadow.bias = -0.0004;
sceneStoffel.add(zonLicht);
const randLicht = new THREE.PointLight(0x5fd4c8, 15, 32, 1.8);
randLicht.position.set(-6, 3.5, -5);
sceneStoffel.add(randLicht);
const vuurLicht = new THREE.PointLight(0xff9a3c, 8, 15, 1.9);
vuurLicht.position.set(2.6, 1.1, 3.4);
sceneStoffel.add(vuurLicht);

/* ---------- zonnestelsel en Melkweg ---------- */
const ZON = new THREE.Vector3(0, 26, -300);
const MELKWEG = new THREE.Vector3(0, 30, -1250);
const ruimteGroep = new THREE.Group();
sceneRuimte.add(ruimteGroep);
sceneRuimte.add(sterrenVeld(2600, 2200, 1234, 7));
sceneRuimte.add(new THREE.AmbientLight(0x334466, 0.38));
const zonPunt = new THREE.PointLight(0xffe2b0, 6200, 0, 2);
zonPunt.position.copy(ZON);
sceneRuimte.add(zonPunt);

const zonMesh = new THREE.Mesh(new THREE.SphereGeometry(7, 72, 48),
  new THREE.MeshBasicMaterial({ map: planeetTexture({ kleur: [1, 0.72, 0.25], kleur2: [0.98, 0.5, 0.1], type: 2, naam: 'Zon' }, 555) }));
zonMesh.position.copy(ZON);
ruimteGroep.add(zonMesh);
const zonGloed = new THREE.Sprite(new THREE.SpriteMaterial({
  map: gloedTexture, color: 0xffc46b, transparent: true, opacity: 0.78,
  depthWrite: false, blending: THREE.AdditiveBlending,
}));
zonGloed.scale.setScalar(44);
zonGloed.position.copy(ZON);
ruimteGroep.add(zonGloed);

const atmosfeerMat = (kleur) => new THREE.ShaderMaterial({
  uniforms: { kleur: { value: new THREE.Color(kleur) } },
  vertexShader: `varying vec3 vN; varying vec3 vW;
    void main(){ vN = normalize(normalMatrix * normal);
      vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz;
      gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform vec3 kleur; varying vec3 vN; varying vec3 vW;
    void main(){ vec3 v = normalize(cameraPosition - vW);
      float f = pow(1.0 - abs(dot(normalize(vN), v)), 2.6);
      gl_FragColor = vec4(kleur, f * 0.75); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.BackSide,
});
PLANETEN.forEach((p, i) => {
  p.hoek = i * 2.4 + 0.6;
  p.mesh = new THREE.Mesh(new THREE.SphereGeometry(p.grootte, 64, 44),
    new THREE.MeshStandardMaterial({ map: planeetTexture(p, 1000 + i * 37), roughness: 0.82, metalness: 0 }));
  p.mesh.rotation.z = 0.18;
  ruimteGroep.add(p.mesh);
  const atm = new THREE.Mesh(new THREE.SphereGeometry(p.grootte * 1.14, 48, 32),
    atmosfeerMat(new THREE.Color(...p.kleur).getHex()));
  p.mesh.add(atm);
  const baanPunten = [];
  for (let j = 0; j <= 160; j++) {
    const a = j / 160 * Math.PI * 2;
    baanPunten.push(new THREE.Vector3(ZON.x + Math.cos(a) * p.baan, ZON.y, ZON.z + Math.sin(a) * p.baan));
  }
  const baan = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(baanPunten),
    new THREE.LineBasicMaterial({ color: 0x7d9bff, transparent: true, opacity: 0.30 }));
  ruimteGroep.add(baan);
  if (p.ring) {
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(p.grootte * 1.45, p.grootte * 2.45, 128, 1),
      new THREE.MeshBasicMaterial({ map: ringTexture, transparent: true, side: THREE.DoubleSide, depthWrite: false }));
    const uv = ring.geometry.attributes.uv, posA = ring.geometry.attributes.position;
    for (let j = 0; j < uv.count; j++) {
      const r = Math.hypot(posA.getX(j), posA.getY(j));
      uv.setXY(j, (r / p.grootte - 1.45), 0.5);
    }
    ring.rotation.x = -Math.PI / 2 + 0.42;
    p.mesh.add(ring);
  }
  if (p.naam === 'Aarde') {
    p.maan = new THREE.Mesh(new THREE.SphereGeometry(0.45, 36, 24),
      new THREE.MeshStandardMaterial({ map: planeetTexture({ kleur: [0.82, 0.82, 0.8], kleur2: [0.58, 0.58, 0.56], type: 1, naam: 'Maan' }, 42), roughness: 0.95 }));
    ruimteGroep.add(p.maan);
  }
  const el = document.createElement('div');
  el.textContent = p.naam;
  el.style.cssText = 'position:absolute;transform:translate(-50%,0);color:#ffe9bd;font-weight:700;' +
    'font-size:15px;text-shadow:0 1px 8px #000;pointer-events:none;display:none;z-index:2';
  document.getElementById('wereld').appendChild(el);
  p.label = el;
});
function planeetPos(p, tijd) {
  const a = p.hoek + tijd * p.snelheid * 0.14;
  return new THREE.Vector3(ZON.x + Math.cos(a) * p.baan, ZON.y, ZON.z + Math.sin(a) * p.baan);
}
/* Melkweg: geseed model uit de Melkwegatlas, als zachte sterpunten */
const melkwegData = maakMelkweg(innerWidth < 700 ? 9000 : 16000);
const melkwegGroep = new THREE.Group();
melkwegGroep.position.copy(MELKWEG);
sceneRuimte.add(melkwegGroep);
{
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(melkwegData.pos, 3));
  const kleur = new Float32Array(melkwegData.aantal * 3);
  for (let i = 0; i < melkwegData.aantal; i++) {
    kleur[i * 3] = melkwegData.kleur[i * 4];
    kleur[i * 3 + 1] = melkwegData.kleur[i * 4 + 1];
    kleur[i * 3 + 2] = melkwegData.kleur[i * 4 + 2];
  }
  geo.setAttribute('color', new THREE.BufferAttribute(kleur, 3));
  const punten = new THREE.Points(geo, new THREE.PointsMaterial({
    size: 3.6, map: gloedTexture, vertexColors: true, transparent: true, opacity: 0.82,
    depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true,
  }));
  melkwegGroep.add(punten);
  const kernGloed = new THREE.Sprite(new THREE.SpriteMaterial({
    map: gloedTexture, color: 0xffd9a0, transparent: true, opacity: 0.5,
    depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  kernGloed.scale.set(150, 72, 1);
  melkwegGroep.add(kernGloed);
  const zonMarker = new THREE.Sprite(new THREE.SpriteMaterial({
    map: gloedTexture, color: 0xffe9a8, transparent: true, opacity: 1,
    depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  zonMarker.scale.setScalar(26);
  zonMarker.position.set(Math.cos(2.2) * 128, 5, Math.sin(2.2) * 128);
  melkwegGroep.add(zonMarker);
  melkwegGroep.userData.zonMarker = zonMarker;
}

/* ---------- post-processing: pmndrs + N8AO + SMAA + bloom ----------
   pmndrs/postprocessing (Zlib) voegt effecten samen in minder passes met
   HalfFloat-buffers; N8AO (CC0) geeft temporaal stabiele contactschaduw;
   SMAA vervangt hardware-MSAA dat niet door een composer heen werkt. */
renderer.antialias = false;
const composer = new THREE.EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType });
const renderPass = new THREE.RenderPass(sceneStoffel, camera);
composer.addPass(renderPass);
const aoPass = new THREE.N8AOPostPass(sceneStoffel, camera, innerWidth, innerHeight);
aoPass.configuration.aoRadius = 0.55;
aoPass.configuration.distanceFalloff = 1.0;
aoPass.configuration.intensity = 2.6;
aoPass.configuration.halfRes = true;
composer.addPass(aoPass);
const bloom = new THREE.BloomEffect({
  intensity: 0.75, luminanceThreshold: 0.62, luminanceSmoothing: 0.25, mipmapBlur: true,
});
const effectPass = new THREE.EffectPass(camera, bloom,
  new THREE.VignetteEffect({ darkness: 0.42, offset: 0.28 }),
  new THREE.SMAAEffect({ preset: THREE.SMAAPreset.HIGH }));
composer.addPass(effectPass);

/* ---------- toestand, camera en vluchten ---------- */
const staat = {
  scene: 'stoffel', planeet: -1, tijd: 0, baanTijd: 0,
  oog: new THREE.Vector3(3.1, 2.5, 6.2), doel: new THREE.Vector3(0, 1.0, 0.1),
  yaw: 0.5, elev: 0.36, afstand: 138,
  doelYaw: 0.5, doelElev: 0.36, doelAfstand: 138,
  stoffelYaw: 0.52, stoffelElev: 0.30, stoffelAfstand: innerWidth < innerHeight ? 7.4 : 4.9,
  doelStoffelYaw: 0.52, doelStoffelElev: 0.30,
  vlucht: null, keten: null, flits: 0, spin: 0, fps: 0,
};
const hint = document.getElementById('hint'), kaart = document.getElementById('kaart'),
  kaartNaam = document.getElementById('kaartNaam'), kaartTekst = document.getElementById('kaartTekst'),
  kaartSchaal = document.getElementById('kaartSchaal'), status = document.getElementById('status'),
  knopVerder = document.getElementById('knopVerder'), knopTerug = document.getElementById('knopTerug'),
  knopPlaneten = document.getElementById('knopPlaneten');
function zetUI() {
  const s = staat.scene;
  knopVerder.hidden = !(s === 'zonnestelsel' || s === 'planeet');
  knopTerug.hidden = s === 'stoffel';
  knopPlaneten.hidden = s !== 'planeet';
  kaart.hidden = !(s === 'planeet' || s === 'melkweg');
  hint.textContent = s === 'stoffel' ? 'Sleep om Stoffel heen · tik op zijn schild'
    : s === 'zonnestelsel' ? 'Sleep om rond te kijken · tik op een planeet'
    : s === 'planeet' ? 'Sleep om de planeet te draaien'
    : 'Dit is ons sterrenstelsel: de Melkweg';
  status.textContent = hint.textContent;
  renderPass.scene = s === 'stoffel' ? sceneStoffel : sceneRuimte;
  aoPass.scene = renderPass.scene;
  aoPass.configuration.aoRadius = s === 'stoffel' ? 0.55 : 6;
  aoPass.enabled = s === 'stoffel' || s === 'planeet';
  melkwegGroep.visible = s === 'melkweg';
  ruimteGroep.visible = s !== 'melkweg';
}
function stoffelOog() {
  return new THREE.Vector3(
    Math.sin(staat.stoffelYaw) * Math.cos(staat.stoffelElev) * staat.stoffelAfstand,
    1.0 + Math.sin(staat.stoffelElev) * staat.stoffelAfstand,
    Math.cos(staat.stoffelYaw) * Math.cos(staat.stoffelElev) * staat.stoffelAfstand + 0.1);
}
function baanOog() {
  const c = staat.scene === 'melkweg' ? MELKWEG : ZON;
  return new THREE.Vector3(
    c.x + staat.afstand * Math.cos(staat.elev) * Math.sin(staat.yaw),
    c.y + staat.afstand * Math.sin(staat.elev),
    c.z + staat.afstand * Math.cos(staat.elev) * Math.cos(staat.yaw));
}
function vliegNaar(oog, doel, duur = 2600, daarna) {
  if (verminderBeweging) duur = 60;
  staat.vlucht = { vanOog: staat.oog.clone(), vanDoel: staat.doel.clone(), oog, doel,
    start: performance.now(), duur, daarna };
}
function vliegKeten(stappen) {
  staat.keten = stappen.slice();
  const volgende = () => {
    const stap = staat.keten && staat.keten.shift();
    if (!stap) { staat.keten = null; return; }
    if (stap.scene) { staat.scene = stap.scene; zetUI(); }
    if (stap.flits !== undefined) staat.flits = stap.flits;
    vliegNaar(stap.oog, stap.doel, stap.duur, volgende);
  };
  volgende();
}
function naarZonnestelsel() {
  staat.planeet = -1;
  staat.doelAfstand = staat.afstand = 138;
  staat.doelYaw = staat.yaw = 0.35; staat.doelElev = staat.elev = 0.34;
  vliegKeten([
    { oog: new THREE.Vector3(0.7, 4.6, 2.4), doel: SCHILD_ZON.clone(), duur: 1700 },
    { oog: new THREE.Vector3(0, 2.3, 0.15), doel: SCHILD_ZON.clone(), duur: 1500, flits: 1 },
    { scene: 'zonnestelsel', oog: baanOog(), doel: ZON.clone(), duur: 3200, flits: 0 },
  ]);
  zetUI();
}
function naarMelkweg() {
  staat.scene = 'melkweg'; staat.planeet = -1;
  staat.doelAfstand = 440; staat.doelYaw = 0.5; staat.doelElev = 0.72;
  kaartNaam.textContent = 'De Melkweg';
  kaartTekst.textContent = 'Onze zon is maar één van honderden miljarden sterren. Kijk: daar woont de zon, in een spiraalarm.';
  kaartSchaal.textContent = 'Een model van de Melkweg — geen foto. Sleep om eromheen te vliegen.';
  staat.afstand = 440; staat.yaw = 0.5; staat.elev = 0.72;
  vliegNaar(baanOog(), MELKWEG.clone(), 3800);
  zetUI();
}
function naarStoffel() {
  staat.planeet = -1;
  vliegKeten([
    { oog: new THREE.Vector3(0, 2.3, 0.15), doel: SCHILD_ZON.clone(), duur: 2800, flits: 1 },
    { scene: 'stoffel', oog: stoffelOog(), doel: new THREE.Vector3(0, 1.0, 0.1), duur: 2400, flits: 0 },
  ]);
  zetUI();
}
function kiesPlaneet(i) {
  staat.scene = 'planeet'; staat.planeet = i; staat.spin = 0;
  const p = PLANETEN[i];
  kaartNaam.textContent = p.naam; kaartTekst.textContent = p.feit;
  kaartSchaal.textContent = 'Planeet ' + (i + 1) + ' van 8 vanaf de zon. Groottes en afstanden zijn verkleind om alles te kunnen zien.';
  zetUI();
}
knopVerder.onclick = naarMelkweg;
knopTerug.onclick = naarStoffel;
knopPlaneten.onclick = naarZonnestelsel;

/* ---------- maat, adaptieve resolutie (FPS-watchdog) ---------- */
let pixelRatio = Math.min(devicePixelRatio || 1, 1.75);
function maat() {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(pixelRatio);
  renderer.setSize(innerWidth, innerHeight);
  composer.setSize(innerWidth, innerHeight);
}
addEventListener('resize', maat); maat();

/* ---------- hoofdloop met gedempte camera ---------- */
let vorig = performance.now(), fpsTeller = 0, fpsVenster = performance.now();
function frame(nu) {
  requestAnimationFrame(frame);
  const dt = Math.min(0.05, (nu - vorig) / 1000); vorig = nu;
  fpsTeller++;
  if (nu - fpsVenster > 1000) {
    staat.fps = Math.round(fpsTeller * 1000 / (nu - fpsVenster));
    fpsTeller = 0; fpsVenster = nu;
    if (staat.fps < 42 && pixelRatio > 1) { pixelRatio = Math.max(1, pixelRatio - 0.25); maat(); }
    else if (staat.fps > 58 && pixelRatio < Math.min(devicePixelRatio || 1, 1.75)) {
      pixelRatio = Math.min(Math.min(devicePixelRatio || 1, 1.75), pixelRatio + 0.25); maat();
    }
  }
  if (!verminderBeweging) {
    staat.tijd += dt;
    staat.baanTijd += dt * (staat.scene === 'planeet' ? 0.25 : 1);
  }
  const demping = 1 - Math.exp(-dt * 7);
  staat.yaw += (staat.doelYaw - staat.yaw) * demping;
  staat.elev += (staat.doelElev - staat.elev) * demping;
  staat.afstand += (staat.doelAfstand - staat.afstand) * demping;
  staat.stoffelYaw += (staat.doelStoffelYaw - staat.stoffelYaw) * demping;
  staat.stoffelElev += (staat.doelStoffelElev - staat.stoffelElev) * demping;

  if (staat.vlucht) {
    const v = staat.vlucht, t = clamp((nu - v.start) / v.duur, 0, 1), e = ease(t);
    staat.oog.lerpVectors(v.vanOog, v.oog, e);
    staat.oog.y += Math.sin(e * Math.PI) * 0.35;
    staat.doel.lerpVectors(v.vanDoel, v.doel, e);
    if (t >= 1) { staat.vlucht = null; if (v.daarna) v.daarna(); }
  } else if (staat.scene === 'stoffel') {
    staat.oog.copy(stoffelOog()); staat.doel.set(0, 1.0, 0.1);
  } else if (staat.scene === 'zonnestelsel' || staat.scene === 'melkweg') {
    staat.oog.copy(baanOog());
    staat.doel.copy(staat.scene === 'melkweg' ? MELKWEG : ZON);
    if (staat.scene === 'melkweg') staat.doel.y -= 64;
  } else if (staat.scene === 'planeet') {
    const p = PLANETEN[staat.planeet];
    const pos = planeetPos(p, staat.baanTijd);
    const afstand = p.grootte * 7.6 + 6;
    staat.doel.copy(pos); staat.doel.y -= p.grootte * 0.55;
    staat.oog.set(pos.x + Math.sin(staat.yaw) * Math.cos(staat.elev) * afstand,
      pos.y + Math.sin(staat.elev) * afstand + 1.2,
      pos.z + Math.cos(staat.yaw) * Math.cos(staat.elev) * afstand);
  }
  camera.position.copy(staat.oog);
  camera.lookAt(staat.doel);

  /* leven: ademhaling, kop wiebelt zacht, vuurvliegjes drijven */
  if (!verminderBeweging) {
    const adem = Math.sin(staat.tijd * 1.5) * 0.012;
    lichaam.scale.set(1, 1 + adem, 1);
    kop.position.y = Math.sin(staat.tijd * 1.5) * 0.018;
    kop.rotation.z = Math.sin(staat.tijd * 0.7) * 0.03;
    kop.rotation.y = Math.sin(staat.tijd * 0.45) * 0.08;
    vuurvliegjes.position.y = Math.sin(staat.tijd * 0.6) * 0.18;
    vuurvliegjes.rotation.y = staat.tijd * 0.03;
    vuurLicht.intensity = 8 + Math.sin(staat.tijd * 7.3) * 1.1 + Math.sin(staat.tijd * 13.7) * 0.7;
  }
  for (const p of PLANETEN) {
    p.mesh.position.copy(planeetPos(p, staat.baanTijd));
    p.mesh.rotation.y += dt * 0.22 + (staat.planeet === PLANETEN.indexOf(p) ? staat.spin * dt * 3 : 0);
    if (p.maan) {
      const ma = staat.tijd * 0.9;
      p.maan.position.copy(p.mesh.position).add(new THREE.Vector3(Math.cos(ma) * 3.6, 0.7, Math.sin(ma) * 3.6));
    }
  }
  zonMesh.rotation.y += dt * 0.02;
  melkwegGroep.rotation.y = 0.4 + (verminderBeweging ? 0 : staat.tijd * 0.008);

  const flitsEl = document.getElementById('flits');
  if (flitsEl) {
    const doelFlits = staat.vlucht && staat.flits ? 0.94 : 0;
    const nuFlits = parseFloat(flitsEl.style.opacity || '0');
    flitsEl.style.opacity = String(nuFlits + (doelFlits - nuFlits) * 0.05);
  }
  for (const p of PLANETEN) {
    if (staat.scene !== 'zonnestelsel') { p.label.style.display = 'none'; continue; }
    const s = p.mesh.position.clone(); s.y += p.grootte + 1.8; s.project(camera);
    if (s.z > 1 || Math.abs(s.x) > 1 || Math.abs(s.y) > 1) { p.label.style.display = 'none'; continue; }
    p.label.style.display = 'block';
    p.label.style.left = ((s.x * 0.5 + 0.5) * innerWidth) + 'px';
    p.label.style.top = ((0.5 - s.y * 0.5) * innerHeight) + 'px';
  }
  composer.render(dt);
}
requestAnimationFrame(frame); zetUI();

/* ---------- bediening: tikken, slepen met inertie, knijpen ---------- */
const pointers = new Map(); let sleepStart = null, knijpAfstand = 0;
canvas.addEventListener('pointerdown', (e) => {
  canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  sleepStart = { x: e.clientX, y: e.clientY, t: performance.now() };
  if (pointers.size === 2) {
    const p = [...pointers.values()];
    knijpAfstand = Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
  }
});
canvas.addEventListener('pointermove', (e) => {
  if (!pointers.has(e.pointerId)) return;
  const vorigP = pointers.get(e.pointerId);
  const dx = e.clientX - vorigP.x, dy = e.clientY - vorigP.y;
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pointers.size === 2) {
    const p = [...pointers.values()], d = Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
    if (knijpAfstand > 0) zoom(knijpAfstand / d);
    knijpAfstand = d; return;
  }
  if (staat.scene === 'stoffel' && !staat.vlucht) {
    staat.doelStoffelYaw -= dx * 0.006;
    staat.doelStoffelElev = clamp(staat.doelStoffelElev + dy * 0.004, 0.06, 1.25);
  } else if (staat.scene !== 'stoffel') {
    staat.doelYaw -= dx * 0.005;
    staat.doelElev = clamp(staat.doelElev + dy * 0.004, -0.15, 1.25);
    if (staat.scene === 'planeet') staat.spin += dx * 0.012;
  }
});
function zoom(factor) {
  if (staat.scene === 'zonnestelsel') staat.doelAfstand = clamp(staat.doelAfstand * factor, 55, 270);
  if (staat.scene === 'melkweg') staat.doelAfstand = clamp(staat.doelAfstand * factor, 300, 1150);
}
canvas.addEventListener('wheel', (e) => { e.preventDefault(); zoom(e.deltaY > 0 ? 1.09 : 0.92); }, { passive: false });
canvas.addEventListener('pointerup', (e) => {
  pointers.delete(e.pointerId);
  if (!sleepStart) return;
  const bewogen = Math.hypot(e.clientX - sleepStart.x, e.clientY - sleepStart.y);
  const duur = performance.now() - sleepStart.t; sleepStart = null;
  if (bewogen > 14 || duur > 600) return;
  tik(e.clientX, e.clientY);
});
canvas.addEventListener('pointercancel', (e) => { pointers.delete(e.pointerId); sleepStart = null; });
function schermPunt(v3) {
  const s = v3.clone().project(camera);
  return { x: (s.x * 0.5 + 0.5) * innerWidth, y: (0.5 - s.y * 0.5) * innerHeight, achter: s.z > 1 };
}
function tik(x, y) {
  if (staat.scene === 'stoffel' && !staat.vlucht) {
    const s = schermPunt(SCHILD_ZON), kopP = schermPunt(new THREE.Vector3(0, 1.34, 1.02));
    const drempel = Math.min(innerWidth, innerHeight);
    if ((!s.achter && Math.hypot(s.x - x, s.y - y) < drempel * 0.36) ||
        (!kopP.achter && Math.hypot(kopP.x - x, kopP.y - y) < drempel * 0.24)) naarZonnestelsel();
    return;
  }
  if (staat.scene === 'zonnestelsel') {
    let beste = -1, besteAfstand = 1e9;
    PLANETEN.forEach((p, i) => {
      const s = schermPunt(p.mesh.position); if (s.achter) return;
      const d = Math.hypot(s.x - x, s.y - y), drempel = Math.max(48, p.grootte * 15);
      if (d < drempel && d < besteAfstand) { beste = i; besteAfstand = d; }
    });
    if (beste >= 0) kiesPlaneet(beste);
  }
}
addEventListener('keydown', (e) => {
  if (e.key === 'Escape') naarStoffel();
  if (e.key === 'Enter' && staat.scene === 'stoffel') naarZonnestelsel();
  if (e.key === 'ArrowRight' && staat.scene === 'planeet') kiesPlaneet((staat.planeet + 1) % 8);
  if (e.key === 'ArrowLeft' && staat.scene === 'planeet') kiesPlaneet((staat.planeet + 7) % 8);
});

/* ---------- testhaken + startscene via URL ---------- */
window.__sterren = { staat, PLANETEN, STOFFEL, melkwegAantal: melkwegData.aantal,
  naarZonnestelsel, naarMelkweg, naarStoffel, kiesPlaneet, tik, maakMelkweg,
  stoffelDelen: DELEN.length, drieVersie: THREE.REVISION };
const q = new URLSearchParams(location.search);
if (q.get('scene') === 'zonnestelsel') {
  staat.scene = 'zonnestelsel'; staat.oog.copy(baanOog()); staat.doel.copy(ZON); zetUI();
}
if (q.get('scene') === 'melkweg') {
  staat.scene = 'melkweg'; staat.afstand = staat.doelAfstand = 440;
  staat.yaw = staat.doelYaw = 0.5; staat.elev = staat.doelElev = 0.72;
  kaartNaam.textContent = 'De Melkweg';
  kaartTekst.textContent = 'Onze zon is maar één van honderden miljarden sterren.';
  kaartSchaal.textContent = 'Een model van de Melkweg — geen foto.';
  staat.oog.copy(baanOog()); staat.doel.copy(MELKWEG); zetUI();
}
if (q.get('scene') === 'planeet') kiesPlaneet(clamp(parseInt(q.get('planeet') || '2', 10), 0, 7));
if (q.has('hoek')) {
  staat.doelStoffelYaw = staat.stoffelYaw = parseFloat(q.get('hoek'));
  staat.doelStoffelElev = staat.stoffelElev = parseFloat(q.get('elev') || '0.34');
}
if (q.has('test')) {
  const uit = [];
  uit.push('stoffelonderdelen=' + STOFFEL.length);
  uit.push('schildplaneten=' + STOFFEL.filter(d => d.label.startsWith('planeetcirkel')).length);
  uit.push('poten=' + STOFFEL.filter(d => d.label === 'poot').length);
  uit.push('tenen=' + STOFFEL.filter(d => d.label === 'teen').length);
  uit.push('sdfdelen=' + DELEN.length);
  uit.push('planeten=' + PLANETEN.map(p => p.naam).join(','));
  uit.push('melkwegpunten=' + melkwegData.aantal);
  uit.push('three=' + THREE.REVISION);
  naarZonnestelsel(); uit.push('scene=' + staat.scene);
  kiesPlaneet(5); uit.push('planeet=' + PLANETEN[staat.planeet].naam);
  naarMelkweg(); uit.push('scene=' + staat.scene);
  naarStoffel(); uit.push('terugketen=' + (staat.keten ? staat.keten.length + 1 : 0));
  setTimeout(() => {
    status.textContent = 'TEST ' + uit.join(' | ') + ' | fps=' + staat.fps;
    document.title = 'TEST ' + uit.join(' | ') + ' | fps=' + staat.fps;
  }, 2600);
}

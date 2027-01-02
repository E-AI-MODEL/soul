/* Solar data and seeded galaxy method adapted from owner-authored SOUL PR #3
 * 331706e36fd85998fa8840afa0a76fd9bd699680 (sterren.js).
 * A schematic model, NOT measured astronomical coordinates or a star catalog. */
export const PLANETEN = [
  { naam:'Mercurius', kleur:[0.66,0.58,0.50], kleur2:[0.46,0.40,0.34], type:1, baan:14, grootte:1.3,  snelheid:0.90,
    feit:'Mercurius is de kleinste planeet en staat het dichtst bij de zon. Overdag is het er gloeiend heet, in de nacht ijskoud.' },
  { naam:'Venus',     kleur:[0.93,0.76,0.50], kleur2:[0.82,0.60,0.36], type:2, baan:20, grootte:2.1,  snelheid:0.66,
    feit:'Venus schittert als een heldere ster aan de avondhemel. Onder haar dikke wolken is het heter dan in een keukenoven.' },
  { naam:'Aarde',     kleur:[0.32,0.56,0.86], kleur2:[0.36,0.66,0.42], type:3, baan:27, grootte:2.2,  snelheid:0.50,
    feit:'Onze aarde! De enige planeet waarvan we weten dat er leven is. Kijk: blauwe zeeën, groen land en witte wolken.' },
  { naam:'Mars',      kleur:[0.82,0.46,0.30], kleur2:[0.60,0.32,0.20], type:4, baan:34, grootte:1.7,  snelheid:0.40,
    feit:'Mars is rood door ijzerhoudend stof. Er staat een gigantische vulkaan: Olympus Mons.' },
  { naam:'Jupiter',   kleur:[0.87,0.73,0.55], kleur2:[0.71,0.53,0.38], type:5, baan:46, grootte:5.6,  snelheid:0.22,
    feit:'Jupiter is de grootste planeet: er passen meer dan duizend aardes in. De rode vlek is een storm die al honderden jaren raast.' },
  { naam:'Saturnus',  kleur:[0.90,0.79,0.60], kleur2:[0.76,0.64,0.45], type:5, baan:60, grootte:4.9,  snelheid:0.16, ring:true,
    feit:'Saturnus draagt ringen van ijs en steen. Ze zijn heel breed, maar op sommige plekken maar zo dun als een huis hoog is.' },
  { naam:'Uranus',    kleur:[0.58,0.82,0.81], kleur2:[0.44,0.70,0.75], type:6, baan:72, grootte:3.3,  snelheid:0.11,
    feit:'Uranus is een ijsreus die bijna op zijn zij draait. Ook deze planeet heeft ringen.' },
  { naam:'Neptunus',  kleur:[0.36,0.48,0.90], kleur2:[0.25,0.35,0.74], type:6, baan:83, grootte:3.2,  snelheid:0.09,
    feit:'Neptunus is het verst van de zon. Nergens waait het harder: de wind raast er sneller dan een vliegtuig.' },
];

export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,t)=>a+(b-a)*t;
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
/* geseede generator, zoals in de Melkwegatlas (xorshift) */
export function randgen(seed){let x=seed|0||1;return()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return((x>>>0)/4294967296)}}

export function maakMelkweg(aantal,seed=20270101){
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



/** A deliberately visible, stylized arm accent for young viewers, retaining
 * PR3's 12° logarithmic pitch. These are not measurements. */
export function maakArmlicht(aantal,seed=707){
  const rnd=randgen(seed),pos=new Float32Array(aantal*3),kleur=new Float32Array(aantal*4),grootte=new Float32Array(aantal),pitch=12*Math.PI/180;
  for(let i=0;i<aantal;i++){
    const arm=i%4,r=43+202*rnd(),t=arm*Math.PI/2+Math.log(r/30)/Math.tan(pitch)+(rnd()-.5)*(.31+.20*r/245);
    pos.set([r*Math.cos(t),(rnd()-.5)*5,r*Math.sin(t)],i*3);
    const major=arm%2===0,cloud=i%3===0,fade=Math.min(1,(r-43)/25,(245-r)/42);kleur.set([.42,.60,.98,Math.max(0,fade)*(major?.84:.48)*(cloud?.26:.64)],i*4);grootte[i]=cloud?3.5+rnd()*3.5:1.0+rnd()*1.5;
  }
  return {pos,kleur,grootte,aantal};
}

// Share of the picture per material, read from the real scene: the world view and every place.
// node beeldaandeel.mjs <width> <height> <1 = light version, 0 = full> <out.json>
import { createRequire } from 'node:module'; import fs from 'node:fs';
const { serve, stage } = await import('../../../world3d/test/server.mjs');
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? '/opt/node22/lib/node_modules/')('playwright');
const [w,h,low]=process.argv.slice(2).map(Number); const s=await serve(new URL('../../../source/public', import.meta.url).pathname,0,{'/_kijk':stage});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();
p.on('pageerror',e=>console.log('[error]',e.message)); await p.goto(s.url+'/_kijk'); await p.evaluate(([w,h,l])=>open3d(w,h,l),[w,h,!!low]);
const P=['wereld','kamp','spar','koningsboom','telios','berg-en-dal','runevaar','moeras','grus','sculptor','eloria','tualu','borealis'];
const r=await p.evaluate(async P=>{ window.S3=SoulWereld.THREE; const names=[]; const done=new Map();
  const tag=m=>{const f=m.fragmentShader; if(/rolls|lace along the sand/.test(f)||/uWhale/.test(f))return'zee'; if(/bare rock gets/.test(f))return'land'; if(/belts of wood/.test(f))return'horizon'; if(/high thin cloud/.test(f))return'lucht'; if(/the water runs/.test(f))return'rivier'; if(/uFall/.test(f))return'rivier'; if(/vec3 deep = vec3\(.045/.test(f))return'rivier'; if(/weed =/.test(f))return'rivier'; if(/uLeaf/.test(f)&&/petal = max/.test(f))return'gras'; if(/uLeaf/.test(f))return'blad'; if(/alb = lin\(mix\(vec3\(.30, .26, .25/.test(f))return'rots'; if(/stone = lin/.test(f))return'rots'; if(m.transparent)return'lucht-effect'; return'overig';};
  const out={}; W.sh.uPass.value=0; await frame('plek=wereld'); 
  W.scene.traverse(o=>{const m=o.material; if(!o.isMesh||done.has(m))return; let t=tag(m); let i=names.indexOf(t); if(i<0)i=names.push(t)-1; done.set(m,t); m.fragmentShader=m.fragmentShader.replace(/void main\(\)\s*\{/,'void main0(){')+`\nvoid main(){ main0(); gl_FragColor = vec4(${((i+1)/32).toFixed(5)}, 0., 0., gl_FragColor.a); }`; if(t==='lucht-effect')m.visible=false; m.needsUpdate=true;});
  W.post.main.samples=0; W.post.samples=0; const w=W.post.main.width,h=W.post.main.height; W.post.size(w+1,h); W.post.size(w,h);
  for(const id of P){ await frame('plek='+id); const buf=new Float32Array(w*h*4); const H=new Uint16Array(w*h*4); W.gl.readRenderTargetPixels(W.post.main,0,0,w,h,H); const c={}; for(let i=0;i<w*h;i++){const k=Math.round(S3.DataUtils.fromHalfFloat(H[i*4])*32)-1; const n=names[k]??'?'; c[n]=(c[n]??0)+1;} for(const k in c)c[k]=+(100*c[k]/(w*h)).toFixed(1); out[id]=c; }
  return out;},P);
fs.writeFileSync(process.argv[5],JSON.stringify(r)); const ks=[...new Set(Object.values(r).flatMap(Object.keys))]; console.log(w+'x'+h); console.log('plek'.padEnd(13),ks.map(k=>k.padStart(9)).join('')); for(const i in r)console.log(i.padEnd(13),ks.map(k=>String(r[i][k]??'').padStart(9)).join('')); console.log('gemiddeld'.padEnd(13),ks.map(k=>(Object.values(r).reduce((a,c)=>a+(c[k]??0),0)/P.length).toFixed(1).padStart(9)).join(''));
await b.close(); s.close();

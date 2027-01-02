// Actual fallback frames, not a second or approximate illustrator renderer.
import {createRequire} from 'node:module';import fs from 'node:fs/promises';import path from 'node:path';import {serve} from './test/server.mjs';
const {chromium}=createRequire(process.env.PLAYWRIGHT_FROM??import.meta.url)('playwright');
const pub=path.resolve(import.meta.dirname,'../source/public');const s=await serve(pub,0);
const b=await chromium.launch({...(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{}),args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
try{const p=await b.newPage({viewport:{width:1200,height:675},reducedMotion:'reduce'});await p.goto(s.url+'/sterrenwereld/?test=1');await p.waitForFunction(()=>document.body.dataset.ruimte==='live');for(const [mode,name] of [['solar','zonnestelsel'],['galaxy','melkweg']]){if(mode==='galaxy')await p.locator('#vlinder').click();await p.waitForFunction(m=>window.__soulSpace.mode===m,mode);const d=await p.evaluate(()=>window.__soulSpace.capture());await fs.writeFile(path.join(pub,'sterrenwereld',name+'.webp'),Buffer.from(d.split(',')[1],'base64'));}
}finally{await b.close();s.close();}

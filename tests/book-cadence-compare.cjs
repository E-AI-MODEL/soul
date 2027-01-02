"use strict";
// Matched-run baseline and candidate; no screenshots, no canvas copies, no encoding.
const {chromium,webkit}=require('playwright');const cp=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const out=path.join(__dirname,'..','book-browser-results');fs.mkdirSync(out,{recursive:true});
const baseline=process.env.SOUL_BASELINE_DIST;if(!baseline)throw Error('Missing pinned baseline dist');
const dirs={baseline,candidate:path.resolve(__dirname,'../dist')};const ports={baseline:8744,candidate:8745};
const servers=Object.keys(dirs).map(k=>cp.spawn('python3',['-m','http.server',String(ports[k]),'--directory',dirs[k],'--bind','127.0.0.1'],{stdio:'ignore'}));
const pause=ms=>new Promise(r=>setTimeout(r,ms));const address=k=>`http://127.0.0.1:${ports[k]}/verhalen/`;
async function probe(page,k){await page.goto(address(k));await page.locator('#readingImage').evaluate(e=>e.decode());
 await page.evaluate(()=>{const leaf=document.getElementById('readingLeaf');window.cadence=new Promise((resolve,reject)=>{let frames=[];const timer=setTimeout(()=>{ob.disconnect();reject(Error('cadence timeout'));},5000);const ob=new MutationObserver(()=>{const v=leaf.dataset.progress;if(v!==undefined)frames.push({t:performance.now(),p:Number(v)});else if(frames.length){clearTimeout(timer);ob.disconnect();resolve(frames);}});ob.observe(leaf,{attributes:true,attributeFilter:['data-progress']});});window.cadence.catch(()=>{});});
 await page.getByRole('button',{name:'Volgende bladzijde'}).click();await page.waitForFunction(n=>document.getElementById('readingCount')?.textContent===n&&!document.querySelector('.paper-leaf.is-turning'),k==='baseline'?'2 / 6':'2 / 7');
 const f=await page.evaluate(()=>window.cadence);assert.ok(f.filter(x=>x.p>0&&x.p<1).length>=2);const gaps=f.slice(1).map((v,i)=>v.t-f[i].t).sort((a,b)=>a-b);return {frames:f.length,medianGapMs:gaps[Math.floor(gaps.length/2)],maxGapMs:gaps.at(-1),durationMs:f.at(-1).t-f[0].t};}
(async()=>{try{for(const k of Object.keys(dirs)){for(let i=0;i<50;i++){try{if((await fetch(address(k))).ok)break;}catch{}await pause(100);}}
 const results={};for(const [e,name] of [[chromium,'chromium'],[webkit,'webkit']]){const b=await e.launch({headless:true});try{for(const [device,width,height] of [['desktop',1366,900],['phone',390,844]]){const p=await b.newPage({viewport:{width,height},deviceScaleFactor:1,hasTouch:device==='phone',isMobile:device==='phone'});const rows=[];for(let i=0;i<3;i++){for(const k of i%2?['candidate','baseline']:['baseline','candidate'])rows.push({kind:k,repeat:i,...await probe(p,k)});}await p.close();results[name+'-'+device]=rows;console.log(name+'-'+device+' paired '+JSON.stringify(rows));}}finally{await b.close();}}
 fs.writeFileSync(path.join(out,'paired-cadence.json'),JSON.stringify(results,null,2));
 }finally{for(const s of servers)s.kill();}})().catch(e=>{console.error(e);process.exit(1)});

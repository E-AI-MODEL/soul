"use strict";
const {chromium,webkit}=require('playwright');
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const candidate=path.resolve(__dirname,'../dist'),baseline=process.env.SOUL_BASELINE_DIST;
if(!baseline)throw Error('Missing pinned older distribution');
const out=path.resolve(__dirname,'../book-browser-results');fs.mkdirSync(out,{recursive:true});
const types={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'application/javascript; charset=utf-8','.webp':'image/webp','.svg':'image/svg+xml','.json':'application/json'};
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const cssName=`/assets/book.${digest(fs.readFileSync(path.join(candidate,'assets/book.css')))}.css`;
const jsName=`/assets/book.${digest(fs.readFileSync(path.join(candidate,'assets/book.js')))}.js`;
assert.notEqual(digest(fs.readFileSync(path.join(baseline,'assets/book.css'))),digest(fs.readFileSync(path.join(candidate,'assets/book.css'))));
assert.notEqual(digest(fs.readFileSync(path.join(baseline,'assets/book.js'))),digest(fs.readFileSync(path.join(candidate,'assets/book.js'))));
const htmlCache=fs.readFileSync(path.join(candidate,'_headers'),'utf8').match(/^\s*Cache-Control:\s*([^\n]+)/m)?.[1];assert.match(htmlCache,/no-cache/);
let phase='old',requests=[];
const server=http.createServer((req,res)=>{
 const pathname=new URL(req.url,'http://127.0.0.1').pathname;
 requests.push({phase,pathname});
 if(pathname==='/cache-control-probe/'){
  // Deliberately use the old logical URLs. Their server bytes are already new,
  // but a browser with long-lived cached old assets must still render stale CSS.
  res.writeHead(200,{'Content-Type':types['.html'],'Cache-Control':htmlCache});
  res.end('<!doctype html><link rel="stylesheet" href="/assets/book.css"><script defer src="/assets/book.js"></script><section class="picture-book"><div class="book-spread" id="readingSpread">probe</div></section>');return;
 }
 const dir=phase==='old'?baseline:candidate;let file=path.resolve(dir,'.'+decodeURIComponent(pathname));
 if(!file.startsWith(path.resolve(dir)+path.sep)&&file!==path.resolve(dir)){res.writeHead(403);res.end();return;}
 if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
 if(!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);res.end();return;}
 const ext=path.extname(file),cache=ext==='.html'?htmlCache:phase==='old'&&(ext==='.css'||ext==='.js')?'public, max-age=31536000, immutable':htmlCache;
 res.writeHead(200,{'Content-Type':types[ext]||'application/octet-stream','Cache-Control':cache});res.end(fs.readFileSync(file));
});
const count=(p)=>requests.filter(r=>r.pathname===p).length;
async function layouts(page){return page.evaluate(()=>({spread:document.querySelector('#readingSpread')?getComputedStyle(document.querySelector('#readingSpread')).display:null,book:getComputedStyle(document.querySelector('.picture-book')).display}));}
async function test(engine,name){phase='old';requests=[];const b=await engine.launch({headless:true}),p=await b.newPage({viewport:{width:1366,height:900}});try{
 const origin=`http://127.0.0.1:${server.address().port}`,url=origin+'/verhalen/';
 await p.goto(url,{waitUntil:'load'});assert.deepEqual(await layouts(p),{spread:null,book:'grid'});
 assert.equal(count('/assets/book.css'),1);assert.equal(count('/assets/book.js'),1);
 phase='new';await p.reload({waitUntil:'load'});assert.deepEqual(await layouts(p),{spread:'grid',book:'block'});
 assert.equal(await p.locator(`link[href="${cssName}"]`).count(),1);assert.equal(await p.locator(`script[src="${jsName}"]`).count(),1);
 assert.equal(count(cssName),1);assert.equal(count(jsName),1);
 await p.getByRole('button',{name:'Volgende bladzijde'}).click();await p.waitForFunction(()=>document.getElementById('readingCount')?.textContent==='2 / 7'&&!document.querySelector('.paper-leaf.is-turning'));
 await p.screenshot({path:path.join(out,'cache-'+name+'-new.png'),fullPage:true});
 // Negative control: old unversioned URL is still in the actual browser cache.
 await p.goto(origin+'/cache-control-probe/',{waitUntil:'load'});assert.deepEqual(await layouts(p),{spread:'block',book:'grid'});
 assert.equal(count('/assets/book.css'),1,'old CSS was unexpectedly requested again');assert.equal(count('/assets/book.js'),1,'old JS was unexpectedly requested again');
 await p.screenshot({path:path.join(out,'cache-'+name+'-stale-control.png'),fullPage:true});
 await p.goto(url,{waitUntil:'load'});assert.deepEqual(await layouts(p),{spread:'grid',book:'block'});
 fs.writeFileSync(path.join(out,'cache-'+name+'-requests.json'),JSON.stringify({oldCssRequests:count('/assets/book.css'),oldJsRequests:count('/assets/book.js'),newCssRequests:count(cssName),newJsRequests:count(jsName),requests},null,2));
 console.log(`${name} PASS: old asset remained cached, reload fetched fingerprinted CSS and JS, actual spread and page turn work`);
 }finally{await b.close();}}
server.listen(0,'127.0.0.1',()=>{(async()=>{try{await test(chromium,'chromium');await test(webkit,'webkit');}finally{server.close();}})().catch(e=>{console.error(e);process.exitCode=1;});});

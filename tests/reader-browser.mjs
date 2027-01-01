import assert from 'node:assert/strict';
import { chromium, webkit } from 'playwright';
import fs from 'node:fs/promises';
const root='http://127.0.0.1:8123';
await fs.mkdir('reader-screenshots',{recursive:true});
for (const [name,engine,settings] of [
 ['chromium-desktop',chromium,{viewport:{width:1440,height:900}}],
 ['webkit-phone',webkit,{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1}]
]) {
 const browser=await engine.launch({headless:true});
 const page=await browser.newPage(settings);
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.goto(root+'/');
 await page.locator('.soul-opening').waitFor({state:'hidden',timeout:4500});
 await page.locator('.soul-start img').evaluate(img=>img.decode());
 assert.equal(await page.locator('h1').innerText(),'Vier vrienden.\nEén wereld.');
 assert.equal(await page.locator('.soul-nav a').count(),3);
 assert(await page.locator('.soul-start img').evaluate(img=>img.naturalWidth>0));
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'horizontal overflow');
 await page.screenshot({path:'reader-screenshots/'+name+'.png',fullPage:true});
 const thumb=(await page.screenshot({type:'jpeg',quality:32})).toString('base64');
 for(let i=0;i<thumb.length;i+=8000)console.log('SOUL_FRAME '+name+' '+i+' '+thumb.slice(i,i+8000));
 // Each route has a working shared menu and start-page return.
 const routes=['/wereld/','/dieren/','/verhalen/'];
 for(const href of routes){
   await page.locator('.soul-nav a[href="'+href+'"]').click();
   await page.waitForURL(root+href);
   assert.equal(await page.locator('.soul-nav a[aria-current="page"]').getAttribute('href'),href);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+href);
   if(href==='/wereld/'){
     await page.locator('#zoomIn').click();
     await page.locator('a[href="/wereld/tualu/"]').first().click();
     assert(page.url().endsWith('/wereld/tualu/'));
   }
   if(href==='/dieren/'){
     await page.locator('a[href="/dieren/otis/"]').first().click();
     assert(page.url().endsWith('/dieren/otis/'));
   }
   if(href==='/verhalen/'){
     await page.locator('#readingNext').click();
     await page.waitForFunction(()=>document.querySelector('#readingCount').textContent!=='1 / 6');
   }
   await page.locator('.soul-brand').click();
   await page.waitForURL(root+'/');
   assert(await page.locator('#soul-opening').isHidden(),'return visit shows opening');
 }
 assert.deepEqual(errors,[]);
 await page.close();
 // Fresh first visit delayed hero, then immediate recovery on failure.
 const slow=await browser.newPage(settings);
 await slow.route('**/assets/reader/*',async route=>{
   if(!route.request().url().includes('-320.webp')&&!route.request().url().includes('-270.webp')){
     await new Promise(resolve=>setTimeout(resolve,2400));await route.abort();
   }else await route.continue();
 });
 await slow.goto(root+'/',{waitUntil:'domcontentloaded'});
 // Deliberately delayed hero; verify actual art appears, then test skip.
 await slow.locator('#soul-opening[data-art]').waitFor({state:'visible',timeout:2200});
 // Capture while waiting, but the screenshot may use up the brief opening window.
 // Test the real keyboard escape immediately before screenshots on a separate page.
 await slow.keyboard.press('Escape');
 await slow.locator('#soul-opening').waitFor({state:'hidden',timeout:4000});
 assert(await slow.locator('.soul-nav a').first().isVisible());
 await slow.close();
 const failure=await browser.newPage(settings);
 await failure.route('**/assets/reader/*',route=>route.abort());
 await failure.goto(root+'/');
 await failure.locator('#soul-opening').waitFor({state:'hidden',timeout:4500});
 await failure.locator('.soul-nav a').first().click();
 await failure.waitForURL(root+'/wereld/');
 await failure.close();
 const fail=await browser.newPage({...settings,reducedMotion:'reduce'});
 await fail.route('**/assets/reader/**',route=>route.abort());
 await fail.goto(root+'/');
 assert(await fail.locator('#soul-opening').isHidden());
 await fail.locator('.soul-cta').first().click();
 await fail.waitForURL(root+'/wereld/');
 await fail.close();
 const nojs=await browser.newPage({...settings,javaScriptEnabled:false});
 await nojs.goto(root+'/');
 assert(await nojs.locator('#soul-opening').isHidden());
 await nojs.locator('.soul-nav a[href="/dieren/"]').click();
 await nojs.waitForURL(root+'/dieren/');
 await nojs.close();
 await browser.close();
 console.log(name+': home, mobile/desktop navigation, existing deep links, book, error/reduced motion/no-JS, screenshot OK');
}

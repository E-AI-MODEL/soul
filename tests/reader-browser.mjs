// The reader's way around: the world with its butterflies, and the plain pages that stay for everyone.
import assert from 'node:assert/strict';
import { chromium, webkit } from 'playwright';
import fs from 'node:fs/promises';
const root='http://127.0.0.1:8123',only=process.env.SOUL_ENGINES?.split(',');
await fs.mkdir('reader-screenshots',{recursive:true});
for (const [name,engine,settings] of [
 ['chromium-desktop',chromium,{viewport:{width:1440,height:900}}],
 ['webkit-phone',webkit,{viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1}]
]) {
 if(only&&!only.includes(name.split('-')[0]))continue;
 const browser=await engine.launch({headless:true});
 const page=await browser.newPage(settings),errors=[];
 page.setDefaultTimeout(60000);page.on('pageerror',e=>errors.push(String(e)));
 // What the page itself says, so that a wait that fails tells where it stood.
 const state=()=>page.evaluate(()=>{const g=document.createElement('canvas').getContext('webgl2'),i=g?.getExtension('WEBGL_debug_renderer_info');return JSON.stringify({place:document.body.dataset.plek,journey:document.body.dataset.reis??'',live3d:document.getElementById('wereld')?.classList.contains('aan'),pictures:document.getElementById('vlinders')?.classList.contains('plat'),code:!!window.SoulWereld,chip:i?g.getParameter(i.UNMASKED_RENDERER_WEBGL):null,seconds:Math.round(performance.now()/100)/10});});
 const at=place=>page.waitForFunction(x=>document.body.dataset.plek===x&&!document.body.dataset.reis,place).catch(async e=>{throw new Error('waiting for '+place+', the page says '+await state().catch(String)+' | '+errors.join(' | '),{cause:e});});
 const follow=async to=>{const a=page.locator('#vlinders [data-naar="'+to+'"]');if(!(await a.isVisible())){await page.locator('#meer').click();const link=page.locator(`#plekken-links [data-naar="${to}"]`);if(settings.hasTouch)await link.tap();else await link.click();}else if(settings.hasTouch)await a.tap();else await a.click();await at(to);};
 // GitHub's machines have no graphics chip. Chromium says so and gets pictures of the scene at once. WebKit calls every chip
 // "Apple GPU": there the entrance starts in 3D, and the page has to notice by itself that it cannot keep up.
 await page.goto(root+'/');
 assert.equal(await page.locator('h1').getAttribute('aria-label'),'SOUL');
 await page.waitForFunction(()=>['kamp','wereld'].includes(document.body.dataset.plek)&&!document.body.dataset.reis);
 if(await page.evaluate(()=>document.body.dataset.plek)==='wereld'){await page.locator('#terug').click();}
 await at('kamp');
 console.log('READER_START '+name+' '+await state());
 await page.screenshot({path:'reader-screenshots/'+name+'.png'});
 await follow('wereld');
 assert(page.url().endsWith('/#wereld'));
 await page.screenshot({path:'reader-screenshots/'+name+'-wereld.png'});
 await follow('tualu');
 assert.match(await page.locator('#tekst').innerText(),/Tualu/);
 await page.goBack();await at('wereld');
 await page.goBack();await at('kamp');
 await follow('otis');
 assert(await page.locator('#beeld img').evaluate(async i=>{await i.decode();return i.naturalWidth>0;}));
 await page.keyboard.press('Escape');await at('kamp');
 await follow('kaart');await page.keyboard.press('Escape');await at('kamp');
 // The physical picture book opens in the scene.
 await follow('boek');
 const book=page.frameLocator('#boek iframe');
 await book.locator('#readingNext').click();
 await book.locator('#readingCount',{hasText:'2 / 7'}).waitFor();
 await page.screenshot({path:'reader-screenshots/'+name+'-boek.png'});
 await page.locator('#terug').click();await at('kamp');
 // The closed book lets go of the scene: the butterflies take a real click or touch again.
 await follow('wereld');await page.goBack();await at('kamp');
 // A shared link opens the place itself.
 const link=await browser.newPage(settings);await link.goto(root+'/#koningsboom');
 await link.waitForFunction(()=>document.body.dataset.plek==='koningsboom'&&!document.body.dataset.reis);await link.close();
 // The plain pages keep working, with their own menu, and lead back to the world.
 for(const href of ['/wereld/','/dieren/','/verhalen/']){
   await page.goto(root+href);
   if(href==='/verhalen/'){assert.equal(await page.locator('.soul-nav,.soul-header,.soul-footer').count(),0);assert(await page.locator('.book-return').isVisible());}else{assert.equal(await page.locator('.soul-nav a').count(),3);assert.equal(await page.locator('.soul-nav a[aria-current="page"]').getAttribute('href'),href);}
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+href);
   if(href==='/wereld/'){
     await page.locator('#zoomIn').click();
     await page.locator('a[href="/wereld/tualu/"]').first().click();
     await page.waitForURL(root+'/wereld/tualu/');
   }
   if(href==='/dieren/'){
     await page.locator('a[href="/dieren/otis/"]').first().click();
     await page.waitForURL(root+'/dieren/otis/');
   }
   if(href==='/verhalen/'){
     await page.locator('#readingNext').click();
     await page.waitForFunction(()=>document.querySelector('#readingCount').textContent!=='1 / 7');
   }
   await page.locator(href==='/verhalen/'?'.book-return':'.soul-brand').click();
   await page.waitForURL(u=>u.pathname==='/');await at('kamp');
 }
 assert.deepEqual(errors,[]);
 await page.close();
 const nojs=await browser.newPage({...settings,javaScriptEnabled:false});
 await nojs.goto(root+'/');
 await nojs.screenshot({path:'reader-screenshots/'+name+'-zonder-script.png'});
 await nojs.locator('#vlinders a[href="/dieren/"]').click();
 await nojs.waitForURL(root+'/dieren/');
 await nojs.close();
 await browser.close();
 console.log(name+': world, place, picture, map, book, Back, shared link, plain pages and no-JS OK');
}

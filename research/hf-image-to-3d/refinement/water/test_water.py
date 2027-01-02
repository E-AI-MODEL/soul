from playwright.sync_api import sync_playwright
from pathlib import Path
import hashlib,json
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
 for name,viewport in [('desktop',{'width':1000,'height':650}),('phone',{'width':390,'height':844})]:
  pg=b.new_page(viewport=viewport);err=[];req=[];pg.on('pageerror',lambda e:err.append(str(e)));pg.on('request',lambda r:req.append(r.url));pg.on('console',lambda m:print('CONSOLE',m.type,m.text,flush=True) if m.type=='error' else None);pg.goto((D/'water.html').as_uri())
  try:pg.wait_for_function('window.ready && window.draw',timeout=15000)
  except Exception:print('PAGE ERRORS',err,flush=True);raise
  pg.evaluate('window.pause()');pg.screenshot(path=D/f'water-{name}-sea.png');before=hashlib.sha256(pg.locator('canvas').screenshot()).hexdigest();pg.evaluate('for(let i=0;i<8;i++)window.step(.04)');after=hashlib.sha256(pg.locator('canvas').screenshot()).hexdigest();assert before!=after
  pg.evaluate("window.setPreset('lake');for(let i=0;i<10;i++)window.step(.04)");pg.screenshot(path=D/f'water-{name}-lake.png');print(name,json.dumps({'draw':pg.evaluate('window.draw'),'animated':before!=after,'errors':err,'external':[x for x in req if x.startswith('http')]}),flush=True);assert not err;assert not any(x.startswith('http') for x in req);pg.close()
 b.close()

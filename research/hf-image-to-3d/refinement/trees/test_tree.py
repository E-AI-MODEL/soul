from playwright.sync_api import sync_playwright
from pathlib import Path
import json
D=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
 for name,viewport in [('desktop',{'width':1000,'height':650}),('phone',{'width':390,'height':844})]:
  pg=b.new_page(viewport=viewport);err=[];requests=[];pg.on('pageerror',lambda e:err.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto((D/'tree.html').as_uri());pg.wait_for_function('window.report && window.drawInfo');pg.wait_for_timeout(800);pg.evaluate('window.near()');pg.wait_for_timeout(100);near=pg.evaluate('window.drawInfo');pg.screenshot(path=D/f'tree-{name}.png');pg.evaluate('window.far()');pg.wait_for_timeout(100);far=pg.evaluate('window.drawInfo');print(name, json.dumps({'report':pg.evaluate('window.report'),'near':near,'far':far,'errors':err,'external':[x for x in requests if x.startswith('http')]}));assert not err;assert not any(x.startswith('http') for x in requests);assert far['triangles']<=near['triangles'];pg.close()
 b.close()

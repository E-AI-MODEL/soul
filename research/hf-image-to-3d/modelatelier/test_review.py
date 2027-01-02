from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib, sys, os, json
from playwright.sync_api import expect
p=Path(__file__).parent
html=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else p/'modelatelier.html'
glb=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else p.parent/'soul-triposr-local/otis-triposr-baseline-256.glb'
sample_count=sys.argv[3] if len(sys.argv)>3 else '28.004'
loaded_count=sys.argv[4] if len(sys.argv)>4 else '115.636'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN','/tmp/chromium'),headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for name,viewport in [('desktop',{'width':1280,'height':845}),('phone',{'width':390,'height':844})]:
  pg=b.new_page(viewport=viewport,device_scale_factor=1,has_touch=name=='phone',is_mobile=name=='phone')
  errors=[]; requests=[]; pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url))
  pg.goto(html.as_uri());expect(pg.locator("#stats")).to_contain_text(sample_count);pg.wait_for_timeout(300)
  assert pg.locator('canvas').count()==1
  pg.screenshot(path=p/f'{name}-review.png',full_page=True)
  c=pg.locator('canvas');before=hashlib.sha256(c.screenshot()).hexdigest();pg.get_by_role('button',name='Zij',exact=True).click();pg.wait_for_timeout(200)
  after=hashlib.sha256(c.screenshot()).hexdigest();assert before!=after
  if name=='phone':
   pg.get_by_role('button',name='Groot model').click();assert pg.locator('body').get_attribute('class')=='model-focus'
   pg.get_by_role('button',name='Vergelijk').click()
   # Genuine browser touch event stream, not a mouse click.
   c=pg.locator('canvas');r=c.bounding_box();x=r['x']+r['width']/2;y=r['y']+r['height']/2
   session=pg.context.new_cdp_session(pg);initial=hashlib.sha256(c.screenshot()).hexdigest()
   session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
   session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+40,'y':y+10}]})
   session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});pg.wait_for_timeout(200)
   assert initial!=hashlib.sha256(c.screenshot()).hexdigest()
  pg.select_option('#character','stoffel');assert 'Stoffel' in pg.locator('#reference').get_attribute('alt')
  pg.set_input_files('#file',str(glb));expect(pg.locator("#stats")).to_contain_text(loaded_count,timeout=20000)
  pg.set_input_files('#file',{'name':'bad.glb','mimeType':'model/gltf-binary','buffer':b'bad'});expect(pg.locator("#notice")).to_contain_text("Niet geladen")
  assert loaded_count in pg.locator('#stats').inner_text(); assert not errors,errors
  assert not any(u.startswith(('https://','http://')) for u in requests),requests
  assert pg.evaluate('document.documentElement.scrollWidth===innerWidth')
  print(name,'passed sample, view, source switch, file, invalid rejection, zero HTTP requests, no horizontal overflow')
 b.close()

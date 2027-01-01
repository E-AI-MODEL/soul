from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
D=Path(__file__).parent
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def ft(sz,bold=False): return ImageFont.truetype(BOLD if bold else FONT,sz)
ink='#f5eede';muted='#c5b9a2';accent='#f0bd73'; bg='#151713'; panel='#27291f'
def canvas(w,h,tag,title):
 im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im);d.text((30,21),tag,font=ft(17,True),fill=accent);d.text((30,48),title,font=ft(32,True),fill=ink);return im,d
def box(im,d,x,y,w,h,src,label,sub):
 d.rounded_rectangle((x,y,x+w,y+h),radius=15,fill=panel); d.text((x+18,y+12),label,font=ft(22,True),fill=ink);d.text((x+18,y+41),sub,font=ft(14),fill=muted)
 a=Image.open(D/src).convert('RGB'); a.thumbnail((w-26,h-75),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+65+(h-65-a.height)//2))
# Direct, unretouched images; source drawing uses its original background.
im,d=canvas(1040,654,'SOUL / CHARACTER R&D • OTIS 01','Original illustration vs. generated 3D');
box(im,d,30,106,480,500,'otis-front-original-crop.png','A / Original reference','Owner-approved front-view crop')
box(im,d,530,106,480,500,'view256-000.png','B / TripoSR render','Native 256³ extraction • 115,636 triangles')
d.text((30,622),'VISUAL GATE: NOT PASSED  •  Fur, eyes and fine anatomy still differ.',font=ft(17,True),fill=accent);im.save(D/'otis-original-vs-mesh.jpg',quality=84,optimize=True)
im,d=canvas(1040,484,'SOUL / CHARACTER R&D • OTIS 01','One mesh, three independent angles');
for i,(file,label,sub) in enumerate([('view256-315.png','01 / Three-quarter','315° camera'),('view256-090.png','02 / Side','90° camera'),('view256-180.png','03 / Back','180° camera')]):box(im,d,30+i*330,106,320,330,file,label,sub)
d.text((30,451),'Real Blender viewport renders • same generated mesh, not three generated images.',font=ft(17),fill=muted);im.save(D/'otis-orbit-views.jpg',quality=84,optimize=True)

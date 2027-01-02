from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=Path(__file__).parent
regular='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n,b=False):return ImageFont.truetype(bold if b else regular,n)
for k,name in [('uliya','Uliya Uil'),('lio','Lio Leeuwenwelp')]:
 im=Image.new('RGB',(1400,818),'#151c17');d=ImageDraw.Draw(im);d.text((24,16),'SOUL / CHARACTER R&D · SINGLE-VIEW RECONSTRUCTION',font=font(16,True),fill='#e8bd7d');d.text((24,45),name+' · original against two actual 3D candidates',font=font(28,True),fill='#f2e7d2')
 panels=[(k+'-original.png','Original front'),(k+'-candidate-view-000.png','Raw 3D · front'),(k+'-source-projection-view-000.png','Projection v1 · front'),(k+'-candidate-view-090.png','Raw 3D · side'),(k+'-candidate-view-180.png','Raw 3D · rear')]
 for i,(p,title) in enumerate(panels):
  if i<3:x,y,w,h=24+i*452,101,432,340
  else:x,y,w,h=244+(i-3)*452,458,432,330
  d.rounded_rectangle((x,y,x+w,y+h),radius=12,fill='#253127');d.text((x+14,y+11),title,font=font(18,True),fill='#eadecc');a=Image.open(D/p).convert('RGB');a.thumbnail((w-26,h-48),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+38+(h-38-a.height)//2))
 d.text((24,795),'NOT APPROVED · Geometry, eyes, fine materials and hidden surfaces require correction.',font=font(16,True),fill='#e8bd7d');im.save(D/f'{k}-comparison.jpg',quality=84,optimize=True)

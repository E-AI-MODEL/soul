"""Compare rendered high/low at the same camera; inspect actual GLB structure."""
from pathlib import Path
import json,struct,hashlib,sys
from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import gaussian_filter
high=Path(sys.argv[1]);low=Path(sys.argv[2]);out=low
A=np.asarray(Image.open(high/'stoffel-quarter.png').convert('RGB'),dtype=np.float32)/255
B=np.asarray(Image.open(low/'stoffel-low-quarter.png').convert('RGB'),dtype=np.float32)/255
assert A.shape==B.shape
alpha1=np.asarray(Image.open(low/'high-mask.png').getchannel('A'))>127;alpha2=np.asarray(Image.open(low/'low-mask.png').getchannel('A'))>127
mask=np.asarray(Image.open(low/'high-mask.png').getchannel('A').resize((A.shape[1],A.shape[0]),Image.Resampling.NEAREST))>127
mask2=np.asarray(Image.open(low/'low-mask.png').getchannel('A').resize((A.shape[1],A.shape[0]),Image.Resampling.NEAREST))>127
mask=mask&mask2

def similarity(a,b,m):
 c1=.01**2;c2=.03**2;ma=gaussian_filter(a,(1.5,1.5,0));mb=gaussian_filter(b,(1.5,1.5,0));va=gaussian_filter(a*a,(1.5,1.5,0))-ma*ma;vb=gaussian_filter(b*b,(1.5,1.5,0))-mb*mb;cov=gaussian_filter(a*b,(1.5,1.5,0))-ma*mb
 s=((2*ma*mb+c1)*(2*cov+c2))/((ma*ma+mb*mb+c1)*(va+vb+c2));d=a-b
 return {'mean_absolute_srgb_8bit':float(np.abs(d[m]).mean()*255),'rmse_srgb_8bit':float(np.sqrt(np.mean(d[m]**2))*255),'masked_ssim_rgb':float(s[m].mean()),'pixels':int(m.sum())}
metrics={'same_camera':True,'resolution':list(A.shape[:2]),'silhouette_iou_512':float((alpha1&alpha2).sum()/(alpha1|alpha2).sum()),'subject':similarity(A,B,mask)}
for name,box in [('near_eye',(615,375,735,505)),('far_eye',(810,342,871,467)),('shell_medallions',(217,274,530,515)),('front_leg',(365,564,565,856))]:
 x1,y1,x2,y2=box;metrics[name]=similarity(A[y1:y2,x1:x2],B[y1:y2,x1:x2],mask[y1:y2,x1:x2]);metrics[name]['roi_xyxy']=box
G=(low/'stoffel-low.glb').read_bytes();magic,version,total=struct.unpack_from('<4sII',G);assert magic==b'glTF' and version==2 and total==len(G);n,kind=struct.unpack_from('<II',G,12);assert kind==0x4e4f534a;doc=json.loads(G[20:20+n]);mats=doc.get('materials',[]);prims=[p for m in doc.get('meshes',[]) for p in m.get('primitives',[])];acc=doc['accessors'];tri=sum(acc[p['indices']]['count']//3 if 'indices'in p else acc[p['attributes']['POSITION']]['count']//3 for p in prims if p.get('mode',4)==4)
metrics['glb']={'bytes':len(G),'sha256':hashlib.sha256(G).hexdigest(),'triangles':tri,'meshes':len(doc.get('meshes',[])),'primitives':len(prims),'skins':len(doc.get('skins',[])),'skin_weighted_primitives':sum('JOINTS_0' in p['attributes'] and 'WEIGHTS_0' in p['attributes'] for p in prims),'images':len(doc.get('images',[])),'textures':len(doc.get('textures',[])),'external_image_uris':[i.get('uri') for i in doc.get('images',[]) if 'uri' in i and not i['uri'].startswith('data:')],'nonmetallic_materials':sum(m.get('pbrMetallicRoughness',{}).get('metallicFactor',1)==0 for m in mats),'materials':len(mats),'basecolor_texture_materials':sum('baseColorTexture' in m.get('pbrMetallicRoughness',{}) for m in mats),'normal_texture_materials':sum('normalTexture' in m for m in mats),'metalrough_texture_materials':sum('metallicRoughnessTexture' in m.get('pbrMetallicRoughness',{}) for m in mats),'occlusion_texture_materials':sum('occlusionTexture' in m for m in mats),'extensions':doc.get('extensionsUsed',[])}
(out/'image-comparison.json').write_text(json.dumps(metrics,indent=2));print(json.dumps(metrics,indent=2))
# Native-resolution crop of both beauty renders. No image downscaling.
box=(115,235,910,880);a=Image.open(high/'stoffel-quarter.png').convert('RGB').crop(box);b=Image.open(low/'stoffel-low-quarter.png').convert('RGB').crop(box);canvas=Image.new('RGB',(a.width+b.width+34,a.height+37),'#17191b');d=ImageDraw.Draw(canvas);d.text((8,7),'HIGH • canonical v1 native crop',fill='white');d.text((a.width+20,7),'LOW • same camera native crop',fill='white');canvas.paste(a,(0,29));canvas.paste(b,(a.width+17,29));canvas.save(out/'high-low-comparison.jpg',quality=93,subsampling=0)

"""Research contact sheet and transparent source-to-render metrics, not identity certification."""
from pathlib import Path
import math,json,hashlib
from PIL import Image,ImageDraw,ImageFont,ImageStat
R=Path.cwd();out=R/'otis-research-output';ref=json.loads((R/'research/otis/reference-metrics.json').read_text());g=json.loads((out/'geometry-report.json').read_text())
assert hashlib.sha256((R/ref['source']).read_bytes()).hexdigest()==ref['source_sha256']==g['source_sha256']
assert hashlib.sha256((R/ref['other_source']).read_bytes()).hexdigest()==ref['other_source_sha256']
source=Image.open(R/ref['source']).convert('RGB');portrait=Image.open(R/ref['other_source']).convert('RGB').crop(tuple(ref['other_source_crop']))
front=Image.open(out/'front.png').convert('RGBA')
render_land=g['landmarks']['front'];source_land=ref['front_landmarks']
# Similarity with no rotation, shear or per-feature adjustment. Height anchors
# establish one uniform scale; the midpoint of the two foot landmarks sets
# translation. Every other landmark remains an independent residual.
def midpoint(l,a,b):return tuple((l[a][i]+l[b][i])/2 for i in [0,1])
sf=midpoint(source_land,'left_foot','right_foot');rf=midpoint(render_land,'left_foot','right_foot')
sh=sf[1]-source_land['head_top'][1];rh=rf[1]-render_land['head_top'][1]
scale=sh/rh;dx=sf[0]-rf[0]*scale;dy=sf[1]-rf[1]*scale
aligned={k:[p[0]*scale+dx,p[1]*scale+dy] for k,p in render_land.items()}
residuals={}
for k,p in source_land.items():
 q=aligned[k];d=math.hypot(p[0]-q[0],p[1]-q[1]);residuals[k]={'reference_px':p,'projected_render_px':[round(x,2) for x in q],'residual_px':round(d,2),'residual_reference_height_pct':round(100*d/sh,2),'alignment_anchor':k in ['head_top','left_foot','right_foot']}
r=[v['residual_reference_height_pct'] for v in residuals.values() if not v['alignment_anchor']]
# Compare visible pixel patches for diagnostic color differences; lighting and
# reference illustration shading differ, so no photometric identity claim.
def median(im,p,rad=4):
 x,y=(round(v) for v in p);c=im.crop((x-rad,y-rad,x+rad+1,y+rad+1)).convert('RGB');return [round(v) for v in ImageStat.Stat(c).median]
colors={}
for name in ['nose','stone','left_eye','right_eye']:
 a=median(source,source_land[name]);b=median(front,render_land[name])
 colors[name]={'source_rgb':a,'render_rgb':b,'rgb_euclidean':round(math.dist(a,b),2),'caveat':'displayed pixel values depend on light, pose, crop, and texture'}
metrics={'source_sha256':ref['source_sha256'],'reference_height_px':sh,'render_height_px':rh,'uniform_scale':scale,'translation':[dx,dy],'mean_independent_landmark_residual_reference_height_pct':sum(r)/len(r),'max_independent_residual_reference_height_pct':max(r),'landmarks':residuals,'diagnostic_color_samples':colors,'reference_manual_marking_uncertainty_px':ref['manual_landmark_uncertainty_px'],'visual_acceptance':'not evaluated automatically; a human must compare same-angle shape, expression, fur and stone first','limitations':g['limitations']}
(out/'visual-comparison.json').write_text(json.dumps(metrics,indent=2))
# Build a research comparison sheet from exact, unaltered owner pixels and
# actual Cycles results. Never publish source design sheets on public routes.
def composite(im,bg=(219,168,135)):
 if im.mode!='RGBA':return im.convert('RGB')
 b=Image.new('RGBA',im.size,(*bg,255));b.alpha_composite(im);return b.convert('RGB')
def fit(im,w,h):im=im.copy();im.thumbnail((w,h),Image.Resampling.LANCZOS);return im
def aligned_pair(im):
 # Retain ALL visible rendered pixels, including silhouette discrepancies.
 # One shared union box and one uniform height transform; no feature warp.
 ww=round(im.width*scale);hh=round(im.height*scale)
 a=im.resize((ww,hh),Image.Resampling.LANCZOS);alpha=a.getchannel('A').point(lambda p:255 if p>25 else 0);bbox=alpha.getbbox() or (0,0,ww,hh)
 bx,by,bx2,by2=ref['front_crop'];ex,ey,ex2,ey2=[round(v) for v in (dx+bbox[0],dy+bbox[1],dx+bbox[2],dy+bbox[3])]
 union=(min(bx,ex)-8,min(by,ey)-8,max(bx2,ex2)+8,max(by2,ey2)+8);uw=union[2]-union[0];uh=union[3]-union[1]
 original=Image.new('RGB',(uw,uh),(219,168,135));original.paste(source.crop(tuple(ref['front_crop'])),(bx-union[0],by-union[1]))
 candidate=Image.new('RGBA',(uw,uh),(219,168,135,255));candidate.alpha_composite(a,(round(dx)-union[0],round(dy)-union[1]))
 return original,candidate.convert('RGB')
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=ImageFont.truetype(fontpath,22);small=ImageFont.truetype(fontpath,17)
front_ref,front_render=aligned_pair(front)
W,H=1500,1200;sheet=Image.new('RGB',(W,H),'#102322');d=ImageDraw.Draw(sheet)
d.text((20,16),'SOUL · Otis research candidate — actual same-angle comparison',font=font,fill='#f5dfb1')
d.text((20,47),'Left: owner source pixels. Right: actual Cycles render, uniform height alignment only.',font=small,fill='white')
for x,img,label in [(24,front_ref,'Owner front reference'),(780,front_render,'Candidate front at same scale')]:
 # Upscale source and aligned render equally for inspection, not to disguise detail.
 factor=min(680/img.width,565/img.height);a=img.resize((round(img.width*factor),round(img.height*factor)),Image.Resampling.LANCZOS)
 sheet.paste(a,(x+(680-a.width)//2,80));d.text((x+15,660),label,font=font,fill='#f5dfb1')
tiles=[('Owner side (different pose)',source.crop(tuple(ref['side_crop']))),('Owner story pose',portrait),('3D three-quarter',composite(Image.open(out/'three-quarter.png'))),('3D rotated back',composite(Image.open(out/'rotated-back.png'))),('Articulated test',composite(Image.open(out/'articulated.png')))]
for i,(label,img) in enumerate(tiles):
 x=i*300;d.text((x+8,705),label,font=small,fill='#f5dfb1');a=fit(img,292,440);sheet.paste(a,(x+(300-a.width)//2,735))
sheet.save(out/'source-render-contact-sheet.jpg',quality=95)
# Separate review overlay: source coordinates in gold, candidate in teal.
overlay=source.copy();draw=ImageDraw.Draw(overlay)
for k,p in source_land.items():
 q=aligned[k];draw.line((p[0],p[1],q[0],q[1]),fill='#16b7ba',width=2)
 draw.ellipse((p[0]-5,p[1]-5,p[0]+5,p[1]+5),outline='#fabe45',width=2)
 draw.ellipse((q[0]-5,q[1]-5,q[0]+5,q[1]+5),outline='#16b7ba',width=2)
overlay.crop((16,0,410,460)).save(out/'landmark-overlay.png')
print('OTIS_COMPARISON',json.dumps({'mean_residual_pct':metrics['mean_independent_landmark_residual_reference_height_pct'],'max_residual_pct':metrics['max_independent_residual_reference_height_pct'],'source_height_px':sh,'render_height_px':rh,'source_verified':True}),flush=True)

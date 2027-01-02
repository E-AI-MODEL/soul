"""Measure silhouette and colour differences of fixed-view outputs. Not source-likeness metrics."""
import argparse,json,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('directory');a=p.parse_args();d=pathlib.Path(a.directory);rep=json.loads((d/'report.json').read_text());baseline=rep['baseline'];spec=[('High-poly',baseline)]+[(f"{c['budget']:,} triangles",c) for c in rep['candidate']];w=300;h=320;canvas=Image.new('RGB',(4*w,len(spec)*h),(32,30,30));draw=ImageDraw.Draw(canvas)
for i,(label,c) in enumerate(spec):
 stats=[]
 for j,(basepath,path) in enumerate(zip(baseline['renders'],c['renders'])):
  ref=np.array(Image.open(d/basepath).convert('RGBA'));cur=np.array(Image.open(d/path).convert('RGBA'));r=ref[...,3]>=128;t=cur[...,3]>=128;inter=r&t;union=r|t
  iou=float(inter.sum()/max(1,union.sum()));mae=float(np.abs(ref[...,:3].astype(float)-cur[...,:3].astype(float))[inter].mean()) if inter.any() else None;stats.append({'angle':[0,45,90,180][j],'silhouette_iou':iou,'rgb_mae_0_to_255':mae})
  im=Image.fromarray(cur);im.thumbnail((w,h-42));bg=Image.new('RGBA',im.size,(224,216,203,255));bg.alpha_composite(im);canvas.paste(bg.convert('RGB'),(j*w+(w-im.width)//2,i*h+28));draw.text((j*w+8,i*h+8),f"{label} / {stats[-1]['angle']}°  IoU {iou:.3f}",fill=(255,255,255))
 if i:
  c['view_comparison']=stats;c['min_silhouette_iou']=min(s['silhouette_iou'] for s in stats);c['mean_rgb_mae']=sum(s['rgb_mae_0_to_255'] for s in stats)/len(stats);c['byte_reduction_pct']=100*(1-c['bytes']/baseline['bytes']);c['triangle_reduction_pct']=100*(1-c['triangles']/baseline['triangles'])
canvas.save(d/'comparison.jpg',quality=92);(d/'evaluation.json').write_text(json.dumps(rep,indent=2));print(json.dumps(rep,indent=2))

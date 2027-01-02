import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from pathlib import Path
import json, hashlib, sys
root=Path(__file__).parent
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else next(root.parent.glob('soul-otis-material/**/references/otis-reference.jpg'))
assert hashlib.sha256(src.read_bytes()).hexdigest()=='41ec9adfa80027a0b9ae3eb2a0511be1fc42cc36cf7822a97d9d7037b564b9c4'
raw=np.array(Image.open(src).convert('RGB'))/255.
S=raw.shape[1]/1200.
def sample(x,y):
 x=np.clip(x*S,0,raw.shape[1]-1.001);y=np.clip(y*S,0,raw.shape[0]-1.001);ix=x.astype(int);iy=y.astype(int);u=(x-ix)[...,None];v=(y-iy)[...,None];return (raw[iy,ix]*(1-u)+raw[iy,ix+1]*u)*(1-v)+(raw[iy+1,ix]*(1-u)+raw[iy+1,ix+1]*u)*v
def smoothstep(x): x=np.clip(x,0,1);return x*x*(3-2*x)
def linear(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
# Independently traced side-head silhouette and landmark correspondence.
# Different pose and rendering scale: this is an estimate, not calibrated multiview.
profile_rows=np.array([(91,707,738),(95,690,746),(105,675,756),(117,658,765),(130,649,773),(140,648,781),(150,650,792),(160,652,789),(171,660,780),(183,671,772),(194,686,760),(200,705,750)])
front_to_side=PchipInterpolator([23,45,75,94,119,143,155,172],[91,105,124,134,150,175,186,200])
def profile_depth(y):
    py=front_to_side(y); left,right=np.moveaxis(PchipInterpolator(profile_rows[:,0],profile_rows[:,1:],axis=0)(py),-1,0); edge=np.sin(np.pi*np.clip((y-23)/(172-23),0,1))**.35
    depth_scale=1.09
    rd=(right-left)*.5*depth_scale;cd=(720-(left+right)*.5)*depth_scale
    return py,np.maximum(.5,rd*edge),cd
def loft(name,sections,depth,backzone='body',n=150,rings=192,axis='z',bias=.0):
    # Source trace sections contain (vertical pixel or x, lower outline, upper outline, depth radius px, depth centre px).
    a=np.asarray(sections,float); yy=np.linspace(a[0,0],a[-1,0],n); vals=PchipInterpolator(a[:,0],a[:,1:],axis=0)(yy)
    t=np.linspace(0,2*np.pi,rings,endpoint=False);co=np.cos(t)[None,:];si=np.sin(t)[None,:];lo,hi,rd,cd=vals.T[:,None,:] if False else [vals[:,i,None] for i in range(4)]
    across=(lo+hi)/2+(hi-lo)/2*si
    if backzone=='head':
      sy,pr,pc=profile_depth(yy[:,None]); rd=.65*rd+.35*pr;cd=.65*cd+.35*pc
    d=cd-rd*co
    if axis=='z':
      x=across;y=np.broadcast_to(yy[:,None],x.shape)
      # Local real relief for eye region, cheek muzzle and nose; not flat surface.
      if backzone=='head':
        dm= (13*np.exp(-((x-172)/13)**2-((y-119)/8)**2) + 10*np.exp(-((x-157)/17)**2-((y-135)/12)**2)+10*np.exp(-((x-194)/17)**2-((y-131)/12)**2)+4*np.exp(-((x-139)/15)**2-((y-101)/13)**2)+4*np.exp(-((x-202)/15)**2-((y-80)/13)**2))*np.maximum(co,0)**3
        d-=dm
    else:
      x=np.broadcast_to(yy[:,None],across.shape);y=across
    # Front sample source pixels. On sides/back use source sheet rear/side in corresponding anatomical band.
    front=sample(x,y)
    if backzone=='head':
      rear_y=379+(y-22)/(165-22)*96
      rear_x=145+((x-(lo+hi)/2)/np.maximum((hi-lo)/2,1))*np.maximum(8,50*np.sin(np.pi*np.clip((rear_y-375)/108,0,1)))
      rear=sample(np.clip(rear_x,99,194),np.clip(rear_y,382,467))
      # Source profile has the same head, not aligned pose. Sample only the lateral fur field, not a second face.
      side_y=96+np.clip((y-26)/(163-26),0,1)*90
      side_x=689 + 26*co + 4*np.sin(y*.19)
      # Reject side-eye projection: another pose produces duplicate eyes at 45 degrees.
      side=sample(side_x,side_y)
    elif backzone=='body':
      rear_y=465+np.clip((y-155)/(334-155),0,1)*125
      rear_x=145+((x-(lo+hi)/2)/np.maximum((hi-lo)/2,1))*37
      rear=sample(np.clip(rear_x,102,192),np.clip(rear_y,465,581)); side=sample(555+36*co+4*np.sin(y*.17),194+np.clip((y-165)/170,0,1)*48)
    else:
      rear=sample(np.full_like(x,382),np.full_like(y,590 if backzone=='tail' else 540))
      # Preserve warm source material from the palette rather than outside the silhouette.
      side=sample(550+25*co+np.zeros_like(x),208+14*np.sin(y*.037));rear=sample(135+20*si+np.zeros_like(x),530+25*np.sin(y*.03))
      if backzone=='tail':
        # The source rear pose shows a curved, broad tail (x=164–255, y=571–598).
        tx=255-(x-35)/(154-35)*105;ty=585+(y-(lo+hi)/2)/np.maximum((hi-lo)/2,1)*9;rear=sample(np.clip(tx,156,254),np.clip(ty,574,598));side=rear
    # The incoming illustration is pre-lit. Exact front pixels at near-frontal angles; soft crossfade to sampled fur.
    wf=smoothstep((co-.12)/.65)
    wr=smoothstep((-co-.15)/.55)
    if backzone=='head': wf=smoothstep((co-.12)/.65)
    col=front*wf[...,None]+(side*(1-wr[...,None])+rear*wr[...,None])*(1-wf[...,None])
    v=np.stack([(x-180)/100,d/100,(334-y)/100],axis=-1).reshape(-1,3)
    col=linear(col).reshape(-1,3)
    faces=[]
    for i in range(n-1):
      j=np.arange(rings); k=(j+1)%rings
      faces.extend(np.stack([i*rings+j,i*rings+k,(i+1)*rings+k,(i+1)*rings+j],axis=1).tolist())
    # Cap ends, near zero-radius sections.
    faces.append(list(reversed(range(rings))));faces.append(list(range((n-1)*rings,n*rings)))
    return v,np.array(faces[:-2],dtype=np.int32),col,np.array(faces[-2:],dtype=np.int32)
# All outlines measured manually on 1200px reference canvas. Head and body are separate source-view lofts.
parts={}
def add(name,*args,**kw):parts[name]=loft(name,*args,**kw)
add('head',[(23,163,168,2,4),(25,151,202,18,3),(30,138,220,35,3),(40,125,236,48,3),(55,114,244,56,3),(75,108,253,59,3),(95,104,261,60,1),(110,102,262,56,0),(126,106,254,51,0),(143,119,244,43,2),(155,137,231,32,4),(166,149,223,21,5),(172,178,180,4,8)],None,'head',n=180,rings=192)
add('body',[(143,162,210,25,11),(160,145,228,35,11),(176,139,232,42,12),(196,139,233,45,11),(218,132,239,47,10),(238,121,251,50,12),(259,116,259,53,14),(280,117,268,53,14),(301,118,267,49,13),(318,129,257,39,12),(330,160,236,20,10),(333,182,185,3,11)],None,'body',n=180,rings=160)
add('earL',[(57,103,105,1,1),(59,97,111,8,2),(64,91,117,11,3),(76,87,119,13,4),(88,93,119,10,3),(98,108,115,3,3),(100,112,113,1,3)],None,'ear',n=65,rings=96)
add('earR',[(19,232,234,1,4),(22,223,244,8,4),(28,218,250,13,4),(39,215,253,15,4),(51,219,249,10,4),(59,231,237,2,4)],None,'ear',n=65,rings=96)
# Arms and paws are separately curved source-aligned volumes, including projecting toes.
add('armL',[(183,145,148,2,-14),(194,137,161,13,-21),(207,130,164,18,-28),(217,132,170,20,-38),(227,143,174,17,-40),(239,155,165,5,-27),(242,160,162,1,-20)],None,'arm',n=85,rings=96)
add('armR',[(181,219,221,2,-13),(193,208,238,13,-23),(208,203,246,18,-30),(219,193,245,21,-40),(229,194,231,17,-40),(240,209,221,5,-27),(242,215,216,1,-20)],None,'arm',n=85,rings=96)
add('pawL',[(301,138,140,1,-12),(307,122,158,12,-22),(317,114,167,18,-27),(326,116,170,13,-29),(333,134,157,5,-25),(335,146,147,1,-24)],None,'paw',n=55,rings=96)
add('pawR',[(301,239,241,1,-11),(308,224,261,13,-23),(317,218,273,17,-27),(327,220,275,14,-29),(334,238,265,4,-25),(335,251,252,1,-24)],None,'paw',n=55,rings=96)
add('tail',[(35,313,319,2,25),(40,306,323,8,28),(51,301,325,12,30),(64,298,326,15,31),(82,292,326,18,33),(106,285,324,20,34),(124,279,320,22,32),(143,280,320,16,30),(154,291,310,5,26)],None,'tail',n=120,rings=96,axis='x')
add('stone',[(203,187,190,2,-44),(206,181,203,8,-49),(214,175,207,14,-52),(221,178,206,14,-51),(228,185,199,7,-46),(230,193,195,1,-43)],None,'stone',n=40,rings=64)
# Source colors on stone sides, so gray pebble doesn't become brown at edges.
v,f,c,cap=parts['stone'];t=np.tile(np.linspace(0,2*np.pi,64,endpoint=False),40);mask=np.cos(t)<.45;c[mask]=linear(np.array([.55,.51,.47]));parts['stone']=(v,f,c,cap)
# Physical raised eye lenses and nose pad. Pixel outlines are measured from the front reference;
# base depth follows the reconstructed cranium, so surface color stays aligned. Not a complete eye rig.
def depth_head(x,y):
    sec=np.array([(23,163,168,2,4),(25,151,202,18,3),(30,138,220,35,3),(40,125,236,48,3),(55,114,244,56,3),(75,108,253,59,3),(95,104,261,60,1),(110,102,262,56,0),(126,106,254,51,0),(143,119,244,43,2),(155,137,231,32,4),(166,149,223,21,5),(172,178,180,4,8)])
    lo,hi,rd,cd=np.moveaxis(PchipInterpolator(sec[:,0],sec[:,1:],axis=0)(y),-1,0)
    _,pr,pc=profile_depth(y);rd=.65*rd+.35*pr;cd=.65*cd+.35*pc
    co=np.sqrt(np.clip(1-((x-(lo+hi)/2)/np.maximum((hi-lo)/2,1))**2,0,1))
    dm=(13*np.exp(-((x-172)/13)**2-((y-119)/8)**2)+10*np.exp(-((x-157)/17)**2-((y-135)/12)**2)+10*np.exp(-((x-194)/17)**2-((y-131)/12)**2)+4*np.exp(-((x-139)/15)**2-((y-101)/13)**2)+4*np.exp(-((x-202)/15)**2-((y-80)/13)**2))*co**3
    return cd-rd*co-dm
def cap(name,cx,cy,rx,ry,angle,bump,n=45,rings=120):
    rr=np.linspace(.0005,1,n)[:,None];t=np.linspace(0,2*np.pi,rings,endpoint=False)[None,:];u=rr*np.cos(t)*rx;v=rr*np.sin(t)*ry;a=np.radians(angle)
    x=cx+u*np.cos(a)-v*np.sin(a);y=cy+u*np.sin(a)+v*np.cos(a)
    d=depth_head(x,y)-.12-bump*np.sqrt(np.maximum(0,1-rr**2))
    vert=np.stack([(x-180)/100,d/100,(334-y)/100],axis=-1).reshape(-1,3)
    col=linear(sample(x,y)).reshape(-1,3)
    faces=[]
    for i in range(n-1):
      j=np.arange(rings);k=(j+1)%rings; faces.extend(np.stack([i*rings+j,i*rings+k,(i+1)*rings+k,(i+1)*rings+j],axis=1).tolist())
    parts[name]=(vert,np.array(faces,dtype=np.int32),col,np.empty((0,rings),dtype=np.int32))
cap('eyeLensL',137.5,104,14,14.7,-17,4.0)
cap('eyeLensR',205.3,83.4,17.4,15.4,-12,4.5)
cap('nosePad',171.3,119.7,18.3,11.8,-12,4.2)
out={}
for name,arrs in parts.items():
 for i,a in enumerate(arrs):out[f'{name}_{i}']=a
np.savez_compressed(root/'mesh.npz',**out)
print(json.dumps({'source_sha':hashlib.sha256(src.read_bytes()).hexdigest(),'vertices':sum(len(a[0]) for a in parts.values()),'quads':sum(len(a[1]) for a in parts.values()),'components':len(parts)},indent=2))

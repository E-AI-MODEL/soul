from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
import trimesh,json
p=Path(__file__).parent;src=p.parent/'soul-retopo-test'
a=np.load(src/'derived-hull.npz'); V=a['v'].copy()/.0045; F=a['f'].copy(); im=np.asarray(Image.open(src/'otis-turnaround-derived.png').convert('RGB')).astype(np.float32)/255
X,Y,Z=V.T
# Recover measured cross-sections; constrain to rounded superelliptical cross-section where valid.
zgrid=np.arange(0,648,3.0); limits=np.full((4,len(zgrid)),np.nan)
for i,z in enumerate(zgrid):
 mask=np.abs(Z-z)<=4
 if mask.sum()>40:limits[:,i]=[np.min(X[mask]),np.max(X[mask]),np.min(Y[mask]),np.max(Y[mask])]
for i in range(4):
 ok=np.isfinite(limits[i]);limits[i]=ndi.gaussian_filter1d(np.interp(zgrid,zgrid[ok],limits[i,ok]),2)
x0,x1,y0,y1=[np.interp(Z,zgrid,v) for v in limits]
cx=(x0+x1)/2;cy=(y0+y1)/2;rx=np.maximum((x1-x0)/2,6);ry=np.maximum((y1-y0)/2,6)
qx=(X-cx)/rx;qy=(Y-cy)/ry
# Use smooth head core; preserve ear tips, muzzle extreme, tail and feet.
def smoothstep(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
head=smoothstep(368,425,Z)*(1-smoothstep(548,607,Z));body=.50*smoothstep(115,170,Z)*(1-smoothstep(330,385,Z))
strength=np.clip(.92*head+body,0,1)
r=np.sqrt(qx*qx+qy*qy);factor=1-strength*(1-1/np.maximum(r,1))
V[:,0]=cx+(X-cx)*factor;V[:,1]=cy+(Y-cy)*factor
# Front features from the actual derived front illustration. Each feature is rendered once on a single connected surface.
features={
 'left eye':(305,190,43,43,6.0), 'right eye':(416,159,47,45,6.0),
 'left brow':(289,128,40,16,2.0), 'right brow':(403,96,44,15,2.0),
 'nose':(366,217,40,27,8.0), 'pebble':(392,411,39,39,14.0),
}
# Local shallow relief + projected facial features: no separate feature on a side-view map.
base=trimesh.Trimesh(vertices=V,faces=F,process=False);base.fix_normals();n=base.vertex_normals.copy()
frontness=np.maximum(-n[:,1],0)
ux=390+V[:,0];uy=677-V[:,2]
for name,(x,y,rx_,ry_,relief) in features.items():
 if 'eye' in name: continue
 if 'eye' in name or 'brow' in name:
  # Map each anatomical eye on an oblique 3D head surface, rather than duplicate image projections.
  theta=np.arctan2((V[:,0]-cx)/rx,-(V[:,1]-cy)/ry)
  center=np.deg2rad({'left eye':-36,'right eye':25,'left brow':-34,'right brow':19}[name])
  aw=np.deg2rad(23 if 'eye' in name else 21)
  rho=((theta-center)/aw)**2+((uy-y)/ry_)**2
  shape=(np.maximum(0,1-rho)**1.8)*smoothstep(.05,.4,frontness)
 else:
  rho=((ux-x)/rx_)**2+((uy-y)/ry_)**2
  shape=(np.maximum(0,1-rho)**1.65)*smoothstep(.06,.42,frontness)
 V+=n*(relief*shape)[:,None]
mesh=trimesh.Trimesh(vertices=V*.0045,faces=F,process=False);mesh.fix_normals();n=mesh.vertex_normals;v=V; x,y,z=v.T
# Remove feature regions from the competing views; nearest non-feature fur sample, then restore front feature uniquely.
views=[('front',(0,565),390,0,list(features.values())),
('right',(565,1086),868,90,[(910,145,39,43,0),(882,88,31,20,0),(998,172,26,25,0),(924,391,37,35,0)]),
('rear',(1086,1610),1292,180,[]),
('left',(1610,2172),1778,270,[(1717,145,39,43,0),(1742,85,31,20,0),(1636,171,24,24,0),(1717,391,36,35,0)])]
colors=np.zeros((len(v),3));wt=np.zeros(len(v)); restore={}; pixelcoords={}
for name,(lo,hi),camcx,angle,marks in views:
 img=im[:,lo:hi];fg=np.asarray(Image.open(src/(name+'-mask.png')).convert('L'))>127
 yy,xx=np.ogrid[:img.shape[0],:img.shape[1]];valid=fg.copy()
 for fx,fy,rx_,ry_,_ in marks:
  valid &= ((xx-(fx-lo))/rx_)**2+((yy-fy)/ry_)**2>1.15**2
 # Nearest unmarked foreground lookup. Source image unchanged; this is texture surface sampling.
 _,nearest=ndi.distance_transform_edt(~valid,return_indices=True)
 axis={0:x,90:-y,180:-x,270:y}[angle];norm={0:-n[:,1],90:-n[:,0],180:n[:,1],270:n[:,0]}[angle]
 uv=[677-z,camcx-lo+axis];ii=np.clip(np.rint(uv[0]).astype(int),0,img.shape[0]-1);jj=np.clip(np.rint(uv[1]).astype(int),0,img.shape[1]-1)
 pi,pj=nearest[:,ii,jj];rgb=img[pi,pj]
 # When a projection lacks valid foreground, sharply reduce its influence.
 fg_cont=ndi.map_coordinates(fg.astype('float32'),uv,order=1,mode='constant',cval=0)
 w=(np.maximum(norm,0)**3+.004)*(.01+.99*fg_cont)
 colors+=rgb*w[:,None];wt+=w
 if angle==0:
  restore['raw']=np.array([ndi.map_coordinates(img[:,:,k],uv,order=1,mode='nearest') for k in range(3)]).T
  restore['norm']=norm;restore['u']=uv[1]+lo;restore['v']=uv[0]
colors/=np.maximum(wt[:,None],1e-8)
contributions={};union=np.zeros(len(v)); feature_color=restore['raw'].copy(); theta=np.arctan2((V[:,0]-cx)/rx,-(V[:,1]-cy)/ry)
for name,(fx,fy,rx_,ry_,_) in features.items():
 if 'eye' in name: continue
 if 'eye' in name or 'brow' in name:
  center=np.deg2rad({'left eye':-36,'right eye':25,'left brow':-34,'right brow':19}[name]);aw=np.deg2rad(23 if 'eye' in name else 21)
  aa=(theta-center)/aw; bb=(restore['v']-fy)/ry_
  rho=np.sqrt(aa**2+bb**2); alpha=(1-smoothstep(.76,1.10,rho))*smoothstep(-.30,.10,restore['norm'])
  # Angular UV chart: one source eye, one 3D surface region, visible naturally from oblique cameras.
  uv=[fy+bb*ry_,fx+aa*rx_];rgb=np.array([ndi.map_coordinates(im[:,:,k],uv,order=1,mode='nearest') for k in range(3)]).T
  feature_color[alpha>union]=rgb[alpha>union]
 else:
  rho=np.sqrt(((restore['u']-fx)/rx_)**2+((restore['v']-fy)/ry_)**2)
  alpha=(1-smoothstep(.72,1.08,rho))*smoothstep(.02,.35,restore['norm'])
  feature_color[alpha>union]=restore['raw'][alpha>union]
 union=np.maximum(union,alpha);contributions[name]=int((alpha>.5).sum())
colors=colors*(1-union[:,None])+feature_color*union[:,None]
# Match the original front's relatively broad juvenile head and shorter neck, using a smooth
# transform of the registered volume and attached features. Do not change the body/feet.
z0=V[:,2].copy();whead=smoothstep(365,445,z0); V[:,0]=cx+(V[:,0]-cx)*(1+.18*whead);V[:,1]=cy+(V[:,1]-cy)*(1+.10*whead)
V[:,2]=z0-.10*(645-z0)*whead
# Trim the derived-view tail's overlong projection, without disconnecting the root.
tailw=(1-smoothstep(90,145,z0))*smoothstep(130,300,-V[:,0]);V[:,0]+=np.maximum(0,-V[:,0]-125)*.08*tailw
# Anatomical relief from source landmarks. Work on the actual registered surface, not overlapping
# generic body primitives. The geometry is still a hypothesis and inspected without texture.
from scipy.sparse import coo_matrix,diags
# Smooth the stair-step and cross-section bands using symmetric Taubin passes.
edges=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);edges=np.vstack([edges,edges[:,::-1]]);A=coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(V),len(V))).tocsr();A.data[:]=1;degree=np.asarray(A.sum(1)).ravel();W=diags(1/np.maximum(degree,1))@A
for _ in range(26):
 V+=.46*(W@V-V);V-=.48*(W@V-V)
local=trimesh.Trimesh(vertices=V,faces=F,process=False);local.fix_normals();nn=local.vertex_normals.copy()
# Coordinates are still tied to the source view before proportional warp.
U=restore['u'];Q=restore['v']; front=smoothstep(.03,.60,-nn[:,1])
def gauss(cx_,cy_,sx,sy):return np.exp(-.5*((U-cx_)/sx)**2-.5*((Q-cy_)/sy)**2)
def linefield(pts,r):
 val=np.zeros(len(U));a=np.c_[U,Q]
 for u,w in zip(pts[:-1],pts[1:]):
  u=np.array(u,float);w=np.array(w,float);d=w-u;t=np.clip(((a-u)@d)/(d@d),0,1);dist=np.linalg.norm(a-u-t[:,None]*d,axis=1);val=np.maximum(val,np.exp(-.5*(dist/r)**2))
 return val
# Forelimbs: separate convex arcing forearms and wrist transitions; chest between them recedes.
larm=linefield([(292,324),(305,386),(327,420),(355,431)],24);rarm=linefield([(478,324),(476,381),(455,419),(429,431)],24)
armfield=16*(larm+rarm)-7*gauss(390,347,34,32)-5*gauss(390,461,55,18)
# Two thighs and feet, with physically indented toe divisions based on the visible source toes.
thigh=8*(gauss(286,544,42,58)+gauss(484,546,42,58))-5*gauss(385,562,45,40)
paw=12*(gauss(285,642,43,17)+gauss(487,643,47,18))
for cx_ in [254,274,296,319,453,474,495,518]:paw-=3.5*gauss(cx_,647,3,14)
# Source muzzle lobes above jaw and central smile valley; one nose relief already exists.
muzzle=13*(gauss(333,235,32,25)+gauss(403,221,31,25))-5*gauss(368,252,31,11)
# Rounded inner ears, not extruded flat silhouettes.
ear=5*(gauss(239,145,22,22)+gauss(464,83,22,20))-11*(gauss(239,146,11,11)+gauss(464,84,11,11))
relief=np.clip(armfield+thigh+paw+muzzle+ear,-12,25)*front
V+=nn*relief[:,None]
# One further low-amplitude smoothing pass avoids ridges while keeping toe and muzzle relief.
for _ in range(5):V+=.28*(W@V-V);V-=.29*(W@V-V)
mesh=trimesh.Trimesh(vertices=V*.0045,faces=F,process=False);mesh.fix_normals()
mesh.visual.vertex_colors=np.c_[(colors.clip(0,1)*255).astype('uint8'),np.full(len(colors),255,dtype='uint8')]
# Build a single physical eye patch for each anatomical eye from the parent head surface.
# Chart coordinates derive from the same fitted sections; the eye patch follows the head boundary.
from scipy.spatial import cKDTree
pre_z=z0; radius=128.0
body_v=mesh.vertices.copy();body_n=mesh.vertex_normals.copy()
head_ind=np.where((pre_z>430)&(pre_z<570)&(np.abs(theta)<1.55))[0]
chart=np.c_[radius*theta[head_ind],pre_z[head_ind]]
chart_tree=cKDTree(chart)
eyes=[]; eye_meta=[]
for eye,fx,fy,src_rx,src_ry,angle,angwidth in [('left',305,190,43,43,-36,23),('right',416,159,47,45,33,24)]:
 # 64 radial steps, 128 angular steps, with coherent wound triangles.
 rows=44; cols=120; Q=[[0.,0.]];faces=[]
 for ri in range(1,rows+1):
  rr=ri/rows
  for ci in range(cols):
   t=2*np.pi*ci/cols;Q.append([rr*np.cos(t),rr*np.sin(t)])
   if ri==1:faces.append((0,1+ci,1+(ci+1)%cols))
   else:
    prev=1+(ri-2)*cols;cur=1+(ri-1)*cols;j=(ci+1)%cols;faces.extend([(prev+ci,cur+ci,cur+j),(prev+ci,cur+j,prev+j)])
 Q=np.array(Q);u,w=Q.T;rr=np.linalg.norm(Q,axis=1)
 target_chart=np.c_[radius*(np.deg2rad(angle)+np.deg2rad(angwidth)*u),677-fy+src_ry*w]
 distances,idx=chart_tree.query(target_chart,k=6);ids=head_ind[idx];weights=1/np.maximum(distances,.15)**2;weights/=weights.sum(1,keepdims=True)
 pv=(body_v[ids]*weights[:,:,None]).sum(1);pn=(body_n[ids]*weights[:,:,None]).sum(1);pn/=np.linalg.norm(pn,axis=1,keepdims=True)
 # Add physically rounded, source-guided ocular surface. Edge fits the body and fades in color.
 bulge=.005+.060*(1-rr**2)**1.4; pv+=pn*bulge[:,None]
 uv=[fy-src_ry*w,fx+src_rx*u];rgb=np.array([ndi.map_coordinates(im[:,:,k],uv,order=1,mode='nearest') for k in range(3)]).T
 base_rgb=(colors[ids]*weights[:,:,None]).sum(1)
 aa=1-smoothstep(.82,1.,rr);rgb=aa[:,None]*rgb+(1-aa[:,None])*base_rgb
 em=trimesh.Trimesh(vertices=pv,faces=np.array(faces),process=False);em.fix_normals();em.visual.vertex_colors=np.c_[(rgb.clip(0,1)*255).astype('uint8'),np.full(len(rgb),255,dtype='uint8')];eyes.append((em,rgb));eye_meta.append({'name':eye,'vertices':len(em.vertices),'triangles':len(em.faces),'source_point':[fx,fy],'chart_angle_deg':angle,'dome_depth_world':.06})
scene=trimesh.Scene();scene.add_geometry(mesh,node_name='Otis body');
for i,(em,rgb) in enumerate(eyes):scene.add_geometry(em,node_name='Eye '+eye_meta[i]['name'])
scene.export(p/'otis-feature-fit-v5.glb');np.savez_compressed(p/'otis-feature-fit-v5.npz',v=mesh.vertices,f=mesh.faces,c=colors,eye0v=eyes[0][0].vertices,eye0f=eyes[0][0].faces,eye0c=eyes[0][1],eye1v=eyes[1][0].vertices,eye1f=eyes[1][0].faces,eye1c=eyes[1][1])
report={'vertices':len(mesh.vertices),'faces':len(mesh.faces),'closed':mesh.is_watertight,'connected_components':len(mesh.split(only_watertight=False)),'feature_vertex_counts':contributions,'separate_eye_surfaces':eye_meta,'geometry':'Taubin-smoothed registered volume, source-defined separate anatomical relief, two separate eye surfaces','relief_range_px':[float(relief.min()),float(relief.max())],'source':'same-pose derived illustration, not calibrated photography'}
(p/'metrics-v5.json').write_text(json.dumps(report,indent=2));print(report)

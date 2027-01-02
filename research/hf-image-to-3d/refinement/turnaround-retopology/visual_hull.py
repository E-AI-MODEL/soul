import numpy as np
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from PIL import Image
from pathlib import Path
import trimesh,json,time
p=Path(__file__).parent
im=np.asarray(Image.open(p/'otis-turnaround-derived.png').convert('RGB')).astype(np.float32)/255
# Center x is pelvis/torso projection, not full silhouette (tail changes the bbox).
# Each view is a derived concept approximation, not calibrated photography.
views=[('front',(0,565),390,0),('right',(565,1086),868,90),('rear',(1086,1610),1292,180),('left',(1610,2172),1778,270)]
fs=[]; masks=[]
for name,(lo,hi),cx,angle in views:
 a=im[:,lo:hi]
 fg=(a.min(-1)<.86)&(a.max(-1)-a.min(-1)>.035)
 fg=ndi.binary_closing(fg,iterations=2); fg=ndi.binary_fill_holes(fg)
 labels,n=ndi.label(fg); sizes=np.bincount(labels.ravel());sizes[0]=0;fg=labels==sizes.argmax()
 # soft distance, allow 1 px uncertainty but no independent view inventing a feature.
 sdf=ndi.distance_transform_edt(fg)-ndi.distance_transform_edt(~fg)
 fs.append((name,a,fg,sdf,cx-lo,angle));masks.append(int(fg.sum()))
 Image.fromarray((fg*255).astype('uint8')).save(p/(name+'-mask.png'))
# Voxel axes [x,y,z], 3.25px grid; actual four projections, approximate scale.
step=3.0; xx=np.arange(-410,260,step,dtype='float32'); yy=np.arange(-200,340,step,dtype='float32'); zz=np.arange(-15,680,step,dtype='float32')
X,Y,Z=np.meshgrid(xx,yy,zz,indexing='ij',sparse=True)
# screen horizontal = x at front, -y at first side, -x at rear, y at other side
fields=[]
for name,a,fg,sdf,cx,angle in fs:
 axis={0:X,90:-Y,180:-X,270:Y}[angle]
 coords=np.broadcast_arrays(677-Z,cx+axis, np.zeros((len(xx),len(yy),len(zz)),dtype='float32'))[:2]
 v=ndi.map_coordinates(sdf,coords,order=1,mode='constant',cval=-300).astype('float32');fields.append(v)
D=np.minimum.reduce(fields)
# A light blur rounds hard intersections. It does NOT generate unseen anatomy.
D=ndi.gaussian_filter(D,2.1); D+=2.5
V,F,N,_=marching_cubes(D,level=0,spacing=(step,step,step),gradient_direction='descent')
V+=np.array([xx[0],yy[0],zz[0]],dtype='float32'); V*=.0045
mesh=trimesh.Trimesh(vertices=V,faces=F,process=True);mesh.fix_normals();parts=mesh.split(only_watertight=False);mesh=max(parts,key=lambda m:len(m.faces)); v=mesh.vertices/.0045;n=mesh.vertex_normals
# Project only into the most relevant visible side by oriented normal; no claim of PBR/original surface depth.
colors=np.zeros((len(v),3));wt=np.zeros(len(v));
for name,a,fg,sdf,cx,angle in fs:
 x,y,z=v.T; axis={0:x,90:-y,180:-x,270:y}[angle];norm={0:-n[:,1],90:-n[:,0],180:n[:,1],270:n[:,0]}[angle]
 coords=[677-z,cx+axis]
 valid=ndi.map_coordinates(fg.astype('float32'),coords,order=1,mode='constant',cval=0)
 # nearest foreground pixel, reducing white outlines
 _,nearest=ndi.distance_transform_edt(~fg,return_indices=True)
 ii=np.clip(np.rint(coords[0]).astype(int),0,a.shape[0]-1);jj=np.clip(np.rint(coords[1]).astype(int),0,a.shape[1]-1)
 pi,pj=nearest[:,ii,jj]; rgb=a[pi,pj]
 w=(np.maximum(norm,0)**5+.015)*(.3+.7*valid)
 colors+=rgb*w[:,None];wt+=w
colors/=np.maximum(wt[:,None],1e-7)
mesh.visual.vertex_colors=np.column_stack(((colors.clip(0,1)*255).astype('uint8'),np.full(len(colors),255,dtype='uint8')))
mesh.export(p/'derived-hull.glb');np.savez_compressed(p/'derived-hull.npz',v=mesh.vertices,f=mesh.faces,c=colors)
report={'source':'AI-derived turnaround, not real calibrated cameras','grid_shape':list(D.shape),'voxels':int(D.size),'foreground_pixels_by_view':masks,'vertices':len(mesh.vertices),'faces':len(mesh.faces),'closed':bool(mesh.is_watertight),'components_before_filter':len(parts),'bounds':mesh.bounds.tolist(),'algorithm':'4 silhouette intersection + Gaussian smoothing + normal-weighted per-view color projection'}
(p/'hull-metrics.json').write_text(json.dumps(report,indent=2));print(report,flush=True)

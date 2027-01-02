"""Research: source texture projected onto 3D vertices, with visibility and facing-angle weights.
No billboard, no invented back texture, no production acceptance."""
from pathlib import Path
import numpy as np, trimesh, cv2,hashlib,json
from PIL import Image
from scipy.ndimage import maximum_filter
D=Path(__file__).parent
res={}
def srgb_linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
for k in ('uliya','lio'):
 mesh=trimesh.load(D/f'{k}-candidate.glb',force='mesh',process=False);v=mesh.vertices;n=mesh.vertex_normals
 im=np.array(Image.open(D/f'{k}-input.png').convert('RGB')).astype(float)/255;h,w=im.shape[:2]
 # Sample bounds in cleaned source, ignoring near-neutral background. Trim rare stray pixels by quantile.
 foreground=np.max(abs(im-127/255),axis=2)>.12;ys,xs=np.where(foreground)
 src=np.array([np.quantile(xs,.003),np.quantile(ys,.003),np.quantile(xs,.997),np.quantile(ys,.997)])
 lo=np.quantile(v[:,[1,2]],.003,axis=0);hi=np.quantile(v[:,[1,2]],.997,axis=0)
 # Camera from source +X, horizontal world +Y and vertical +Z; an orthographic hypothesis.
 u=src[0]+(v[:,1]-lo[0])/(hi[0]-lo[0])*(src[2]-src[0]);y=src[3]-(v[:,2]-lo[1])/(hi[1]-lo[1])*(src[3]-src[1])
 ix=np.clip(np.round(u).astype(int),0,w-1);iy=np.clip(np.round(y).astype(int),0,h-1)
 depth=np.full((h,w),-100.,dtype=np.float32);np.maximum.at(depth,(iy,ix),v[:,0]);depth=maximum_filter(depth,size=5)
 occlusion=np.clip((.025-(depth[iy,ix]-v[:,0]))/.02,0,1)
 front=np.clip((n[:,0]-.12)/.65,0,1)
 weight=front*occlusion*foreground[iy,ix];weight*=.95
 # Apply source color in glTF-linear space; leave the unobserved surface unchanged.
 raw=mesh.visual.vertex_colors.astype(float)/255
 projected=srgb_linear(im[iy,ix])
 mixed=raw.copy();mixed[:,:3]=raw[:,:3]*(1-weight[:,None])+projected*weight[:,None]
 mesh.visual.vertex_colors=np.round(mixed*255).astype('uint8')
 out=D/f'{k}-source-projection.glb';mesh.export(out)
 res[k]={'projection':'front only, source color on visible 3D vertices, no geometry edits','vertices':len(v),'faces':len(mesh.faces),'weight_above_0.5':int((weight>.5).sum()),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source_mask_bounds':src.tolist(),'status':'unapproved; side and back are not reconstructed from source'}
 print(k,res[k])
(D/'projection-report.json').write_text(json.dumps(res,indent=2))

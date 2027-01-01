import sys,os,time,pathlib,types,json,resource
from pathlib import Path
D=Path(__file__).resolve().parent
P=next(D.glob('TripoSR-*'))
sys.path.insert(0,str(P)); os.environ['HF_HUB_OFFLINE']='1'
import torch
from PIL import Image
from omegaconf import OmegaConf
import numpy as np
import trimesh
# Pinned local DINO config; no weight or image requests to external endpoints.
import huggingface_hub
huggingface_hub.hf_hub_download=lambda repo_id,filename,*a,**kw: str(D/'dino-config.json') if repo_id=='facebook/dino-vitb16' and filename=='config.json' else (_ for _ in ()).throw(RuntimeError('unapproved remote download'))
try:
    import torchmcubes
    extractor='torchmcubes native'
except ImportError:
    from skimage.measure import marching_cubes as skmc
    mod=types.ModuleType('torchmcubes')
    def marching_cubes(level,iso):
        vv,ff,_,_=skmc(level.detach().cpu().numpy(),level=iso,gradient_direction='descent',allow_degenerate=False)
        return torch.from_numpy(vv[:,::-1].copy()),torch.from_numpy(ff.copy()).long()
    mod.marching_cubes=marching_cubes;sys.modules['torchmcubes']=mod;extractor='scikit-image CPU marching cubes adapter (zyx reordered for TSR)'
from tsr.system import TSR
torch.set_num_threads(2);torch.set_num_interop_threads(1)
res=int(os.environ.get('TSR_RESOLUTION','128')); suffix=os.environ.get('TSR_SUFFIX','')
T=time.monotonic(); stamps={}
def mark(s):
    stamps[s]=round(time.monotonic()-T,3);print(s,stamps[s], 'maxrss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
mark('imports')
cfg=OmegaConf.load(D/'weights/config.yaml');OmegaConf.resolve(cfg)
model=TSR(cfg);mark('constructed')
state=torch.load(D/'weights/model.ckpt',map_location='cpu',weights_only=True,mmap=True)
model.load_state_dict(state,strict=True,assign=True);del state;model.eval();model.renderer.set_chunk_size(4096);mark('loaded')
img=D/'otis-input-rembg.png'; assert img.exists(),str(img)
with torch.inference_mode():
    codes=model([Image.open(img).convert('RGB')],device='cpu');mark('inference')
    mesh=model.extract_mesh(codes,has_vertex_color=True,resolution=res)[0];mark('surface')
# Fix orientation consistent with mesh axis; preserve raw coordinates. Source output has colors but no UV/baking/rig.
mesh.fix_normals();mesh.export(D/f'otis-triposr-baseline{suffix}.glb');mark('export')
report={'extractor':extractor,'cpu_threads':2,'marching_cube_resolution':res,'vertices':len(mesh.vertices),'faces':len(mesh.faces),'is_watertight':bool(mesh.is_watertight),'components':len(mesh.split(only_watertight=False)),'bounds':mesh.bounds.tolist(),'timings_s':stamps}
(D/f'pilot-report{suffix}.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report),flush=True)

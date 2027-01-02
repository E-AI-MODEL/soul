"""Generate two independent single-view candidates from exact source crops; never publish them as approved."""
from pathlib import Path
import os,sys,time,json,hashlib
import cv2,numpy as np,onnxruntime as ort
from PIL import Image
D=Path(__file__).parent.resolve()
B=Path(os.environ.get('SOUL_MODEL_WORK',str(D.parent/'soul-triposr-local'))).resolve()
REF=Path(os.environ.get('SOUL_REFERENCES',str(D.parent/'soul-github-foundation/references'))).resolve()
specs={'uliya':(17,12,328,436),'lio':(93,39,461,426)}
manifest={v['name']:v['sha256'] for v in json.loads((REF/'manifest.json').read_text())}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
ort.disable_telemetry_events();session=ort.InferenceSession(str(B/'weights/u2netp.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
for k,box in specs.items():
    p=REF/f'{k}-reference.jpg';assert digest(p)==manifest[p.name]
    src=Image.open(p).convert('RGB').crop(box);src.save(D/f'{k}-original.png')
    a=np.asarray(src.resize((320,320),Image.Resampling.LANCZOS)).astype('float32');a=a/max(a.max(),1e-6);a=(a-np.array([.485,.456,.406]))/np.array([.229,.224,.225]);a=a.transpose(2,0,1)[None].astype('float32')
    y=session.run(None,{session.get_inputs()[0].name:a})[0][0,0]
    m=Image.fromarray(((y-y.min())/(y.max()-y.min())*255).astype('uint8')).resize(src.size,Image.Resampling.LANCZOS);ma=np.array(m);ma[ma<16]=0
    # Retain the main contiguous character. Exclude detached decorative label or banner fragments.
    n,labels,st,_=cv2.connectedComponentsWithStats((ma>16).astype('uint8')); main=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA]));ma[labels!=main]=0
    m=Image.fromarray(ma);fg=src.convert('RGBA');fg.putalpha(m);fg=fg.crop(m.getbbox());side=round(max(fg.size)/.85);canvas=Image.new('RGB',(side,side),(127,127,127));canvas.paste(fg,((side-fg.width)//2,(side-fg.height)//2),fg);canvas.save(D/f'{k}-input.png')
    if k=='lio':
        a=np.array(canvas);yy,xx=np.indices(a.shape[:2]);region=(xx>300)&(yy<102);green=(a[:,:,1].astype(float)>a[:,:,0].astype(float)*.99)&(a[:,:,0].astype(float)<190);remove=(region&green)|((xx>300)&(yy<64));remove|=((xx>320)&(yy<93))|((xx>340)&(yy<105));a[remove]=127;Image.fromarray(a).save(D/f'{k}-input.png')
    print(k,'exact crop',box,'mask',m.getbbox(),'sha',digest(D/f'{k}-input.png'),flush=True)
del session
# use local checkpoint and deny runtime downloads
sys.path.insert(0,str(next(B.glob('TripoSR-*'))));os.environ['HF_HUB_OFFLINE']='1'
import torch,huggingface_hub
from omegaconf import OmegaConf
huggingface_hub.hf_hub_download=lambda repo_id,filename,*a,**kw: str(B/'dino-config.json') if repo_id=='facebook/dino-vitb16' and filename=='config.json' else (_ for _ in ()).throw(RuntimeError('unapproved remote download'))
try:
    import torchmcubes
    extractor='torchmcubes native'
except ImportError:
    from skimage.measure import marching_cubes as skmc
    import types
    mod=types.ModuleType('torchmcubes')
    def marching_cubes(level,iso):
        vv,ff,_,_=skmc(level.detach().cpu().numpy(),level=iso,gradient_direction='descent',allow_degenerate=False)
        return torch.from_numpy(vv[:,::-1].copy()),torch.from_numpy(ff.copy()).long()
    mod.marching_cubes=marching_cubes;sys.modules['torchmcubes']=mod;extractor='scikit-image CPU marching cubes adapter (zyx reordered)'
from tsr.system import TSR
torch.set_num_threads(2);torch.set_num_interop_threads(1)
cfg=OmegaConf.load(B/'weights/config.yaml');OmegaConf.resolve(cfg);model=TSR(cfg)
state=torch.load(B/'weights/model.ckpt',map_location='cpu',weights_only=True,mmap=True);model.load_state_dict(state,strict=True,assign=True);del state;model.eval();model.renderer.set_chunk_size(4096)
r={}
for k,box in specs.items():
    start=time.monotonic()
    with torch.inference_mode():
        codes=model([Image.open(D/f'{k}-input.png').convert('RGB')],device='cpu')
        mesh=model.extract_mesh(codes,has_vertex_color=True,resolution=256)[0]
    mesh.fix_normals();p=D/f'{k}-candidate.glb';mesh.export(p)
    r[k]={'extractor':extractor,'source':f'{k}-reference.jpg','source_sha256':manifest[f'{k}-reference.jpg'],'crop':box,'input_sha256':digest(D/f'{k}-input.png'),'glb_sha256':digest(p),'glb_bytes':p.stat().st_size,'vertices':len(mesh.vertices),'faces':len(mesh.faces),'is_watertight':bool(mesh.is_watertight),'components':len(mesh.split(only_watertight=False)),'seconds_inference_to_export':round(time.monotonic()-start,3),'status':'unapproved; source fidelity not established'}
    (D/'report.json').write_text(json.dumps(r,indent=2));print(k,r[k],flush=True)

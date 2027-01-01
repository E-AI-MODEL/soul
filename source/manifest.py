from pathlib import Path
from blake3_min import digest
import base64, json, mimetypes, hashlib
project=Path(__file__).resolve().parents[1];root=project/'dist'
assets=[]
for f in sorted(root.rglob('*')):
 if not f.is_file() or f.name=='_headers':continue
 data=f.read_bytes();value=base64.b64encode(data).decode('ascii');ext=f.suffix[1:];h=digest((value+ext).encode()).hex()[:32]
 assets.append(dict(path='/'+str(f.relative_to(root)),key=h,metadata=dict(contentType=mimetypes.guess_type(f.name)[0] or 'application/octet-stream'),base64=True,sha256=hashlib.sha256(data).hexdigest(),size=len(data)))
(project/'manifest.json').write_text(json.dumps({a['path']:a['key'] for a in assets},separators=(',',':')))
(project/'asset-manifest.json').write_text(json.dumps(assets,indent=2))
print('Assets',len(assets),'bytes',sum(a['size'] for a in assets))

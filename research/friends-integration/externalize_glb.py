"""Convert embedded images into same-origin files without weakening SOUL CSP.
Preserve decoded texture bytes, geometry, material and UV data exactly."""
import json,struct,hashlib,sys
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
b=src.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);old=b[20+n+8:];images=g.get('images',[]);remove=set()
for i,img in enumerate(images):
 if 'bufferView' not in img:raise ValueError('external input image unexpected')
 v_idx=img.pop('bufferView');remove.add(v_idx);v=g['bufferViews'][v_idx];p=v.get('byteOffset',0);data=old[p:p+v['byteLength']]; ext={'image/jpeg':'jpg','image/png':'png','image/webp':'webp'}[img['mimeType']];name=f'{src.stem}-{i}.{ext}';(out/name).write_bytes(data);img['uri']=name
new=bytearray();views=[];lookup={}
for i,v in enumerate(g['bufferViews']):
 if i in remove:continue
 while len(new)%4:new.append(0)
 p=v.get('byteOffset',0);d=old[p:p+v['byteLength']];lookup[i]=len(views);v={**v,'byteOffset':len(new)};views.append(v);new.extend(d)
for a in g['accessors']:
 if 'bufferView' in a:a['bufferView']=lookup[a['bufferView']]
 if 'sparse' in a:
  for x in ('indices','values'):a['sparse'][x]['bufferView']=lookup[a['sparse'][x]['bufferView']]
while len(new)%4:new.append(0)
g['bufferViews']=views;g['buffers'][0]['byteLength']=len(new);js=json.dumps(g,separators=(',',':')).encode();js+=b' '*((-len(js))%4);data=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(new))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(new),b'BIN\0')+new;(out/src.name).write_bytes(data)
print(src.name,hashlib.sha256(b).hexdigest(),len(b),'→',len(data),'external textures',len(images),hashlib.sha256(data).hexdigest())

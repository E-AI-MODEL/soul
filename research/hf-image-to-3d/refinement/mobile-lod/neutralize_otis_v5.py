"""Reproduce the ONE observed Otis V5 glTF material-export defect; refuses other inputs."""
import argparse,hashlib,json,pathlib,struct
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');a=p.parse_args();src=pathlib.Path(a.source);out=pathlib.Path(a.output);b=src.read_bytes();assert hashlib.sha256(b).hexdigest()=='dfc59327064d0be4d7952f043a84a8ba31987fa18a226702e26b54ba744a2443','not exact Otis V5 source';assert not out.exists();magic,version,oldlen=struct.unpack('<4sII',b[:12]);l,typ=struct.unpack('<II',b[12:20]);d=json.loads(b[20:20+l]);assert len(d['materials'])==3
for m in d['materials']:
 assert 'emissiveFactor' in m and 'emissiveTexture' not in m
 m['emissiveFactor']=[0,0,0]
j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);tail=b[20+l:];out.write_bytes(struct.pack('<4sII',magic,version,20+len(j)+len(tail))+struct.pack('<II',len(j),typ)+j+tail)
print(hashlib.sha256(out.read_bytes()).hexdigest())

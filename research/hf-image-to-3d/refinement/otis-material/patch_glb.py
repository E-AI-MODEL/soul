"""Reapply the reviewed material correction to the exact earlier research GLB.
This changes JSON material factors only; the geometry BIN must not change.
"""
import json, struct, hashlib, sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:3])
b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='f0b0018278da614ed1a131cacc01994ef71e6425ce50a5084b317d97dbcc041b'
assert b[:4]==b'glTF' and struct.unpack_from('<I',b,4)[0]==2
n,typ=struct.unpack_from('<II',b,12)
assert typ==0x4e4f534a
j=json.loads(b[20:20+n]); tail=b[20+n:]
colors={
 'Brown eye rim and lids':[0.07227185368537903,0.020288562402129173,0.006512090563774109,1],
 'Dark warm brow':[0.07227185368537903,0.020288562402129173,0.006512090563774109,1],
 'Smile crease, source warm brown':[0.07227185368537903,0.020288562402129173,0.006512090563774109,1],
 'Short fine ivory whiskers':[0.9822505712509155,0.7605245113372803,0.5711248517036438,1],
 'Warm inner ear':[0.013702083379030228,0.002124688820913434,0.0003035269910469651,1],
 'Otis soft brown nose':[0.19120168685913086,0.06301001459360123,0.026241222396492958,1],
 'Nostril shadow':[0.0018211619462817907,0.0003035269910469651,0,1],
}
seen=set()
for mat in j['materials']:
 if mat['name'] in colors:
  mat['pbrMetallicRoughness']['baseColorFactor']=colors[mat['name']]
  seen.add(mat['name'])
assert seen==set(colors)
data=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode()
data+=b' '*(-len(data)%4)
out=b'glTF'+struct.pack('<II',2,20+len(data)+len(tail))+struct.pack('<II',len(data),typ)+data+tail
dst.write_bytes(out)
print(len(out),hashlib.sha256(out).hexdigest(),len(seen),'corrected materials')

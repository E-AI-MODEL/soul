"""Generate deterministic, dashboard-ready ZIP from the verified dist."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
dist=root/'dist'
assert (dist/'index.html').is_file(), 'Build first'
out=root/'SOUL-dist.zip'
with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(dist.rglob('*')):
        if p.is_file():
            info=ZipInfo(p.relative_to(dist).as_posix(),(1980,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            info.external_attr=0o100644 << 16
            z.writestr(info,p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(out) as z:
    assert z.testzip() is None
    assert 'index.html' in z.namelist()
print(out.name,out.stat().st_size)

"""Fail closed on broken local links, private files and Pages upload limits."""
import hashlib, json, subprocess
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
root = Path(__file__).resolve().parents[1]
dist = root/'dist'
files = sorted(p for p in dist.rglob('*') if p.is_file())
assert (dist/'index.html').is_file(), 'Missing entrypoint'
assert len(files) <= 1000, 'Dashboard upload file limit'
allowed = {'.html','.css','.js','.webp','.avif','.png','.jpg','.jpeg','.svg','.glb','.gltf','.ktx2','.bin','.woff2','.json','.mp3','.ogg','.webm','.mp4'}
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self, tag, attrs):
        self.links += [(tag,k,v) for k,v in attrs if k in ('href','src') and v]
for p in files:
    assert not p.is_symlink(), f'Symlink: {p}'
    assert p.stat().st_size <= 25*1024*1024, f'Pages size limit: {p}'
    path = p.relative_to(dist)
    assert not any(v.startswith('.') or v in ('references','private-reference','research') for v in path.parts), f'Private path: {path}'
    assert p.suffix.lower() in allowed or p.name in ('_headers','_redirects'), f'Unexpected file: {path}'
    if p.suffix == '.html':
        parser=Links(); parser.feed(p.read_text(encoding='utf-8'))
        for tag,attribute,link in parser.links:
            target=urlsplit(link)
            if target.scheme or target.netloc or not target.path: continue
            q=(dist/unquote(target.path).lstrip('/')) if target.path.startswith('/') else p.parent/unquote(target.path)
            q=q.resolve()
            assert q.is_relative_to(dist.resolve()), f'Outside dist: {link}'
            assert q.is_file() or (q/'index.html').is_file(), f'Broken local link: {path}: {link}'
            if ((tag,attribute) in (('script','src'),('link','href')) and q.suffix.lower() in ('.css','.js')):
                expected=hashlib.sha256(q.read_bytes()).hexdigest()
                assert q.stem.endswith('.'+expected), f'Unversioned or incorrect entrypoint hash: {path}: {link}'
    if p.suffix == '.js': subprocess.run(['node','--check',str(p)],check=True)
entries=[{'path':p.relative_to(dist).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
digest=hashlib.sha256(json.dumps(entries,separators=(',',':'),sort_keys=True).encode()).hexdigest()
print(f'{len(files)} public files; {sum(p.stat().st_size for p in files)} bytes; SHA256 {digest}')
(root/'dist.sha256').write_text(digest+'\n')

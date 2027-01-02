// Serves a folder with the headers from its own _headers file, so tests meet the same CSP as Cloudflare Pages.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream', '.mp4': 'video/mp4', '.webm': 'video/webm', '.svg': 'image/svg+xml' };
export function serve(root, port = 0, extra = {}) {
  const head = {}; const f = path.join(root, '_headers');
  if (fs.existsSync(f)) for (const l of fs.readFileSync(f, 'utf8').split('\n')) { const m = l.match(/^\s+([\w-]+):\s*(.+)$/); if (m) head[m[1]] = m[2]; }
  const log = [];
  const s = http.createServer((q, r) => {
    const u = new URL(q.url, 'http://x'); if (extra[u.pathname]) { r.writeHead(200, { 'content-type': 'text/html' }); return r.end(extra[u.pathname]); }
    let p = path.join(root, decodeURIComponent(u.pathname)); if (p.endsWith('/')) p += 'index.html'; else if (fs.existsSync(p) && fs.statSync(p).isDirectory()) { r.writeHead(308, { location: u.pathname + '/' }); return r.end(); }
    if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); }
    const b = fs.readFileSync(p); log.push([u.pathname, b.length]); r.writeHead(200, { 'content-type': T[path.extname(p)] ?? 'application/octet-stream', ...head }); r.end(b);
  });
  return new Promise(k => s.listen(port, '127.0.0.1', () => k({ url: `http://127.0.0.1:${s.address().port}`, log, close: () => s.close() })));
}
/** a bare page around the real World, for stills and measurements. A shot is
 *  in=<seconds of the entrance> | plek=<place>[,yaw,pitch] | cam=x,y,z,tx,ty,tz,fov[,night] | beeld=<picture> | kaart=<0..1 of the map unfolding> */
export const stage = `<!doctype html><body style="margin:0"><canvas id=c></canvas><script src="/assets/wereld/wereld.js"></script><script>
async function open3d(w, h, low = false, rest = true) { const S = window.SoulWereld, gl = new S.THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, preserveDrawingBuffer: true }); window.W = new S.World(gl, '/assets/wereld/', low); await W.load(() => {}); W.resize(w, h, 1); await W.loadCamp(); window.T = new S.Things(W); await T.load(); if (rest) await W.loadRest(); window.E = new S.Entrance(W); window.R = new S.Route(W, T); await R.load?.(); }
async function frame(a) { const [k, v = ''] = String(a).split('='), n = v.split(',').map(Number), V = S3.Vector3; W.clock = 20; W.night = 0; W.torch.on = false; W.emerge = 1; W.dusk = 0; W.plain = 0; W.paper = 0; R.shape(W.cam.aspect); T.butterflies([]);
  if (k === 'in') { W.clock = 20 + n[0]; E.shape(); E.at(n[0]); T.hang(W.torch.dir, W.torch.pos); await T.show('vrienden'); }
  else if (k === 'cam') { W.pose = { pos: new V(n[0], n[1], n[2]), tgt: new V(n[3], n[4], n[5]), fov: n[6], roll: 0 }; W.night = n[7] || 0; W.plain = n[8] || 0; for (const a of T.art.keys()) if (a !== 'kaart') await T.show(a); E.at(0); W.torch.on = false; if (!n[7]) W.night = 0; W.pose = { pos: new V(n[0], n[1], n[2]), tgt: new V(n[3], n[4], n[5]), fov: n[6], roll: 0 }; T.hang(W.torch.dir, W.torch.pos); }
  else window.C = await R.still(k, v);
  if (window.noFlies) T.butterflies([]); W.render(0); }
async function shot(a, type = 'image/jpeg', q = .92) { window.S3 = SoulWereld.THREE; await frame(a); return document.getElementById('c').toDataURL(type, q); }
</script>`;

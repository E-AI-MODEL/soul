// Serves a folder with the headers from its own _headers file, so tests meet the same CSP as Cloudflare Pages.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const T = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream' };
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
/** a bare page around the real World, for stills and measurements */
export const stage = `<!doctype html><body style="margin:0"><canvas id=c></canvas><script src="/voorproef/wereld.js"></script><script>
async function open3d(w, h, low = false) { const { World, THREE } = window.SoulWereld, gl = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, preserveDrawingBuffer: true }), map = new Image(); map.src = '/voorproef/kaart.jpg'; window.W = new World(gl, '/voorproef/wereld/', map, low); await W.load(() => {}); W.resize(w, h, 1); await W.loadCamp(); }
function frame(a) { W.clock = 20; W.yaw = W.pitch = W.zoom = 0; W.manual = null; if (String(a).startsWith('cam=')) { const v = a.slice(4).split(',').map(Number), V = W.cam.position.constructor; W.manual = { pos: new V(v[0], v[1], v[2]), tgt: new V(v[3], v[4], v[5]), fov: v[6] }; W.stage = v[7] ?? 1; } else { const [s, y, q] = String(a).split(':').map(Number); W.stage = s; W.yaw = y || 0; W.pitch = q || 0; } W.render(0); }
function shot(a, type = 'image/jpeg', q = .92) { frame(a); return document.getElementById('c').toDataURL(type, q); }
</script>`;

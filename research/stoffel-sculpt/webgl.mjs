// node webgl.mjs THREE_DIR OUTDIR file.glb ...   real browser test: load, draw and photograph every GLB
import http from "node:http";
import { createRequire } from "node:module";
import { readFile, writeFile } from "node:fs/promises";
import { dirname, extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
const { chromium } = createRequire(import.meta.url)("playwright");
const here = dirname(fileURLToPath(import.meta.url));
const [three, out, ...files] = process.argv.slice(2);
const type = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".glb": "model/gltf-binary" };
const srv = http.createServer(async (q, a) => {
  const p = decodeURIComponent(new URL(q.url, "http://x").pathname);
  const f = p.startsWith("/three/") ? join(three, p.slice(7)) : p.startsWith("/glb/") ? resolve(files[+p.slice(5)]) : join(here, p);
  try { const b = await readFile(f); a.writeHead(200, { "content-type": type[extname(f)] ?? "application/octet-stream" }); a.end(b); } catch { a.writeHead(404); a.end(); }
}).listen(0, "127.0.0.1");
await new Promise(r => srv.once("listening", r));
const b = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const res = {};
let bad = 0;
for (const [i, f] of files.entries()) {
  const page = await b.newPage({ viewport: { width: 760, height: 760 } });
  const log = [];
  page.on("pageerror", e => log.push(String(e)));
  page.on("console", m => ["error", "warning"].includes(m.type()) && !/GPU stall|favicon/.test(m.text() + m.location().url) && log.push(m.text()));
  await page.goto(`http://127.0.0.1:${srv.address().port}/webgl.html?glb=/glb/${i}`);
  await page.waitForFunction(() => window.ready, null, { timeout: 60000 });
  const name = f.split("/").pop().slice(0, -4), info = await page.evaluate(() => ready);
  for (const [v, ...at] of [["voor", 0, 4], ["45", -45, 10], ["zij", -77, 8], ["achter", 180, 8], ["gezicht", 0, 4, 10, 2.5, 2.4]]) {
    Object.assign(info, await page.evaluate(a => view(...a), at));
    await page.screenshot({ path: `${out}/webgl-${name}-${v}.png` });
  }
  res[name] = { ...info, meldingen: log };
  if (log.length || info.gl || info.triangles < 1000) bad = 1;
  await page.close();
}
await b.close(); srv.close();
await writeFile(`${out}/webgl.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
process.exit(bad);

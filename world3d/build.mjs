// Bundles the runtime into classic scripts, so the page works under the site's `script-src 'self'`.
import { build } from 'esbuild';
import fs from 'node:fs';
const out = new URL('../source/public/voorproef/', import.meta.url).pathname;
const r = await build({ entryPoints: { wereld: 'src/wereld.ts', voorproef: 'src/app.ts' }, absWorkingDir: new URL('.', import.meta.url).pathname, bundle: true, minify: true, format: 'iife', target: ['es2020', 'safari15'], outdir: out, legalComments: 'eof', metafile: true });
for (const f of Object.keys(r.metafile.outputs)) console.log(f, Math.round(r.metafile.outputs[f].bytes / 1024), 'KiB');
for (const f of ['index.html', 'voorproef.css']) fs.copyFileSync(new URL('src/' + f, import.meta.url), out + f);
// The first frame is the supplied illustration itself, byte for byte.
fs.copyFileSync(new URL('../references/world-map.jpg', import.meta.url), out + 'kaart.jpg');

// Bundles the runtime into classic scripts, so the page works under the site's `script-src 'self'`.
import { build } from 'esbuild';
import fs from 'node:fs';
const out = new URL('../source/public/', import.meta.url).pathname;
const r = await build({ entryPoints: { 'assets/wereld/wereld': 'src/wereld.ts', 'assets/wereld/ingang': 'src/app.ts', 'sterrenwereld/sterren': 'src/sterren.mjs' }, absWorkingDir: new URL('.', import.meta.url).pathname, bundle: true, minify: true, format: 'iife', target: ['es2020', 'safari15'], outdir: out, legalComments: 'eof', metafile: true });
for (const f of Object.keys(r.metafile.outputs)) console.log(f, Math.round(r.metafile.outputs[f].bytes / 1024), 'KiB');
fs.copyFileSync(new URL('src/index.html', import.meta.url), out + 'index.html'); fs.copyFileSync(new URL('src/ingang.css', import.meta.url), out + 'assets/wereld/ingang.css');
// the map in the world is the supplied illustration itself, byte for byte
fs.copyFileSync(new URL('../references/world-map.jpg', import.meta.url), out + 'assets/wereld/kaart.jpg');

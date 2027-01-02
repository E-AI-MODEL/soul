// Builds the proof in a temporary copy of the repository; the repository itself is only read.
//   node research/world-quickwins/proof/maak.mjs <temporary folder> [commit] [rots_en_vlakte,verte,gras,kruinen,loofkleur]
// Leaves <folder>/voor (the site as it is) and <folder>/na (the same with the patches), both built with the pinned esbuild.
import { execFileSync as run } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { apply } from './patches.mjs';
const here = import.meta.dirname, repo = path.resolve(here, '../../..'), [to, rev = 'origin/main', only] = process.argv.slice(2); if (!to) throw new Error('give a temporary folder'); const dir = path.resolve(to);
if (!path.relative(repo, dir).startsWith('..')) throw new Error('the temporary folder must lie outside the repository');
fs.mkdirSync(dir, { recursive: true }); const modules = path.join(repo, 'world3d/node_modules'); if (!fs.existsSync(modules)) throw new Error('first run: npm ci in world3d/');
for (const n of ['voor', 'na']) { const d = path.join(dir, n); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d); run('tar', ['-x', '-C', d], { input: run('git', ['-C', repo, 'archive', rev, 'source/public', 'world3d/src', 'world3d/test', 'world3d/build.mjs', 'world3d/package.json', 'world3d/tsconfig.json', 'references/world-map.jpg'], { maxBuffer: 1e9 }) }); fs.symlinkSync(modules, path.join(d, 'world3d/node_modules')); }
const na = path.join(dir, 'na'), f = p => path.join(na, p); apply(p => fs.readFileSync(f(p), 'utf8'), (p, s) => fs.writeFileSync(f(p), s), only?.split(','));
fs.copyFileSync(path.join(here, 'bron/klif.webp'), f('source/public/assets/wereld/klif.webp')); fs.copyFileSync(path.join(here, 'bron/vlakte.bin'), f('source/public/assets/wereld/vlakte.bin'));
if (!only || only.includes('kruinen')) for (const n of ['plants.glb', 'plants_near.glb', 'plants_far.glb', 'pluk.webp']) fs.copyFileSync(path.join(here, 'bron', n), f('source/public/assets/wereld/' + n)); // written by planten.py
for (const n of ['voor', 'na']) run('node', ['build.mjs'], { cwd: path.join(dir, n, 'world3d'), stdio: 'inherit' });
console.log(run('git', ['-C', repo, 'rev-parse', rev]).toString().trim());

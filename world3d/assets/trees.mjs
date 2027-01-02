// Grows the branches of the landmark trees with EZ-Tree (MIT, vendor/ez-tree) and writes them as plain lines with a thickness.
// plants.py bends them to the outlines in the illustrations and gives them bark and leaves. Same seeds, same trees.
import { build } from 'esbuild'; import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const here = import.meta.dirname, work = path.join(here, '../.work'), tmp = path.join(work, 'ez-tree.mjs'); fs.mkdirSync(work, { recursive: true });
await build({ entryPoints: [path.join(here, '../vendor/ez-tree/lib/index.js')], bundle: true, format: 'esm', platform: 'node', outfile: tmp, logLevel: 'error' });
const { Tree } = await import(pathToFileURL(tmp));
const V = a => Object.fromEntries(a.map((x, i) => [i, x])), W = a => Object.fromEntries(a.map((x, i) => [i + 1, x]));
const tree = (seed, o) => ({ seed, type: 'deciduous', branch: { levels: o.levels, angle: W(o.angle), children: V(o.children), force: { direction: { x: 0, y: 1, z: 0 }, strength: o.up }, gnarliness: V(o.gnarl), length: V(o.length), radius: V(o.radius), sections: V(o.sections), segments: V([8, 6, 5, 4]), start: W(o.start), taper: V(o.taper), twist: V([0, 0, 0, 0]) }, leaves: { count: o.leaves ?? 1, start: .5, angle: 30, size: 1, sizeVariance: .3 } });
// short thick trunk, a handful of great limbs, many forks; the crown is as wide as the map paints it
const king = { levels: 3, angle: [56, 42, 40], children: [6, 4, 3], up: .012, gnarl: [.03, .10, .14, .18], length: [13, 26, 15, 8], radius: [2.1, .62, .62, .6], sections: [6, 8, 6, 4], start: [.45, .35, .3], taper: [.35, .55, .6, .7], leaves: 1 };
const acacia = { levels: 2, angle: [44, 40], children: [4, 4], up: .006, gnarl: [.07, .12, .15], length: [11, 15, 9], radius: [.95, .62, .6], sections: [6, 7, 4], start: [.55, .4], taper: [.4, .6, .7] };
// the swamp trees of the map and the panorama: a bent trunk, forks like antlers, blunt ends
const dead = { levels: 3, angle: [58, 52, 48], children: [3, 3, 1], up: .010, gnarl: [.19, .20, .18, .16], length: [20, 21, 13, 8], radius: [1.6, .66, .66, .7], sections: [9, 9, 7, 5], start: [.48, .35, .35], taper: [.42, .5, .5, .6] };
// twigs for the great tree of the night plain: thin, much forked
const twig = { levels: 2, angle: [48, 44], children: [4, 3], up: .004, gnarl: [.10, .16, .18], length: [9, 6, 4], radius: [.30, .6, .6], sections: [6, 5, 4], start: [.25, .3], taper: [.6, .6, .7] };
const recipes = { twig: tree(5, twig), twigB: tree(14, twig), king: tree(41, king), acacia: tree(7, acacia), acaciaB: tree(23, acacia), dead: tree(9, dead), deadB: tree(27, dead) };
for (const a of process.argv.slice(2)) { const [n, s] = a.split('='); recipes[n].seed = +s; }   // try another seed: king=12
const out = {}, r = x => +x.toFixed(4);
for (const [name, o] of Object.entries(recipes)) {
  const t = new Tree(); t.loadFromJson(o); const s = t.skeleton;
  out[name] = { branches: s.branches.map(b => b.sections.map(q => [q.origin.x, q.origin.y, q.origin.z, q.radius].map(r))), tips: s.leaves.map(l => [l.origin.x, l.origin.y, l.origin.z].map(r)) };
  console.log(name, s.branches.length, 'branches', s.leaves.length, 'tips');
}
fs.writeFileSync(path.join(work, 'trees.json'), JSON.stringify(out));

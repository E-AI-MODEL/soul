'use strict';
/* Logica-tests voor de sterrenwereld. De browsercode gebruikt DOM/WebGL,
   dus laden we alleen de pure delen via een kleine sandbox-stub. */
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const src = fs.readFileSync(
  path.join(__dirname, '..', 'source', 'public', 'sterrenwereld', 'sterren.js'), 'utf8');

/* knip de pure kop eruit: gegevens, wiskunde en melkwegmodel */
const kop = src.split('/* ---------- WebGL ---------- */')[0];
const mod = { exports: {} };
new Function('module', 'exports', kop +
  '\nmodule.exports={PLANETEN,maakMelkweg,randgen,ease,clamp,STOFFEL,bouwStoffel};')(mod, mod.exports);
const { PLANETEN, maakMelkweg, randgen, ease, STOFFEL } = mod.exports;

/* acht planeten, juiste volgorde vanaf de zon */
assert.deepStrictEqual(PLANETEN.map(p => p.naam),
  ['Mercurius', 'Venus', 'Aarde', 'Mars', 'Jupiter', 'Saturnus', 'Uranus', 'Neptunus']);
/* banen oplopend, elke planeet heeft een feit in het Nederlands */
for (let i = 1; i < 8; i++) assert(PLANETEN[i].baan > PLANETEN[i - 1].baan);
for (const p of PLANETEN) assert(p.feit.length > 40, p.naam);
/* alleen Saturnus heeft de grote ring in dit model */
assert.deepStrictEqual(PLANETEN.filter(p => p.ring).map(p => p.naam), ['Saturnus']);

/* melkweg: geseed = reproduceerbaar, juiste aantallen en eindige coördinaten */
const a = maakMelkweg(2000, 42), b = maakMelkweg(2000, 42), c = maakMelkweg(2000, 43);
assert.strictEqual(a.aantal, 2000);
assert.deepStrictEqual([...a.pos.slice(0, 30)], [...b.pos.slice(0, 30)]);
assert.notDeepStrictEqual([...a.pos.slice(0, 30)], [...c.pos.slice(0, 30)]);
for (const v of a.pos) assert(Number.isFinite(v));
/* schijf is vlakker dan breed: spreiding in y kleiner dan in x/z */
const spreiding = arr => { const m = arr.reduce((s, v) => s + v, 0) / arr.length;
  return Math.sqrt(arr.reduce((s, v) => s + (v - m) ** 2, 0) / arr.length); };
const xs = [], ys = [];
for (let i = 0; i < a.pos.length; i += 3) { xs.push(a.pos[i]); ys.push(a.pos[i + 1]); }
assert(spreiding(ys) < spreiding(xs), 'melkwegschijf moet vlak zijn');

/* easing en generator gedragen zich */
assert.strictEqual(ease(0), 0); assert.strictEqual(ease(1), 1);
assert(ease(0.5) > 0.4 && ease(0.5) < 0.6);
const r = randgen(7); for (let i = 0; i < 1000; i++) { const v = r(); assert(v >= 0 && v < 1); }


/* Stoffel volgens de bron: 4 poten, 3 tenen per voet, zon + 8 planeetcirkels */
const tel = label => STOFFEL.filter(d => d.label === label).length;
assert.strictEqual(tel('poot'), 4);
assert.strictEqual(tel('voet'), 4);
assert.strictEqual(tel('teen'), 12);
assert.strictEqual(tel('zon'), 1);
assert.strictEqual(STOFFEL.filter(d => d.label.startsWith('planeetcirkel')).length, 8);
assert.strictEqual(tel('baanring'), 3);
assert.strictEqual(tel('randplaat'), 24);
assert.strictEqual(tel('iris'), 2);
for (const d of STOFFEL) {
  assert(/^#[0-9a-f]{6}$/.test(d.c), d.label);
  for (const v of [...d.p, ...d.s]) assert(Number.isFinite(v), d.label);
}
/* verhoudingen uit de design sheet: lengte groter dan hoogte, schild breedst */
const schild = STOFFEL.find(d => d.label === 'schild');
assert(schild.s[2] > schild.s[0] && schild.s[0] > schild.s[1]);

console.log('sterrenwereld: alle logica-tests geslaagd');

/* herbouw op openbare techniek: vendor-bundle aanwezig, module-import klopt */
const vendorPad = path.join(__dirname, '..', 'source', 'public', 'sterrenwereld', 'vendor', 'three.bundle.js');
assert(fs.existsSync(vendorPad), 'vendor/three.bundle.js ontbreekt');
assert(fs.statSync(vendorPad).size > 400000, 'vendor-bundle verdacht klein');
assert(src.includes("from './vendor/three.bundle.js'"), 'import van vendor-bundle ontbreekt');
assert(src.includes('N8AOPostPass') && src.includes('BloomEffect') && src.includes('SMAAEffect'),
  'post-processing-keten ontbreekt');
assert(src.includes('bakStoffel') && src.includes('stoffelVeld'), 'SDF-bakker ontbreekt');
const indexHtml = fs.readFileSync(
  path.join(__dirname, '..', 'source', 'public', 'sterrenwereld', 'index.html'), 'utf8');
assert(indexHtml.includes('type="module"'), 'index laadt sterren.js niet als module');
console.log('sterrenwereld: vendor/post/SDF-controles geslaagd');

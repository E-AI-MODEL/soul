# The 3D world and the journey to Kamp Otterstroom

Preview route: `/voorproef/`. It is `noindex`, no live page links to it, and no existing page, book or navigation file is changed by it.

## What the reader gets

The supplied map fills the screen, byte for byte the original file. One button, *Ontdek de wereld*, lets it become land. *Naar Kamp Otterstroom* (or a tap on the camp itself) flies there. Every step can be turned around on the way, with the button, Escape or browser Back. Drag, swipe, pinch, wheel and arrow keys look around. `#wereld` and `#kamp` are deep links.

## How it is built

- `world3d/assets/*.py` makes the geometry and textures, `pack.mjs` writes meshopt GLB, `world3d/src` is the TypeScript / Three.js runtime, `build.mjs` bundles it into `source/public/voorproef/`. Built files are committed because the site's CI has no npm step.
- **Registration.** `assets/layout.py` holds painted positions in map pixels; `px2w` puts them in the world through one fixed camera (height 100, distance 128, pitch 38°, 35° vertical field of view). `assets/pano_camera.py` recovered the panorama's camera from 18 landmarks: practically the same one, so a single view is compared with both illustrations.
- **No painted texture in the world.** The map is projected on the geometry only while a spot has not yet turned into land. After that every surface has its own colour, relief and light. The comparison renders contain no map pixels.
- **One number.** The whole journey is a pure function of `stage` (0 map, 1 world, 2 camp), so it runs backwards through the same frames.

Rebuild: `npm ci` in `world3d/`, `PY=<python with assets/requirements.txt> assets/all.sh` (about three minutes), `node build.mjs`, `node stills.mjs`. `evidence.sh` makes the pictures below. A clean rebuild gave identical hashes for all files in `voorproef/wereld/`.

## Evidence

| File | Shows |
| --- | --- |
| [reis.jpg](voorproef/reis.jpg) | start, emergence (3×), hold, approach (3×), arrival |
| [naast-panorama.jpg](voorproef/naast-panorama.jpg) | supplied panorama beside the 3D world from the matching camera |
| [registratie.jpg](voorproef/registratie.jpg) | painted outlines (pink) and built ones (cyan) on both pictures |
| [uitsneden.jpg](voorproef/uitsneden.jpg) | detail crops at equal scale, source above, render below |
| [gedraaid.jpg](voorproef/gedraaid.jpg) | independent camera positions |
| [kamp-naast-bron.jpg](voorproef/kamp-naast-bron.jpg) | arrival beside the two supplied camp scenes |
| [telefoon.jpg](voorproef/telefoon.jpg) | the same stages at 390 × 844 |
| [meting.json](voorproef/meting.json) | all measurements |

## Visual identity gate: not passed yet

What matches: coast, placement of all landmarks, rivers and lakes, overall palette, the order of the land, and a recognisable camp. What does not match yet, from the crops and the measurements:

1. **Rock.** Gletsjer, Berg en Dal and Runevaar look rounded and streaked; the paintings have sharp facets with crisp light and dark sides.
2. **Telios** reads low and wide, with too much glow in the crater and a thin plume.
3. **Rotsbogen van Grus** is a lumpy arch; the paintings show separate cut blocks.
4. **Spar van Uliya** hides its tree house under the crown from the matching camera.
5. **Koningsboom and the plain trees** are round where the painted ones are flat umbrellas.
6. **Camp on the map.** The fall is 27 px (1.8 % of the picture width) from its painted place and about 1.6 times too wide; the slide box is a third of the painted width.
7. **Camp arrival.** In the supplied scenes the slide winds down left of the fall, on the map it lies right of it. The world follows the map. Trees behind the pool are rounder and the light is greener than painted; ferns and boulders are fewer.
8. **Tualu** is larger than on the map (1.25 × 1.43). Eloria is too yellow (ΔE 11).

There was no threshold agreed before the measurements, so none is claimed as met.

## Derived, inferred, invented

- **Derived** from the illustrations: coast, landforms, lakes, rivers, landmark places and sizes, tree kinds per region, blossom spots, camp parts, sign text and emblems, colours.
- **Inferred:** heights and depths (solved so that they project onto the painting), everything behind a painted edge, the camp's ground plan.
- **Invented** to keep the world closed: the far plain and ranges beyond the map (after the panorama's horizon), undergrowth, single stones and plants, the sea floor.

## Next: the entrance inside this world

Direction from the owner, for a separate change after this one. The flat flashlight-on-a-picture entrance is not the final one.

- The entrance starts inside this renderer, in real geometry, not in a mask or overlay.
- A soft light moves physically through the scene, **turns toward the reader and shines into the camera**, and gently fills the view. No white flash, no strobe.
- Then the camera is drawn forward into the world. One continuous path of light and camera; it does not end on a menu.
- Skip, reduced motion and the picture fallback stay available. The exact source start frame, the book and the navigation stay.
- Hooks: `World.stage` / `manual` camera and `lamp()` in `src/materials.ts` (point lights on all camp surfaces). The `soul:world-ready` contract in [cinematic-entrance.md](cinematic-entrance.md) is the place to connect it.
- Otis and Stoffel are made on their own branches and are not touched here.

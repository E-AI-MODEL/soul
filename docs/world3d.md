# The 3D world is the page

`/` opens inside the world. There is no home page around it. The older pages (`/wereld/`, `/dieren/`, `/verhalen/` and the places under them) are unchanged and stay as the plain way in for readers without JavaScript.

## What the reader gets

1. **Dark camp.** The first thing on the screen is a picture of the scene's own first frame; the live scene takes its place without a jump.
2. **The torch.** It hangs on a rope above the landing stage. Its beam wanders over the sign, the fall and the slides, turns to the reader and shines into the camera. The warm light fills the view, the camera is drawn forward under the lamp, and day breaks.
3. **Kamp Otterstroom.** Five golden butterflies lead on: the picture book that lies on the boards, the map in the crate, the four friends, Otis, and the whole world. The things themselves can be tapped too.
4. **The whole world.** Twelve places, each in its own hour: Tualu at sunset, Borealis and Runevaar under the stars, Eloria in mist.
5. **The map** is a real sheet in a crate. Tapped, it fills the view as the exact supplied illustration, and the land rises out of it. It is a choice, never a step on the way.
6. **The book** is the existing book, loaded from `/verhalen/` in a frame on top of the one in the scene. Its code is untouched.

Drag, swipe, pinch, wheel and arrow keys look around. *Meteen naar binnen* or Escape skips the entrance; both work from the first moment, before the live scene has loaded. The reader then enters pictures of the same places, and the live scene takes over at the same spot when it is ready. A second visit in the same tab goes straight to the camp. Every place has an address (`/#tualu`). Browser Back works. Less motion: no entrance, no flights, a still scene. No 3D, lost graphics or missing files: pictures of the same places with the same butterflies.

## How it is built

- `world3d/assets/*.py` makes geometry and textures, `pack.mjs` writes meshopt GLB, `build.mjs` bundles `world3d/src` into `source/public/`. Built files are committed because the site's CI has no npm step.
- `entrance.ts` is one function of time: lamp, beam, camera and daylight. The torch is a spotlight with a shadow map and a beam through the air; the glow in the eye follows from the distance and angle between lamp and camera. There is no mask or overlay.
- `spots.ts` lists the places and words, `route.ts` the flights and butterflies, `things.ts` the objects that carry supplied artwork, `app.ts` touch, keys, history and fallbacks.
- **Detail on demand.** `flock.ts` draws only the plants in view, each in one of up to three forms by distance. The land is cut into squares with a fine and a coarse form. What lies beyond the camp loads after arrival.
- **Registration** is as in the previous change: painted positions from the map, one fixed camera, comparison renders without any map pixels in them.

Rebuild: `npm ci` in `world3d/`, `PY=<python with assets/requirements.txt> assets/all.sh`, `node build.mjs`, `node stills.mjs`. `evidence.sh` makes the pictures below.

## Trees grown to the illustrations

- **Koningsboom, swamp trees and umbrella trees** get their branches from [EZ-Tree](https://github.com/dgreenheck/ez-tree) (MIT, pinned source in `world3d/vendor/ez-tree`). `assets/trees.mjs` grows them while making assets; no EZ-Tree code reaches the reader and three.js stays at 0.180.
- `plants.py` bends those branches to outlines measured in the illustrations and adds our own bark and leaves. Each has a near and a far form.
- **The Koningsboom** follows the outline in the map: a low, wide dome of round masses on a few great limbs. It is also smaller than before, because its crown is now as wide as painted.
- **Borealis** is seen from beside the Koningsboom, as the night illustration shows a great tree at the left. That this is the same tree is inferred; no tree was added to the map.

## Borealis, built from the night illustration

`assets/meadow.py` reads positions off the lower right picture of `four-landscapes.jpg` and sets them in the world through one fixed eye, so trunk, limbs, flower drifts and leaves stand where they are painted from that place.

- **Ground:** real blades of grass close by, a lighter form farther off, violet flower drifts at the painted patches, long leaves in the lower corners, a pool of gold light. The red earth stays by day and on the map; at night this plain turns olive. Shrubs that earlier work had placed on this open plain are removed.
- **The great tree** has two forms on one foot. By day it keeps the dome of the map. At night it has the leaning, grooved trunk, the limbs and the palmate leaves of the illustration. On the journey one form dissolves into the other.
- **Sky:** orange, rose, violet and deep blue above each other, and the Milky Way with its three bright places along the painted line.
- **Upright screens** have their own viewpoint, three steps farther back, so that the tree and the last light both fit.
- `assets/borealis_evidence.py` compares fourteen regions, fixed on the painting before tuning. Evidence: [bron-voor-na.jpg](borealis/bron-voor-na.jpg).


- The Spar van Uliya, the firs and the palms are unchanged. They already have their own forms, made from the illustrations.
- CozyWater is not used: it needs three.js 0.187, and a second renderer would double the code readers download.

| | |
| --- | --- |
| [bron-voor-na.jpg](bomen/bron-voor-na.jpg) | supplied illustration, previous tree, this tree |
| [omtrek-koningsboom.jpg](bomen/omtrek-koningsboom.jpg) | rendered outline (dark) over the painted one (gold) |

## Evidence

The pictures in `docs/ingang/` show the state before the trees.


| File | Shows |
| --- | --- |
| [ingang-breed.jpg](ingang/ingang-breed.jpg) | the entrance, nine moments from 0.8 to 9.2 s |
| [ingang-telefoon.jpg](ingang/ingang-telefoon.jpg) | the same at 390 × 844, light version |
| [schermen-telefoon.jpg](ingang/schermen-telefoon.jpg) | the page on a phone-sized screen: camp, world, Otis, book, Tualu |
| [schermen-computer.jpg](ingang/schermen-computer.jpg) | the page on a wide screen: camp, world, Spar, book |
| [kaart.jpg](ingang/kaart.jpg) | the supplied map turning into land |
| [plekken-naast-bron.jpg](ingang/plekken-naast-bron.jpg) | supplied illustration above, 3D below |
| [plekken.jpg](ingang/plekken.jpg) | six more places |
| [naast-panorama.jpg](ingang/naast-panorama.jpg), [registratie.jpg](ingang/registratie.jpg), [uitsneden.jpg](ingang/uitsneden.jpg), [meting.json](ingang/meting.json) | same view as the panorama, outlines, crops and all measurements |

These are software renders and emulated screens, not photographs of devices. The pictures in `docs/voorproef/` belong to the previous change.

## Strengthened from the sources in this change

Glacier and Berg en Dal have sharper faces. The Rotsbogen are separate cut blocks on footings. The swamp has pools, mud and reeds. Eloria has mist. Uliya's house shows under a full crown. The whale's tail has the painted fork. Tualu has the low sun and the path of light on the water.

## Visual identity gate: not passed yet

1. **Borealis** has the meadow, horizon and tree, but is not the painting yet. The orange band is narrower and partly hidden: on the map Telios and two umbrella trees stand in that direction, where the painting has low hills. The grooves of the trunk are too regular and its shaded side is too brown (ΔE 19). The leaves are darker (ΔE 33), and the limbs divide less finely. The Milky Way has less glow. The grass shows clumps, and a river crosses the far right. The yellow flowers in the corner and the mossy mound at the foot of the tree are missing.
2. **Tualu** misses the beach with shells and hibiscus that the source looks out from. On the map it is still too large (1.25 × 1.43).
3. **Glacier and Berg en Dal** are still softer than the painted rock.
4. **Camp.** The supplied scenes have the slide left of the fall, the map has it right of it; the world follows the map. From the map's own camera the fall is 27 px (1.8 %) from its painted place and 1.6 times too wide, and the slides about a third of the painted width.
5. **Koningsboom:** the limbs show less than in the map, and the crown is 1.68 heights wide where 1.83 is painted. **Swamp trees** stand straighter and closer together than painted. **Eloria** is too yellow (ΔE 9).
6. Near bushes now have finer, shaded leaves and no smooth gaps, but very close by the leaf sprays still show as flat pieces. Trees in the middle distance are unchanged.
7. **Friends.** Otis, Uliya, Lio and the four together appear in the supplied artwork on boards, not as 3D characters. Stoffel has no place of his own yet. The Otis and Stoffel models are made on their own branches and are not touched here.

## Derived, inferred, invented

- **Derived** from the illustrations: coast, landforms, lakes, rivers, landmark places and sizes, tree kinds, blossom, camp parts, sign, colours, the hour of Tualu, Borealis and Runevaar.
- **Inferred:** heights and depths, everything behind a painted edge, the camp's ground plan.
- **Invented** for the experience: the torch and its gate, the crate, the boards that hold the artwork, the golden butterflies as guides, night in the camp, the far plain and ranges, undergrowth, the sea floor. The short sentences per place describe what can be seen and add no story.

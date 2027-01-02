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

Rebuild: `npm ci` in `world3d/`, `PY=<python with assets/requirements.txt> assets/all.sh`, `node build.mjs`, `node stills.mjs`, then `node entrance-film.mjs` and right after it `node opening-map-film.mjs` (they need Chromium and ffmpeg). Pictures and films show the same scene as the 3D, so any visible change to the world needs all of them again. `evidence.sh` makes the pictures below.

## Trees grown to the illustrations

- **Koningsboom, swamp trees and umbrella trees** get their branches from [EZ-Tree](https://github.com/dgreenheck/ez-tree) (MIT, pinned source in `world3d/vendor/ez-tree`). `assets/trees.mjs` grows them while making assets; no EZ-Tree code reaches the reader and three.js stays at 0.180.
- `plants.py` bends those branches to outlines measured in the illustrations and adds our own bark and leaves. Each has a near and a far form.
- **The Koningsboom** follows the outline in the map: a low, wide dome of round masses on a few great limbs. It is also smaller than before, because its crown is now as wide as painted.
- **Borealis** is seen from beside the Koningsboom, as the night illustration shows a great tree at the left. That this is the same tree is inferred; no tree was added to the map.

## The world in the shapes and colours of the map

`references/world-map.jpg` decides shape, outline and colour; `world-panorama.jpg` decides the direction and warmth of the light and the depth. Pictures and measurements: [wereld-naar-de-kaart](wereld-naar-de-kaart/README.md).

- **Trees, shrubs and firs** (`assets/map_trees.py`). One tuft is one square that the vertex shader turns to the eye and lights as a ball; one fir bough is one strip that turns around its own axis. So crowns are round without extra triangles. Leaves are drawn by the script (`pluk.webp`). Umbrella trees, swamp trees, palms, Uliya's spruce and the wood at the camp keep their forms.
- **Rock** on steep ground, and the far ranges, get strokes and facets from `klif.webp` (ambientCG Rock023, CC0). Runevaar stays red, Telios dark.
- **The plain** has dry tufts (`vlakte.bin`, `assets/plain_grass.mjs`).
- **Far ranges** are dark blue below, with a little of the panorama's gold where a high flank faces the sun. Not at night or at Tualu.
- **If one of these files fails to load** the world still opens: plain round tufts, the older rock, no extra grass.
- **Drawing order:** plants near to far, then the land, the far country and the sky. The land skips texture reads that end up behind the new rock or on flat ground.

## Borealis, built from the night illustration

`assets/meadow.py` reads positions off the lower right picture of `four-landscapes.jpg` and sets them in the world through one fixed eye, so trunk, limbs, leaves, mound and flowers stand where they are painted from that place.

- **Viewpoint:** just beside the Koningsboom, looking a little west of north over the plain that carries the name Borealis on the map. Telios is out of sight there, so the last light lies free above the low far hills.
- **The great tree** has two forms on one foot. By day it keeps the dome of the map. At night it leans in from the left with a flared foot, grooved bark of its own (`schors-oud.webp`, baked relief), the painted limbs and separate bent palmate leaves. On the journey one form dissolves into the other.
- **Near the reader:** the moss-covered mound at the foot, yellow flowers, violet flowers near the painted patches, long leaves in both lower corners, blades of grass and a pool of gold light.
- **Far off:** twelve umbrella trees stand where the painting has them, in place of earlier ones in that direction. Everything more than about 27 units away is drawn at 0.36 of its height at this hour, because a map draws mountains larger than an eye on the plain sees them. Place and order stay as on the map.
- **Sky:** orange, rose, violet and deep blue above each other, and a brighter Milky Way along the painted line.
- **Upright screens** have their own viewpoint.
- `assets/borealis_evidence.py` compares colour in fourteen regions fixed before tuning. `assets/borealis_shape.py` compares outlines and places, without colour. Evidence: [bron-voor-na.jpg](borealis/bron-voor-na.jpg).

## Tualu, seen from the painted beach

`assets/strand.py` does the same for the sunset, upper left of the same sheet. The reader now stands on the mainland beach across from the island, under the palm that the map draws there. Until now the view hung above open water.

- Real geometry: the ringed palm with its fronds, a second palm at the right, bushes with hibiscus and white flowers, eight shells on the sand and rocks in the surf. All of it loads after arrival and is drawn only at this place and hour.
- The island keeps its place and its palms from the map. From the beach its back is wooded, as painted; those crowns are instances of the world's own shrubs.
- The sea has rows of waves, a path of sun and a line of foam. The sand has soft waves and grain. Cloud sprites stand where the painting has clouds.
- Evidence: [tualu.jpg](borealis/tualu.jpg), `assets/borealis_evidence.py … tualu` for colour and `assets/tualu_shape.py` for places.

## Gletsjer van Sculptor, close by

Only the map and the panorama show this place. `assets/glacier.py` lays sharp summits, forked crests and gullies over the land as geometry of their own (39 thousand triangles). Snow holds on the crests, bare rock lies between them. It rises out of the land as the reader comes near, so the map picture does not change. Evidence: [gletsjer.jpg](borealis/gletsjer.jpg).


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

1. **Borealis** is now recognisably the painted place, but not yet the painting. The shaded side of the trunk is too brown (ΔE 14), the last light too yellow (ΔE 21). The Milky Way is narrower than painted (3.3 % of the width, painted 5.2 %) and about four degrees steeper. Violet flowers cover 8 % of the meadow where 3 % is painted, and only partly in the same blocks (correlation 0.59). The left umbrella tree sits a little low. The grass is more even, and the limbs divide less finely.
2. **Tualu** has the painted composition, with differences. The island carries the palms of the map, where the painting has a bare wooded ridge; it is nearer, and its highest point lies more to the left. It shows a rim of sand. The palm trunk is redder and smoother, its rings are coarser. Hibiscus petals are smooth, without the painted veins. The shells are simpler. The sea has less clear wave crests. The large cloud is paler and the others are fewer. Leaves cover more of the picture than painted. On the map the island is still too large (1.25 × 1.43).
3. **Glacier:** crests and snow now follow the map, but the snow is heavier and its edges rounder than the fine painted lines.
4. **Camp.** The supplied scenes have the slide left of the fall, the map has it right of it; the world follows the map. From the map's own camera the fall is 27 px (1.8 %) from its painted place and 1.6 times too wide, and the slides about a third of the painted width.
5. **Koningsboom:** the limbs show less than in the map, and the crown is 1.68 heights wide where 1.83 is painted. **Swamp trees** stand straighter and closer together than painted. **Eloria** is too yellow (ΔE 9).
6. **Trees and shrubs** now have the round tufts of the map. Very close by, shrubs are too much a pile of balls. Around the camp and behind Uliya's spruce older leaf forms still stand beside the new ones. **Berg en Dal** has painted rock now, but its land forms are still too smooth and round.
7. **Friends.** Otis, Uliya, Lio and the four together appear in the supplied artwork on boards, not as 3D characters. Stoffel has no place of his own yet. The Otis and Stoffel models are made on their own branches and are not touched here.

## Derived, inferred, invented

- **Derived** from the illustrations: coast, landforms, lakes, rivers, landmark places and sizes, tree kinds, blossom, camp parts, sign, colours, the hour of Tualu, Borealis and Runevaar.
- **Inferred:** heights and depths, everything behind a painted edge, the camp's ground plan.
- **Invented** for the experience: the torch and its gate, the crate, the boards that hold the artwork, the golden butterflies as guides, night in the camp, the far plain and ranges, undergrowth, the sea floor. The short sentences per place describe what can be seen and add no story.

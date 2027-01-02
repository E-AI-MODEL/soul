# Validation of the initial base

- All 21 HTML documents statically parsed; all local href/src targets resolved; no reference-sheet files in dist. site.js syntax passed Node.
- 30 assets in verified upload manifest; Cloudflare API direct upload, content registration, successful preview deployment. CSS/JS and WebP assets rendered in real desktop Chromium browser preview.
- Real preview browser: homepage to map, zoom/reset, prentenboek next/back, friends to Stoffel detail. Rapid previous during page turn revealed an ignored click, fixed with queued navigation that cleans up the active turn only once. Production deployment 8c9455fa-7c1a-4353-89f7-382a9a9ff789, exact updated JS asset, successful deploy. Tested the live HTTPS custom domain in Chromium: homepage image fully loaded, no horizontal overflow (1363×936); live prentenboek forward and immediate queued back passed; returned to homepage. Verified preview world zoom/reset and Stoffel detail. No physical iPhone/WebKit test.
- Cloudflare custom domain active and verification active.
- Not claimed: full redesigned living 3D world, final animals or space scene; physical iPhone test, final WebKit test and production scene-performance measurements. These are acceptance gates for the full interactive release.

# Validation of the 3D world preview (`/voorproef/`), 1 Jan 2027

Needs a Playwright with Chromium (`PLAYWRIGHT_FROM=<folder>/`) and, for `webkit`, `WebKitWebDriver` and `Xvfb`. Run on the built `dist/` with the site's own `_headers`, by `world3d/test/run.mjs` (`SITE=../dist node test/run.mjs`, parts can be run one at a time).

| Part | Engine | Result |
| --- | --- | --- |
| `files` | none | First frame identical to `references/world-map.jpg` (SHA-256). Page without art 7 KiB, illustration 1018 KiB, world 2921 KiB, camp 1103 KiB (fetched later). |
| `world` | Chromium | 3D start view differs 1.72 of 255 on average from the illustration at 1536 × 1024. Frames on the way back are identical to those on the way there (difference 0). |
| `desktop` | Chromium 720 × 450 | Keyboard, next/back, turning round in flight, stop, browser Back, Escape, own address per place. Illustration fetched once, no other hosts, clean console. |
| `phone` | Chromium 390 × 844, touch | Tap targets, swipe, no page scroll, camp, turning to landscape. |
| `calm` | Chromium, reduced motion | Deep link and every step without flight. |
| `nogl` | Chromium | No WebGL, no graphics chip, and context lost on the way: pictures of the same scene, there and back. |
| `webkit` | WebKitGTK 2.52.6, 1024 × 768 | Whole journey in 3D, there and back, no errors, and no invalid (NaN or infinite) values in the picture at stages 1, 1.6 and 2. |
| `speed` | Chromium | Draw calls and triangles below; fewer than 200 draw calls. |

Registration and colour from the matching camera (`docs/voorproef/meting.json`): coast 0.8 px median, 1.5 px at p90, 7.2 px at most, on a 1536 px wide picture. Nine landmarks within 14 px (0.9 %); the camp's fall 27 px and slide 18 px. Colour difference to the panorama between ΔE 1.5 and 11 per region. Tone p5/50/95: panorama 17/48/87, render 11/53/86.

**Found by looking, not by a passing test.** The first WebKit run was green while its screenshots showed dotted black lines with white glow in the light beams: a negative base in `pow()` at polygon edges. It is fixed in `src/materials.ts`. The check for invalid values was added afterwards and was seen to fail on the old build (2697, 1107 and 2937 values) before it passed on the new one.

**Speed.** One frame asks for 91 draw calls and 1.4 (light version) to 1.6 million triangles. This machine has no graphics chip: a frame takes 1.5 to 12 s in software, which says nothing about a phone. Tests therefore use `?proef=`, which insists on 3D and hurries the clock. Without it such a machine gets the pictures.

**Not verified:** any physical phone, tablet or graphics chip; frame rate, heat and memory on a device; Safari itself (WebKitGTK shares its engine family, not its graphics layer); slow networks; a reader test with a child. The triangle count is the first thing to lower if a phone falls short.

**Visual identity gate:** not passed, see the list in [world3d.md](world3d.md). Not for publication.

# Validation of the entrance in the 3D world, 2 Jan 2027

`node world3d/test/run.mjs` on the built `dist/` with the site's own `_headers`. All parts pass on the final build.

| Part | Engine | Result |
| --- | --- | --- |
| `files` | none | Scripts and styles linked by content hash. Map identical to `references/world-map.jpg`. First view 10 KiB of page and a picture of 77 (upright) or 109 KiB (wide). |
| `light` | Chromium, 93 moments of the entrance | See below. |
| `places` | Chromium | No invalid values in the picture at 17 places and pictures. The unfolded map differs 1.8 of 255 on average from the illustration at 1536 × 1024. |
| `desktop` | Chromium 720 × 450 | Entrance to camp, butterflies as named links, book by keyboard and its pages, Back, addresses, arrow keys, stop, Escape, clean console, no other hosts. |
| `phone` | Chromium 390 × 844, touch | Skip, swipe, pinch, tap on a butterfly, tap targets of 44 px, no page scroll, turning to landscape. |
| `touch`, `turned`, `things` | Chromium 390 × 844, real touch events | See *Tapping the things themselves*. |
| `calm` | Chromium, reduced motion | No entrance, no flights, a scene that stands still; a link opens its place. |
| `nogl` | Chromium | No WebGL, no graphics chip, graphics lost on the way, world files missing: pictures, and the book still opens. |
| `webkit` | WebKitGTK 2.52.6 | Entrance, camp, world and Tualu in 3D, no errors, no invalid values at seven moments. |
| `speed` | Chromium | Budgets below. |

**Light on the camera.** From 4.8 to 6.6 s the beam points at the camera (cosine 1.0000), nothing solid stands in between, and the light on the camera grows from 0.15 to 0.63. Mean brightness changes at most 0.047 (of 1) in a tenth of a second. No moment has any fully white area. At most two opposite changes of 10 % or more within any second, in any of 24 parts of the picture; the WCAG 2.3.1 limit is six (three flashes). The camera's speed changes at most 0.025 units/s from one frame to the next. The first version failed this test: the glow vanished in 0.2 s when the lamp passed overhead. That was repaired in the scene; the limit stayed.

**Tapping the things themselves.** An independent review of `bebebb4` found that a tap on open water at (90, 630) opened the book: every thing had one round tap area, about 200 px for the book. A tap now reads the depth of the drawn picture at that point and asks which thing's own mesh is that surface. Whatever stands in front of a thing hides it. The butterflies stay the large, named targets.

The reference for the test is the picture, not the page's own sums: points that change when a thing is taken out of the scene are the points where it is seen.

| View, 390 × 844 | on the thing, answered | beside it, wrongly answered |
| --- | --- | --- |
| book, camp at rest | 748 of 754 | 0 of 1016 |
| book, turned | 984 of 988 | 0 of 1672 |
| book, turned and pinched closer | 1392 of 1395 | 0 of 860 |
| friends | 545 of 545 | 0 of 1462 |
| Otis, pinched closer | 358 of 365 | 0 of 1378 |
| map | 107 of 108 | 0 of 2583 |

Among the points beside were 1422 where the thing is there but something stands in front of it. Real touches: water at (90, 630) does nothing, the book at (89, 765) opens, four points around its edge do nothing, and a finger that goes round and ends on the book, a pinch with one still finger on it, and two fingers down and up do not open it. Seen from above, the sea leads nowhere and the land of a place flies there.

This work also brought up a second fault: after the book closed, its invisible frame stayed on top of the scene and took every touch. Earlier tests clicked through code and missed it. The frame now goes away, and both CI tests touch a butterfly after the book. The two exact points above are in the CI test for Chromium and WebKit.

**Budgets.** Limits were set before the last round of work. Previous change: 1400 to 1600 thousand triangles per frame.

| | limit | phone-sized, light version | 1280 × 800 |
| --- | --- | --- | --- |
| thousand triangles, highest of 13 places | 350 / 450 | 311 | 438 |
| thousand triangles in the entrance, shadow pass included | 500 / 900 | 365 | 537 |
| draw calls, highest | 200 | 163 | 194 |
| entrance and camp, compressed | 3072 KiB | 2924 KiB | the same |
| rest of the world, after arrival | none | 1244 KiB | the same |

First paint came after 56 ms from a local server. The largest paint varied from 0.07 to 5.3 s, because software rendering holds up the page on this machine; neither says anything about a real connection.

**CI.** `tests/entrance-browser.mjs` and `tests/reader-browser.mjs` tested the old home page and are rewritten for this one. They keep skip, return visit, less motion, no script, failing files, the plain pages and the book, and add the light on the camera. Left out, because the thing itself is gone: the timing of the painted torch and its slow-picture case. Run here in Chromium; the WebKit half runs on GitHub.

**Seen on the way.** Without JavaScript, headless Chromium sometimes stays stuck after going from `/wereld/` to `/dieren/`. Those pages are unchanged and it happens without this change's page; it was not looked into further.

**Not verified:** any physical phone, tablet or graphics chip; frame rate, heat and memory on a device; Safari itself; slow networks; a screen reader; a reader test with a child.

# Validation of the trees, 2 Jan 2027

All parts of `world3d/test/run.mjs` and both CI tests were run again on this build.

**Outline of the Koningsboom.** `test/outline.mjs` draws the tree alone in the browser; `assets/outline.py` lays it over the painted outline, same height, same foot. The lit sides of the painted trunk were traced by hand.

| | painted | before | now |
| --- | --- | --- | --- |
| overlap with the painted outline, mean of 8 sides | | 0.44 | 0.82 |
| width of the crown, in heights of the tree | 1.83 | 1.41 | 1.68 |
| widest at this part of the height | 0.42 | 0.80 | 0.43 |
| width of the trunk, in heights | 0.33 | 0.28 | 0.36 |
| width seen from the map's own camera | 120 px | 133 px | 130 px |

The figure of 1.24 for this tree in earlier reports came from an assumed box, not from the render. The table above replaces it.

**Budgets, same limits as before.**

| | limit | phone-sized, light version | 1280 × 800 |
| --- | --- | --- | --- |
| thousand triangles, highest of 13 places | 350 / 450 | 312 | 440 |
| thousand triangles in the entrance | 500 / 900 | 365 | 537 |
| draw calls, highest | 200 | 166 | 197 |
| entrance and camp, compressed | 3072 KiB | 2925 KiB | the same |
| rest of the world, after arrival | none | 1664 KiB (was 1244) | the same |

The first version was over the wide-screen limit (522 thousand). The trees then got a far form; the limit stayed.

**Not verified:** the same list as above. No physical device was used.

# A browser that hides a missing graphics chip, 2 Jan 2027

GitHub's reader test failed in WebKit on `3fd4f24`: 60 seconds after the first page opened, the camp was not reached. This was a fault in the page, not in the test. The limit of 60 seconds is unchanged.

- **Cause.** WebKit names every graphics chip "Apple GPU", so the page could not tell that it was drawing in software and started the live entrance. Here, in WebKitGTK without `?proef`, one frame took about 1.2 s. The entrance advances at most 0.07 s per frame, so it needed minutes. The part of the page that gives up on slow devices skipped every frame longer than 1 s, so it never acted.
- **Earlier passes were narrow.** The whole WebKit part took about 70 s on the three runs that passed. The comment in the test, that this machine shows pictures, was true for Chromium only.
- **Repair.** Very slow frames count too, and the middle one of a series decides, so one long pause does not. At more than 0.25 s per frame the resolution drops at once; if the next series is as slow, the prepared pictures take over.
- **Result in WebKitGTK:** pictures in the camp 14 s after opening. Before, it was still in the dark after 99 s.

The part `pace` plays the clock of the frames: 1.2 s and 0.4 s per frame lead to pictures; 0.07 s per frame, and a fluent device with one pause of 4 s, keep the live scene. On the old build the first two fail. `tests/entrance-browser.mjs` checks the change to pictures without `?proef` in both engines. `tests/reader-browser.mjs` keeps every step and limit, and now says where the page stood when a wait fails.

The state of the failed run on GitHub was not recorded, so its cause is concluded from the reproduction here and from the timing of the earlier runs. The same code is in the previous change, the entrance, which passed its own run.

# One candidate: cold start and Borealis, 2 Jan 2027

Branch `claude/soul-kandidaat`, against `main`. It contains the entrance, the world as the page, the trees and the slow-device repair. Chromium here draws in software; times are of this machine and say nothing about a phone.

**Cold start.** *Meteen naar binnen* is a link in the page itself. Each case is measured apart from the 3D load, by `tests/entrance-browser.mjs`. "Usable" means that the middle of the button can be hit and the first picture is drawn. Limits: 3 s to the choice, 3 s from the choice to the camp.

| case | choice usable | camp after the choice | live scene |
| --- | --- | --- | --- |
| every model 9 s late | 33 ms | 635 ms, pictures; the book opens and turns a page | takes over at 28 s, same place; an open book is left alone |
| the same, 4 s late, reader waits | | | the whole story plays, from the dark to the reader to the camp |
| one model never answers | 34 ms | 908 ms, pictures | stays with pictures |
| one model missing (404) | 28 ms | 359 ms, pictures | stays with pictures |
| no 3D on the device | not needed | camp 343 ms after opening | none |
| no graphics chip, and the browser hides it | 44 ms | nobody has to choose: camp 8.2 s after opening | replaced by pictures |

**Touch.** At 390 × 844, real touch input in Chromium: water at 90, 630 does nothing, the book at 89, 765 opens. After closing the book a swipe turns the view (0.27 rad) and two fingers bring it closer (0.57). The browser test repeats this in both engines; its swipe and pinch are pointer events made by the test, because Playwright has no touch moves for WebKit.

**Budgets, same limits as before.**

| | limit | phone-sized, light version | 1280 × 800 |
| --- | --- | --- | --- |
| thousand triangles, Borealis | 350 / 450 | 328 | 418 |
| thousand triangles, highest of 13 places | 350 / 450 | 328 (Borealis) | 438 (whole world) |
| thousand triangles in the entrance | 500 / 900 | 366 | 539 |
| draw calls, highest | 200 | 165 | 198 |
| entrance and camp, compressed | 3072 KiB | 2983 KiB (was 2925) | the same |
| rest of the world, after arrival | none | 2530 KiB (was 1664) | the same |

The first meadow went over (490 and 617 thousand). The grass got a lighter far form.

**Borealis beside its source.** Same size, fourteen regions fixed on the painting before tuning, colour difference in Lab. Mean 41.1 before, 14.2 now. It is a check on colour, not on likeness.

| region | before | now | | region | before | now |
| --- | --- | --- | --- | --- | --- | --- |
| sky, top | 31 | 6 | | front grass | 36 | 11 |
| sky | 62 | 13 | | dusk grass | 18 | 12 |
| Milky Way | 36 | 12 | | bark, shaded | 18 | 19 |
| violet band | 73 | 23 | | bark, lit | 50 | 8 |
| last light | 76 | 32 | | leaves | 58 | 33 |
| far grass | 21 | 8 | | flowers, left | 22 | 9 |
| lit grass | 43 | 5 | | flowers, right | 32 | 10 |

The remaining differences are in [world3d.md](world3d.md). The gate is not passed.

**The part `pace` was miscounting.** Playwright looked at the page on every frame, and the test counted those looks as frames of the scene. It now looks by timer. Devices at 1.2 and 0.4 s per frame get the pictures after 11 and 15 frames. With the protection taken out, both cases fail as they should.

**Not verified:** any physical phone, tablet or graphics chip; frame rate, heat and memory on a device; Safari itself; a real slow network; a screen reader; a reader test with a child.

# Closer to the sources: Borealis, Tualu, glacier, 2 Jan 2027

Before is `b39a185`. All pictures come from a real browser (Chromium, software rendering) at the reader's own viewpoints. Colour and likeness are measured apart: a low colour difference says nothing about form.

## Borealis

**Form**, in per cent of the width or height of the picture unless stated, from `borealis_shape.py`. Picture: [bron-voor-na.jpg](borealis/bron-voor-na.jpg).

| | painted | before | now |
| --- | --- | --- | --- |
| great tree, overlap with the painted outline | 100 | 73 | 83 |
| great tree, mean distance from that outline | 0 | 1.9 | 0.8 |
| trunk, right edge half-way | 10.7 | 27.1 | 12.1 |
| upper limb, reach | 55.5 | 54.3 | 55.1 |
| lower limb, reach | 41.9 | 47.8 | 41.5 |
| left umbrella tree, middle / top / width | 21.5 / 43.0 / 17.1 | 22.2 / 40.0 / 18.5 | 21.2 / 44.3 / 15.9 |
| right umbrella tree, middle / top / width | 88.6 / 38.5 / 22.7 | 91.0 / 39.1 / 18.0 | 88.7 / 37.9 / 22.5 |
| far hills, mean distance from the painted edge | 0 | 2.9 | 0.7 |
| Milky Way, middle across / down | 69.6 / 22.2 | 70.9 / 26.7 | 68.1 / 23.7 |
| Milky Way, slope in degrees | -36.7 | -37.6 | -40.5 |
| Milky Way, width | 5.2 | 4.8 | 3.3 |
| Milky Way, contrast with the sky (ratio) | 2.6 | 1.8 | 2.6 |
| violet flowers, same blocks (correlation, 1 is equal) | 1 | 0.35 | 0.59 |
| violet flowers, share of the meadow | 3.3 | 10.1 | 8.4 |

Farther from the painting than before: the slope and the width of the Milky Way.

**Colour**, difference in Lab, the same fourteen regions as before. Mean 14.2 before, 9.1 now.

| region | before | now | | region | before | now |
| --- | --- | --- | --- | --- | --- | --- |
| sky top | 5 | 4 | | front grass | 10 | 10 |
| sky | 13 | 12 | | dusk grass | 12 | 12 |
| milky way | 12 | 7 | | bark shade | 19 | 13 |
| violet band | 22 | 8 | | bark lit | 8 | 4 |
| last light | 31 | 20 | | leaves | 32 | 8 |
| far grass | 8 | 8 | | flowers left | 10 | 8 |
| lit grass | 6 | 6 | | flowers right | 11 | 8 |

## Tualu

**Places**, per cent, from `tualu_shape.py`. Picture: [tualu.jpg](borealis/tualu.jpg). Before, the view hung over open water and had no beach.

| | painted | before | now |
| --- | --- | --- | --- |
| sun, across / down / width | 52.4 / 39.0 / 3.2 | 38.8 / 39.7 / 6.9 | 51.8 / 38.1 / 3.2 |
| horizon | 48.0 | 54.7 | 48.4 |
| edge of the sand | 68.4 | none | 68.2 |
| island, left to right | 55.1 to 93.4 | 57.4 to 60.9 | 44.3 to 84.5 |
| island, highest part, across | 73.6 | 60.5 | 60.8 |
| leaves in the upper third, share | 8.5 | 0 | 23.2 |
| leaves in the upper third, same place (overlap) | 100 | 0 | 20 |

The island stands too far left and the leaves cover too much. The measure for leaves counts only clearly green ones, and the painted leaves are partly gold, so part of that gap is colour.

**Colour.** Mean 41.2 before, 15.5 now. Twelve regions were fixed on the painting before tuning; `palm` and `hill` were added when the first render of the new beach existed. The wooded hill stays far off (37) because the painting has it farther away, in haze.

| region | before | now | | region | before | now |
| --- | --- | --- | --- | --- | --- | --- |
| sky top | 48 | 10 | | sea | 44 | 21 |
| sky | 16 | 4 | | sea near | 29 | 12 |
| sky low | 38 | 14 | | foam | 24 | 17 |
| sky gold | 45 | 18 | | sand far | 49 | 11 |
| by the sun | 45 | 14 | | sand near | 60 | 7 |
| cloud | 12 | 10 | | palm | 48 | 25 |
| sea far | 63 | 18 | | hill | 55 | 37 |

## Glacier

No scene illustration exists, only the map and the panorama, and they are seen from high above. [gletsjer.jpg](borealis/gletsjer.jpg) shows the map cut beside renders along the same direction. Compared by eye only: summits are sharp again, and snow and bare rock alternate along the crests. No figure for likeness is claimed.

## The map itself

Unchanged by this round: outlines lie 0.8 px (median) and at most 7.2 px from the supplied map at 1536 × 1024, as before. The unfolding map still starts on the illustration (mean difference 1.72 of 255).

## Budgets, same limits

| | limit | phone-sized, light version | 1280 × 800 |
| --- | --- | --- | --- |
| thousand triangles, Borealis | 350 / 450 | 294 (was 328) | 430 (was 418) |
| thousand triangles, Tualu | 350 / 450 | 258 | 315 |
| thousand triangles, glacier | 350 / 450 | 258 | 364 |
| thousand triangles, highest of 13 places | 350 / 450 | 308 (Spar) | 445 (whole world) |
| thousand triangles in the entrance | 500 / 900 | 368 | 542 |
| draw calls, highest | 200 | 164 | 197 |
| entrance and camp, compressed | 3072 KiB | 2983 KiB (unchanged) | the same |
| rest of the world, after arrival | none | 3266 KiB (was 2530) | the same |

On the way two places went over the limit on the wide screen (camp 482, Borealis 489). The beach is now drawn only at its own hour, and the far grass ends sooner.

## Tests

- On this machine: all parts of `world3d/test/run.mjs` (touch, turning, things, places, calm, no graphics chip, files, light, pace, speed, phone, desktop, WebKitGTK), the entrance and reader checks in Chromium, `validate.py` and 14 unit tests. No limit, test or workflow was changed.
- Touch is real touch input in Chromium: water at 90, 630 does nothing, the book at 89, 765 opens, and a swipe and pinch work again after closing it.
- The results on GitHub for the exact commit are in the pull request.

**Not verified:** any physical phone, tablet or graphics chip; frame rate, heat and memory on a device; Safari itself; a real slow network; a screen reader; a reader test with a child. The visual identity gate is not passed; see [world3d.md](world3d.md).

# The world in the shapes and colours of the map, 2 Jan 2027

Pictures, colour and time: [wereld-naar-de-kaart](wereld-naar-de-kaart/README.md). Base: main `1df4827`.

| | limit | phone-sized, light version | 1280 × 800 |
| --- | --- | --- | --- |
| thousand triangles, highest of 13 places | 350 / 450 | 284 (was 308) | 409 (was 447) |
| thousand triangles at the start of the unfolding map | none | 368 (was 408) | 407 (was 451) |
| draw calls, highest | 200 | 134 | 147 |
| plant files and code for the entrance, gzip | | 439 kB (was 425) | the same |
| extra files after arrival, gzip | | 386 kB (was 365) | the same |
| stills and films together | | 3.9 MB smaller | the same |

- **Map:** the 3D land starts exactly on the illustration (mean difference 1.73 of 255, limit 2.5).
- **Film to 3D:** the last film picture before compression equals the 3D picture (0.0). After video compression 9.0 and 8.1 of 255, nearly all of it colour detail; with the old films it would have been 20.8 and 17.2.
- **Stills and films:** all 30 stills and all eight films were rendered again, the sky over Borealis included. `plekken.json` now also has the sky and Stoffel, which the routes already had.
- **Missing, broken or unanswered new files:** the world opens and draws in all cases.
- **Looking round:** 78 views on 13 places, none filled by one leaf or colour.
- **Chromium, real WebGL in software, and the pictures without 3D:** `reader-browser`, `reader-ux`, `intro-mode`, `places-menu`, `free-journey`, `world-polish`, `entrance-browser`. `reader-ux` and `intro-mode` on main still expect 12 butterflies where the world has 13 since the sky was added; they and `entrance-browser` were run in the versions of pull request 26, which corrects that. That change is not in this branch.
- **`world3d/test/run.mjs`:** `files`, `places` and `calm` pass. `light` has two failures with the same numbers as main. `desktop`, `phone`, `touch`, `turned`, `things`, `speed`, `pace` and `nogl` stop in the script itself: they look for a button that the page no longer has, or wait for a state it no longer reaches. Checked on main for five of these, with the same result. Not repaired here; CI does not run this file.

**Not verified:** any physical phone, tablet or graphics chip, so no claim about frame rate; Safari itself. The visual identity gate is not passed.

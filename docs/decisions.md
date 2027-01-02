# Decisions · SOUL foundation, 1 Jan 2027

- Independent Cloudflare Pages Direct Upload project. Source code is separated from published dist, no public arbitrary upload route, no modifications to other EAI apps, no Git integration selected (future CI can use Pages direct upload).
- Discarded v1/v2 navigation anchors and the single embedded HTML. New browser-native base uses proper routes, original illustrations, small reusable CSS and JS, a zoomable original map, twelve destination pages, four character pages, and a short six-image reading route.
- The advanced 3D/galaxy/immersive-scene experience is **not part of this initial public base**. It is the next major visual development, explicitly gated by AGENTS.md; prior models/renderer not acceptable as finished creative work.
- User-supplied images only. Design sheets remain in references/ outside dist; the owner authorized public repository access. No tracker, account, school information, public upload, recording or personal data handling.

## 3D world preview, 1 Jan 2027

- Separate `noindex` route `/voorproef/`, not linked from live pages. Live pages, book, navigation, headers and publishing stay as they were.
- The first frame is the original file instead of the smaller WebP: the owner asked for the exact illustration. It costs 1 MB, on a route whose page weighs 7 KiB.
- Geometry is registered to the map through one camera and measured. Where map and camp scenes disagree, the map decides the place and the scenes decide the look.
- Classic scripts and the JavaScript meshopt decoder, because the site's content policy allows neither WebAssembly nor blob workers.
- `wereld.js` loads later but is named in the page, so the site build gives it a content fingerprint too.
- Software rendering and devices that stay below about 9 frames per second get pictures of the same scene. No device is left with a stutter or a dead button.

## The world is the page, 2 Jan 2027

- Owner's direction: the 3D world is the interface. `/` no longer comes from `source/build.py` but from `world3d/`. The other pages stay for readers without JavaScript or 3D.
- Golden butterflies are the only signposts. They are real links, so keyboard, touch and screen readers meet the same route.
- The camp is the first place, because the torch, the book, the map and the friends can all lie there as things.
- The book runs in a same-origin frame instead of being copied, so there is one book to maintain.
- The map is an object and keeps the exact supplied file.
- Artwork shows the friends until the real models are ready. No stand-in characters.
- `assets/reader-opening.js`, the painted torch, is no longer used by any page. It is left in place so that going back stays simple.

## Trees, 2 Jan 2027

- EZ-Tree is an authoring tool here. It grows branches; the illustrations decide the outline. Its ready-made trees are not used.
- The reader's place for Borealis moved to the foot of the Koningsboom, instead of adding a tree the map does not show.
- Water stays as it is until a separate proof of a newer three.js passes the same tests and budgets. No character work here.

## Borealis and the cold start, 2 Jan 2027

- The way in is a real link in the page itself. It does not wait for a script or the scene. No limit was raised.
- Pictures first, live scene after, at the same place. An open book, picture or map is never interrupted.
- The night illustration and the map draw the great tree differently. Each form is shown where its own source shows it, instead of one tree that matches neither.
- The view looks along the line where the map has the fewest things in the way, but Telios stays. Removing a named place to match one painting would break the map.
- The meadow first went over the triangle limit. The grass got a lighter far form; the limit stayed.

## Closer to the sources, 2 Jan 2027

- Borealis looks over the plain that carries its name, not towards Telios. That frees the horizon without removing a place from the map. This replaces the earlier viewpoint.
- At that hour far land is drawn lower (0.36 of its height). This is an interpretation: the map enlarges mountains, the night illustration shows them as low hills. Bearing and order do not change, and by day nothing changes.
- Tualu is seen from the beach, as painted. The whale is no longer in that picture, so the sentence there is about the sunset and the shells.
- The map shows palms on the island, the sunset shows a wooded ridge. Both are kept: palms from the map, wood below them, seen only from the beach.
- Fine forms of the beach and the glacier are separate files that load after arrival and are drawn only near their place. The entrance did not grow.
- The meadow first went over the triangle limit on a wide screen (489 of 450 thousand). The far grass now ends sooner; the limit stayed.

## The world in the shapes and colours of the map, 2 Jan 2027

- Where the two illustrations differ, the map decides shape, outline and colour, and the panorama the light and the depth. The owner set this rule.
- Trees become round through how a square is lit and turned, not through more triangles. The limits of 350 and 450 thousand triangles stayed.
- Rock texture is the one outside source (CC0). It replaces more noise of our own because strokes and facets are what the map shows. Only its relief and lightness are used.
- The tint of the old paper is not copied: greens go to olive, not to brown.
- The gold is only on high flanks of the far ranges that face the sun, so it does not become a haze over everything.
- Work that is never seen was removed; resolution, distances and quality steps were not lowered.
- Stills and films were all made again, because a visitor can go from film or still to 3D at any moment.

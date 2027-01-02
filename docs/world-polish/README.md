# World polish

- The original upper-sky star field used `asin(clamp(1.28*d.y))`. Above 51.4° latitude this pinned the star coordinates to one row, creating long radial streaks. The replacement fades in a stereographic polar chart before that saturation point. At the same normal Borealis shot the pixels remain equal; pointing fully up now shows discrete stars. Before/after candidate camera range also increases at Borealis only. In matched 640×540 cloud renders the longest bright connected streak in the top 300 rows moved from 154 to 2 pixels (mean RGB threshold 100; this visual regression is not physical device performance).
- The first-visit film uses actual 3D geometry with the original registered map, not an illustrated zoom. It holds the full map then draws the real terrain as it emerges. The portrait variant preserves the entire map inside the frame; no final crop. The source torch clip and continuation can be reproduced with `world3d/entrance-film.mjs` then `world3d/opening-map-film.mjs`. The film ends at the world panorama; Skip still works and goes directly to camp. A reader first leaving camp for the world can see the morph again, without reopening the torch introduction.
- Four names converge into SOUL during the torch introduction, with small soft gold points dissolving during the fade. No fixed sticker persists.
- At most three active butterfly destinations: the others remain reachable in quiet groups by time or an accessible, subtle group control. A focused, hovered, or actively dragged target is stable; reduced-motion mode remains static. Instanced butterfly alpha controls the wing-to-sparkle dissolve in WebGL; picture mode has the same restrained visual language.
- The four-friend storyboard is a design document; no unfinished animal model is part of production. See [storyboard](../character-storyboard.md).

[Zenith comparison](zenith-before-after.jpg) · [Landscape map frames](map-liggend.jpg) · [Portrait map frames](map-staand.jpg)

## Review and slow loading

The camp-to-world film now records its own history entry before playback. Browser Back cancels the map film while playing, or returns to the camp after it ends, without pushing a new entry during history traversal. When a reader pauses the live world, manually selecting another group keeps every butterfly in that group visible and clickable. Actual browser regressions exercise both cases. The final torch shot holds without repeatedly drawing identical 3D frames while the remaining scene decodes. If readiness times out before the original map texture is decoded, the reader gets the genuine recorded map journey rather than silently losing it.

The delayed-opening test uses the same accelerated proof clock as the normal cinematic test, records the actual source texture/terrain phases (or actual map film), and requires the live world to take over. Its time limit is unchanged; this is a software-renderer correctness test, not a physical device timing measurement.

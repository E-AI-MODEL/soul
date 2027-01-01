# The SOUL reading route

Preview candidate, separate from the living world. The existing six supplied scenic illustrations are retained. The copy is a description of the image, not invented dialogue, chronology or book text. No original character design sheet is served.

## Interaction

A flexible sheet leaves the reader's view, rather than a rigid rectangle rotating out of sight. During the turn, 32–64 narrow planes form one continuous bent leaf. Their midpoints integrate along a strip curve in x/z; neighbours share the same edges. Perspective-project each panel and rasterize the visible sheet as a single temporary transparent canvas, resolving the depth owner of each output column. One continuous texture sample per pixel removes anti-aliased polygon seams and browser-dependent CSS backface stacking. The old illustration is sampled as one contained print. The reverse side is warm paper, with shading dependent on curvature and a moving shadow on the next leaf. The image underneath is loaded before the animation starts. At rest there is no animated geometry or continuous rendering.

The book is a distinct reader route. Artwork is kept uncropped, with physical paper edges and a readable adjacent/stacked page. Controls are 48 px high; keyboard arrows, tap/click and horizontal pointer swipes share one queue. Multiple requests during a turn update the desired position, not overlapping sheets. A stale queued turn is cancelled before animation; the committed page and copy change together when the current leaf settles. Vertical gestures and taps on the artwork do not turn. Reduced-motion mode skips the leaf; resizing or hiding the page settles an active turn.

## Verification

- Static build/link/asset validation succeeds; all pre-existing non-book HTML documents remain byte-identical. Two book-only assets are added.
- Ten Node tests cover the six illustrations, queue/order/bounds/error reset, obsolete input, physical leaf continuity over 21 sampled positions, mirroring, image fit and swipe filtering.
- Browser acceptance workflow runs Chromium and WebKit at 1366×900 and 390×844, plus reduced motion at 390×844, and preserves actual start/turn/settled/end screenshots plus two exact in-animation canvas captures with the visible next image beneath. Checks controls, key input, rapid queued input, real pointer movement, boundaries, image fit, no overflow and clean leaf teardown.
- Local Chromium executable and Playwright's browser binaries are unavailable in the build environment. The initial CSS-strip candidate passed six interaction scenarios but visual review of actual WebKit frames revealed seams and a blank-looking sheet; a long title also displaced the facing pages. An intermediate triangle-based canvas corrected layout but still showed thin texture seams on Chromium. This revision uses one continuous per-column depth-resolved raster and equal facing-page alignment. Its own exact-head engine tests and image review remain mandatory; do not infer them from the earlier green run. Physical iPhone Safari/touch hardware and extended performance are not established. Do not publish this candidate without reviewing it.

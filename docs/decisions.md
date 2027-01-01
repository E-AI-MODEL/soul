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

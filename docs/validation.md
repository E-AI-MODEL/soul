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

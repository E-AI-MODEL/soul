# SOUL Modelatelier

## Actual browser preview

![Mobile comparison](phone-review.jpg)

![Desktop comparison](desktop-review.jpg)

Both screenshots are real Chromium frames of the unapproved CPU mesh, not generated concept art.

## Review

Research review only; never offered as the reader-facing world. Four original references are embedded byte-for-byte after manifest SHA-256 verification. The local Otis crop is made by the existing build pipeline. The actual generated GLB, when supplied, is embedded in the resulting standalone HTML. Additional uncompressed embedded GLBs may be selected locally. No upload or internet calls; no user data leaves the browser.

On phone: compare side-by-side, tap Groot model for the larger view, drag to rotate, pinch to zoom, switch the original source or open a new GLB. The button views are relative to the selected axis; they are not claims of automatically calibrated poses. On desktop: two larger panes. The current Otis model fails visual identity; never represent it as a finished character.

Build after running the existing CPU pipeline:
```sh
cd research/hf-image-to-3d/modelatelier
npm ci --ignore-scripts --no-audit --no-fund
node build.mjs ../../../references /path/to/otis-triposr-baseline.glb modelatelier.html /path/to/otis-front-original-crop.png
```
The research workflow now produces modelatelier.html in its artifact. Open in a JavaScript-capable browser; iOS file-preview may not execute scripts, so physical mobile operation is not claimed. Source/build are not part of dist or production.

Local browser check: Chromium 131 software render, desktop 1280×845 and emulated touch 390×844; embedded actual 128³ candidate (28,004 triangles), actual imported 256³ candidate (115,636). Checked side-by-side source, angle change, genuine emulated touch rotation, large-model toggle, source selection, valid/invalid GLB, zero HTTP requests and no horizontal overflow. Test:
```sh
CHROMIUM_BIN=/path/to/chrome python test_review.py modelatelier.html /path/to/256.glb 28.004 115.636
```
No device-performance claim. Standard Three.js r180, pinned npm lock, MIT notice embedded. No Draco/Meshopt/KTX2 in this review-only viewer; accepts self-contained uncompressed GLB under 36 MB and 600k triangles. The viewer is not a substitute for source-fidelity review, native rendering or mobile deployment testing.

# Render the same world with less work

The reader-facing release is separate; this candidate changes the rendering path only. High-quality geometry, materials, texture maps, lighting and original starting resolution remain. Adaptive quality reductions are triggered by measured slowness and restored after three consecutive fast windows; no quality increase during motion. The existing very-slow fallback remains. An explicit `?fps=1` URL shows local frame cadence and buffer size without telemetry or a default UI overlay.

## Measurements
![Same-detail render comparison](same-detail.jpg)

At 390×844, matched camp and Borealis renders using 2× MSAA on local **SwiftShader software rendering**: median synchronized render + readback fell from 839.7 to 765.0 ms (8.9% lower time), and from 519.2 to 457.5 ms (11.9% lower time). These numbers are not a physical iPhone framerate. No model or texture was reduced. Across those 2 static frames and 11 transition/destination frames, max channel difference was 1/255; more than 99.88% of pixels were identical in every frame. The scenes, the map emergence, and the flashlight turning towards the camera were rendered from the actual runtime.

Desktop 1280×800 CSS, full original DPR 1.5, 4× MSAA, 2,304,000 pixels: baseline median 7,495 ms and subsequent baseline median 8,773 ms; optimized median 7,829 ms. Variation is too high to establish a same-quality desktop speed win yet. A separately tested lower-resolution option uses 1,600,000 pixels and median 5,715 ms, but this is **not the default** and is an adaptive mitigation only. Real Mac/iPhone GPU measurements are outstanding.

Raw measurements: [measurements.json](measurements.json). Synchronized readback measures renderer work in this deliberately slow software configuration, not actual user-visible 60Hz cadence.

## What changed

- Skip mathematical haze, camp-light and glade calculations when their original contribution is exactly zero; skip redundant map sampling when a surface has fully emerged.
- Do not render the sun-ray pass when its contribution is zero. Keep all visible effects.
- Cache screen-space butterfly coordinates until camera, focus, place or viewport changes. The wings still animate in the shader. Remove forced layout reads for permanently hidden text labels.
- Reuse existing render targets on identical dimensions; do not rebuild camera paths during adaptive resize.
- Adaptive resolution reacts to sustained timing, not one poor frame. Four direct policy tests cover original high-quality startup, fallback and hysteresis.

The full prior browser and cinematic gates must still pass before publication.

A second actual idle instrumented five-frame software-WebGL probe recorded 5 layout reads, 5 cue updates and 5 wing instance uploads before, versus 0/0/0 after when the viewpoint remained still. No errors. Fixed scene and effects remain; this is operation-count evidence and not a phone FPS claim. The owner targets 60 fps on modern iPhones and 100+ on powerful desktops with appropriate display/browser cadence; neither can be established on this software GPU. No deliberate frame cap is added.

# Stoffel — reference-sculpt research (v1)

**Research only. Visual identity gate: NOT PASSED.** This is an independently modeled, rigged 3D pilot, not the approved SOUL character and not a production asset. The website and original source illustration bytes are unchanged. The owner wants the illustration itself in 3D; the native comparison still shows an overly round face/eyes, a too-horizontal and wide front shell rim, and legs that are too straight. A v2 correction follows those concrete differences. Do not publish this v1 model.

## Evidence

- [Front source compared with native 3D render](front-source-comparison.jpg) · [native-resolution front render](front-render.jpg)
- [Side source compared with native 3D render](side-source-comparison.jpg) · [native-resolution side render](side-render.jpg)
- [Geometry and rig](geometry.json) · [landmarks and source hashes](landmarks.json)

The reference crops are upsampled to comparable subject size; no retouching or downscaling of the rendered crop to hide defects. The original owner reference sheet is outside `dist` and is not embedded in geometry. The Cycles output is actual independent 3D from Blender 4.3.2 at 1024×1024, 96 samples, AgX, soft area lighting and no metallic surfaces. This Blender build lacks OIDN so no denoiser is claimed. The sculpt is procedural with actual eye and mouth cavities, one fused connected skin, closed carapace, concentric physical motifs and real limb/tail/head armature. No projected image geometry or reference image textures.

The skin has 77,823 vertices in **one connected component**, zero boundary/nonmanifold edges; the shell has 10,562 vertices and zero boundary/nonmanifold edges. Four feet each have three toes, one sun and exactly eight planetary medallions. The rig pose moved 33,525 skin vertices by more than 0.01 model units and moved its attached toe/iris geometry. These are geometry checks, not a likeness certificate.

Manual reference landmarks (approximate ±5 px) compared with projected model geometry: front width/height +10.8%; head width/height +4.4%/+3.5%; eye-center spacing/head width +7.1%; side width/height −8.7%; shell width relative to subject −3.8%; shell-crown gap −8.5%. The owner's separately drawn viewpoints are stylized rather than calibrated photography, so these discrepancies are indicative; same-view visual comparison is the actual gate.

## Reproduction

Run Blender on the canonical script; the output is a genuine editable compressed `.blend` plus neutral/posed renders and measured JSON.

```sh
STOFFEL_OUT=/tmp/stoffel-high STOFFEL_REFERENCE_DIR="$PWD/references" \
STOFFEL_RES=1024 STOFFEL_SAMPLES=96 STOFFEL_VIEWS=front,side,quarter,top,pose \
blender -b -t 7 --python research/stoffel-reference-sculpt/v1/build_stoffel.py
```

The separate experimental LOD process retains the high model, decimates surfaces with actual silhouette constraints, UV-unwraps four primary surfaces and bakes sRGB basecolor and linear normal/roughness/AO. Smaller geometric motifs and eyes retain solid or vertex-color PBR. This is **decimation**, not hand retopology. `build_lod.py` is a prototype, and its final measured low output and comparison are recorded only once actually generated. No source identity or browser release is implied by LOD silhouette preservation.

```sh
STOFFEL_LOD_OUT=/tmp/stoffel-low blender -b /tmp/stoffel-high/stoffel-pilot.blend \
  -t 3 --python research/stoffel-reference-sculpt/v1/build_lod.py
```

Follow the BlueprintEAI workflow of measuring source features before modeling, rendering from matching views, and iterating visibly. No architectural geometry, external generator, sound, or source asset was copied into the character. Current discrepancies are the reason this remains a research branch, not a PR for main.

## Completed 3D and hybrid LOD evidence (v1, rejected)

- [Genuine rotated view](quarter-render.jpg), [top view with exactly eight planets](top-render.jpg), [deformed pose](pose-render.jpg), [group illustration comparison](group-quarter-comparison.jpg).
- [High/low native image comparison](high-low-comparison.jpg), [LOD geometry report](lod-report.json), [measured image/export report](image-comparison.json), [evaluation script](evaluate_lod.py).

All 16 primary PBR maps were generated in Blender. Actual exported GLB: 8,000,896 bytes, 29,131 triangles vs 337,920 high, one skinned primitive with joint/weight attributes, 12 embedded images, four materials with basecolor/normal/metalrough/occlusion maps, 18/18 nonmetallic materials, no external image URIs. The glTF exporter packs roughness and AO maps, hence 12 embedded images from 16 baked source maps. No browser decoder or mobile performance has been established.

Silhouette IoU is 0.99852, but masked beauty SSIM only 0.852 overall, 0.790 near eye and 0.736 far eye. **The low mesh is rejected:** generic decimation mangled pupil caps, flattened embossed medallions into visibly faceted shapes, and introduced light shading artifacts on limbs. High silhouette score must never substitute for feature-level visual acceptance. Regular radial resampling instead of generic collapse is the next LOD experiment. This v1 is not an asset for the site.

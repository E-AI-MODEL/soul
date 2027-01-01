# SOUL · Otis source-faithful sculpt pilot (research only)

The exact owner-supplied Otis anatomy reference is the authority, not the earlier v2 mesh. Its SHA-256 is `41ec9adfa80027a0b9ae3eb2a0511be1fc42cc36cf7822a97d9d7037b564b9c4`. No original is edited, copied into web dist, or replaced. No commercial or external character asset. No publication.

## Goal and scope

Reconstruct the friendly young upright Otis, stone in both paws, from the approved front pose: head/eye/muzzle expression, small ears and short whiskers, cream chest and muzzle, brown soft fur, five digits per paw, long powerful tapering tail and textured grey stone. The owner side view is quadrupedal; do not pretend a rotated upright pose is that quadrupedal pose. Same-angle silhouette/likeness/pose is the primary pass/fail, followed by a rotated real 3D view and an articulated change. No numerical count certifies likeness. Source sheet coordinates, exact pixel swatch samples, and manual landmarks are in `reference-metrics.json`. The unmodified owner story portrait is a secondary mood/morphology reference.

## Geometry and look development

`blender_otis.py` creates a lofted anatomical trunk/neck/head and curved tapering anatomical limbs, digits and tail. A voxel sculpt remesh merges the overlapping input surfaces into **one continuous closed skin**, then smooths the topology. Eyes and the stone are separate anatomical meshes; fur is real tapered short strand mesh with deformable weights, with soft anisotropic matte shading, not a primitive pile, not a planar projection. Source palette is applied by continuous vertex color masks. Grey pebble is irregular and speckled, matte and held by the paws. Eye surface has actual curved radial warm iris, glossy controlled glints and fine lids; no giant white floating eye discs are intentional. The explicit armature and normalized influence weights allow the head, spine, limbs and tapered tail to move. The pose check compares evaluated skin vertices before/after real deformation.

Source comparison uses a real Cycles front camera and independently rotated 3-quarter/back camera, 960 × 960 pixels, 48 samples, denoising, warm diffuse ambient/area light, natural contact shadows and matte surfaces (no metallic toy gloss). `compare_source.py` constructs a research-only contact sheet from exact source crop pixels and actual render pixels, one uniform height alignment and translation only, plus source/render landmark residuals and lighting-dependent pixel-color diagnostics. The original source and full unaltered render PNGs remain available for independent visual judgment.

## Evidence gate and known limits

The initial in-memory Blender 4.3.2 topology check succeeded: 61,344 vertices, 61,342 faces, one connected component, zero nonmanifold edges, 22 bones, 8,800 actual short strands, and 39,906 vertices moved in an articulated head/tail check. These are geometry checks, **not visual acceptance or identity claims**. A first actual render may still be visibly wrong. Do not approve until front source-to-render comparison (pose, eyes/muzzle/stone, fur, proportions), independently rotated render, source-bound material review and actual rig motion all pass. Report residuals/visual mismatches rather than hide them. The side pose, expressive facial rig, physically accurate fur grooming, web performance and glTF material transfer remain separate research gates; Blender-looking material cannot be assumed identical in browser.

Run from repository root with Blender 4.3.2:
```sh
blender -b --factory-startup --python-exit-code 1 --python research/otis/blender_otis.py
python research/otis/compare_source.py
```
The workflow saves PNGs, a source comparison sheet, landmark overlay/metrics, the Blender scene and an experimental actual skinned GLB in a research-only artifact. Neither `source/public/` nor the deployment pipeline changes. No merge or publish.


## Iteration 2 — reject v1 visually, correct before optimization

The first contact sheet failed the human likeness gate. In particular neon-green ear, eyelid, nose, mouth and whisker materials came from a hex decoder that skipped the first nibble when called without a hash prefix; both hex forms are now regression-asserted. Rebuild the eye surface with a smaller and more recessed globe, warm darker iris and stronger upper lid; broaden the sitting haunches and the real curved tail, reduce shoulder width, improve cheek pads and brown grasping paws, add irregular speckled contact pebble material, and increase the directional groom. The resulting in-memory geometry check still passes; actual visual re-evaluation is mandatory. Neither version is approved.

After visual likeness is accepted, retain high-poly as canonical; retopology/UV baking then target about 20–30k triangles as an initial benchmark, not a budget guarantee. Preserve eye and muzzle silhouettes and tail articulation. Bake base color in sRGB and normal, roughness and AO as linear data; near LOD needs actual groom or thin hair cards at the silhouette, distant LOD may use baked normals. Test same-angle and rotated appearance with the actual browser/CSP/decoder and frame time before acceptance. GLB from this branch is a research payload only; previous exporter failed to preserve authored vertex-color material, so do not equate render quality with browser quality.

# Uliya and Lio — 3D research

![Uliya: exact source, real mesh, color projection and independent rotated views](uliya-repo.jpg)

![Lio: exact source, real mesh, color projection and independent rotated views](lio-repo.jpg)

Two actual single-image reconstructions at native 256³, using the already pinned TripoSR weights. No external reference upload, no paid generator. Uliya (75,582 vertices / 150,924 triangles, nine components) and Lio (60,013 vertices / 119,816 triangles, six components) are real volumetric meshes. Neither is watertight or approved. See the [measured report](report.json). Inference through export was 38.139 and 34.269 seconds respectively on the local CPU; no mobile GPU performance claim.

The source maps are exact front crops verified against the repository manifest. Segmentation removed the background; Lio's crop also contains a small banner leaf, which is manually masked before inference. A residual detached geometry fragment persists near the ear. The native source views differ in pose; side and rear are withheld visual checks, not calibrated multiview input.

A second controlled test, [front texture projection](projection-report.json), uses visible/facing 3D vertices, source RGB converted to linear, with unobserved side/back untouched. It changed color, not geometry: 16,627 and 16,450 vertices have weight >0.5. The color is closer but displaced eye/muzzle detail creates double features; no production adoption. This shows why texture projection on unregistered geometry is not sufficient. The next step is genuine calibrated multi-view/rigged sculpt, not repeated resolution increases or source-facing billboards.

The models are intentionally NOT included in the live site or its distribution. The existing [Modelatelier](../modelatelier/) can open the exported uncompressed GLBs locally. The branch-only CPU workflow builds them as a seven-day artifact, not a deployment. Edit the request string in `build-request.json` on this research branch to trigger a fresh build. The standard runner may use the declared scikit-image adapter rather than the native extension, so its outputs need independent verification.

Reproduce with the pinned local TripoSR cache and the authenticated source checkout:
```sh
SOUL_MODEL_WORK=/path/to/model-cache SOUL_REFERENCES=/path/to/soul/references /path/to/venv/bin/python batch.py
/path/to/venv/bin/python project_front.py
blender -b -t 2 -P render.py
SOUL_VARIANT=source-projection blender -b -t 2 -P render.py
python figures.py
```
For the already completed local run the projection report and actual renders are kept here. UI and scene integration remain gated by source likeness.

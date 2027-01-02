# Image-to-3D: SOUL research adapter

**Research only. Not a website feature; visual gate FAILED.** The original character sheets remain the authority. The model generates a candidate mesh, not a faithful character by definition.

## Actual render examples

![Otis original illustration versus actual TripoSR 3D render](otis-original-vs-mesh.jpg)

![Three independent Blender views of the same mesh](otis-orbit-views.jpg)

These are renders of the actual native 256³ output, not concept art or a mocked result. The front-view drawing is the exact original crop. The source side sheet uses a different pose and therefore cannot be treated as a calibrated side view without registration.

## Tested baseline — Stability AI / TripoSR

Code: [TripoSR](https://github.com/VAST-AI-Research/TripoSR) commit `107cefdc244c39106fa830359024f6a2f1c78871`; model [stabilityai/TripoSR](https://huggingface.co/stabilityai/TripoSR) revision `5b521936b01fbe1890f6f9baed0254ab6351c04a` (MIT). Input was the front view from owner reference `references/otis-reference.jpg` SHA-256 `41ec9adfa80027a0b9ae3eb2a0511be1fc42cc36cf7822a97d9d7037b564b9c4`, exact crop (26,8,355,434), isolated locally with U2NetP and manual tail-mask correction. No image was sent to a generator service. The checkpoint was loaded on CPU with weights_only=True.

128^3 extraction: 14,008 vertices / 28,004 triangles, watertight, 3 disconnected components, 57.16 s from loaded Python imports through exported GLB on two CPU threads. The fallback scikit-image marching cubes was used in this run because the native package was compiling; it is disclosed in the JSON report. GLB was 549 KiB. It is not rigged, not UV baked, and vertex color is not production PBR. Actual orbit renders confirmed volumetric geometry, the stone and recognizable silhouette, but coarse skin/color, face/eye detail and rear anatomy do not meet the reference. **Do not ship.**

## Candidate backends (not executed)

- [Pixal3D](https://github.com/TencentARC/Pixal3D), [weights](https://huggingface.co/TencentARC/Pixal3D): particularly promising because pixels explicitly correspond to surface geometry; official multi-view inference supports several calibrated views. Code and model card indicate MIT; dependency notices apply. CUDA / TRELLIS.2 dependencies, no GPU on our current executor. Reference sheet poses are not all identical — do not assign arbitrary 90-degree camera transforms to unlike poses. Select comparable views or fit camera parameters, then compare withheld source images.
- [TRELLIS.2-4B](https://huggingface.co/microsoft/TRELLIS.2-4B): officially MIT, PBR mesh generation from one image; published hardware requirement >=24 GB NVIDIA, Linux. Candidate for high-detail skin/shell.
- [Stable Fast 3D](https://huggingface.co/stabilityai/stable-fast-3d): outputs UV-unwrapped textured mesh; gating and Stability license must be accepted/reviewed before use.
- [ActionMeshV2](https://huggingface.co/facebook/ActionMeshV2): experimental animation after a character passes identity gate; GPU, separate noncommercial research license, not a production dependency.

## Reproduction (CPU research)

Use a separate working directory; place scripts there. Download the pinned TripoSR source and the pinned model config/checkpoint into `TripoSR-107cefdc244c39106fa830359024f6a2f1c78871/` and `weights/` respectively, verifying the SHA-256 below. Download DINO config only from `facebook/dino-vitb16` revision `f205d5d8e640a89a2b8ef0369670dfc37cc07fc2` as `dino-config.json`; complete model weights are in the TripoSR checkpoint. U2NetP from [rembg release](https://github.com/danielgatis/rembg/releases/tag/v0.0.0) is for local masking only. Python 3.12, CPU Torch 2.6.0, numpy 1.26.4, transformers 4.35.0, huggingface-hub 0.17.3, omegaconf 2.3.0, trimesh 4.0.5, Pillow 11.3.0, einops 0.7.0, imageio, onnxruntime, opencv-python-headless, rembg 2.0.69, scikit-image. Optional native torchmcubes revision `a9ac95aa329957ba646e7bb057f825f5dfa77f38` (MPL-2.0); if not installed, the explicit SciPy-stack fallback in the pilot is used.

```sh
python -c "from PIL import Image; Image.open('/path/to/soul/references/otis-reference.jpg').crop((26,8,355,434)).save('otis-front-original-crop.png')"
python prepare.py
python mask_direct.py
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python pilot.py
blender -b -t 2 -P render_orbit.py
```

SHA-256:
- config.yaml: 74ca708ce086bf68e97709ea6b3d91f14717921c04691e84043f0eb8fcc68e62
- model.ckpt: 429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee
- dino-config.json: b87c0270b97db085fd82cf114a761fd0f62ae7914fbd407c752a2260646b689c
- u2netp.onnx: 309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8
- 128³ candidate GLB: aec3f7b5e97f200e4df31bf3a32c607876567ed1323238e516a163b2c0a7d105

## Integration boundary

SOUL uses approved, versioned GLB assets in its existing 3D renderer, not external inference requests at reader runtime. Before an asset enters the website: compare source front/side/back and rotated views; correct eyes, expression, paw/stone, palette and fur; build rig, bake PBR and inspect actual LOD renders, then test mobile/WebGL performance and fallback. Geometry counts and silhouette overlap alone cannot pass the quality gate. No production files or live website are changed on this branch.

## Native 256³ repeat

The installed native torchmcubes path produced 57,931 vertices and 115,636 triangles (2,315,552-byte GLB, SHA-256 `6f40765cbc6f84b2e5ffa8350f645f9b6a932957ccb8571a0dae753c5430051d`) in 48.067 s from completed imports. It is not watertight and contains 6 components. Eight real smooth-shaded Blender views: face shape and overall silhouette improved relative to the 128³ candidate, but fur is still wood-like, eyes lack the illustrated character's form and gloss, and paws/stone detail is inadequate. The quality gate remains FAILED. These timings are individual observed runs, not a speed ranking.

For this repeat: `TSR_RESOLUTION=256 TSR_SUFFIX=-256 python pilot.py` and `blender -b -t 2 -P render_orbit_256.py`. See [report](pilot-report-256.json).

## Mobile and authoring

- A phone must be able to open the approved asset offline or through SOUL without external model calls, orbit with one finger, pinch to zoom, and return from the scene. The original source fallback remains accessible if WebGL fails. Validate physical iPhone Safari and lower-powered Android devices; WebKitGTK/headless Chromium are not proof of device performance.
- Build/generation is separate from display. A phone-triggered build should run on the controlled CPU/GPU build machine, retain input hashes and outputs, and allow review from the browser before publication. Do not promise running large CUDA models directly on a phone. No such hosted build interface has been deployed as part of this research yet.
- Quality, GPU memory, frame-time and transfer must be measured together. Retain the high-poly master; make browser LODs from it and validate eyes, fur, shell and silhouette independently. An arbitrary triangle limit cannot be the acceptance gate.

### Start a research build from a phone

The branch-only workflow `SOUL image-to-3D research build` uses a standard Ubuntu CPU runner, no paid GPU or secrets, read-only token permissions, pinned image/model files with SHA-256 checks, and uploads an explicitly unapproved candidate as a 7-day artifact. It never deploys to SOUL.

1. Open [build-request.json](build-request.json) in the GitHub mobile browser while signed in as an authorized contributor.
2. Edit the short `request` label (and select either 128 or 256); commit onto **research/hf-image-to-3d**, not main.
3. Open [Actions](https://github.com/E-AI-MODEL/soul/actions), find the build for that commit, and download the research GLB and report when it finishes.

This path deliberately uses a branch-only push trigger so it does not depend on a manual-dispatch workflow merged into main. The first hosted run is now **verified**: [run 53216479613](https://github.com/E-AI-MODEL/soul/actions/runs/53216479613), source commit `eac7fe21e7d90fbb32f5a131193026e54dfcc82a`, [artifact](https://github.com/E-AI-MODEL/soul/actions/runs/53216479613/artifacts/18431527832) available for seven days. The downloaded ZIP SHA-256 matched GitHub's declared digest; all three internal files matched their recorded hashes. The 561,196-byte GLB has valid glTF v2 headers, one mesh and no external buffer URIs. It contains 14,008 vertices / 28,004 triangles, matching local 128³ counts; 3 components and watertight. Input hash matches the local run byte for byte; the output hash differs (no byte-identical result claimed). Observed CPU model initialization through export: 14.169 s, excluding environment setup. This is a working repository-triggered generation path, not a physical phone rendering test. No production assets are included yet.


### Mobile model review

[Modelatelier](modelatelier/README.md) compares each generated GLB with the four exact character references on one screen. Research artifacts now include a standalone HTML viewer, with local import and touch orbit. The current model is explicitly unapproved; this is a review tool, not a deployment.

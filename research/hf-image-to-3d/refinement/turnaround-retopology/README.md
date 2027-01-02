# Otis: same-pose reference and retopology experiment

## Outcome

CurioMesh is useful for production mesh cleanup **after** the character looks right. It is not a character reconstruction model. The real CPU four-view visual-hull reconstruction is not accepted: appearance at intermediate angles contains duplicate projected facial features. Nothing in this directory is a production character.

![Derived pose-consistent turnaround](otis-turnaround-derived.jpg)

The image above is AI-derived supplementary reference art, not an original design sheet or calibrated 3D scan. The original source has an upright front and quadrupedal side. The new sheet uses the same seated pose throughout, but its generated views are still approximate. The original design remains authoritative. Exact derived PNG SHA-256 `53534c5d89eeba50a89e81af7527e23b51df72a0bd6a22f18fa28196c9263abf`; the JPEG here is a visual preview, not byte-identical input.

![Actual projected-hull views, rejected](hull-comparison.jpg)

The CPU reconstruction evaluates 9,354,240 voxels from four derived masks. The exported mesh has 129,260 vertices, 258,516 triangles, one closed component. GLB SHA-256 `742e7e5388272ae4f97e47ccf204f315002aaadd9e39a4918984426e73b750d2`. Actual Blender renders at 0, 45, 90, 180 degrees are shown below the derived reference. The 45-degree rendering shows duplicate eyes and paws; projected texture cannot substitute for correct 3D feature correspondence. No claim of independent measured geometry, rig, PBR quality or mobile readiness.

## CurioMesh 1.1.0, tested locally

[Official release](https://github.com/CurioCrafter/CurioMesh/releases/tag/v1.1.0), Blender 4.3.2 Linux CPU. Official 4.3 extension SHA-256 `24741cb1bbef79f929243cfc17ff4bb65a2082d84902b8c965dfc7e98211a491`; independent install kept outside SOUL source. The tool ran on the existing study's head, not the new hull.

- Original: 34,370 faces; retopology: 8,990 quads, no triangles or n-gons, 73.84% less faces.
- Three runs reached the same face count, 22.7–24 seconds. Final applied copy retains the original object and adds `head_Retopo` with optional two-level Multires.
- Tool-reported shape difference 0.09% and smooth shading difference 0.0%, against the *old mesh*, not the illustration.
- Ten folded-over faces, one flagged spot, verdict CHECK. The report is not a certificate and the output is not approved.
- GPLv3 tool is used as an external offline utility; its code is not vendored into SOUL.

## Source assessment

| Proposal | Decision |
|---|---|
| [CurioMesh](https://github.com/CurioCrafter/CurioMesh) | Adopt as candidate offline cleanup after visual acceptance; actual test above. |
| [ReQuad](https://github.com/mlstr0m/requad) and [AutoRemesher](https://github.com/huxingyi/autoremesher) | Useful alternative retopology; no source-likeness guarantee. Not yet run. |
| [LocalMesh Engine](https://github.com/Quentincls/localmesh-engine/blob/main/docs/INSTALL.md) | Strongest proposed multi-view path for 8 GB NVIDIA VRAM. Requires CUDA extensions and gated DINOv3 access; CPU cloud has no NVIDIA card. No install or output claimed. |
| [Hunyuan3D-2 license](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE) | Excludes EU, UK and South Korea; do not use in NL without appropriate separate rights. |
| [Threefiner](https://github.com/3DTopia/threefiner) and [PaintMeshEditing](https://github.com/Alschain/PaintMeshEditing) | Relevant refinement concepts, but the inspected optimization paths depend on GPU; CPU preview is not GPU optimization. PME has no declared repository license visible in reviewed root; do not copy source without rights. |
| [SPAR3D](https://github.com/Stability-AI/stable-point-aware-3d) | A different promising point-cloud-conditioned, CPU-capable model. Official checkpoint access requires account/terms agreement; present CPU memory feasibility is unverified. |

Next: test a genuine multi-view reconstruction model on appropriate supported hardware, use the same-pose sheet only as supplementary conditioning, compare actual 3D renders against original front and anatomical evidence, then use retopology and texture baking. Reject intermediate-angle duplicated features, incorrect tail, toes, and identity drift. 

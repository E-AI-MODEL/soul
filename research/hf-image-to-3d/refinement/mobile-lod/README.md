# Character LOD and baked-detail experiment

**Status: research only.** An existing experimental Otis V5 is used as a known test asset, not as the approved character. This experiment is independent of the artistic likeness gate and does not change the live SOUL world. The master must be kept. Final device budgets are measured in the full interactive scene, not inferred from triangle counts.

## What was measured

Blender 4.3.2 software CPU (8 threads), exact GLB reopened before rendering; four fixed orthographic views 0°, 45°, 90°, 180°, 384×384; 24 Cycles samples; same lights, distance, exposure and camera framing. Source was Otis V5, SHA-256 `dfc59327064d0be4d7952f043a84a8ba31987fa18a226702e26b54ba744a2443`. Its exported `emissiveFactor` was erroneously untextured white: the Blender vertex-colour emission link had not survived glTF export. A narrow, exact-hash material correction disabled the constant glow; geometry, vertex colours and roughness stayed the same. The resulting PBR baseline is SHA-256 `caa6e5b7f253b831e32325cead29b9dd7f5d431b0a5416ad5f269ef8ac8f5e2a`.

| Asset | Triangles | GLB bytes | Worst of four silhouette IoUs | Mean in-mask RGB absolute error, 0–255 |
|---|---:|---:|---:|---:|
| Neutral PBR master | 279,396 | 8,211,520 | reference | reference |
| Decimation only | 39,997 | 975,520 | 0.999684 | 4.821 |
| Decimation + texture bake | 39,997 | 2,516,448 | 0.999684 | 0.893 |
| Higher-detail + texture bake | 149,998 | 6,007,976 | 0.999976 | 0.801 |

The 40k baked version carries 85.7% fewer triangles and is 69.4% smaller than its PBR master. It retains the fur pattern missed by plain decimation, with an 81.5% lower mean pixel error in these renders. A 150k tier is closer geometrically and can be evaluated near the camera. Neither the 40k nor 150k tier is a claimed phone limit or chosen production default.

![High-poly master, decimation alone, and baked details](bake-comparison.jpg)

![Master, baked 40k and baked 150k](tier-comparison.jpg)

This tests fidelity to a given experimental mesh ONLY. The originating Otis anatomy still needs a better reconstruction. The renders show the remaining side-profile/limb defects. IoU is an alpha-mask overlap, not anatomy or source illustration likeness; pixel error is an image difference on intersecting pixels, not a perceptual metric. Finite render sampling and light-driven shading can affect the measurements. The baked colour atlas is not a fitted geometric normal map; no rig or animation test, real mobile measurement, KTX2/Draco compression or production integration has been performed. The tool refuses animated/rigged inputs. For material/UV-based model outputs use the `character_lod.py` inspection path; the bake script specifically targets static vertex-colour surfaces.

## Reproduction

Use the V5 GLB from the previous feature-registration experiment (not a new generated substitute); exact source hash above.

```sh
python neutralize_otis_v5.py otis-feature-fit-v5-pbr.glb neutral.glb
blender -b -t 8 --python character_lod.py -- neutral.glb raw-lods --budgets 40000 80000
blender -b -t 8 --python bake_vertex_color.py -- neutral.glb baked40 --budget 40000 --texture 1024
blender -b -t 8 --python bake_vertex_color.py -- neutral.glb baked150 --budget 150000 --texture 1024
blender -b -t 8 --python character_lod.py -- neutral.glb comparisons --existing raw-lods/lod-40000.glb baked40/baked.glb
python compare.py comparisons
blender -b -t 8 --python character_lod.py -- neutral.glb tiers --existing baked40/baked.glb baked150/baked.glb
python compare.py tiers
```

The external comparison utility uses Pillow and NumPy. GLB files are deliberately not shipped as release assets. The next step is to use the same fixed-camera gate on independently generated character meshes, then rig only the accepted masters, test animation deformation and load/peak GPU memory/frame time across a representative iPhone and lower-tier devices. The on-device tier choice must preserve detail close to the camera and never interrupt book gestures.

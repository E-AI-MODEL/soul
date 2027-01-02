# SOUL refinement — working experiments, not production

## Lio: quad cage, actual groom, source-bound optical details

![Original, reconstructed and groomed Lio, real Blender renders](lio/lio-groom-comparison.jpg)

The source drawing is still much more expressive. Neither groom is approved. The raw front-view reconstruction was cleaned, voxel-remeshed, smoothed and rebuilt as 7,418 **quad** faces with a Catmull–Clark subdivision level of 1. It removes 56 detached vertices and retains 97.6% silhouette IoU against the *raw candidate* in three fixed cameras (not against the original sheet). The portable base is 59,344 triangles after evaluation. See [measurements](lio/quad-report.json) and [silhouette control](lio/silhouette-report.json).

V2 builds 32,127 actual editable strands and four curved material caps for eyes, nose, mouth (using the exact cleaned source crop), and exports a thinned groom as a test GLB (253,140 triangles, 9 meshes, one embedded source texture, 8,619,288 bytes). Desktop and 390×844 emulated touch Modelatelier import, orbit, file handling, no external HTTP work; not physical phone performance. Visible eye/muzzle alignment, mane, paws and material color are still wrong. Do not ship this character. Blender's local build lacked denoising; the renders used 40 Cycles samples with denoising off.

**Actual open-source reuse:** [threejs-procedural-animals](https://github.com/majidmanzarpour/threejs-procedural-animals/tree/c95ae49346aa8e140a924376cec6cf0073d99512), MIT, downloaded archive SHA-256 `7d0a04f0e1b910f13acc5fb3fe3d1372d73f8c257f8d168afe937a80fe34b82e`. Its independent `furSlope.js` function is copied byte-for-byte as [furSlope.mjs](lio/vendor/coat/furSlope.mjs), with upstream [MIT license](lio/vendor/coat/LICENSE). We ran its fur-length field smoother on the real subdivided Lio: 334 vertices corrected, zero slope violations in the tested edges, no length increase. [Measurement](lio/fur-slope-report.json). Not yet integrated into the rendered groom; full coat material is tightly coupled to the upstream animal's DQS skeleton, not a drop-in for SOUL. No upstream animal meshes/poses were used.

Reproduce from the local or downloaded [duo candidates](../duo/) with `lio-candidate.glb` and `lio-input.png` in the duo directory:

```sh
cd lio
blender -b -t 2 -P quad.py
blender -b -t 3 -P groom-v1.py
blender -b -t 3 -P groom.py
blender -b -t 2 -P silhouette.py
node test-fur-slope.mjs lio-quad.glb
```

The two local .blend masters and GLBs are research outputs, not committed binaries or live builds. The original source SHA and raw model SHA are recorded in the duo report.

## Trees — actual pinned EZ-Tree source in SOUL's Three.js r180

![Two procedural test trees in the actual browser](trees/tree-desktop.jpg)

![Actual emulated phone profile](trees/tree-phone.jpg)

[EZ-Tree](https://github.com/dgreenheck/ez-tree), MIT. The npm package 1.1.0 lacks `generateLODs` despite the current README. The pinned **source** commit `dcf309bd86bd521083d9c70f01f2de45fdc7c457` contains it; archive SHA-256 `4a516c975b199308fa396943a53fe35fd75f021a30222501b4418185bc29268b`. Bundle with **three 0.180.0**, esbuild 0.28.2, two seeded presets, own procedural leaf maps, no downloaded textures. Main scene geometry and original tree assets untouched.

- Oak: 13,806 → 3,962 → 2,294 triangles per level.
- Pine: 19,872 → 5,124 → 2,478.
- Scene: 33,778 near versus 4,872 distant including ground, five draw calls, 85.6% fewer triangles; both camera profiles rendered, no page errors or external HTTP. See [raw report](trees/tree-report.jsonl).
- The trees here are generic proof of the branch/leaf/LOD technique; they do not match SOUL's source silhouettes. Shape the Koningsboom, Spar van Uliya and palms separately. Keep hero landmark trees registered to original illustrations.

From trees directory, fetch the exact MIT source archive and confirm SHA before extracting (the published npm package is intentionally not substituted for this source):

```sh
npm ci --ignore-scripts --no-audit --no-fund
curl -fL https://codeload.github.com/dgreenheck/ez-tree/tar.gz/dcf309bd86bd521083d9c70f01f2de45fdc7c457 -o ez-tree-source.tar.gz
echo '4a516c975b199308fa396943a53fe35fd75f021a30222501b4418185bc29268b  ez-tree-source.tar.gz' | sha256sum -c
tar xzf ez-tree-source.tar.gz
./node_modules/.bin/esbuild tree.js --bundle --format=esm --outfile=tree-bundle.js --minify
python test_tree.py
```

The local test used Chromium 131 at /tmp/chromium in the isolated research environment. Adjust the test browser path for another machine.

## Water — actual Cozywater experiment in WebGL2 (separate r187)

![Sea: actual WebGL2 render, moving foam rings and reflection](water/water-desktop-sea.jpg)

![Lake preset from the same tested renderer](water/water-desktop-lake.jpg)

![Emulated phone: sea](water/water-phone-sea.jpg)

[Cozywater](https://github.com/LeanEntropy/cozywater), MIT, npm 0.4.4, peer three >=0.187 and <0.200. Pinned to three 0.187.0 in a separate prototype. The actual browser rendered animated sea and lake modes, obstacle foam, and reflected highlights; test independently confirmed different frame hashes as time advanced, 41,680 submitted triangles and six draw calls at measurement, no page errors and no external network requests. Desktop and phone profile passed. [Report](water/water-report.jsonl).

This is not a benchmark of hardware frame rates or an integration test in the SOUL world. The preview needs a separate renderer because SOUL currently pins three r180. Do not silently upgrade SOUL or load a second Three runtime in production. Preserve route tests and mobile budget in a separate migration proof, or port the applicable shaders with MIT notice.

```sh
cd water
npm ci --ignore-scripts --no-audit --no-fund
./node_modules/.bin/esbuild water.js --bundle --format=esm --outfile=water-bundle.js --minify
python test_water.py
```

## Next candidates and adoption decisions

| Source | License / version | Useful parts | Decision |
|---|---|---|---|
| [GroomLab](https://github.com/thekesslereffect/groomlab) / [fur & feather docs](https://www.getgroomlab.com/docs/fur-and-feathers) | Apache-2.0 core; Blender extension GPL-3.0-or-later, Blender 5.2 Windows beta | combed flow, short fur, layered contour and flight feathers, baked cards | Excellent for authoring; current Linux Blender 4.3 is not compatible with packaged extension. CLI/source build investigation required; not yet executed. |
| [AnyHair](https://github.com/baitouwuya/any-hair) | Apache-2.0, Blender 5.3 add-on/CLI | volumetric curves and groom cards from sculpted hair regions | Separate authoring trial; no replacement for correctly sculpted face or mane. |
| [threejs-procedural-animals](https://github.com/majidmanzarpour/threejs-procedural-animals) | MIT, three >=0.160 | fur slope (tested), shell / fins shading, curved feather cards, rig math | Reuse isolated verified parts; do not generate a generic lion/owl. |
| [Vegetation](https://github.com/yomotsu/vegetation) | MIT, three >=0.170 | seeded plants, firs, grass, rocks, worker/LOD/impostors | Compatible peer requirement; trial next, not yet tested. |
| [WaterThreeJS](https://github.com/achrefelouafi/WaterThreeJS) | MIT, three r185 | sea depth coloration, Gerstner waves, contact foam, refraction | Useful shader study; heavier pipeline and version mismatch, defer. |
| [SeedOcean](https://github.com/reed-soul/SeedOcean) | MIT, three >=0.184, alpha | wave cascade, foamy coast, stylized presets | Compare only after simpler water works. |
| [three-waterworks](https://github.com/voyager-so/three-waterworks) | MIT/Apache-2.0 in package metadata; r188 | river rapids and waterfalls | Separate prototype; verify both license files and runtime tradeoffs before transfer. |

**Scope:** all examples are research, separate from the reader-facing site and Claude's in-progress world. No new external assets transferred to the site, no world replacement, no main merge/deploy. The acceptance gate remains the original SOUL reference artwork, a real 3D interaction and tested mobile performance.

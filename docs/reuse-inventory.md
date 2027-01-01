# Proven reusable engineering

Inspect the actual implementation, not just repository names. Reuse algorithms and contracts only after checking licences and the current source; do not copy the earlier visual style.

| Source | Relevant implementation | Adaptation for SOUL |
| --- | --- | --- |
| [BlueprintEAI courtyard film](https://github.com/E-AI-MODEL/blueprintEAI/blob/main/houses/courtyard/film.py) | px2w, smoother/pchip, catmull, Path.at arc-length, ease_io, dive_view/cam_at, pop/key_flash | Map registration, continuous camera speed, object-tagged stage reveal. The original film is offline Blender, not a browser renderer. |
| [BlueprintEAI terrain](https://github.com/E-AI-MODEL/blueprintEAI/blob/main/houses/courtyard/build.py) | heightfield, site_z/terrain/ridge_layer, ground_mat/moss_mat/fog_mat/water_mat | Adaptive scene mesh, seeded location-dependent geometry and materials. |
| [BlueprintEAI asset toolkit](https://github.com/E-AI-MODEL/blueprintEAI/blob/main/kit/bkit.py) | tex_maps/textured, model_src/model_variants/_instance/place_variant/recolor_leaves, sstep/fbm | Source-aware texture pipeline, real vegetation/rock variants, low-detail versions. Audit each third-party asset's rights. |
| [House of Talents 3D](https://github.com/E-AI-MODEL/website/blob/main/houseoftalents/3d/index.html) | applyCam/sphFrom/flyTo/easeIO, Raycaster/pickAt/handleClick, animate | Camera interrupt on drag/touch, raycast actual visible object rather than screen pins. No dashboard/menu copying. |
| [Anatomiespiegel renderer](https://github.com/E-AI-MODEL/website/blob/main/content/anatomie/labs/anatomiespiegel/body.mjs) | createBody/load/need, GLTFLoader/DRACOLoader worker limit, loading/ready/error lifecycle | Load visible scene layers, limit decompression workers, dispose other zones. Use pinned dependencies. |
| [Melkwegatlas](https://github.com/E-AI-MODEL/website/blob/main/tools/science-observatory/labs/melkweg/index.html) | randgen/initStars, project, drawDust/drawStars/drawGalacticCore, camSet/tick | Seeded stars, camera motion and render budgets for later child-friendly galaxy. Canvas projection alone is not the final world model. |
| SOUL prior work | source/public/assets/site.js; research/v2/objects.js; research/v2/scenes.js | Preserve pointer/swipe and queued page-turn mechanics; maintain testing of start/hold/return; reject primitive meshes and fixed percentage-pins. |

For a browser-native engine, Three.js CatmullRomCurve3 (centripetal) with getPointAt/getTangentAt, quaternion interpolation, GLTFLoader/DRACO/KTX2/Meshopt, and InstancedMesh are appropriate candidates. Pin and test a compatible release rather than depend on a moving CDN. Measure surface/device load, panning, independent view angles, transition frames, memory and context restoration.

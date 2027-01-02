# Otis: registered facial surfaces and anatomical relief

Research only, not a released asset. Derived four-view inputs from the previous experiment remain approximate; the original illustration is the authority.

- On the same measured hull (129,260 body vertices; 258,516 triangles; one closed body), shape is rounded using cross-section fitting and Taubin passes. The juvenile head is broadened and neck shortened, guided by the original front's proportions.
- Each eye is mapped once onto its own surface, consisting of 5,281 vertices and 10,440 triangles per eye. The side-view eye graphics are excluded from competing projections. There are two separate physical surfaces, not repeated painted eyes. They remain open patches, not complete eyeballs or a validated rig.
- The arms, thighs, toes, inner ears and muzzle receive shallow measured landmark-based relief (-6.96 to +16.33 approximate projected pixels). These are not observations of real 3D anatomy.
- Actual views at 0, 30, 45, 60, 90, 135, 180 and 270 degrees, plus 45/90/135 neutral clay views were rendered. The 45-degree texture duplication was fixed; side-eye foreshortening, muzzle depth, fused limb volumes and material seams remain unacceptable.
- The PBR GLB is 7.9 MB (SHA-256 `dfc59327064d0be4d7952f043a84a8ba31987fa18a226702e26b54ba744a2443`). It is not mobile-optimized, rigged, or published.

![Actual render and clay comparison](comparison.jpg)

## Local Blender handoff

The standalone, packed SOUL Otis workbench has three scenes: original/derived reference plates, textured model, and clay render of the same model. Five camera timeline markers cover front, 45°, right, rear, left. The compressed Blender file was reopened and rendered in Blender 4.3.2; all three source images are packed. SHA-256 `ec8c0fab876aab2e8ae41321d5b2a0b1ea1d4b1d444c70c7d77cc70953fe038f`. It was delivered to the owner, not added as a heavy production binary. The local Blender 5.3.1 installation and Apple Silicon/Metal runtime have not been independently tested; local GPU suitability depends on actual chip and RAM. No script runs automatically on open.

The next substantial geometry improvement should use source-consistent image-to-3D inference or manual sculpting of truly separate limb and facial volumes, then CurioMesh and UV/normal baking, not simply more projected pixels.

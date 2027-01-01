# From illustrations to a living world

The owner added four references: a panoramic landscape, a vertical portrait of the four friends, four contrasting landscapes and a horizontal group scene. These change the art direction: rich depth, warm lighting, expressive eyes, dense but carefully composed vegetation, distant mountains, inviting water and visible atmosphere. They do not prescribe a page layout.

## Visual identity is a release gate

The owner clarified that the originals are ground truth, not a loose mood board. Use the actual original map for the opening; register the genuine 3D scene so the corresponding view retains the source silhouette, landmarks, palette, materials, proportions and painterly lighting. Match the precise character designs in the four sheets and story scenes. Use same-view source/render comparisons, detail crops, normalized landmark error where measurable, colour/contrast evidence and independent camera views. Preserve identity even while the viewer changes perspective; do not make a false promise of identical pixels from every angle. See the non-negotiable visual identity section of [AGENTS.md](../AGENTS.md).

## Explore three different experiences

| Experience | What a child does | Strength | Risk |
| --- | --- | --- | --- |
| The living illustrated world | The flat map becomes terrain; move towards a waterfall and meet Otis | A continuous geographical journey, true physical depth | Hard terrain, materials and mobile performance |
| The magical picture book | Turn pages, open one scene into a diorama, return to the book | Natural entry for young children, readable at rest | Repeating the same pop-up reduces surprise |
| The four friends | Meet a lifelike character, investigate its distinctive detail, enter the character world | Immediate emotional connection, strong tactile interaction | Loses the sense of geography if disconnected |

Choose the living illustrated world for the first proof. Retain the interactive book as a separate pathway; character discovery belongs naturally inside a scene. Do NOT build three competing menus or arbitrary card grids. The new panoramic and four-landscape images set visual quality, not depth maps to tilt. The friend portraits supplement the existing individual character sheets.

## Build in order

1. **Art and spatial proof:** map registration, source-derived regions, terrain mesh, independent landscape elements, physically plausible material response, occlusion, scene lighting, camera approach. Build with genuine geometry; prove it with detached camera views.
2. **One place, one encounter:** Kamp Otterstroom as a detailed arrival scene, recognizable Otis model and expressive movement. Touch/orbit, return to the world, camera transitions. Compare review frames against reference illustrations.
3. **Design the interface around what is actually working:** direct exploration, one clear starting action, quiet controls; map/world, friends and book paths; mobile thumb reach, visual continuity, no developer terminology. Retain plain text and alternatives.
4. **Expand only after passing the visual slice:** Stoffel and his shell, planetary system and Milky Way, Uliya and Lio, wider locations, book interactions.
5. Check on real Chromium and Safari/WebKit (ideally a physical phone), measure frame times/assets, record browser evidence and limitations. Deploy a preview of the exact distribution; compare, then publish. Avoid the rejected sphere-only animals, tilted map and repetitive dashboard UI.

## First implementation admission

A first slice is a candidate until it has actual frames at map, emergence, approach and arrival; independent geometry views; character face and side/rear evidence; responsive navigation and return; and a clear mobile performance report. A rendering smoke test, visual sketch or CSS transition is not evidence that the final animation works.

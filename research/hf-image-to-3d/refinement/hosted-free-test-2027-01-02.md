# Hosted image-to-3D feasibility — 2027-01-02

**Outcome: no downloadable model qualified. €0 spent. Production assets unchanged.**

Both experiments used the original public Otis illustration, front crop (329 × 426, source rectangle x=26..355, y=8..434). SHA-256 of input PNG: `1535a55eed322a0f80ef07323b1634f448de706bd4bc350e20853cd4dff9e30f`. The standing front, quadrupedal side and rear on the source sheet are not calibrated views of one identical pose. Do not mix them as if they were.

| Service | Actual result |
|---|---|
| [Microsoft TRELLIS.2](https://huggingface.co/spaces/microsoft/TRELLIS.2) | Authenticated preprocessing completed; output SHA-256 `15986434d4450a47fd70a052eb5b48fb2754b2724194499732067a45c4d04f98`. Generation at 1024, seed 0, rejected because requested GPU duration was 360 seconds (free limit). |
| [ifire/Pixal3D](https://huggingface.co/spaces/ifire/Pixal3D) | Single front view, 1024, seed 0. GPU processing completed far enough for the Gradio client to try downloading a rendered normal-map frame. Download returned HTTP 403 (Forbidden); no GLB or independent visual result recovered. A retry disabling automatic preview downloads was rejected: 270 seconds requested, 216 seconds remaining, reset in approximately 24 hours. |

The free account used a temporary fine-grained token granting no private repository, inference-provider, job, organization, write or billing privileges. The token was verified revoked after the tests; existing tokens were not changed. No paid GPU task or subscription was initiated.

## Next technical route

- A single-view result is a baseline, not anatomically authoritative. Compare front/profile/rear, face and muzzle proportions, base colors, limb topology, tapered tail, and recognizability against the original. Only compare actual model renders.
- Pixal3D supports multi-view conditioning with coherent camera poses. Acquire a consistent turnaround before multi-view conditioning, rather than treating disparate source poses as measurements.
- The free hosted demos have hard GPU duration and file-export limits. A usable route must return actual GLB within those limits or run the licensed model on suitable authorized hardware. More procedural primitives, interpolated vertices or front-view texture projection alone are not a successful replacement.
- No production release without verified 3D geometry, materials, rigging and mobile browser performance.

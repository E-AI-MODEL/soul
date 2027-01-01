# Reader shell visual review

Owner-supplied reference files are the identity ground truth. These three art-first directions were composed and visually reviewed at 1000 × 440 before implementation:

| Direction | Result |
| --- | --- |
| Landscape portal | Geography is beautiful but the four friends are missing from the first emotional encounter. Retained as the next editorial section. |
| Friends' journey | Clear purpose and one obvious action, with the entire group and source composition visible. Chosen. |
| Illustrated book opening | Warm and engaging but book framing on the home page falsely makes all routes look like a book. Retained only as a visual reference for the opening. |

The home page uses the original group scene horizontally and the supplied vertical composition on phones. No geometric approximation or false 3D. A second section introduces the landscape, and a third links to the existing book. All navigation remains direct and works without JS. Asset derivatives preserve the original frame and colour; resizing and lossy WebP compression only. Original reference hashes and derived dimensions/hashes are in this document's companion JSON. Artwork supplied and authorized by SOUL's owner; retain source identity and provenance.

The optional first-visit opening shows original art with a soft moving beam, not a percent-complete meter or an artificial minimum duration. It dismisses on eager hero load / error, Escape, skip, or bounded timeout; repeat visits and reduced-motion readers bypass it. The `soul:ready` readiness event is a seam for a real scene renderer; this branch does not claim the 3D world is present or alter the renderer. Browser checks use Chromium desktop and WebKit phone, screenshots as a workflow artifact, existing map/book navigation and failure/reduced-motion/no-script paths.

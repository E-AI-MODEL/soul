# The map comes to life

The first live 3D visit now moves from the flashlight to the physical, original map and into the landscape. The reader can skip the ceremony, use the normal map route independently, or request reduced motion. The existing book and the rest of the world are unchanged.

![The source map, registered perspective and actual terrain growth, wide](soul-map-final-wide-contact.jpg)

![The same scene at portrait aspect](soul-map-final-portrait-contact.jpg)

These are fixed samples of the real WebGL geometry, not an edited storyboard or screenshots of a fake tilt. The physical map is briefly kept clear of nearby instanced plants; plants return for the rising terrain. The source painting, scene terrain, landmarks, and shader projection are shared. If loading the original map fails or stalls, the reader enters the camp instead of viewing a blank or fake rise. A device without usable WebGL still has the real, prerendered 3D flashlight film and the accessible picture-world navigation.

## Optical axis

![Four frames from the newly rendered portrait fallback film](centered-torch-portrait.jpg)

The previous camera could turn abruptly near the lamp. The revised path approaches, briefly centers on the bright light, then passes beneath it while the light dims. In direct samples of the actual Three.js camera model, the projected lamp center was approximately (0,0) in normalized device coordinates between 4.9 and 6.6 s on portrait and wide aspect ratios. The largest sampled angular velocity at 0.05 s intervals between 6.4 and 8.2 s fell from about 290 to under 16 degrees/s. This is a geometric test, not a physical-device framerate benchmark. The live rendering and both sizes/formats of the genuine 3D fallback are generated from the same corrected camera path.

The automated entrance browser test checks the optical center, gaze motion, visible map source, natural terrain rise, skip, missing files, back navigation, and reduced motion. Full Chromium/WebKit CI and the exact preview are required before production.

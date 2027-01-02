# Het licht dat we deelden

A new, short companion adventure for SOUL, written from the supplied picture book illustrations and original series description at the owner's express request. It is not a transcription of an unpublished original book. The six previous source illustrations are retained unaltered in composition, and the original four-friends landscape closes the seventh story spread. No new character designs or invented visual assets are presented as approved illustrations.

![Real Chromium book frames: first spread, curved page, final phone spread](book-browser.jpg)

Full book: leather edges, paper stack, spine, printed serif type, physical outer page corners instead of visible navigation buttons, no site header/footer, and a close path to the world. The physical page curl remains, complete with its front and reverse texture. Swipes, corner taps, keyboard arrows and reduced-motion behavior all remain functional. Small phone layouts permit vertical reading; no horizontal overflow or cropped text.

Local Chromium: seven spreads inspected at 1280×800, 390×844 and 320×568; unique original images, no clipped text, keyboard and corner interactions passed. Physical drag, change-of-mind, reversal, cancellation, resize, visibility and actual emulated touch were checked on desktop/phone. Median 16.6 ms between observed page-turn updates (39 updates) in both local Chromium viewports. This is **book animation cadence measured in the cloud**, not a device-wide 3D GPU performance claim. Full WebKit CI remains mandatory.

In the 3D world captions have a discrete dismiss control, with focus restored to the scene and a new caption when visiting another place. The first-visit intro waits for actual asset loading instead of automatically starting a film after 2.8 seconds. The film is still a genuine prerendered 3D fallback, not an interactive world, and if autoplay is blocked a direct tap can start it. The earlier film uses the previous camera path; the live scene's camera has a more pronounced initial approach. No assumption is made of actual iPhone/Mac performance.

![Actual live-scene render frames in a software WebGL phone-sized test](intro-frames.jpg)

[Camera/torch metrics](intro-metrics.json): the torch first looks elsewhere, then aligns with the camera at 5.6 and 6.6 seconds as measured by direction dot product, and daylight takes over by 7.8 seconds. The 22% early path component replaces 10%, making the perspective movement evident sooner. The rendered fallback film keeps the prior path and is not represented as the new live sequence. Chromium intentionally delayed source loading, simulated rejected autoplay, recovered on tap, and verified caption dismissal and subsequent world navigation.

The subsequent [centered entrance and original map emergence](../opening-tour/README.md) supersedes the earlier entrance path and fallback film described above.

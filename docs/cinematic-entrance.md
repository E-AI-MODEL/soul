# SOUL first-visit cinematic entrance (v2)

> Superseded: the entrance now takes place inside the 3D world, see [world3d.md](world3d.md). This page describes the earlier one.

A narrative entrance, not a loader. On a new browser session (or the first visit after installing this version), the ordinary homepage is briefly covered by the exact supplied four-friends artwork. The original source frames are never cropped or reconstructed. The scene persists as the home experience after the reveal: there is no editorial page, card layout or full-site navigation chrome underneath. Three direct route entrances float at the quiet lower edge of the source scene, and keyboard navigation remains native. The scene surface is a distinct `#soul-world-surface` layer; the navigation is an independent sibling. A Canvas 2D composite adds a dark forest atmosphere, a sweeping soft cone with a bright elliptical pool and very small warm atmospheric motes. The pool widens toward the viewer and reveals the artwork. No lightning, white flash, artificial percentages, logo countdown, audio or tracking. The intended duration is 2100 ms plus a 220 ms fade (deadline capped at 2145 ms plus fade); a click/tap or Escape ends it at once. Returning in the same session, reduced motion, unavailable canvas, failed source art, or a backgrounded tab exits safely. No external dependencies.

Art comes from the same existing responsive source as the home page: the owner-provided horizontal and vertical four-friends illustrations, with the small exact-source derivatives as a network fallback. The full hero image replaces the tiny source when decoded. The scene never claims this entrance or visible origin illustration is 3D.

## Renderer contract (for the future real 3D world)

The existing original illustration remains the default full-screen experience. The real world module may prepare its own visible, connected render root behind the entrance, then set `data-soul-world-ready="true"` ONLY after a successful frame and dispatch on window:

```js
window.dispatchEvent(new CustomEvent('soul:world-ready', {
  detail: {ready: true, root: actualRenderedWorldRoot}
}));
```

The root must be a connected HTMLElement inside `#soul-world-surface`, with layout boxes and not hidden. An already-ready root marked before the entrance starts is discovered automatically. The entrance never extends its duration to wait for this event. At the end it dispatches `soul:world-enter` on the valid real root (the renderer owns its own camera/visual transition). It always broadcasts `soul:entrance-complete` on window, with `{version, reason, elapsedMs, worldReady, mode}`. Without a valid root mode is `illustration`; no replacement is inserted and no fake 3D is shown. Late modules do not forcibly interrupt the reader. The optional `soul:entrance-start` event reports the narrative duration/deadline. These are local browser events, not analytics.

The visual CI samples the old release on a warmed HTTP cache, then the new entrance at actual elapsed 180, 620, 1120, 1660 ms and after completion. It captures real Chromium desktop and WebKit phone screenshots. New-session and repeat navigation, click/tap or Escape, failed and slow art, reduced motion, disabled JavaScript, and the renderer event contract are tested independently. The renderer test uses a layout fixture and does not purport to render 3D. No publication or merge until actual frames are reviewed.

The golden butterfly is also a native `/wereld/` link with a subtle ring, keyboard focus and a bounded 44–96 CSS pixel hit target. Its measured source-space centre is `(0.474,0.788)` in the horizontal art and `(0.50,0.43)` in the portrait; a source-aspect frame matches the contained image, so the hotspot follows the art and never becomes a screen-percentage guess. A separate clear route control remains accessible. Browser checks compare the rendered hotspot centre with source projection, verify an adjacent point is not clickable, and activate it by desktop keyboard and WebKit touchscreen. The physical scene renderer may later replace the source frame, with the independent persistent route controls unchanged.

# Sterrenwereld · module-notities

Zelfstandige module op `source/public/sterrenwereld/` (route `/sterrenwereld/` in de
bestaande dist-build; geen wijziging aan prentenboek of landschappen).

## Reis

1. Begin- en terugkeerplek is de originele illustratie zelf
   (`source/public/assets/allfour.webp`; bron `references/all-four-cave.jpg`,
   sha256 `af58b7aeb84fd963f15103ab1bfdec81312866e044fd7a67854800194165ff56`
   in `references/manifest.json`). Tik op Stoffels schild — daar staan in de
   illustratie de zon en acht planeetmotieven — en de camera vliegt de ruimte in.
2. Zonnestelsel in echte 3D (WebGL): acht planeten in de juiste volgorde,
   sleep om rond te kijken, knijp/scroll om te zoomen, tik op een planeet om
   erheen te vliegen, sleep om hem te draaien. Eén feit per planeet, in het
   Nederlands, met één schematische-schaalzin.
3. Verder de Melkweg in: synthetisch model met schijf, spiraalarmen, verdikking,
   balk, halo en stof; de zon gemarkeerd in een spiraalarm.
4. Terug naar Stoffel brengt de camera terug naar dezelfde originele illustratie.

## Brongetrouwheid (harde eis)

- Geen karakter is hertekend of in 3D nagemaakt. Stoffel, Uliya, Otis en Lio
  verschijnen uitsluitend als de originele illustratie. Een procedurele
  3D-Stoffel zou een stijlinterpretatie zijn en is daarom bewust niet gebouwd;
  dat is de expliciete grens van deze module.
- Kleuren van de ruimte (diep nachtblauw, warm amber/goud) volgen de
  sterrennacht-illustraties `references/lio-stars.jpg` en
  `references/campfire.jpg`. Verhaalanker: sterren en oude verhalen als rode
  draad, verbondenheid en verwondering (`references/series-description.md`).
- Design sheets (`references/*-reference.jpg`) zijn alleen als referentie
  gelezen en staan niet in de module of dist.

## Hergebruikte techniek (met licentiecheck)

- Melkwegatlas (`website/tools/science-observatory/labs/melkweg`): geseede
  stochastische sterverdeling (xorshift), exponentiële schijf,
  logaritmische spiraalarmen met pitchhoek 12°, verdikking/balk/halo/stof,
  camera met yaw/elevatie/zoom, pixelratio begrensd op 1.7,
  `prefers-reduced-motion`. Opnieuw geïmplementeerd in WebGL, vereenvoudigd
  voor kinderen; geen code of data gekopieerd.
- House of Talents 3D (`website/houseoftalents/3d`): camera-vlucht met
  easing, tikken op het zichtbare object. Techniek overgenomen, geen code.
- Anatomiespiegel (`website/content/anatomie/labs/anatomiespiegel`):
  gelaagde scène met duidelijke toestanden. Geen camera/herkenning overgenomen.
- BlueprintEAI (`houses/courtyard/film.py`): continue camerasnelheid,
  ease-in-out. Alleen het principe.
- Alle vier zijn eigen E-AI-MODEL-repos; er is geen externe code, asset of
  betaalde dienst gebruikt, dus geen aanvullende licentieverplichting.
  Wetenschappelijke bronnen staan in `sterrenwereld/bronnen.html`
  (ESA Melkwegstructuur, ESA Gaia, A&A 2023 rotatiekromme).

## Tests (echt gedraaid)

- `node --check sterren.js` — geslaagd.
- `node tests/sterrenwereld.test.cjs` — geslaagd: acht planeten in volgorde,
  oplopende banen, alleen Saturnus met grote ring, geseed melkwegmodel
  reproduceerbaar en vlak, easing/generator binnen grenzen.
- Browsertest met Chrome for Testing 159 (headless, SwiftShader-WebGL):
  `?test=1` doorloopt zonnestelsel → Saturnus → Melkweg → Stoffel en meldt
  `TEST planeten=Mercurius,…,Neptunus | melkwegpunten=9500 | scene=…` —
  geslaagd. Screenshots gemaakt van illustratie-start, zonnestelsel,
  Saturnus van dichtbij, Melkweg en mobiel formaat (390×844).
- Niet geverifieerd: fysieke telefoon/WebKit, echte GPU-frame-rate,
  multitouch op hardware. Dat blijft een release-gate uit AGENTS.md;
  deze PR is preview-only en niet gemerged/gepubliceerd.

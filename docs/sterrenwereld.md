# Sterrenwereld · module-notities

Zelfstandige module op `source/public/sterrenwereld/` (route `/sterrenwereld/` in de
bestaande dist-build; geen wijziging aan prentenboek of landschappen).

## Reis

1. Begin- en terugkeerplek is **3D-Stoffel** onder een sterrenhemel, met zachte
   grondgloed en vuurvliegjes. Sleep om hem heen; tik op zijn schild (of kop)
   en de camera vliegt eerst boven het schild, duikt dan naar de centrale
   zon op het schild en gaat door een warme gouden flits de ruimte in.
2. Zonnestelsel in echte 3D (WebGL): acht planeten in de juiste volgorde,
   sleep om rond te kijken, knijp/scroll om te zoomen, tik op een planeet om
   erheen te vliegen, sleep om hem te draaien. Eén feit per planeet, in het
   Nederlands, met één schematische-schaalzin.
3. Verder de Melkweg in: synthetisch model met schijf, spiraalarmen, verdikking,
   balk, halo en stof; de zon gemarkeerd in een spiraalarm.
4. Terug naar Stoffel vliegt door de schildzon terug en landt weer bij
   3D-Stoffel (uitzoomend naar dezelfde beginplek).

## 3D-Stoffel: bron → keuze

- **Vorm, maten, onderdelen:** `research/v2/models.py`, `init('stoffel')` —
  onderdeelcoördinaten ongewijzigd overgenomen als vouwrecept in
  `bouwStoffel()`: lichaam, gouden buikpantser, bruin schild met oranje
  onderrand, 24 randplaten, plaatnaden op het gebogen oppervlak, 3
  baanringen, centrale zon, precies 8 verhoogde planeetcirkels met kern,
  4 poten met 3 crèmekleurige tenen per voet, nek/kop/gezicht, grote warme
  bruine ogen (oogkas, oogwit, iris, pupil, vanglicht, glinstering,
  wenkbrauw), snuit, neusgaten, glimlach, staart.
- **Kernkenmerken en palet:** `references/stoffel-reference.jpg`
  (Anatomische Referentie – Definitief Ontwerp; door Hans op 1 januari 2027
  opnieuw als leidend bronbeeld gestuurd). Palet in het beeld gemeten:
  huid licht `#a6b423`, huid donker `#6f7c08`, buikpantser `#fdd02c`,
  schild basis `#944816`, schild rand `#ea7406`, cirkel zon `#fca301`,
  cirkels planeten `#fea106`, tenen `#fde0b5`. Verhoudingen hoogte
  ±12–15 cm : lengte ±18–22 cm. Uit de details toegevoegd: lange wimpers
  (oog-detail) en segmentnaden in het buikpantser (onderaanzicht).
  Waar `models.py`-kleuren en het palet iets verschilden is naar het palet
  bijgestuurd (zon, tenen, buikpantser, schild); coördinaten bleven staan.
- **Sfeer/kleur:** sterrennacht `references/lio-stars.jpg` (hemel gemeten
  rond `#010e28`, gemiddelde `#091634`) en `references/campfire.jpg`
  (violette melkwegband, warm vuurlicht), plus de vier-vrienden-scène
  (all-four-cave; door Hans opnieuw gestuurd): warm goud tegen diepblauw/
  teal, zachte gloed. Daarom: diep indigo achtergrond, warm gouden
  grondgloed op teal grond, zachtere minder verzadigde planeetkleuren,
  violettere melkwegstof, zachtere melkwegkern, crème/gouden UI.
- Verhaalanker: sterren en oude verhalen als rode draad, verbondenheid en
  verwondering (`references/series-description.md`).
- Design sheets staan niet in de module of dist; alleen als referentie
  gelezen. Geen botsing gevonden tussen repo-bronnen en de door Hans
  gestuurde beelden: het zijn dezelfde bronnen
  (`stoffel-reference.jpg`, `all-four-cave.jpg` in `references/manifest.json`).

### Eerlijke grenzen van de 3D-versie

- Procedurele ellipsoïde-onderdelen (zoals het bronrecept), geen gesculpte
  mesh met huidtextuur; zachte klei-achtige vormen benaderd, geen
  fotorealistische gelijkenis. AGENTS.md vraagt voor het eindproduct
  hoogwaardige mesh/rig-assets; dit blijft preview.
- Geen rig/animatie behalve subtiele ademhaling van de kop; geen
  vacht/huiddetail, geen buikpantser-reliëf behalve segmentnaden.
- Alleen Stoffel is 3D; Uliya, Otis en Lio komen in deze module niet voor
  (hun landschappen/prentenboek zijn van andere bouwers).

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
  reproduceerbaar en vlak, easing/generator binnen grenzen, en Stoffel
  volgens de bron (4 poten, 4 voeten, 12 tenen, 1 zon, 8 planeetcirkels,
  3 baanringen, 24 randplaten, 2 irissen, geldige kleuren/coördinaten).
- Browsertest met Chrome for Testing 159 (headless, SwiftShader-WebGL):
  `?test=1` doorloopt Stoffel → zonnestelsel → Saturnus → Melkweg →
  terugkeerketen naar Stoffel en meldt onder meer
  `schildplaneten=8 | poten=4 | tenen=12`. Screenshots gemaakt en visueel
  bekeken: 3D-Stoffel (desktop + mobiel 390×844), zonnestelsel, Saturnus
  van dichtbij, Melkweg.
- Niet geverifieerd: fysieke telefoon/WebKit, echte GPU-frame-rate,
  multitouch op hardware. Dat blijft een release-gate uit AGENTS.md;
  deze PR is preview-only en niet gemerged/gepubliceerd.

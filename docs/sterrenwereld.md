# Sterrenwereld · module-notities

Zelfstandige module op `source/public/sterrenwereld/` (route `/sterrenwereld/` in de
bestaande dist-build; geen wijziging aan prentenboek of landschappen).

## Reis

1. Begin- en terugkeerplek is **3D-Stoffel** onder een sterrenhemel, met zachte
   grondgloed en vuurvliegjes. Sleep om hem heen; tik op zijn schild (of kop)
   en de camera vliegt eerst boven het schild, duikt dan naar de centrale
   zon op het schild en gaat door een warme gouden flits de ruimte in.
2. Zonnestelsel in echte 3D: acht planeten in de juiste volgorde met
   procedurele textures en atmosfeer-gloed, sleep om rond te kijken,
   knijp/scroll om te zoomen, tik op een planeet om erheen te vliegen,
   sleep om hem te draaien. Eén feit per planeet, in het Nederlands, met
   één schematische-schaalzin.
3. Verder de Melkweg in: synthetisch model met schijf, spiraalarmen, verdikking,
   balk, halo en stof; de zon gemarkeerd in een spiraalarm.
4. Terug naar Stoffel vliegt door de schildzon terug en landt weer bij
   3D-Stoffel (uitzoomend naar dezelfde beginplek).

## Herbouw op openbare techniek (januari 2027)

De eerste 3D-Stoffel (handgeschreven WebGL, losse ellipsoïden) werd door Hans
verworpen: zichtbare primitief-naden, vlak licht, geen schaduwen. Onderzoek in
openbare repos (GitHub-topics, awesome-lijsten, three.js-forum/showcases,
pmndrs, Babylon/PlayCanvas) gaf deze maatstaf en keuze:

- **three.js 0.188.0** (https://github.com/mrdoob/three.js — MIT), vendored in
  `sterrenwereld/vendor/three.bundle.js` (gebundeld met esbuild, licentie-
  headers behouden, geen CDN). ACES-filmic tone mapping, PCF-schaduwen,
  `MeshPhysicalMaterial` met sheen/clearcoat/`diffuseRoughness` (klei-look),
  RoomEnvironment-belichting via PMREM (procedureel, geen HDRI-bestand).
- **Stoffel als SDF → mesh**: aanpak van
  [fournarin/claymation](https://github.com/fournarin/claymation) (MIT) —
  vormen zijn signed distance functions (ellipsoïde, capsule, bol) met
  smooth-min-versmelting (Inigo Quilez, MIT), één keer gebakken met surface
  nets; ambient occlusion uit hetzelfde veld in vertexkleuren. Eigen
  implementatie in `bakStoffel()`/`stoffelVeld()`; geen code/assets
  overgenomen. Dit verslaat three's MarchingCubes-metaballs (alleen bollen,
  CPU-herbouw per frame, geen capsules/AO) en fullscreen SDF-raymarching
  (fill-rate-zwaar op mobiel, slecht te integreren met de wereld).
- **Post-processing**: [pmndrs/postprocessing](https://github.com/pmndrs/postprocessing)
  (Zlib) — effecten samengevoegd in minder fullscreen passes, HalfFloat-
  buffers tegen banding; bloom + SMAA + vignette. SMAA vervangt hardware-MSAA,
  dat niet door een composer heen werkt.
- **N8AO** (https://github.com/N8python/n8ao — CC0): temporaal stabiele
  contactschaduw, half-res; de grootste enkele kwaliteitswinst voor klei.
- **FPS-watchdog** (recept uit
  [zjoooooo/galaxy-explorer](https://github.com/zjoooooo/galaxy-explorer),
  MIT; alleen het idee, geen assets — die repo bundelt NASA-texturen met
  eigen licenties): pixelratio schroeft terug onder 42 fps, omhoog boven 58.
- Beoordeeld en niet gekozen: Babylon.js (Apache-2.0) en PlayCanvas (MIT) —
  complete engines, maar hun meerwaarde (editor/physics/asset-workflow) helpt
  niet bij procedurele klei; drei (MIT) is React-gebonden en haalt HDRI's van
  een CDN; three.js WebGPU/TSL is de toekomst maar breekt `onBeforeCompile`-
  materiaalwerk en is een migratieproject op zich.

## 3D-Stoffel: bron → keuze

- **Vorm, maten, onderdelen:** definitief ontwerp
  `references/stoffel-reference.jpg` en vouwrecept `research/v2/models.py`
  als maatvoering. SDF-delen: romp, schildbasis, gouden buikpantser, nek,
  kop, wangen, snuit, 4 poten (capsules) met voeten en precies 3
  crèmekleurige tenen per voet, staart. Daaroverheen: schildkoepel met
  procedureel getekend motief (plaatnaden, baanringen, oranje segmentrand),
  verhoogde centrale zon + precies 8 planeetschijven met kern, schildzijde
  met plaatsegmenten, grote warme bruine ogen met iris/pupil/vanglicht,
  wimpers, neusgaten, glimlach, wangblosjes.
- **Palet** in het ontwerp gemeten: huid licht `#a6b423`, huid donker
  `#6f7c08`, buikpantser `#fdd02c`, schild basis `#944816`, schild rand
  `#ea7406`, zon `#fca301`, planeetcirkels `#fea106`, tenen `#fde0b5`.
- **Sfeer/kleur:** sterrennacht `references/lio-stars.jpg`, warm vuurlicht
  `references/campfire.jpg`, warm goud tegen diepblauw/teal uit de
  vier-vrienden-scène. Verhaalanker: sterren als rode draad
  (`references/series-description.md`). Design sheets staan niet in de
  module of dist; alleen als referentie gelezen.

### Eerlijke grenzen

- Zachte klei-benadering van de illustratie, geen fotorealistische
  gelijkenis en geen gesculpte mesh met huidtextuur/rig. AGENTS.md vraagt
  voor het eindproduct hoogwaardige mesh/rig-assets; dit blijft preview.
  Concreet ontbrekend voor dat niveau: een door een artiest gesculpte
  Stoffel-mesh (GLB met textures/rig) — de renderer, belichting en
  post-keten hier kunnen die direct dragen zodra het asset er is.
- Alleen Stoffel is 3D; Uliya, Otis en Lio komen in deze module niet voor.
- Fysieke telefoon/WebKit en echte GPU-frame-rate zijn nog niet
  geverifieerd — release-gate uit AGENTS.md vóór mergen/publiceren.

## Overige hergebruikte techniek

- Melkwegatlas (`website/tools/science-observatory/labs/melkweg`): geseede
  stochastische sterverdeling, exponentiële schijf, logaritmische
  spiraalarmen met pitchhoek 12°, verdikking/balk/halo/stof,
  `prefers-reduced-motion`. Vereenvoudigd voor kinderen.
- House of Talents 3D: camera-vlucht met easing, tikken op het zichtbare
  object. Anatomiespiegel: gelaagde scène met duidelijke toestanden.
  BlueprintEAI: continue camerasnelheid, ease-in-out. Alleen principes.
- Wetenschappelijke bronnen in `sterrenwereld/bronnen.html`
  (ESA Melkwegstructuur, ESA Gaia, A&A 2023 rotatiekromme).

## Tests (echt gedraaid)

- `node --check` op `sterren.js` (als module) — geslaagd.
- `node tests/sterrenwereld.test.cjs` — geslaagd: acht planeten in volgorde,
  oplopende banen, alleen Saturnus met grote ring, geseed melkwegmodel
  reproduceerbaar en vlak, Stoffel volgens de bron (4 poten, 12 tenen,
  1 zon, 8 planeetcirkels), plus vendor-bundle/post-keten/SDF-controles.
- Browsertest met Chrome headless-shell (SwiftShader, software-rendering):
  `?test=1` doorloopt Stoffel → zonnestelsel → Saturnus → Melkweg →
  terugkeerketen en meldt `schildplaneten=8 | poten=4 | tenen=12 |
  sdfdelen=29 | three=188`. Screenshots visueel beoordeeld: Stoffel
  (desktop + mobiel 390×844), bovenanzicht schild (zon + 8 schijven),
  zonnestelsel, Saturnus, Melkweg.
- Frame-rate in SwiftShader (pure CPU-rendering, volledige post-keten):
  10–21 fps afhankelijk van scène op 1000×625. Dat is een ondergrens zonder
  GPU; echte GPU-frame-rate en fysieke telefoon blijven ongeverifieerd.

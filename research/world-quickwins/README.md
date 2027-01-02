# Snelle zichtbare winst in de wereld: scan en proef

Onderzoek van 2 januari 2027, gemaakt vanaf `main` `7cdcdcb`. Alles staat in deze map. `source/`, `world3d/`, intro, boek, dieren en PR 19 zijn niet gewijzigd. Alle beelden van de wereld zijn echte renders van de bestaande scène.

## Uitkomst

Afgesproken volgorde van bronnen: **de kaart bepaalt vorm, silhouet en kleur; het panorama bepaalt richting en warmte van het licht, en diepte.**

1. **Bomen, struiken en sparren hebben nu de vorm van de kaart:** ronde bladbollen in schermen op een vertakte stam, sparren met lagen korte opkrullende takken. Dat kost minder driehoeken dan nu.
2. **Kleur:** loof is olijfgroen in plaats van felgroen, rots warmer, verre bergen blauwer. Het bruin van het oude papier is niet overgenomen.
3. **Laden is veilig:** ontbreekt een bestand, is het kapot of blijft het hangen, dan opent de wereld toch.
4. **PR 19:** de kaartmorph werkt met de proef, maar de films daarin moeten na het overzetten opnieuw worden gemaakt.

![Kaart, panorama, voor en na](beeld/06-kaart-panorama-voor-na.jpg)

![Voor en na op computerformaat](beeld/04-voor-na-computer.jpg)

![Voor en na op telefoonformaat](beeld/05-voor-na-telefoon.jpg)

[Overige plekken, voor en na](beeld/07-overige-plekken.jpg)

## Wat een bezoeker ziet

![Bron naast de wereld van nu](beeld/01-scan-bron-naast-nu.jpg)

Alle plekken: [computer](beeld/02-scan-plekken-computer.jpg) · [telefoonformaat](beeld/03-scan-plekken-telefoon.jpg).

| Onderdeel | Deel van het beeld, computer / telefoon | Bron | Wereld nu |
|---|---:|---|---|
| Bladeren en bomen | 29,1 / 27,1 % | schermkruinen uit veel kleine ronde plukjes, licht bovenop, vertakte stammen zichtbaar | punten, hoekig licht, bijna zwarte binnenkant, sparren met losse stekels |
| Grond en rots | 23,6 / 24,5 % | scherpe ribben, warm licht, paarsbruine plooien; gras in streken | uitgesmeerde rots, effen gele grond |
| Lucht | 17,5 / 24,1 % | lila, goud, duidelijke wolken | overdag grijsbeige met strepen |
| Verre bergen en vlakte | 5,8 / 4,2 % (hele wereld 25,1 / 20,5 %) | leesbare hellingen | wazig, als was |
| Zee | 2,5 / 3,3 % (hele wereld 21,3 / 35,9 %) | dunne golflijnen, gouden glinstering | crèmekleurige snippers |
| Gras, rivier, losse stenen | 8,1 / 7,2 % samen | | goed genoeg, geen snelle winst |

Het beeldaandeel is het gemiddelde van 13 plekken, per pixel gemeten ([script](meting/beeldaandeel.mjs)). Tualu, Borealis en Kamp Otterstroom zijn nu al sterk. De camera en de plaats van de herkenningspunten vragen geen snelle ingreep.

## De proef

### Vorm

- **Loofboom en struik:** elke bladbol is één vlak dat naar de camera draait en als een bol wordt belicht. Twee driehoeken per bol, licht bovenop, schaduw eronder. Stam en takken zijn echte, vertakte vormen.
- **Spar:** ongeveer negen lagen gebogen takken met ronde punt, in plaats van een gladde kegel met losse stekels.
- **Koningsboom:** stam, takken en omtrek zijn gebleven, alleen het blad is vervangen.
- Het zijn vervangers in de bestaande plantbestanden. Plaats, aantal en grootte van de bomen zijn gelijk.

| Driehoeken per vorm | Nu | Proef |
|---|---:|---:|
| Loofboom dichtbij, gewoon / breed | 3054 / 3522 | 2494 / 2706 |
| Loofboom veraf, gewoon / breed | 172 / 198 | 142 / 142 |
| Struik dichtbij / midden / veraf | 528 / 96 / 60 | 472 / 80 / 54 |
| Spar dichtbij / midden / veraf | 457 / 131 / 91 | 376 / 110 / 76 |
| Koningsboom dichtbij / veraf | 22.124 / 4124 | 15.316 / 2792 |

### Kleur

Per vak zijn de donkere, middelste en lichte toon vergeleken. Tint is in graden: 70 is okergeel, 90 geel, 120 geelgroen, 150 groen. "Minder papier" is de kaart waarvan de kleur van het kale papier half is weggerekend; dat is een eigen benadering.

![Kleurstalen](beeld/09-kleurstalen.jpg)

| Middelste toon | Kaart | Kaart, minder papier | Panorama | Voor | Na |
|---|---:|---:|---:|---:|---:|
| Loofbos | 87° | 107° | 123° | 125° | 104° |
| Sparren | 84° | 102° | 110° | 149° | 132° |
| Rots | 70° | 79° | 88° | 89° | 68° |
| Runevaar | 51° | 15° | 41° | 34° | 46° |
| Bloesem | 45° | 21° | 18° | 4° | 30° |

Kleurverschil (ΔE, lager is beter) over de eerder gekozen vakken:

| Vak | Met de kaart, voor → na | Met het panorama, voor → na |
|---|---:|---:|
| Loofbos | 17,3 → 11,8 | niet gemeten |
| Rots | 17,7 → 12,3 | 14,2 → 11,3 |
| Runevaar | 7,8 → 3,0 | 16,2 → 9,8 |
| Vlakte | 25,0 → 23,9 | 5,1 → 3,9 |
| Verre bergen | staan niet op de kaart | 4,8 → **9,7** |

Twee uitkomsten vallen tegen of vragen uitleg:

- **Verre bergen:** de donkere toon ging van paars (302°) naar blauw (272°; panorama 260°), zoals gevraagd. Het gemiddelde ligt daardoor verder van het panorama, want daar valt goudgeel licht op de toppen. Dat licht ontbreekt in de wereld.
- **Loofbos:** het vooraf gestelde doel was gemiddeld 85 tot 100°. Het is 108° geworden (was 120°). Nog verder schuiven maakte het bos mosterdbruin in plaats van olijfgroen.

### Veilig laden en shaders

- De nieuwe code gebruikt `smoothstep` alleen nog met oplopende grenzen; de uitkomst bij omgekeerde grenzen is in GLSL niet vastgelegd. In de **bestaande** code staan er nog 56 (7 in `glsl.ts`, 49 in `materials.ts`). Die zijn hier niet aangepast en horen bij het overzetten te worden omgezet.
- De drie extra bestanden worden meteen opgevraagd en hebben een maximale wachttijd (4 s voor rots en gras, 1,5 s extra voor blad). Daarna opent de wereld zonder dat bestand: rots en vlakte zoals nu, bladbollen als effen ronde bollen.
- Getest ([`uitval.mjs`](proof/uitval.mjs)): alles aanwezig, 404 met een webpagina als antwoord, kapotte inhoud en nooit antwoord. Alle vier openen en tekenen zonder fouten.
- Tijdens het werk vulde één blad vlak bij de camera het hele beeld bij Berg en Dal en Telios. Dat is hersteld. [`rondkijken.mjs`](proof/rondkijken.mjs) kijkt nu op 13 plekken in drie richtingen en twee formaten rond: 0 van 78 beelden verdacht. Dezelfde test op de foute versie gaf er 6.
- Alleen Chromium is getest. **Safari en Firefox zijn niet getest.**

### Omvang en rekentijd

| | Nu | Proef |
|---|---:|---:|
| Nieuwe bestanden | – | `klif.webp` 76.716 B, `vlakte.bin` 61.306 B (gzip), `pluk.webp` 49.472 B |
| Drie plantbestanden met gzip | 541.184 B | 386.700 B |
| `wereld.js` met gzip | 233.781 B | 236.519 B |
| **Samen, verschil** | – | **circa 36 kB extra** |
| Meeste driehoeken, computer | 448.993 | 409.007 |
| Meeste driehoeken, telefoonversie | 405.944 | 366.345 |
| Tekenopdrachten per plek | – | hoogstens 1 erbij |

Over alle standen samen zijn er 6 tot 7 % minder driehoeken. De grootste toename is 1268, bij Runevaar op telefoon.

Rekentijd van hetzelfde beeld, na gedeeld door voor. Voor, na en na zonder de fijnste rotslaag zijn om beurten gemeten; van drie rondes (telefoon) en twee rondes (computer) telt de snelste.

| | Telefoon, alles aan | Telefoon, zonder fijnste rotslaag | Computer, alles aan | Computer, zonder fijnste rotslaag |
|---|---:|---:|---:|---:|
| **Mediaan van 21 standen** | 1,19 | 1,14 | 1,17 | 1,18 |
| **p95 van 21 standen** | 1,34 | 1,24 | 1,33 | 1,32 |
| Hele wereld | 1,19 | 1,11 | 1,09 | 1,18 |
| Berg en Dal | 1,29 | 1,24 | 1,25 | 1,29 |
| Koningsboom | 1,08 | 1,11 | 1,05 | 1,04 |
| Runevaar | 1,26 | 1,20 | 1,30 | 1,32 |
| Spar van Uliya | 1,02 | 1,02 | 1,08 | 1,08 |
| Eloria | 1,11 | 1,13 | 1,07 | 1,14 |
| Grus | 1,20 | 1,18 | 1,33 | 1,21 |

De rekentijd zelf, p95 over dezelfde standen: telefoon 575 → 663 ms, computer 2749 → 2856 ms. De fijnste rotslaag uitzetten scheelt op telefoon ongeveer 5 %; op computerformaat valt het effect weg in de meetruis, die hier ongeveer 10 % per plek is.

Gemeten met softwarerendering, zonder videokaart, op 7 plekken in 3 richtingen. De kwaliteit op telefoon is niet verlaagd. **Dit is geen toestelmeting:** of 60 beelden per seconde op een moderne telefoon en 100 of meer op een computer worden gehaald, is nog niet vastgesteld.

### Samen met PR 19

![Kaartmorph van PR 19, zonder en met de proef](beeld/08-kaartmorph-pr19.jpg)

Gebouwd op de echte stand van PR 19 (`fc86e68`) en de morph in acht stappen getekend, liggend en staand, zonder fouten.

- De eerste beelden, kaart 0 tot 0,15, zijn exact gelijk. De openingskaart verandert dus niet.
- Vanaf het opkomen van het bos (0,45) wijkt het beeld duidelijk af: gemiddeld 10 tot 18 van 255.
- Het laatste filmbeeld past nu goed op de wereld (verschil 8). Met de proef wordt dat 17 tot 20, en springt het beeld zichtbaar van film naar wereld.
- **Daarom moeten `kaart-*`, het verlengde deel van `intro-*` en de stilstaande beelden na het overzetten opnieuw worden gemaakt** met `opening-map-film.mjs` en `stills.mjs`.

### Wat nog afwijkt

- De rotsen bij Berg en Dal zijn rond en breed; beide bronnen hebben spitse pieken. Dat is landvorm, geen kleur.
- De bollen zijn groter en gladder dan de bladgroepjes op de kaart. Dichtbij, vooral bij struiken, blijft dat zichtbaar.
- In de kroon van de Koningsboom zijn minder takken te zien dan op de kaart.
- In de nevel van Eloria steken een paar losse bollen boven de mist uit.
- Rond Kamp Otterstroom en de Spar van Uliya staan nog bomen en varens in de oude vorm, groener dan de rest. De grote Spar zelf kreeg alleen een andere kleur.
- Bij trage verbinding verschijnt eerst de oude rots en dan de nieuwe, zonder zachte overgang.

## Volgende stappen, op zichtbare winst

| | Winst | Werk |
|---|---|---|
| 1 | Deze proef overzetten | klein tot middelgroot, na PR 19 |
| 2 | Oude bomen bij kamp en Spar in dezelfde vorm | middelgroot, zelfde generator |
| 3 | Zee: glinstering in groepjes, dunne golflijnen | klein, alleen shader; niet geprobeerd |
| 4 | Goud licht op lucht en verre toppen | klein tot middelgroot; raakt `sky()`, dat ook in PR 19 verandert |

## Gebruikte en onderzochte bronnen

| Bron | Licentie | Bestand en grootte | Besluit |
|---|---|---|---|
| [ambientCG Rock023](https://ambientcg.com/view?id=Rock023), via [Terrain3D `d562259`](https://github.com/TokisanGames/Terrain3D/tree/d56225952df170936abaa91f0227c38280ef39d9/project/demo/assets/textures) | CC0 1.0 volgens [`asset_licenses.txt`](proof/bron/LICENTIE-terrain3d-textures.txt) | `rock023_alb_ht.png` 2.691.666 B, `rock023_nrm_rgh.png` 2.575.727 B, beide 1024² | **gebruikt**: alleen reliëf en helderheid, samengepakt tot 512² WebP van 76.716 B door [`klif.py`](proof/klif.py) |
| zelfde map, `ground037_*` | CC0 1.0 | 3,34 en 3,43 MB | niet: groene bosgrond, past niet bij de gouden vlakte |
| Terrain3D `RockA/B/C.glb` | geen aparte licentie gevonden | 8 tot 10 kB | niet gebruikt |
| [`@pmndrs/assets` 1.7.0](https://www.npmjs.com/package/@pmndrs/assets), HDRI's van Poly Haven | CC0 1.0 | EXR 512², circa 100 tot 200 kB per stuk | niet nodig voor deze wereld: die rekent haar eigen lucht uit. Bruikbaar als lichtreferentie |
| [blueprintEAI `2d3463e`](https://github.com/E-AI-MODEL/blueprintEAI/tree/2d3463e42de902bef64157fdfb0dc1d09790b740) | MIT | `kit/bkit.py` (`tex_maps`, `textured`); `houses/courtyard/build.py` (`ground_mat`, `moss_mat`, `ridge_layer`); `houses/courtyard/fetch_assets.py` | **techniek gebruikt**: textuur van opzij, twee schalen, herkleuren. De lijst met Poly Haven-planten en mos (CC0) is bruikbaar voor winst 2; de bestanden zelf staan niet in de repo |
| [EAI-website `5af72a3`](https://github.com/E-AI-MODEL/website/tree/5af72a3d41b0e84c467c8bf3d22e4b09ea8b6bfb) | – | alleen anatomiemodellen in `tools/anatomie/models/` | niets bruikbaars voor landschap |
| SOUL zelf | eigen | `world3d/assets/plants.py` en `pack.mjs`; `tuft.leaf` in `plants_near.glb`, `ruis.webp`, `grond.webp`, `land-kleur.webp` | **gebruikt**: de nieuwe bomen zijn hiermee gemaakt, [`planten.py`](proof/planten.py); bladplaatje `pluk.webp` is zelf getekend |

Poly Haven en ambientCG zelf waren vanaf deze werkplek niet bereikbaar. Daarom komt Rock023 uit Terrain3D.

## Overzetten na PR 19

PR 19 is op 2 januari 2027 samengevoegd. De proef is daarna ook gebouwd op `main` `670df0d`: de patches passen zonder wijziging, de typecontrole is schoon en de morph en de uitvaltest geven geen fouten. Overzetten kan dus beginnen, op een aparte branch.

1. Neem de groepen over uit [`patches.mjs`](proof/patches.mjs): `rots_en_vlakte`, `verte`, `gras`, `kruinen` en `loofkleur`. `verte` heeft `rots_en_vlakte` nodig, `loofkleur` heeft `kruinen` nodig.
2. Zet de functies uit [`planten.py`](proof/planten.py) in `world3d/assets/plants.py`, zodat er één generator blijft. De generator maakt de huidige bestanden byte voor byte na; alleen de genoemde vormen veranderen.
3. Zet de 56 bestaande omgekeerde `smoothstep`-aanroepen om en bekijk de wereld in Safari.
4. Maak de kaartfilms en stilstaande beelden opnieuw.
5. Voeg Rock023 (CC0) toe aan `docs/asset-provenance.md`.
6. Draai de bestaande tests en meet op een echte telefoon. Pas als dat te traag blijkt, kan de fijnste rotslaag uit met `uKlifFijn`.

## Nagaan

Nodig: Node 22, Playwright met Chromium, ffmpeg, `npm ci` in `world3d/`, en Python met numpy en pillow (voor `planten.py` ook scipy). De tijdelijke map moet buiten de repository liggen; het script leest de wereld uit git en past alleen daar aan.

```bash
node research/world-quickwins/proof/maak.mjs /tmp/soul-proef 7cdcdcb
```

```bash
node research/world-quickwins/proof/meet.mjs /tmp/soul-proef 1280 800 0 beeld
```

```bash
node research/world-quickwins/proof/meet.mjs /tmp/soul-proef 390 844 1 beeld
```

```bash
node research/world-quickwins/proof/uitval.mjs /tmp/soul-proef
```

```bash
node research/world-quickwins/proof/rondkijken.mjs /tmp/soul-proef
```

Tijd, zonder ander werk op de computer:

```bash
node research/world-quickwins/proof/tijd.mjs /tmp/soul-proef 390 844 1 3
```

De combinatie met PR 19 (`git fetch origin pull/19/head` vooraf):

```bash
node research/world-quickwins/proof/maak.mjs /tmp/soul-pr19 fc86e68
```

```bash
node research/world-quickwins/proof/morph.mjs /tmp/soul-pr19 720 480 0 liggend
```

```bash
node research/world-quickwins/proof/morph.mjs /tmp/soul-pr19 420 744 1 staand
```

Daarna de bladen en getallen:

```bash
python3 research/world-quickwins/meting/vergelijk.py /tmp/soul-proef /tmp/soul-pr19
```

Gecontroleerd: beide builds slagen, de typecontrole geeft geen fouten (ook op PR 19 en op `main` `670df0d`) en 17 beelden per formaat geven geen pagina- of shaderfouten. Niet gedaan: de testreeks van de site, Safari, Firefox en een echte telefoon.

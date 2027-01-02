# Snelle zichtbare winst in de wereld: scan en proef

Onderzoek van 2 januari 2027, gemaakt vanaf `main` `7cdcdcb`. Alles staat in deze map. `source/`, `world3d/`, intro, boek, dieren en PR 19 zijn niet gewijzigd. Alle beelden van de wereld zijn echte renders van de bestaande scène.

## Uitkomst

1. **Grootste snelle winst: het landoppervlak.** Grond en rots vullen gemiddeld een kwart van het beeld. Nu zien rotsen er gesmolten uit en is de vlakte kaal geel. De proef hieronder lost dat grotendeels op met één vrij beschikbare rotstextuur van 77 kB, zonder nieuwe modellen.
2. **Zachter en ronder** (vraag van Hans tijdens de scan) is terecht en staat op plek 2. Alleen de belichting verzachten is klein werk, maar geeft ook maar een klein effect. De echte winst zit in de kruinvorm en in olijfgroener blad: middelgroot werk.
3. **Kaart en panorama verschillen in kleur.** De proef is afgestemd op het panorama. De kaart is donkerder en bruiner; welke bron de kleur bepaalt, moet vóór het overzetten vaststaan.
4. Daarna volgen zee, lucht en het verder verzachten van de verre bergen.

![Voor en na op computerformaat](beeld/04-voor-na-computer.jpg)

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

## Ranglijst

| | Winst | Zichtbaar | Werk en kosten | Hergebruik |
|---|---|---|---|---|
| 1 | **Rots, vlakte en verte** | zeer groot: grond, rots en horizon samen bijna 30 % van het beeld | klein, werkt al in de proef; circa 140 kB extra | Rock023 (CC0), bestaand `tuft.leaf`, bestaande ruis en grondtextuur |
| 2 | **Zachtere, rondere kruinen** | groot, mits de vorm meegaat: 29 % van het beeld | licht: klein, geprobeerd, weinig effect. Vorm: middelgroot, nieuwe bladkaarten en sparkruinen in Blender | bestaande `blad.webp` en plaatsing |
| 3 | **Zee**: glinstering in groepjes en dunne golflijnen | groot op telefoon: 36 % van het wereldbeeld | klein, alleen shader; niet geprobeerd | bestaande ruis en golven |
| 4 | **Lucht overdag**: warmer, lila en goud | groot op telefoon: 24 % | klein tot middelgroot; pas na PR 19, want die wijzigt dezelfde functie `sky()` | bestaande wolken |
| 5 | **Verre bergen verder naar de bron**: blauwer, donkerder plooien | middelgroot, vooral bij binnenkomst | klein, bijstellen van de proef | zelfde textuur als 1 |

## De proef

![Bron, voor en na](beeld/06-bron-voor-na.jpg)

![Voor en na op telefoonformaat](beeld/05-voor-na-telefoon.jpg)

- **Rots:** de textuur ligt vanaf de zijkant op de steile wand in plaats van van bovenaf. De kleuren zijn afgelezen uit het panorama. De grote plooien, het licht en de vorm van het land blijven van de bestaande wereld. Runevaar blijft rood; de as van Telios en de sneeuw houden hun eigen kleur.
- **Vlakte:** lange streken droog gras en olijfgroen, plus 4800 bestaande graspolletjes.
- **Verte:** dezelfde textuur op de verre bergen, met minder nevel.

Kaart en camera blijven gelijk. De openingskaart, Tualu, Borealis, Kamp Otterstroom en de Spar zijn in beide formaten vrijwel pixelgelijk (hoogstens 0,01 van 255 gemiddeld verschil).

### Metingen

| | Voor | Na |
|---|---:|---:|
| Extra download, pas na aankomst | – | `klif.webp` 76.716 B + `vlakte.bin` 76.800 B (61.246 B met gzip) |
| `wereld.js` met gzip | 232.905 B | 234.744 B |
| Meeste driehoeken, computer | 444.811 | 444.811 (grootste toename 7.432, Koningsboom) |
| Meeste driehoeken per plek, telefoonversie | 308.454 | 308.502 (grootste toename 5.272, Koningsboom) |
| Tekenopdrachten per plek | – | hoogstens 1 erbij |

Kleur en contrast tegenover het panorama. De vakken zijn gekozen vóór het bijstellen. ΔE is het kleurverschil: lager is beter.

| Vak | ΔE voor → na | Contrast voor → na (bron) |
|---|---:|---:|
| Rots | 14,2 → 9,2 | 22,2 → 18,7 (20,0) |
| Runevaar | 16,2 → 9,0 | 16,3 → 15,1 (17,7) |
| Verre bergen | 4,8 → 2,0 | 8,7 → 9,1 (14,8) |
| Vlakte | 5,1 → 3,9 | 17,4 → 17,9 (12,8) |
| Verre vlakte | 47,7 → **49,5** | 4,3 → 6,8 (15,8) |

De verre vlakte gaat in kleur dus iets achteruit. In dat bronvak ligt een blauw dal, in de wereld gele grond; dit vak zegt daardoor weinig, maar is niet achteraf geschrapt.

Rekentijd per beeld, na gedeeld door voor:

| Plek | Telefoonformaat | Computerformaat |
|---|---:|---:|
| Hele wereld | 1,20 | 1,16 |
| Berg en Dal | 1,26 | 1,39 |
| Koningsboom | 1,05 | 1,21 |
| Grus | 1,34 | 1,07 |
| Runevaar | 1,16 | 1,19 |
| Telios | 1,12 | 1,22 |
| Vergeten Moeras | 1,06 | 1,10 |

Dit is gemeten met softwarerendering, zonder videokaart, in beurten en met de mediaan van zeven beelden. Het is alleen een onderlinge vergelijking. **Er is niet op een echte iPhone of andere telefoon gemeten.** De eerste versie kostte bij Berg en Dal 1,41 keer zo veel op telefoonformaat; door alleen de nodige projectierichting te lezen is dat nu 1,26. Op computerformaat blijft Berg en Dal het zwaarst.

### Zachter en ronder

![Kaart, panorama, zonder en met zachte kruinen](beeld/07-zacht.jpg)

Aparte schakelaar `zacht`, niet meegeteld in de metingen hierboven. Elke kruin krijgt licht als één ronde vorm, de binnenkant wordt niet meer zwart en de verscherping over het hele beeld gaat van 0,38 naar 0,12. Kruinen worden iets rustiger en struiken krijgen geen zwarte gaten meer, maar **het verschil is bescheiden**:

- de hardheid zit vooral in de vorm. Op kaart én panorama is een loofboom een brede kruin van tientallen kleine ronde plukjes op een vertakte stam. In de wereld is het een klomp met grote bladpunten. Een spar is nu een gladde kegel met losse takken, een struik heeft een hoekige kern; zachter licht maakt die kern zelfs beter zichtbaar;
- nodig zijn dus kruinen uit kleine ronde bladplukjes, zichtbare takken, en sparren met korte, dichte, opkrullende takken, binnen dezelfde driehoekruimte;
- dit verandert alle plekken, ook het kamp, en moet dus overal opnieuw worden bekeken.

### Kaart of panorama

Hans merkte op dat de bomen van het panorama niet op die van de kaart lijken. Dat klopt. Deze vakken zijn daarna toegevoegd, dus niet vooraf gekozen. ΔE is het kleurverschil met de **kaart**; tint is in graden (geel is ongeveer 90, groen ongeveer 135).

| Vak | Kaart: tint, lichtheid | Panorama | Wereld voor | Wereld na | ΔE kaart voor → na |
|---|---:|---:|---:|---:|---:|
| Loofbos | 86°, 32 | 113°, 39 | 120°, 36 | 120°, 36 | 17,3 → 17,3 |
| Rots | 69°, 31 | 84°, 50 | 90°, 43 | 85°, 49 | 17,7 → **20,7** |
| Runevaar | 52°, 35 | 49°, 45 | 40°, 30 | 50°, 36 | 7,8 → 1,9 |
| Vlakte | 72°, 60 | 85°, 72 | 84°, 77 | 84°, 75 | 25,0 → 24,2 |

Het loof is in de wereld groener dan op beide bronnen. De nieuwe rotskleur komt dichter bij het panorama, maar verder van de kaart. Een deel van het bruin op de kaart is het oude papier en hoort niet op losse voorwerpen.

**Advies:** de kaart leidend voor soorten, vormen en tint, zoals `AGENTS.md` de openingskaart voorschrijft; het panorama voor licht en diepte overdag. Voor de rots betekent dat: iets donkerder en warmer dan in deze proef. Die kleurwaarden staan op één plek in `patches.mjs`.

### Wat nog afwijkt

- De rotsen bij Berg en Dal houden ronde, brede vormen; de bron heeft spitse pieken. De rotskleur is op grote vlakken nog wat te grijsbeige.
- De verre bergen zijn lichter en minder blauw dan geschilderd.
- Wie de wereld opent, ziet bij trage verbinding eerst de oude rots en daarna de nieuwe. Een zachte overgang ontbreekt in de proef.

## Gebruikte en onderzochte bronnen

| Bron | Licentie | Bestand en grootte | Besluit |
|---|---|---|---|
| [ambientCG Rock023](https://ambientcg.com/view?id=Rock023), via [Terrain3D `d562259`](https://github.com/TokisanGames/Terrain3D/tree/d56225952df170936abaa91f0227c38280ef39d9/project/demo/assets/textures) | CC0 1.0 volgens [`asset_licenses.txt`](proof/bron/LICENTIE-terrain3d-textures.txt) | `rock023_alb_ht.png` 2.691.666 B, `rock023_nrm_rgh.png` 2.575.727 B, beide 1024² | **gebruikt**: alleen reliëf en helderheid, samengepakt tot 512² WebP van 76.716 B door [`klif.py`](proof/klif.py) |
| zelfde map, `ground037_*` | CC0 1.0 | 3,34 en 3,43 MB | niet: groene bosgrond, past niet bij de gouden vlakte |
| Terrain3D `RockA/B/C.glb` | geen aparte licentie gevonden | 8 tot 10 kB | niet gebruikt |
| [`@pmndrs/assets` 1.7.0](https://www.npmjs.com/package/@pmndrs/assets), HDRI's van Poly Haven | CC0 1.0 | EXR 512², circa 100 tot 200 kB per stuk | niet nodig voor deze wereld: die rekent haar eigen lucht uit. Bruikbaar als lichtreferentie |
| [blueprintEAI `2d3463e`](https://github.com/E-AI-MODEL/blueprintEAI/tree/2d3463e42de902bef64157fdfb0dc1d09790b740) | MIT | `kit/bkit.py` (`tex_maps`, `textured`); `houses/courtyard/build.py` (`ground_mat`, `moss_mat`, `ridge_layer`); `houses/courtyard/fetch_assets.py` | **techniek gebruikt**: textuur van opzij, twee schalen, herkleuren. De lijst met Poly Haven-planten en mos (CC0) is bruikbaar voor winst 2; de bestanden zelf staan niet in de repo |
| [EAI-website `5af72a3`](https://github.com/E-AI-MODEL/website/tree/5af72a3d41b0e84c467c8bf3d22e4b09ea8b6bfb) | – | alleen anatomiemodellen in `tools/anatomie/models/` | niets bruikbaars voor landschap |
| SOUL zelf | eigen | `tuft.leaf` in `plants_near.glb`, `ruis.webp`, `grond.webp`, `land-kleur.webp` | **gebruikt** |

Poly Haven en ambientCG zelf waren vanaf deze werkplek niet bereikbaar. Daarom komt Rock023 uit Terrain3D.

## Overzetten na PR 19

1. Wacht tot PR 19 in `main` staat. De patches passen zonder wijziging op de stand `fc86e68` van PR 19; alleen het passen van de tekst is getest, niet een render van die combinatie.
2. Neem `klif.webp`, `vlakte.bin` en de groepen `rots_en_vlakte`, `gras` en `verte` over uit [`patches.mjs`](proof/patches.mjs). `gras` kan apart; `verte` heeft `rots_en_vlakte` nodig. Voeg Rock023 toe aan `docs/asset-provenance.md`.
3. Leg vast of de kaart of het panorama de kleur bepaalt en stel rots en blad daarop bij.
4. Laat de rots zacht invloeien zodra de textuur binnen is.
5. **Maak de kaartfilms en stilstaande beelden opnieuw** (`opening-map-film.mjs`, `stills.mjs`). Halverwege het opkomen van de kaart verandert 26 tot 34 % van de pixels; anders verspringt het beeld van film naar wereld.
6. Draai de bestaande tests en meet op een echte iPhone, met Berg en Dal en Grus als zwaarste plekken. Is dat te zwaar, zet dan op telefoons eerst de fijnste rotslaag uit.
7. Doe daarna `zacht` samen met nieuwe spar- en struikvormen, als eigen stap.

## Nagaan

Nodig: Node 22, Playwright met Chromium, `npm ci` in `world3d/`, en Python met numpy en pillow. De tijdelijke map moet buiten de repository liggen; het script leest de wereld uit git en past alleen daar aan.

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
python3 research/world-quickwins/meting/vergelijk.py /tmp/soul-proef
```

Met `tijd` in plaats van `beeld` meet het script de rekentijd. Voor de zachte kruinen: geef aan `maak.mjs` als derde waarde `rots_en_vlakte,verte,gras,zacht` mee, in een tweede tijdelijke map, en noem die map als tweede waarde bij `vergelijk.py`.

Gecontroleerd: beide builds slagen, typecontrole van de aangepaste versie geeft geen fouten, en 16 beelden per formaat geven geen pagina- of shaderfouten. Niet gedaan: de testreeks van de site, Safari, een echte telefoon en de combinatie met PR 19 in beeld.

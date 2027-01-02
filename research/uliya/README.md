# Uliya Uil · vormstudie

Alleen voor beoordeling. De Blender-scène en de twee zelfstandige GLB's staan buiten de website. Begin bij [de gezichten](review/face.jpg), [alle vijf aanzichten](review/plates.jpg) en [de echte browserbeelden](review/browser.jpg).

![Bronblad, onderzoek uit PR 13, nieuwe studie en meetpunten](review/plates.jpg)

## Bekijken

- Open [Uliya.blend](Uliya.blend) in Blender 4.3.2. De tijdlijn bevat vijf **stilstaande** meetposes op frame 1 t/m 5. Kies een frame en druk op F12 voor vooraanzicht, profiel, rug, portret en bovenaanzicht. De drie bakes zijn ingepakt als dezelfde JPEG’s als in Detail. De build bewaart ook een lokale `work/master.blend` met de verliesvrije PNG-bakes, gebruikt voor de meetplaten.
- Start vanuit deze map met `npm ci --ignore-scripts` en `python -m http.server 8080 --bind 127.0.0.1`. Open [de lokale viewer](http://127.0.0.1:8080/). Klein is standaard, Detail laadt de zwaardere versie. Sleep om te draaien, gebruik het wiel voor zoom of focus het canvas en gebruik de pijlen en Home.
- [Klein](uliya-small.glb) en [Detail](uliya-near.glb) gebruiken de vooraanzichtpose. Bij draaien blijft de kop dus op zijn plaats ten opzichte van het lijf. Het gedraaide browserbeeld is een onafhankelijke controle op volume en overlap. De geposeerde Blender-platen vergelijken de illustraties in hun verschillende houdingen.

## Herkomst en keuzes

De bron is het [oorspronkelijke ontwerpblad](../../references/uliya-reference.jpg), aangeleverd door de eigenaar en geïdentificeerd in het [manifest](../../references/manifest.json). De vergelijking bevat uitsneden voor intern ontwerpwerk. Geen bronblad of viewer in de websitebuild. Geen extern diermodel, generatieve vervanging, upload, betaalde API of betaalde dienst. Three.js 0.180.0 (MIT) en de Khronos-validator (Apache-2.0) staan vast in de lokale npm-lockfile.

Het vertrekpunt was `research/vormstudies/Uliya.blend` uit [PR #13](https://github.com/E-AI-MODEL/soul/pull/13), commit `9deb5e4cf8096a8dc4df379ce87993bfd63345be`. De gemeten kop was 1,58 × 1,118 × 1,21 Blender-eenheden, het oogwit 0,435 × 0,212 × 0,462 en de iris 0,361 × 0,178 × 0,391. Het profiel had een korte, bijna verticale vleugel en een ondiepe romp. De oorspronkelijke scène is apart gerenderd. De nieuwe topologie is vanaf de hoofdvolumes opgebouwd, zonder overname van de opeenstapeling van losse basisvormen.

[Camera's, oriëntaties, bronpunten, palet en grenzen](targets.json) zijn vooraf vastgelegd in de eerste commit. Eén vormeenheid is 0,43 mm. De tekeningen geven geen gekalibreerde diepte of exacte gewrichtshoeken. Die zijn geïnterpreteerd. Het profiel kijkt 18° omhoog. Voor het portret op 45° draait het lijf 79° en de kop 32° om de verticale as om de vleugel links te tonen. De bovencamera kijkt op een 16° gekantelde kop. PR #13 behoudt zijn eigen vaste houding. De verhoudingen en pose samen bepalen de overeenkomst.

[Van grove vorm naar detail](review/steps.jpg) toont de opnieuw uitvoerbare bouwstappen. Kop en romp hebben doorlopende dwarsdoorsneden. De gelaatsschijven, wangen en oogkassen vloeien in de kop. De kap en borst gebruiken verspringende veerrijen met reliëf, pigment en fijne baarden. Onder de mantel lopen slagpennen over de flank naar de staart. Extra geometrie zit vooral in de oogleden, wimpers, gekromde snavel, oortjes, wangen, vrije veerranden, gekrulde tenen en vijf roze bloemblaadjes met gele meeldraden. De tekening van iris en lichtpunt zit op de gewelfde oogbol. De fijne glans reageert op de verlichting.

Cycles bakt pigment via EMIT, ruwheid via ROUGHNESS en reliëf via tangent-space NORMAL. De kop en borst gebruiken hun eigen oppervlak. Herhaalde UV-vakken krijgen elk een vlak bakmonster om conflicten tussen hergebruikte vleugel- en andere UV's te voorkomen. Dat zijn lokale materiaaldetails, geen volledige projectie van een hoogpoly-sculpt of gebakken omgevingsschaduw. De GLB bevat drie JPEG's zonder chroma-subsampling. Voor samenvallende punten met een nulvector vult de verpakker een loodrechte raakvector in. De positie en indices blijven intact. Het aantal staat in [geometry.json](geometry.json).

## Beoordeling

De blauwe lijn is de [handmatig gevolgde broncontour](outlines.json). Cirkels zijn de vooraf gekozen bronpunten, stippen de [handmatig afgelezen renderpunten](observed.json) in dezelfde volgorde. Die laatste moeten opnieuw worden afgelezen na vormwijzigingen. Reken op enkele pixels onzekerheid, vooral bij de grenzen tussen de kop en de nek, pluimuiteinden en afgedekte tenen. De bronuitsneden behouden de verhoudingen. Beide Blender-versies gebruiken dezelfde orthografische camera's, drie studiolampen, 24 Cycles-samples en 600 × 600 pixels. Voor PR #13 is de hoogte boven de grond genormaliseerd op 405 eenheden. Voor de nieuwe studie ligt de fysieke schaal vast.

IoU is de doorsnede van bronpolygoon en render met alpha boven 127, gedeeld door hun vereniging. Puntfouten zijn afstanden gedeeld door de beeldbreedte. ΔRGB is het grootste absolute verschil tussen de drie kanaalgemiddelden binnen de twee silhouetten, op 255. [comparison.json](comparison.json) bevat ook de spreiding van de helderheid en alle afzonderlijke punten. Richtwaarden voor beoordeling zijn IoU ≥ 0,85, maximaal 4% per punt en ΔRGB ≤ 20. Dit zijn interne ontwerpdoelen.

| Aanzicht | IoU #13 → nieuw | Gemiddelde puntfout #13 → nieuw | Grootste fout nieuw | ΔRGB nieuw |
|---|---:|---:|---:|---:|
| Voor | 0,809 → 0,881 | 4,87% → 1,23% | 3,14% | 11,21 |
| Profiel | 0,588 → 0,831 | 14,51% → 3,12% | 5,03% | 9,90 |
| Achter | 0,820 → 0,871 | 7,11% → 4,46% | 8,41% | 16,65 |
| Portret | 0,721 → 0,802 | 16,67% → 3,34% | 7,01% | 15,94 |
| Boven | 0,604 → 0,795 | 11,27% → 3,36% | 4,43% | 20,19 |

**Alleen het vooraanzicht haalt alle drie de grenzen.** Op 600 px zijn de afstanden tussen de iriscentra vooraan ongeveer 114 px op het blad, 111 px in #13 en 114 px in deze studie. In het portret is dat respectievelijk 116, 80 en 113 px. Het oogwit is nog vrij rond en de glans regelmatiger dan in de illustratie. De wangen zijn gladder, de onderrand van de kop en de nek liggen achteraan te laag. In profiel steekt de kop minder ver naar voren en is de staart dun. De pluimpunten en de romphouding wijken in het portret af. Van boven is het bruin te licht en blijven de rijen en de bevestiging van de bloem zichtbaar. De veerpunten en de borsttekening zijn nog regelmatiger dan het geschilderde voorbeeld. Visuele goedkeuring staat open.

| GLB | Bytes | Vertices | Driehoeken | Kleur / normaal / ruwheid (px per zijde) | RGBA8 + mips |
|---|---:|---:|---:|---:|---:|
| Klein | 1.773.372 | 14.825 | 22.596 | 1024 / 1024 / 512 | 12 MiB |
| Detail | 7.453.448 | 47.673 | 82.862 | 2048 / 2048 / 1024 | 48 MiB |

Beide GLB’s doorstonden de validator zonder fouten of waarschuwingen. De browser rapporteerde dezelfde aantallen driehoeken bij 390 × 844 en 1080 × 900. Het terugzetten met Home gaf in beide gevallen hetzelfde canvasbeeld als bij de start. Na heropening in Blender waren de vijf camera’s en de drie bakes aanwezig. Het portret uit het compacte Blender-bestand verschilde van de PNG-versie gemiddeld 0,83 rood, 0,68 groen en 0,71 blauw op 255, gemeten als absolute verschillen over het hele beeld.

## Reproduceren

Getest op Linux met Blender 4.3.2 inclusief de glTF-exporter en Cycles CPU, DejaVu Sans, Python 3.12 en Node 24. Gebruik een eigen Python-omgeving. De voorbeelden veronderstellen een lokaal Chromium-programma met WebGL 2 en SwiftShader.

```bash
cd research/uliya
sha256sum -c SHA256SUMS
npm ci --ignore-scripts
python -m pip install -r requirements.txt
export CHROMIUM=/pad/naar/chromium
node validate.mjs
python browser.py
bash baseline.sh
bash build.sh
python compare.py
```

De eerste drie tests kunnen op de meegeleverde bestanden draaien. De laatste drie opdrachten maken de oude renders, bouwen de studie opnieuw en tekenen de vergelijkingen. De baseline wordt zo nodig met git opgehaald op de vastgelegde commit. Alleen uitvoeren in een werkcheckout, want de scripts overschrijven de lokale studie-uitvoer. De hashcontrole geldt voor de ingecheckte exemplaren. Cycles, exportmetadata en Blender-bestanden kunnen per uitvoering licht verschillen. Tussenbestanden en logs staan in de genegeerde map `work/`.

De [browsermeting](browser.json) opent de viewer in Chromium via Playwright, test de detailkeuze, controleert de weergegeven driehoeken, drie texturen, twee tekenopdrachten en de WebGL-foutstatus, draait met slepen en vergelijkt de terugkeer met Home pixel voor pixel. De [glTF-controle](validation.json) gebruikt de Khronos-validator. De kleine versie heeft een bovengrens van 3 MiB en 40.000 driehoeken. De geschatte textuurlast veronderstelt RGBA8 inclusief alle mipniveaus. Dat is geen gemeten apparaatgeheugen. SwiftShader op Linux is softwarematige WebGL 2. Safari, WebKit, fysieke telefoons, GPU-prestaties, bewegingsanimatie en productie-integratie zijn niet getest.

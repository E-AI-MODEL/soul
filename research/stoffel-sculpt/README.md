# Stoffel, nieuwe sculpt

Onderzoeksmodel, nog niet goedgekeurd en nergens op de site gebruikt. Bron: `references/stoffel-reference.jpg` (voor, zij, achter, boven) en, voor de houding schuin van voren, `references/four-friends-portrait.jpg`.

![Voorkant](renders/vergelijk-voor.jpg)
![Zijkant](renders/vergelijk-zij.jpg)
![Achterkant](renders/vergelijk-achter.jpg)
![45 graden](renders/vergelijk-45.jpg)

Verder: [gezicht](renders/vergelijk-gezicht.jpg), [boven](renders/vergelijk-boven.jpg), [naast PR 12](renders/naast-pr12-voor.jpg), [WebGL in Chromium](renders/webgl-medium.jpg).

## Bestanden

| bestand | driehoeken | grootte | texturen huid / schild / ogen |
|---|---|---|---|
| `glb/stoffel-detail.glb` | 106.792 | 5,74 MB | 4096 / 2048 / 1024 |
| `glb/stoffel-medium.glb` | 44.180 | 2,65 MB | 2048 / 2048 / 512 |
| `glb/stoffel-licht.glb` | 21.355 | 1,17 MB | 1024 / 1024 / 512 |

Elk bestand heeft drie materialen met kleur, normaal, ruwheid en occlusie, en geen externe verwijzingen. De texturen zijn WebP (`EXT_texture_webp`). De sculpt zelf telt 11,7 miljoen driehoeken; die staat niet in git, maar `sculpt.py` maakt hem in twee tot drie minuten opnieuw.

## Werkwijze

1. `sculpt.py` bouwt het lijf als één doorlopende huid uit een afstandsveld. Plooien, oogleden, lippen en schubben zitten in de geometrie. Schild, schildrand, zon en acht planeten zijn aparte oppervlakken met eigen reliëf.
2. De camera's in `views.json` liggen vast op de pixels van het blad. Elke render heeft dus dezelfde uitsnede als de tekening, zonder achteraf te schalen.
3. De ooglidopening is niet op het oog gezet. De omtrek uit de voor- en de zijtekening is teruggeprojecteerd op de oogbol. De voortekening leidt; de buitenhoek, die van voren bijna niet te zien is, volgt de zijtekening. Ook de boog van de schildrand komt uit punten die in de voortekening zijn opgemeten.
4. `bake.py` reduceert de sculpt met behoud van normalen, met voorrang voor de driehoeken rond oogleden, mond, neusgaten en nagels. Vlakken die niemand kan zien vervallen. Daarna bakt Cycles kleur, normaal, ruwheid en occlusie.

## Metingen

Alles is gerenderd met dezelfde camera's, hetzelfde licht en dezelfde kleurinstelling (Standard). Silhouet is de overlap met de tekening (IoU, 1 is gelijk). Kleur is het gemiddelde kleurverschil over 29 vaste vlakken (CIEDE2000, 0 is gelijk). Alle waarden staan in `metingen.json`.

| model | voor | zij | achter | boven | kleurverschil |
|---|---|---|---|---|---|
| sculpt | 0,931 | 0,922 | 0,873 | 0,816 | 9,2 |
| GLB detail | 0,930 | 0,922 | 0,870 | 0,817 | 8,9 |
| GLB medium | 0,930 | 0,922 | 0,870 | 0,818 | 8,8 |
| GLB licht | 0,930 | 0,922 | 0,870 | 0,819 | 8,7 |
| PR 12, `detail.glb` | 0,908 | 0,889 | 0,853 | 0,836 | 13,1 |

PR 12 is hier op hoogte en middelpunt passend gemaakt. Zijn eigen cijfers zijn orthografisch en per aanzicht genormaliseerd, en zijn dus niet met deze tabel te vergelijken. Elk kleurvlak wordt in blad en render op precies dezelfde pixels gelezen.

| GLB tegen de sculpt | silhouet | SSIM | kleurverschil |
|---|---|---|---|
| detail | 0,992 tot 0,998 | 0,88 tot 0,94 | 1,2 tot 2,5 |
| medium | 0,991 tot 0,995 | 0,86 tot 0,93 | 1,3 tot 2,6 |
| licht | 0,986 tot 0,992 | 0,82 tot 0,90 | 1,7 tot 3,1 |

Silhouet zegt niets over het gezicht. Kijk daarvoor naar de beelden.

## Ronde 3: wenkbrauwboog, blik opzij, snuit en wang

![Gezicht: bron, ronde 2, nu, licht en medium](renders/ronde3-gezicht.jpg)
![Kop van opzij](renders/ronde3-zijkop.jpg)
![45 graden](renders/ronde3-45.jpg)
![Lichte en medium GLB in WebGL, ronde 2 en nu](renders/ronde3-webgl.jpg)

Meer: [voor](renders/ronde3-voor.jpg), [zij](renders/ronde3-zij.jpg), [achter](renders/ronde3-achter.jpg), [boven](renders/ronde3-boven.jpg).

Camera's, licht, maskers, meetpunten en kleurvlakken zijn niet aangeraakt. Nieuw is dat `landmarks.py --glb` dezelfde punten ook op de GLB's zelf meet; ronde 2 is daarmee opnieuw gemeten.

- **Boog.** De wenkbrauw volgde de lengtegraden van de oogbol en werd boven het oog samengeknepen. Hij ligt nu als ronde bult op vaste afstand van het ooglid, het hoogst boven de binnenste helft van het oog, met een ondiep dal erachter.
- **Blik.** De bovenrand van het oog loopt ronder door naar achteren. De donkere lijn wordt naar buiten toe dunner.
- **Snuit.** Stomper en voller van voren, met een opgevulde overgang naar oog en wang.
- **Kleur.** Een bredere, warmere gloed om de blos en een iets warmere schildrand.

| | sculpt ronde 2 | sculpt nu | licht ronde 2 | licht nu | medium ronde 2 | medium nu |
|---|---|---|---|---|---|---|
| oog links / rechts van voren, overlap | 0,882 / 0,873 | 0,872 / 0,863 | 0,886 / 0,875 | 0,873 / 0,870 | 0,882 / 0,874 | 0,872 / 0,865 |
| bovenrand oog links / rechts, te hoog (px) | 1,0 / 1,0 | 1,3 / 1,7 | 1,0 / 1,0 | 1,7 / 1,3 | 1,0 / 1,0 | 1,7 / 1,3 |
| oog opzij, overlap zoals het is | 0,358 | 0,373 | 0,359 | 0,373 | 0,359 | 0,373 |
| oog opzij, overlap zonder verschuiving door kophoek | 0,836 | 0,845 | 0,837 | 0,843 | 0,836 | 0,846 |
| oog opzij, te laag (px, boven / onder) | 19,7 / 16,7 | 19,3 / 16,7 | 19,7 / 17,0 | 19,0 / 16,7 | 19,7 / 16,7 | 19,3 / 17,0 |
| mond, overlap | 0,848 | 0,883 | 0,877 | 0,903 | 0,866 | 0,897 |
| iris links / rechts, afstand (px) | 0,9 / 1,6 | 0,9 / 1,6 | 0,9 / 1,6 | 1,0 / 1,6 | 1,0 / 1,6 | 1,0 / 1,6 |
| neusgat links / rechts, afstand (px) | 1,1 / 1,4 | 1,0 / 1,4 | 1,0 / 1,5 | 1,1 / 1,4 | 1,1 / 1,4 | 1,0 / 1,2 |
| schildrand laagste punt links / rechts (px) | 8,0 / 3,2 | 8,0 / 3,2 | 10,8 / 5,7 | 10,8 / 5,7 | 9,1 / 4,4 | 9,1 / 4,4 |
| schildrand buitenste punt links / rechts (px) | 5,1 / 5,4 | 5,1 / 5,4 | 3,5 / 4,1 | 3,5 / 4,1 | 9,1 / 8,9 | 9,1 / 8,9 |
| zon in bovenaanzicht, afstand (px) | 16,8 | 16,8 | 16,8 | 16,8 | 17,0 | 17,0 |
| silhouet voor | 0,931 | 0,931 | 0,930 | 0,930 | 0,930 | 0,930 |
| silhouet zij | 0,921 | 0,922 | 0,921 | 0,922 | 0,922 | 0,922 |
| silhouet achter | 0,873 | 0,873 | 0,871 | 0,870 | 0,870 | 0,870 |
| silhouet boven | 0,816 | 0,816 | 0,819 | 0,819 | 0,818 | 0,818 |
| kleurverschil, 29 vlakken | 9,3 | 9,2 | 8,9 | 8,7 | 9,0 | 8,8 |
| kleur voor, wang | 11,9 | 9,9 | 11,5 | 9,7 | 11,7 | 10,2 |
| kleur voor, rand | 25,6 | 26,4 | 25,9 | 26,6 | 25,9 | 26,2 |
| kleur zij, wang | 15,4 | 14,2 | 15,1 | 13,9 | 14,9 | 13,8 |
| kleur zij, rand midden | 5,5 | 2,8 | 5,4 | 2,7 | 5,4 | 2,8 |
| kleur zij, rand voor | 27,2 | 27,3 | 27,8 | 27,4 | 27,7 | 27,1 |
| kleur achter, rand | 3,0 | 1,8 | 3,4 | 1,9 | 3,0 | 1,9 |

Beter werden de mond, het oog van opzij, de wang en de schildrand van opzij en achter. Niet alles ging vooruit:

- **Oog van voren.** De overlap is 0,005 tot 0,013 lager en de bovenrand ligt 0,3 tot 0,7 px hoger dan in ronde 2. De rondere boog van opzij en de tekening van voren spreken elkaar hier tegen; gekozen is voor opzij en 45 graden.
- **Blik recht van voren.** Die verandert weinig. In het vlakke licht van het blad blijft hij iets strenger dan de bron, omdat de holte tussen oog en neusrug nog als een V leest.
- **Kleur.** Kruin (2,3 wordt 4,0), voorhoofd (2,7 wordt 3,6), wenkbrauw (7,7 wordt 9,4), schildrand van voren (25,6 wordt 26,4) en staart (2,3 wordt 4,7) wijken iets meer af. Kruin en staart veranderden doordat de kleurvlekken per schub niet meer op gladde huid liggen; die gaven naast het oog hoekige vlekken. Gemiddeld daalt het verschil.
- **Schildrand op de GLB's.** De punten zijn daar van de overgebleven hoekpunten gelezen en liggen dus iets anders dan op de sculpt. Aan de rand zelf is alleen de kleur veranderd.

### De achterkant van het schild

Hier is in deze ronde niets aan de vorm veranderd. Het blad tekent van achteren de zon en alle acht planeten recht van voren. Het model toont daar de zon plat op de kruin en vijf planeten: drie helemaal en twee half aan de zijkant. De kop is van achteren breder dan getekend en het schild is hoger en rechter dan de lage, brede boog op het blad. Dat is het grootste verschil dat Stoffel nog heeft. Het is niet op te lossen met één vast schild zonder zij- en bovenaanzicht los te laten; zie de proef met de zon hieronder.

## Proef in het echte kamp

![Stoffel in Kamp Otterstroom, licht en medium](renders/kamp.jpg)

In een losse checkout van `main` (`7cdcdcb`) is Stoffel op de steiger gezet. Hij wordt daar belicht met de eigen formules van het kamp: dezelfde zon, bladschaduw, lantaarns, nacht, nevel en kleurnabewerking als het hout en de stenen om hem heen. De wereld, de camera en de bestanden zijn die van de site. Alleen het materiaal voor een personage en een zachte grondschaduw zijn nieuw. Er is niets aan de site veranderd of gepubliceerd; de losse checkout is weer weg.

**Lees de tijden als verhouding, niet als snelheid.** Deze machine heeft geen grafische kaart: Chromium tekent in software (SwiftShader, 4 kernen), ook zonder Stoffel al veel te traag om te spelen. Over een iPhone of andere telefoon zegt dit niets.

| eerste keer laden, mediaan van 6 (hoogste) | licht | medium |
|---|---|---|
| bestand | 1,17 MB | 2,65 MB |
| uitpakken: mesh en plaatjes | 53 ms (56) | 113 ms (128) |
| eerste textuur-upload, alle 9 samen | 41 ms (48) | 158 ms (168) |
| zwaarste losse textuur | 7 ms (9) | 35 ms (40) |
| textuurgeheugen, berekend | 27 MB | 99 MB |

| tijd per beeld | zonder Stoffel | licht | medium |
|---|---|---|---|
| telefoonformaat 390 × 844, zuinige stand, mediaan | 688 ms | 758 ms | 746 ms |
| telefoonformaat 390 × 844, zuinige stand, p95 | 975 ms | 1063 ms | 918 ms |
| computerformaat 900 × 600, mediaan | 1759 ms | 1791 ms | 1785 ms |
| computerformaat 900 × 600, p95 | 2157 ms | 2202 ms | 2230 ms |
| driehoeken in beeld, telefoonformaat | 230.208 | 251.565 | 274.390 |

- Stoffel maakt het mediane beeld 10% (licht) en 8% (medium) langer op telefoonformaat, en 2% en 1% op computerformaat. Hij kost vier tekenopdrachten extra.
- Het verschil tussen licht en medium zit per beeld binnen de ruis van de meting; op telefoonformaat kwam medium zelfs iets lager uit. De p95 is gebaseerd op 48 en 40 beelden per variant en schommelt daardoor nog.
- Het echte verschil zit in het laden: medium vraagt bijna vier keer zoveel uploadtijd en textuurgeheugen. Op deze afstand is er weinig extra detail te zien. Voor het kamp is licht de logische keuze; medium past bij een scène van dichtbij.
- **In volle zon worden kop en poten te fel geelgroen** (derde beeld). De kampzon is veel sterker dan het licht van het blad. Dat vraagt een aparte afstemming als hij echt in het kamp komt. Bladschaduw op zijn lijf volgt dezelfde formule als de planken; een echte slagschaduw bestaat in het kamp niet, daarom ligt er een zachte vlek onder zijn poten.

Zelf draaien: `bash kamptest/opzetten.sh /tmp/kamp` en daarna `node kamptest/kamptest.mjs /tmp/kamp upload|beeld|plaat ...` (uitleg bovenin het bestand). Alle losse tijden staan in `kamptest/metingen.json`.

## Ronde 2: gezicht, rand, poten en zon

De beelden van ronde 2 staan in commit `cbfcad6`. "Nu" in dit stuk is de stand van toen.

Camera's, licht en maskers zijn gelijk gebleven. De punten in `landmarks.json` zijn op het blad gezet voordat er iets aan de vorm veranderde. De twee kleurvlakken die in de eerste ronde in de render waren verlegd, staan weer op dezelfde pixels als in de bron; de vorige ronde is daarmee opnieuw gemeten.

| sculpt | vorige ronde | nu |
|---|---|---|
| oog links / rechts, overlap van voren | 0,84 / 0,85 | 0,88 / 0,87 |
| bovenrand van het oog, te hoog | 4,7 px | 1,0 px |
| oog opzij, overlap zonder / met correctie voor de kophoek | 0,37 / 0,82 | 0,36 / 0,84 |
| mond, overlap | 0,82 | 0,85 |
| neusgaten, afstand links / rechts | 3,1 / 2,4 px | 1,1 / 1,4 px |
| iris, afstand links / rechts | 1,3 / 1,2 px | 0,9 / 1,6 px |
| laagste punt schildrand, afstand links / rechts | 17,6 / 13,5 px | 8,0 / 3,2 px |
| buitenste punt schildrand, afstand links / rechts | 1,1 / 2,5 px | 5,1 / 5,4 px |
| zon zichtbaar opzij / achter / 45 graden | 2354 / 1454 / 1351 px² | 2586 / 1661 / 1501 px² |
| silhouet voor / zij / achter / boven | 0,927 / 0,920 / 0,872 / 0,817 | 0,931 / 0,921 / 0,873 / 0,816 |
| kleurverschil, gemiddeld over 29 vlakken | 9,0 | 9,3 |

Niet alles ging vooruit:

- Het gemiddelde kleurverschil is iets hoger. Dat komt door één vlak, `zij/schildsteen`: het model laat daar nu bruine steen zien waar de bron oranje is (14,5 wordt 34,7). Zonder dat vlak daalt het gemiddelde van 8,9 naar 8,4. Het vlak telt gewoon mee en is niet verplaatst.
- De wang wijkt iets meer af (9,7 wordt 11,9), omdat de blos zachter is gemaakt.
- Het buitenste punt van de schildrand ligt verder van de bron, omdat de ronde rand lager uitbuikt.
- De rechteriris ligt 1,6 px van de bron (was 1,2) en de ongecorrigeerde overlap van het oog opzij is 0,36 (was 0,37).
- De lichte GLB is 1,18 MB (was 1,15).
- Het silhouet van boven is 0,001 lager door de rondere rand.

### De zon

Zij- en achteraanzicht tonen de zon recht van voren, het bovenaanzicht toont hem bovenop. Als tie-breaker zijn de twee eigen 3/4-scènes gebruikt. In `four-friends-landscape.jpg` ligt hij op de kruin. In `four-friends-portrait.jpg` ligt hij iets naar de kijker toe, maar daar staan de planeten ook onregelmatig, dus dat beeld is niet maatvast. Het hele patroon is als proef over een ongewijzigd schild naar achteren geschoven:

| verschuiving | zichtbaar van achteren | van opzij | 45 graden | afwijking in bovenaanzicht |
|---|---|---|---|---|
| 0 | 1455 px² | 2354 px² | 1351 px² | 17 px |
| 0,15 | 1896 | 2315 | 1258 | 31 px |
| 0,30 | 2504 | 2314 | 1165 | 44 px |
| 0,45 | 3289 | 2313 | 1050 | 58 px |

Schuiven helpt alleen van achteren en maakt opzij, 45 graden en boven slechter; het bovenaanzicht zet de zon zelfs iets naar voren. De plek blijft daarom de kruin. Wel ligt de kruin nu iets dieper en is de schijf hoger, zodat hij van alle kanten beter te zien is zonder boven het getekende profiel uit te steken. Het blijven acht planeten en er is geen truc per camerastand.

### Verbeterd in de GLB's

- Het detailgewicht voor de oogleden liep door over de wangen. Dat gaf in WebGL een lichte naad over de wang en verspilde driehoeken. Het gewicht stopt nu bij het ooglid.
- De occlusie werd over de randen van UV-eilanden heen vervaagd. Dat gebeurt nu per eiland.
- Ogen en mondholte zijn minder glad, zodat de browser er geen extra glimlicht of grijze waas op zet.

## Wat nog afwijkt

- **Schild van opzij en van achteren.** De zon blijft van opzij een platte schijf op de kruin en er zijn drie tot vijf planeten te zien in plaats van acht. Dat volgt uit één vast schild.
- **Lengte.** Van boven is het getekende schild bijna rond (1,06), terwijl voor en zij samen ongeveer 1,3 geven. Het model volgt voor en zij.
- **Kop van opzij.** De tekening kijkt daar ongeveer 12 graden hoger dan van voren. Het oog ligt daardoor in het model 17 tot 20 pixels lager. De overlap van het oog is zowel zonder als met correctie voor die verschuiving gemeten.
- **Ooghoek.** De bovenste buitenhoek van het oog is van voren nog hoekiger dan getekend. Lager zetten maakt het oog van voren 0,002 beter en van opzij 0,01 slechter.
- **Wenkbrauw.** De boog is nu rond en loopt door, maar is van opzij nog lager en minder dik dan getekend, met minder groen erboven.
- **Snuit opzij.** Stomper dan in ronde 2, maar hij wijst nog schuin naar beneden. Op het blad staat de kop van opzij ongeveer 12 graden hoger dan van voren.
- **Schildrand.** De hoeken hangen nu op de goede hoogte, maar het laagste punt ligt nog iets te ver naar buiten.
- **Achterpoten.** Het blad belicht achterpoten en staart even licht als de voorkant; onder een schild valt daar in echt licht schaduw. De kleur van die delen is daarom tot 17% lichter gemaakt. Dat is verf en geen licht: in een scène met veel licht van achteren ogen ze iets lichter dan de voorpoten.
- **Kleur.** `voor/rand`, `zij/rand voor` en `zij/schildsteen` vallen door vormverschil op een ander onderdeel dan in de bron. Ze tellen gewoon mee.
- **Niet gedaan.** Geen skelet of animatie, geen test op een echte telefoon, geen vergelijking met TRELLIS: in de repo staat geen TRELLIS-uitvoer, alleen het verslag van een geweigerde proef.

## Herkomst

Alle vorm en verf is eigen code op basis van de eigen SOUL-tekeningen. Er is geen generatief model, betaalde dienst of extern 3D-model gebruikt, en geen geometrie uit PR 12 of 13 overgenomen; die zijn wel bekeken en PR 12 is meegemeten. Gereedschap: Blender als Python-pakket (GPL, alleen als programma gebruikt), xatlas en meshoptimizer (MIT), numpy, scipy, scikit-image en Pillow. De tekeningen zelf zitten niet in de GLB's. De vergelijkingsbeelden bevatten wel uitsneden van het blad en horen, net als deze map, niet in `dist`.

## Zelf draaien

```bash
pip install -r requirements.txt
```
```bash
python sculpt.py /tmp/stoffel.npz 0.0085
```
```bash
python bake.py /tmp/stoffel.npz /tmp/uit medium
```
```bash
python preview.py /tmp/uit/stoffel-medium.glb /tmp/uit voor:2 zij:1.5 achter:2
```
```bash
python compare.py /tmp/uit /tmp/uit/vergelijking.jpg voor zij achter
```

`check.py` controleert de opbouw van de GLB's (12 nagels, zon en 8 planeten, wikkeling, UV, geen externe bestanden) en `webgl.mjs` laadt ze in een echte browser. De workflow `stoffel-sculpt.yml` doet beide en bouwt het lichte model opnieuw.

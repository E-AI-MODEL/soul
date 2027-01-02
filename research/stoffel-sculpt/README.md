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
| `glb/stoffel-detail.glb` | 106.789 | 5,81 MB | 4096 / 2048 / 1024 |
| `glb/stoffel-medium.glb` | 44.164 | 2,68 MB | 2048 / 2048 / 512 |
| `glb/stoffel-licht.glb` | 21.359 | 1,18 MB | 1024 / 1024 / 512 |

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
| sculpt | 0,931 | 0,921 | 0,873 | 0,816 | 9,3 |
| GLB detail | 0,930 | 0,922 | 0,870 | 0,817 | 9,0 |
| GLB medium | 0,930 | 0,922 | 0,870 | 0,818 | 9,0 |
| GLB licht | 0,930 | 0,921 | 0,871 | 0,819 | 8,9 |
| PR 12, `detail.glb` | 0,908 | 0,889 | 0,853 | 0,836 | 13,1 |

PR 12 is hier op hoogte en middelpunt passend gemaakt. Zijn eigen cijfers zijn orthografisch en per aanzicht genormaliseerd, en zijn dus niet met deze tabel te vergelijken. Elk kleurvlak wordt in blad en render op precies dezelfde pixels gelezen.

| GLB tegen de sculpt | silhouet | SSIM | kleurverschil |
|---|---|---|---|
| detail | 0,992 tot 0,998 | 0,88 tot 0,94 | 1,2 tot 2,4 |
| medium | 0,991 tot 0,995 | 0,86 tot 0,93 | 1,3 tot 2,6 |
| licht | 0,986 tot 0,992 | 0,81 tot 0,90 | 1,7 tot 3,1 |

Silhouet zegt niets over het gezicht. Kijk daarvoor naar de beelden.

## Ronde 2: gezicht, rand, poten en zon

![Gezicht, vorige ronde en nu](renders/ronde2-gezicht.jpg)
![Kop van opzij](renders/ronde2-zijkop.jpg)
![Lichte GLB in WebGL, vorige ronde en nu](renders/ronde2-webgl.jpg)

Meer: [voor](renders/ronde2-voor.jpg), [zij](renders/ronde2-zij.jpg), [achter](renders/ronde2-achter.jpg), [45 graden](renders/ronde2-45.jpg).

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
- **Ooghoek.** De buitenhoek van het oog is nog iets hoekiger dan getekend. Nog ronder maken zet het oog van voren te ver open.
- **Wenkbrauw en blik.** De boog is nu aanwezig, maar van opzij en op 45 graden nog lager, vlakker en minder dik dan getekend. De blik is daar iets strenger dan die van de bron. Dit is het grootste verschil dat nog in het gezicht zit.
- **Snuit opzij.** De snuit loopt schuiner af en lijkt langer dan in de zijtekening, die een kortere, rondere neus heeft.
- **Schildrand.** De hoeken hangen nu op de goede hoogte, maar het laagste punt ligt nog iets te ver naar buiten.
- **Achterpoten.** Het blad belicht achterpoten en staart even licht als de voorkant; onder een schild valt daar in echt licht schaduw. De kleur van die delen is daarom tot 17% lichter gemaakt. Dat is verf en geen licht: in een scène met veel licht van achteren ogen ze iets lichter dan de voorpoten.
- **Kleur.** `voor/rand`, `zij/rand voor` en `zij/schildsteen` vallen door vormverschil op een ander onderdeel dan in de bron. Ze tellen gewoon mee.
- **Niet gedaan.** Geen skelet of animatie, geen test op een telefoon, geen vergelijking met TRELLIS: in de repo staat geen TRELLIS-uitvoer, alleen het verslag van een geweigerde proef.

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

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
| `glb/stoffel-detail.glb` | 106.801 | 5,68 MB | 4096 / 2048 / 1024 |
| `glb/stoffel-medium.glb` | 44.186 | 2,58 MB | 2048 / 2048 / 512 |
| `glb/stoffel-licht.glb` | 21.366 | 1,15 MB | 1024 / 1024 / 512 |

Elk bestand heeft drie materialen met kleur, normaal, ruwheid en occlusie, en geen externe verwijzingen. De texturen zijn WebP (`EXT_texture_webp`). De sculpt zelf telt 9,8 miljoen driehoeken en is 270 MB; die staat niet in git, maar `sculpt.py` maakt hem in anderhalve minuut opnieuw.

## Werkwijze

1. `sculpt.py` bouwt het lijf als één doorlopende huid uit een afstandsveld. Plooien, oogleden, lippen en schubben zitten in de geometrie. Schild, schildrand, zon en acht planeten zijn aparte oppervlakken met eigen reliëf.
2. De camera's in `views.json` liggen vast op de pixels van het blad. Elke render heeft dus dezelfde uitsnede als de tekening, zonder achteraf te schalen.
3. De ooglidopening is niet op het oog gezet. De omtrek uit de voor- en de zijtekening is teruggeprojecteerd op de oogbol; de twee tekeningen verschillen daar ongeveer 0,1 rad. Ook de boog van de schildrand komt uit punten die in de voortekening zijn opgemeten.
4. `bake.py` reduceert de sculpt met behoud van normalen, met extra driehoeken rond ogen, mond en nagels. Vlakken die niemand kan zien vervallen. Daarna bakt Cycles kleur, normaal, ruwheid en occlusie.

## Metingen

Alles is gerenderd met dezelfde camera's, hetzelfde licht en dezelfde kleurinstelling (Standard). Silhouet is de overlap met de tekening (IoU, 1 is gelijk). Kleur is het gemiddelde kleurverschil over 29 vaste vlakken (CIEDE2000, 0 is gelijk). Alle waarden staan in `metingen.json`.

| model | voor | zij | achter | boven | kleurverschil |
|---|---|---|---|---|---|
| sculpt | 0,927 | 0,920 | 0,872 | 0,817 | 8,4 |
| GLB detail | 0,926 | 0,921 | 0,871 | 0,818 | 9,0 |
| GLB medium | 0,925 | 0,921 | 0,871 | 0,818 | 9,0 |
| GLB licht | 0,925 | 0,921 | 0,872 | 0,819 | 8,8 |
| PR 12, `detail.glb` | 0,908 | 0,889 | 0,853 | 0,836 | 14,0 |

PR 12 is hier op hoogte en middelpunt passend gemaakt. Zijn eigen cijfers zijn orthografisch en per aanzicht genormaliseerd, en zijn dus niet met deze tabel te vergelijken. Van boven scoort PR 12 iets beter dan dit model. De kleurvlakken zijn op het blad gekozen, maar twee ervan zijn in de render verlegd naar dezelfde plek op dít model. Voor PR 12 is het kleurverschil daardoor iets te streng.

| GLB tegen de sculpt | silhouet | SSIM | kleurverschil |
|---|---|---|---|
| detail | 0,994 tot 0,997 | 0,87 tot 0,94 | 1,2 tot 2,5 |
| medium | 0,992 tot 0,997 | 0,86 tot 0,93 | 1,4 tot 2,6 |
| licht | 0,990 tot 0,993 | 0,81 tot 0,90 | 1,7 tot 3,0 |

Silhouet zegt niets over het gezicht. Kijk daarvoor naar de beelden.

## Wat nog afwijkt

- **Schild van opzij en van achteren.** Het blad toont in zij- en achteraanzicht de zon recht van voren, terwijl het bovenaanzicht hem bovenop zet. Eén vast 3D-schild kan niet allebei. Dit model volgt het bovenaanzicht, dus van opzij zie je de zon plat van boven liggen en vier planeten in plaats van acht.
- **Lengte.** Van boven is het getekende schild bijna rond (1,06), terwijl voor en zij samen ongeveer 1,3 geven. Het model volgt voor en zij. Van boven steken kop en voorpoten daardoor te ver naar voren.
- **Kop.** Opzij kijkt de tekening ongeveer 12 graden hoger dan van voren; het model zit ertussenin. Van achteren is de getekende kop smaller. De slapen van het model zijn nog iets te hoekig.
- **Gezicht.** De plooi boven het ooglid en de wenkbrauwboog zijn vlakker dan getekend, de ogen staan daardoor iets opener. De sproetjes op de wang zijn nauwelijks te zien.
- **Kleur.** De achterpoten, de wang van opzij en de onderkant van de buik zijn donkerder dan op het blad, vooral door de schaduw van deze belichting. Het vlak `voor/rand` valt in de tekening in de schaduw en in de render in het licht.
- **Schildrand van voren.** De buitenhoeken hangen op het blad lager en ronder.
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

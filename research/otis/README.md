# Otis met zijn steen

**Vormstudie voor beoordeling.** Open [otis.blend](otis.blend) in Blender of start de lokale [draaiproef](index.html). De browser laadt [Portret](portrait.glb) en [Licht](light.glb) rechtstreeks. Sleep horizontaal, gebruik de vier vaste hoeken of kies **Kop**. **Kop recht** verandert de houding van de nek onafhankelijk van de camera. De GLB's hebben een vaste houding zonder animatierig.

## Herziening van PR #18

[Vergelijk bron, eerste versie en huidige versie op volle grootte](proof/revision.jpg). De uitsnede bij de 45°-renders toont het echte zijprofiel van de bron. De twee modellen staan daar onder dezelfde hoek. Onderin staan zowel de gekantelde als de rechte kop. De WebGL-camera’s en lampen zijn identiek aan die van [de eerste versie](https://github.com/E-AI-MODEL/soul/tree/c42efc3e354265160ace1b56e5a0e2f32d773c41/research/otis).

De twee snuithelften steken verder uit en de dunnere mondlijn volgt hun onderrand. De neus is matter. De bovenste oogrand loopt ronder en de wenkbrauwen hebben een zachtere boog. De schedel kreeg meer diepte. Een warmere kruin en korte taps toelopende haren verzachten de rand van wangen, oren en kruin. De overgang van nek naar rug is breder, de heupen zijn voller en de staartbasis sluit lager aan.

![Bron, eerste en tweede versie](proof/revision.jpg)

![Uitsnede bronblad en twee WebGL-portretten](proof/face.jpg)

![Portret en Licht in WebGL en Portret in Cycles](proof/views.jpg)

## Wat de tekeningen bepalen

Op het [originele blad](../../references/otis-reference.jpg) zit Otis voor en achter. In profiel loopt hij op vier poten. Ik koos het zittende portret met steen als basis. De illustratie van opzij geeft richting aan de uitstekende snuit, kleine oren en taps aflopende staart. De zittende staart buigt om de heup. Daardoor is de lengte in profiel sterk verkort. Het schuine portret geeft bij verschillen de doorslag voor de blik en de vorm rond de neus. De 45°-render is een extra controle van die volumes. Het blad bevat geen afzonderlijke zittende foto onder een exact gemeten hoek van 45°.

De doorsneden in [guide.json](guide.json) komen uit Hans' geïsoleerde TRELLIS-model. De robuuste diepte bij heup, hals, schedel en steen begrenst de reconstructie. De posities van de vingers, de diepte van de oogkassen en de wangovergang zijn interpretaties. Het bronblad geeft een bandbreedte voor de hoogte. Hier is één eenheid op de verkleinde tekening vertaald naar 1 mm.

[sculpt.py](sculpt.py) verbindt de volumes van staart, lijf, kop, oren en poten in één afstandsveld. Na extractie en afvlakking verwijdert lokale quadric error-vereenvoudiging vooral vlakken in rustige gebieden. De mediane oppervlakken van de huiddriehoeken zijn in Portret 4,081 mm² op de rug, 1,473 in het gezicht en 0,747 bij de tenen. De huid is na samenvoegen van UV-naden één gesloten component. Ogen, wenkbrauwen, neus, mond, sprieten en steen hebben afzonderlijke oppervlakken. De vacht gebruikt een herhaalde haartextuur met lokale kleuring. De rand heeft 645 korte haartjes in Portret, 92 in Licht. De huid zelf ging terug van 34.500 naar 31.200 driehoeken en van 11.000 naar 9.300 in Licht. Portret bevat meer vertices door de losse haarpunten en groeit daardoor met 29.244 bytes ondanks iets minder driehoeken. De vacht is nog gladder dan in de illustratie.

## Metingen

De vaste camera's en handmatig getrokken contouren staan in [baseline.json](baseline.json). Orthografisch beeldveld van 256 mm op 768 px, met vooraan het nulpunt op (121, 209) van het blad op 750 × 500. Achter gebruiken we (92, 378) met schaal 0,72 voor het kleinere paneel. Alle modellen krijgen dezelfde registratie per paneel. IoU is de doorsnede gedeeld door de vereniging van getekend en gerenderd masker. Een morfologische opening van twee renderpixels onderdrukt dunne haren. Voor de lopende zijpose ontbreekt een vergelijkbaar masker. De cijfers zijn gevoelig voor de handmatige contour en houding.

| Proef | Voor | Achter | Gemiddelde absolute sRGB-afwijking |
| --- | ---: | ---: | ---: |
| PR #13, opnieuw gerenderd in Cycles | 84,58% | 81,36% | 24,39 |
| TRELLIS 2K in WebGL | 82,54% | 77,74% | 35,78 |
| Portret in Cycles | 93,44% | 84,39% | 19,78 |
| Eerst · Portret in WebGL | 93,15% | 82,76% | 10,33 |
| Eerst · Licht in WebGL | 93,14% | 82,78% | 9,00 |
| Nu · Portret in WebGL | 93,41% | 84,37% | 4,22 |
| Nu · Licht in WebGL | 93,40% | 84,37% | 4,61 |

De achtercontour blijft onder de vooraf gekozen 90%, ook met rechte kop (van 84,26% naar 85,29%). De kop is breder en de heupcontour smaller dan achter op het blad. De zittende voorpose blijft leidend. De kleurgrens is 20 op 255. [check.py](check.py) vergelijkt zes vaste beeldplekken bij voorhoofd, snuit, buik, neus, heup en steen met de werkelijk getekende kleuren. Het gebruikt per plek de mediaan over 5 × 5 pixels op de eigen resolutie. De paletstalen zijn afzonderlijk vastgelegd. Verlichting, plaatsing en materiaal beïnvloeden deze uitkomst samen.

De zeven projectiefouten van Portret bedragen 1,49 / 0,60 / 1,10 / 0 / 0,99 / 0,04 / 1,00 px voor de pupillen, neus, steen, staartpunt en beide vooraan zichtbare voeten op de 750 px brede bron. Ook Licht blijft binnen 4 px. De punten komen uit de geëxporteerde geometrie. Wit geeft hun projectie, turkoois de getekende omtrek. Zie [alle metingen](proof/metrics.json) en [browsergegevens](proof/browser.json).

![Overlays en apart rechtop gezette kop](proof/outlines.jpg)

![PR 13, geïsoleerd TRELLIS en de nieuwe vorm](proof/compare.jpg)

## Belasting

| Bestand | Driehoeken | Tekenopdrachten | GLB in bytes | Geometriebuffers in bytes | Texturen | Geschatte RGBA8 met mipmaps |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Licht | 14.502 | 6 | 434.720 | 399.668 | 256² + 64² | 0,35 MiB |
| Portret | 52.680 | 6 | 1.558.444 | 1.450.972 | 512² + 128² | 1,42 MiB |
| TRELLIS 2K | 137.876 | 1 | 8.737.156 | 6.364.624 | 2 × 2048² | 42,67 MiB |

Chromium 131 met SwiftShader, Three.js 0.171.0 en Blender 4.3.2. De schatting rekent met vier bytes per texel maal 4/3. Werkelijk GPU-geheugen, snelheid en gedrag op een fysieke telefoon zijn niet gemeten. De twee nieuwe modellen gebruiken meer tekenopdrachten dan de geïsoleerde versie.

## Zelf bekijken en herhalen

Voer de opdrachten uit vanuit research/otis met Node en Python 3.12. Voor de draaiproef zijn alleen deze stappen nodig.

```sh
npm install --no-package-lock
npm test
python -m http.server 8080 --bind 127.0.0.1
```

Open [de lokale proef](http://127.0.0.1:8080/). De validator meldt voor beide modellen nul fouten en nul waarschuwingen. De suggesties over optionele bufferdoelen zijn informatief.

Voor herbouw en controle in een tweede terminal met Blender op PATH en DejaVu Sans beschikbaar:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python sculpt.py
npm test
blender -b -t 4 --python-exit-code 1 -P studio.py
python render.py
python check.py
```

Met CHROMIUM kan een lokaal browserpad worden gekozen. De scripts schrijven de GLB's, het ingepakte Blender-project en de bewijzen opnieuw. De oorspronkelijke TRELLIS-bestanden zijn alleen nodig om de doorsneden of de vergelijking te herhalen. Voor die volledige proef, na bovenstaande stappen:

```sh
T=/workspace/shared/soul-local-trellis
python guide.py "$T/otis-isolated.glb"
cp "$T/otis-isolated-2k.glb" trellis.glb
git fetch --depth 1 origin ed946af2884c6c19209496e0a887f13752ab0034 refs/pull/13/head
sh previous.sh
python before.py
python render.py --compare
python check.py
python plates.py
```

[before.py](before.py) laadt de twee eerste GLB’s en bijbehorende viewer uit de lokale Git-historie van commit c42efc3 in een tijdelijke map. Het controleert de oorspronkelijke camera- en lichtinstellingen vóór het renderen. Bij een ondiepe kloon kan deze commit ontbreken. Haal hem dan op met `git fetch --depth 1 origin c42efc3e354265160ace1b56e5a0e2f32d773c41`. De regressietest vereist voor beide modellen minimaal 93% vooroverlap en maximaal vier pixels per meetpunt. Met de eerdere beelden erbij moet ook de achteroverlap stijgen. De artistieke doelwaarde van 90% achter blijft open.

[previous.sh](previous.sh) gebruikt de historische Otis-sculptuur en de materiaalinstellingen uit PR #13 vóór de kleipassage. De historische camera wordt voor de vier metingen vervangen, met 0,011 Blender-eenheid per bronpixel. Het TRELLIS-model krijgt schaal 0,64 en een vaste verschuiving voor de lichaamsas. Het oorspronkelijke 2K-bestand heeft SHA-256 `aff0cb2458364ca5770ebbe6b01557780a42e23203bdaec9a7ad3c77fb3aab90`. Er is geen koppeling met de livewereld.

# Otis met zijn steen

**Vormstudie voor beoordeling.** Open [otis.blend](otis.blend) in Blender of start de lokale [draaiproef](index.html). De browser laadt [Portret](portrait.glb) en [Licht](light.glb) rechtstreeks. Sleep horizontaal, gebruik de vier vaste hoeken of kies **Kop**. **Kop recht** verandert de houding van de nek onafhankelijk van de camera. De GLB's hebben een vaste houding zonder animatierig.

![Uitsnede bronblad en twee WebGL-portretten](proof/face.jpg)

![Portret en Licht in WebGL en Portret in Cycles](proof/views.jpg)

## Wat de tekeningen bepalen

Op het [originele blad](../../references/otis-reference.jpg) zit Otis voor en achter. In profiel loopt hij op vier poten. Ik koos het zittende portret met steen als basis. De illustratie van opzij geeft richting aan de uitstekende snuit, kleine oren en taps aflopende staart. De zittende staart buigt om de heup. Daardoor is de lengte in profiel sterk verkort. Het schuine portret geeft bij verschillen de doorslag voor de blik en de vorm rond de neus. De 45°-render is een extra controle van die volumes. Het blad bevat geen afzonderlijke zittende foto onder een exact gemeten hoek van 45°.

De doorsneden in [guide.json](guide.json) komen uit Hans' geïsoleerde TRELLIS-model. De robuuste diepte bij heup, hals, schedel en steen begrenst de reconstructie. De posities van de vingers, de diepte van de oogkassen en de wangovergang zijn interpretaties. Het bronblad geeft een bandbreedte voor de hoogte. Hier is één eenheid op de verkleinde tekening vertaald naar 1 mm.

[sculpt.py](sculpt.py) verbindt de volumes van staart, lijf, kop, oren en poten in één afstandsveld. Na extractie en afvlakking verwijdert lokale quadric error-vereenvoudiging vooral vlakken in rustige gebieden. De mediane oppervlakken van de huiddriehoeken zijn in Portret 3,415 mm² op de rug, 1,407 in het gezicht en 0,676 bij de tenen. De huid is na samenvoegen van UV-naden één gesloten component. Ogen, wenkbrauwen, neus, mond, sprieten en steen hebben afzonderlijke oppervlakken. De eerste proef had bolle ogen, een vlakke mond en weinig scheiding tussen tenen. De tweede verplaatste de oogkassen naar binnen en maakte de twee snuithelften en de glimlach duidelijker. De laatste bewerking richtte zich op vingergreep, kuif, steen en kleur. De vacht gebruikt een herhaalde, procedurele haartextuur met lokale kleuring. De zachte losse haren langs de rand van de illustratie ontbreken grotendeels.

## Metingen

De vaste camera's en handmatig getrokken contouren staan in [baseline.json](baseline.json). Orthografisch beeldveld van 256 mm op 768 px, met vooraan het nulpunt op (121, 209) van het blad op 750 × 500. Achter gebruiken we (92, 378) met schaal 0,72 voor het kleinere paneel. Alle modellen krijgen dezelfde registratie per paneel. IoU is de doorsnede gedeeld door de vereniging van getekend en gerenderd masker. Een morfologische opening van twee renderpixels onderdrukt dunne haren. Voor de lopende zijpose ontbreekt een vergelijkbaar masker. De cijfers zijn gevoelig voor de handmatige contour en houding.

| Proef | Voor | Achter | Gemiddelde absolute sRGB-afwijking |
| --- | ---: | ---: | ---: |
| PR #13, opnieuw gerenderd in Cycles | 84,58% | 81,36% | 24,39 |
| TRELLIS 2K in WebGL | 82,54% | 77,74% | 35,78 |
| Portret in Cycles | 93,19% | 82,79% | 19,22 |
| Portret in WebGL | 93,15% | 82,76% | 10,33 |
| Licht in WebGL | 93,14% | 82,78% | 9,00 |

De achtercontour blijft onder de vooraf gekozen 90%, ook met rechte kop (84,26%). De kop is breder en de heupcontour smaller dan achter op het blad. De zittende voorpose blijft leidend. De kleurgrens is 20 op 255. [check.py](check.py) vergelijkt zes vaste beeldplekken bij voorhoofd, snuit, buik, neus, heup en steen met de werkelijk getekende kleuren. Het gebruikt per plek de mediaan over 5 × 5 pixels op de eigen resolutie. De paletstalen zijn afzonderlijk vastgelegd. Verlichting, plaatsing en materiaal beïnvloeden deze uitkomst samen.

De zeven projectiefouten van Portret bedragen 1,89 / 1,42 / 1,80 / 0 / 3,48 / 0,03 / 1,00 px voor de pupillen, neus, steen, staartpunt en beide vooraan zichtbare voeten op de 750 px brede bron. Ook Licht blijft binnen 4 px. De punten komen uit de geëxporteerde geometrie. Wit geeft hun projectie, turkoois de getekende omtrek. Zie [alle metingen](proof/metrics.json) en [browsergegevens](proof/browser.json).

![Overlays en apart rechtop gezette kop](proof/outlines.jpg)

![PR 13, geïsoleerd TRELLIS en de nieuwe vorm](proof/compare.jpg)

## Belasting

| Bestand | Driehoeken | Tekenopdrachten | GLB in bytes | Geometriebuffers in bytes | Texturen | Geschatte RGBA8 met mipmaps |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Licht | 15.834 | 6 | 467.276 | 432.208 | 256² + 64² | 0,35 MiB |
| Portret | 52.868 | 6 | 1.529.200 | 1.421.720 | 512² + 128² | 1,42 MiB |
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
python render.py --compare
python check.py
python plates.py
```

[previous.sh](previous.sh) gebruikt de historische Otis-sculptuur en de materiaalinstellingen uit PR #13 vóór de kleipassage. De historische camera wordt voor de vier metingen vervangen, met 0,011 Blender-eenheid per bronpixel. Het TRELLIS-model krijgt schaal 0,64 en een vaste verschuiving voor de lichaamsas. Het oorspronkelijke 2K-bestand heeft SHA-256 `aff0cb2458364ca5770ebbe6b01557780a42e23203bdaec9a7ad3c77fb3aab90`. Er is geen koppeling met de livewereld.

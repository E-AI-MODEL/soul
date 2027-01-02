# Stoffel in Blender

Onderzoeksmodel voor visuele beoordeling. Alle bestanden blijven onder `research/stoffel`. Open [de master](Stoffel.blend) in Blender 4.3.2 en kies de opgeslagen camera. De zes kleurtexturen zitten in het bestand. De GLB's bevatten uitsluitend het personage. Er is geen rig of animatie.

![Stoffel in driekwartaanzicht](portret.png)

## Vergelijking met de ontwerpplaat

[Volledige ontwerpplaat](../../references/stoffel-reference.jpg)

![Ogen op vrijwel gelijke kopbreedte, bron links en nieuwe master rechts](ogen-naast-bron.png)

Met een kopbreedte van circa 385 pixels bedraagt de afstand tussen de donkere pupilcentra ongeveer 189 pixels in de bron en 186 in de render. De donkere kern meet links 52 × 52 pixels in de bron en 45 × 50 in de render. De oogopening zelf is ongeveer 104 pixels breed in de bron en 109 in de render, handmatig afgelezen inclusief ooglid. De donkere kern is gevoelig voor highlights, kleur en de gekozen drempel. De binnenhoeken staan nog iets dichter bij elkaar dan op de plaat.

De oogopeningen zijn breder en hoger gemaakt. De pupillen liggen dichter bij elkaar. De onderoogleden volgen het snijvlak van het oogwit met de wang. De iris wordt donkerder aan de rand. De bovenlip en de mondhoeken zijn verlaagd.

![Ontwerpplaat, eerdere master van 67f3a6b en nieuwe master](vergelijking.jpg)

De eerste kolom bevat uitsneden van de aangeleverde illustratie, de tweede toont de eerste versie van deze PR en de derde de huidige renders. Elke uitsnede is uniform geschaald. De kleur van de huid varieert minder sterk op de kruin. De voorpoten staan iets verder naar voren. De hals is smaller geworden en de blik gaat iets omhoog.

| Voorkant | Zijkant |
| --- | --- |
| ![Voor](voor.png) | ![Zij](zij.png) |
| De brede kop, warme bruine irissen, neusgaatjes, wangblos en open lach volgen het voorbeeld. De hals is breder en meer van het schild is zichtbaar naast de kop. | De opgewipte snuit, gele buik en aflopende schildrand zijn herkenbaar. De overgang van de hals naar de buik is steiler. De bron laat meer van de bovenkant van het schild zien. |
| **Achterkant** | **Bovenkant** |
| ![Achter](achter.png) | ![Boven](boven.png) |
| De staart staat tussen de achterpoten. De achterkop komt hoger boven het schild uit. De illustratie toont meer medaillons tegelijk. | Eén zon, drie banen en acht kleine medaillons. De gestrekte kop neemt meer ruimte in en de voeten steken minder uit. De ontwerpplaat toont een compactere houding. |
| **Ogen en snuit** | **Buik en tenen** |
| ![Ogen](ogen.png) | ![Onder](onder.png) |

De voorpoten en achterpoten zijn apart gevormd. Elke voet draagt drie crèmekleurige tenen. De ogen hebben een eigen oogwit, iris, pupil, bovenlid en twee lichtpuntjes. Mond en tong volgen de gebogen huid als aparte oppervlakken. De mond heeft geen volledige mondholte. De buikplaat heeft een groef in het midden, gebogen dwarsnaden en kleinere vakken bij de hals. De schalen zijn nog regelmatiger dan in de illustratie. De master bestaat uit overlappende onderdelen en is niet voorbereid op 3D-printen.

### Vorm zonder kleur

| Driekwart | Profiel | Achter |
|---|---|---|
| ![Driekwart](Stoffel-klei-0.png) | ![Opzij](Stoffel-klei-1.png) | ![Achter](Stoffel-klei-2.png) |

Dezelfde master met één mat materiaal, zonder kleurkaarten of gesimuleerd reliëf. De mond leest in deze versie minder duidelijk. De opname van de leeuwenwelp diende als referentie voor de afwerking, de ontwerpplaat bepaalt Stoffels vorm.

## Metingen

| Bestand | Driehoeken | Bytes |
| --- | ---: | ---: |
| [Blender-master](Stoffel.blend) | 1.379.415 | 23.629.408 |
| [Ultra](ultra.glb) | 459.864 | 9.968.072 |
| [Detail](detail.glb) | 143.685 | 3.545.900 |
| [Medium](medium.glb) | 48.226 | 1.560.508 |
| [Licht](licht.glb) | 18.243 | 907.964 |

[Controle na heropenen](metingen.json) meet de driehoeken zonder studiovloer, koppelt de tenen aan de dichtstbijzijnde poot en telt de benoemde onderdelen en geladen texturen. De detailniveaus gebruiken dezelfde oppervlakken met verschillende aantallen segmenten. Het UV-bakscript berekent zes kleurkaarten voor kop, huid, iris, buikschild, schild en rand. De master gebruikt ook subtiel reliëf via de materiaalnodes. De GLB's bevatten de gebakken kleurkaarten als JPEG. Er is geen afzonderlijke normal- of AO-bake. Prestaties op telefoons zijn niet getest.

| Master in Cycles | Lichtste GLB opnieuw ingelezen in dezelfde studio |
| --- | --- |
| ![Master](portret.png) | ![Licht](licht.png) |

### Hoe goed past de omtrek?

[PR #3 op 331706e](https://github.com/E-AI-MODEL/soul/blob/331706e36fd85998fa8840afa0a76fd9bd699680/source/public/sterrenwereld/sterren.js#L379-L671) bouwt het lichaam uit een afstandsveld. Het uitgevoerde model inclusief schild en gezicht telt 100.286 driehoeken. De breedte gedeeld door de hoogte is 1,20. De ontwerpplaat geeft vooraan ongeveer 0,88 en de master meet 0,88.

| Orthografische projectie | PR #3 | Eerste master | Huidige master |
| --- | ---: | ---: | ---: |
| Voor | 62,9% | 93,1% | 92,7% |
| Zij | 76,9% | 84,5% | 85,6% |
| Achter | 60,2% | 83,1% | 82,7% |
| Boven | 77,9% | 63,7% | 66,0% |

De percentages meten de doorsnede gedeeld door de vereniging van twee silhouetten (IoU). Het script selecteert het grootste aaneengesloten kleurvlak per bronuitsnede, vult gaten en projecteert alle driehoeken met behoud van verhoudingen gecentreerd in het bronkader. Voor en achter hebben dezelfde geometrische buitenvorm. De brontekeningen en uitsneden verschillen. Deze schatting is gevoelig voor schaduwen, perspectief en houding. Ze beoordeelt geen expressie, kleuren of materiaal. De studiorenders gebruiken licht verhoogde camera's voor de leesbaarheid.

## Reproduceren

Voer dit uit in een schone kopie in deze map. De scripts overschrijven gelijknamige uitvoer. Gebruikt zijn Blender 4.3.2 met Cycles op de CPU, Python met NumPy, Pillow en SciPy, ImageMagick, Node en de gratis Open Image Denoise-filter via oidn 0.2.1. Zonder OIDN_PATH blijft de render ongefilterd.

```sh
python -m pip install numpy scipy pillow
python -m pip install --no-deps --target /tmp/stoffel-oidn oidn==0.2.1
export OIDN_PATH=/tmp/stoffel-oidn
python bake.py
for m in master ultra detail medium licht; do
  blender -b -t 5 --python-exit-code 1 -P model.py -- "$m" || exit 1
done
blender -b Stoffel.blend -t 5 --python-exit-code 1 -P views.py
blender -b Stoffel.blend -t 3 --python-exit-code 1 -P glb_preview.py
blender -b --python-exit-code 1 -P check.py
blender -b Stoffel.blend --python-exit-code 1 -P clay.py
bash compare.sh
python oogmeting.py
python review.py /tmp/Stoffel.html
git fetch origin refs/pull/3/head
python silhouette.py
```

De vergelijking leest de vaste Git-commit van PR #3. Het script voert alleen de modelcode en bijbehorende Three.js-bundel uit met lege vervangers voor de canvastexturen. Geen van de experimenten wijzigt de website.

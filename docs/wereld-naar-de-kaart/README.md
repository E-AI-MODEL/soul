# De wereld in de vormen en kleuren van de kaart · 2 januari 2027

Alle beelden zijn renders van deze branch naast `references/world-map.jpg` en `references/world-panorama.jpg`. "Voor" is main `1df4827`.

| Blad | Wat het toont |
| --- | --- |
| [bronnen-voor-na.jpg](bronnen-voor-na.jpg) | kaart, panorama, voor, na: bergen, rots, vlakte, bos, sparren, Koningsboom, struiken |
| [computer-voor-na.jpg](computer-voor-na.jpg) | vier plekken, 1280 × 800 |
| [telefoon-voor-na.jpg](telefoon-voor-na.jpg) | vier plekken, 390 × 844, lichte versie |
| [andere-plekken-voor-na.jpg](andere-plekken-voor-na.jpg) | Eloria, Spar van Uliya, kamp, moeras, kust |
| [kleuren.jpg](kleuren.jpg) | donker, midden en licht per materiaal: helderheid en tint in graden |
| [kaartmorph.jpg](kaartmorph.jpg) | de kaart die de 3D-wereld wordt, liggend en staand |
| [overgang.jpg](overgang.jpg) | laatste filmbeeld, 3D en terugvalbeeld naast elkaar |

## Kleur tegen de bronnen

Afstand in CIELAB (ΔE76, lager is dichter bij de bron), gemiddelde van vaste vakken.

| | tegen | voor | na |
| --- | --- | --- | --- |
| loofbos | kaart | 17,3 (tint 120°) | 11,8 (tint 108°; kaart 86°, panorama 113°) |
| rots | kaart | 17,6 | 12,4 |
| Runevaar | kaart | 9,0 | 2,8 |
| vlakte | kaart | 16,1 | 14,5 |
| verre bergen | panorama | 4,8 | 7,0 |

Bij de verre bergen is het gemiddelde verder weg, omdat ze donkerder zijn. De drie tonen apart liggen dichterbij in blauw: donker 272° (was 302°, panorama 260°). De lichte toon blijft achter: helderheid 72, panorama 80.

## Rekentijd

Software-weergave zonder videokaart, zelfde camera's, beste van de rondes. **Dit is geen meting op een telefoon of computer van een lezer** en zegt niets over beelden per seconde.

| | mediaan voor → na | p95 voor → na |
| --- | --- | --- |
| 390 × 844, wereld, Berg en Dal, Runevaar (3 rondes) | 326 → 259 ms | 553 → 338 ms |
| 390 × 844, Koningsboom, Spar, Eloria, Grus (3 rondes) | 416 → 260 ms | 603 → 357 ms |
| 1280 × 800, dezelfde zeven (1 ronde) | 1949 → 1183 ms | 2897 → 1830 ms |

Wat eruit ging is werk dat niemand ziet: planten worden van dichtbij naar ver getekend, daarna het land, de verte en de lucht. Het land leest de oude steen niet meer waar de nieuwe rots hem afdekt of waar de grond vlak is. Met en zonder deze besparing is op 30 standen vergeleken, op computer- en telefoonvorm: het gemiddelde verschil is hooguit 0,015 van 255. Resolutie, afstanden en kwaliteitsstappen zijn niet verlaagd.

Op een echte videokaart kan de winst kleiner of groter zijn.

## Nog niet goed

- Struiken van heel dichtbij zijn te veel een stapel ballen. In de bomen aan de kust zie je minder stammen dan in de kaart.
- Rond het kamp en achter de Spar van Uliya staan nog bomen in de oude bladvorm.
- De landvormen van Berg en Dal zijn te glad en te rond; alleen het oppervlak is beter.
- Het goud op de verre bergen is zacht. Het panorama is daar lichter.
- In de mist van Eloria zijn nog vaag een paar losse bladbollen te zien.

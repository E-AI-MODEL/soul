# Eerste vormstudies van Lio, Uliya en Otis

De linker kolom toont uitsneden uit de originele ontwerpplaten. Rechts staan de nieuwe Cycles-renders. Alleen de schaal en uitsnede zijn aangepast voor de vergelijking. De volledige renders staan in deze map.

![Links de bron, rechts de studie](vergelijking.jpg)

### Lio

[Ontwerpplaat](../../references/lio-reference.jpg) · [Blender-studie](Lio.blend) · [Kleurrender](Lio.png)

De voxelbewerking verbindt schouders, achterpoten en staart met de romp. De kop en wangen hebben een eigen doorlopende huid. De kuif, wangplukken, nek en staartpluim zijn gebogen volumes die vanuit meerdere hoeken zichtbaar blijven. De opname van het draaiende grijze model diende als referentie voor de vorm. De studiepootjes staan dichter op elkaar dan op de plaat en de manen blijven regelmatiger dan in de opname.

| Driekwart | Profiel | Achter |
|---|---|---|
| ![Lio](Lio-klei-0.png) | ![Lio opzij](Lio-klei-1.png) | ![Lio achter](Lio-klei-2.png) |

### Uliya

[Ontwerpplaat](../../references/uliya-reference.jpg) · [Blender-studie](Uliya.blend) · [Kleurrender](Uliya.png)

De schuine kop, oranje snavel, roze bloem, wimpers, twee pluimoortjes en overlappende vleugel-, kop- en rugveren zijn in 3D gemodelleerd. De borsttekening is nog te regelmatig en de gezichtssluier moet zachter overlopen naar de wangen.

| Driekwart | Profiel | Achter |
|---|---|---|
| ![Uliya](Uliya-klei-0.png) | ![Uliya opzij](Uliya-klei-1.png) | ![Uliya achter](Uliya-klei-2.png) |

### Otis

[Ontwerpplaat](../../references/otis-reference.jpg) · [Bestaande sculptuur op ed946af](https://github.com/E-AI-MODEL/soul/blob/ed946af2884c6c19209496e0a887f13752ab0034/research/otis/blender_otis.py) · [Close-up](Otis.png)

De maker van de bestaande sculptuur leverde de geometrie, het skelet en de houding. Deze proef verandert in het geheugen de steentextuur, neuskleur, lichtsterkte en camera. De kleinere korrel laat de steen gladder ogen. De onderkant van de ogen verdwijnt deels achter de snuit. De zittende houding verschilt van de staande zijaanblik op het blad. Er is geen tweede Otis-master opgeslagen.

| Driekwart | Profiel | Achter |
|---|---|---|
| ![Otis](Otis-klei-0.png) | ![Otis opzij](Otis-klei-1.png) | ![Otis achter](Otis-klei-2.png) |

### Reproduceren

Deze map is uitsluitend voor onderzoek. Er zijn geen wijzigingen aan de website of bestaande personagebranches. De kleirenders van Lio en Uliya laten de basisvorm zien vóór het aanbrengen van korte haren. De kleurversies bevatten 90.788 korte haren voor Lio en 85.124 dons- en veerhaartjes voor Uliya. Beide modellen bewaren die haren als afzonderlijke geometrie in de opgeslagen houding. Er is geen animatietest, printcontrole of mobiele validatie uitgevoerd.

Gebruik Blender 4.3.2, Python, Pillow, NumPy en ImageMagick. Voer dit vanuit de repositoryroot uit in een schone kopie. De opdrachten vervangen de gelijknamige onderzoeksbestanden. Het Otis-script gebruikt een vaste broncommit.

```sh
python -m pip install --no-deps --target /tmp/dieren-oidn oidn==0.2.1
export OIDN_PATH=/tmp/dieren-oidn
d=research/vormstudies
for n in Lio Uliya; do
  blender -b --python-exit-code 1 -P "$d/studies.py" -- "$n"
  blender -b "$d/$n.blend" --python-exit-code 1 -P "$d/clay.py"
  blender -b "$d/$n.blend" --python-exit-code 1 -P "$d/fur.py"
  blender -b "$d/$n.blend" --python-exit-code 1 -P "$d/fur.py"
done
git fetch origin research/otis-source-sculpt
export OTIS_SCRIPT=$(mktemp)
git show ed946af2884c6c19209496e0a887f13752ab0034:research/otis/blender_otis.py > "$OTIS_SCRIPT"
blender -b --factory-startup --python-exit-code 1 -P "$d/otis.py"
(cd "$d" && bash compare.sh)
```

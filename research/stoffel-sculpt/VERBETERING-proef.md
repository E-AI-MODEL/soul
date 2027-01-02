# Stoffel — drie verbeteringen uit de visuele kwaliteitsproef

Researchbranch afgeleid van de stand van PR #17
(`claude/relaxed-euler-5yerf3`, commit `6febdcaf`). PR #17, PR #19, de
live-site en het werk van Claude/Codex zijn niet aangeraakt. Niet mergen,
niet publiceren zonder oordeel van Hans.

Bron: onafhankelijke visuele kwaliteitsproef (PR #17 vs `references/`),
drie afwijkingen gerangschikt op impact × uitvoerbaarheid. De originele
illustratie blijft leidend; voorsilhouet, verhoudingen, kopgrootte,
oogafstand, 4 poten, 3 tenen per poot, buikpantser-segmentatie en
1 zon + precies 8 planeten zijn behouden. Geen extra polygonen, geen
fijnere texturen, geen rig.

## Wat er veranderd is

### 1. Schildkoepel en zonnestelsel-motief
- `sculpt.py`: `shell_height` is nu een doorlopende ronde cosinuscurve;
  koepelhoogte boven de rand −15% (kruin 2.63 → 2.41), rand op r = 1
  exact ongemoeid, onderkant niet verbreed.
- Oranje rand 40% dunner in hoogte (`rim`: sectie onder de bovenkant
  × 0.60), flanklip volgt mee.
- Zon +40% diameter (`SUN_R` 0.385 → 0.539) met hogere lift
  (`SUN_LIFT` 1.45 → 1.60), als verhoogde schijf in plaats van platte kap.
- Planeetring 15% naar binnen (`RINGS` 0.735 → 0.625), planeten +10%
  (`PLANET_R` 0.160 → 0.176); binnen-/buitenring en steenbanen volgen.

### 2. Oogconstructie
- Iris +30% diameter (`ir` 0.193 → 0.251, pupil mee), doel
  irisbreedte ≈ 65–70% van de oogopening.
- Oogopening ronder (`LID` hoogte × 1.10), minder wit aan de voorkant.
- Blik naar binnen en omhoog (`GAZE` x 0.235 → 0.16, z −0.03 → 0.06).
- Wenkbrauwboog dunner (`BROW_RIDGE` 0.036 → 0.026, pad 0.012 → 0.009),
  liner dunner (0.021 → 0.014) en warmbruin (`lijn` 0c0402 → 3a1c0c).
- Oogafstand en oogpositie ongewijzigd.

### 3. Kleurtemperatuur en materiaalcontrast
- Schildbasis lichter/warmer (`steen` 6c3010 → 8a4a1c), voeg lichter
  (46200c → 6b3a16), groefcontrast −40% (mix 0.85 → 0.51), plaatcontrast
  en korrel omlaag. Geen extra textuurdetail.
- Kop/poten groener (`groen` bcbf06 → a8c408, `donker`, `net`, `wenk`
  mee), snuit/buik goudgeel gehouden (`geel`, `buik` vrijwel gelijk).
- Wangblos sterker (`wang` ee7420 → f06a18, mix 0.54 → 0.65), mond
  smaller (`MOUTH_W` 0.402 → 0.375) en minder zwart (4a0f0c → 5a2418).
- Randoranje minder verzadigd (`rand` f08a04 → e07f14).

## Uitvoerbare route en metingen

Blender/bpy is in deze omgeving niet beschikbaar, dus de sculpt opnieuw
bakken kon hier niet. Daarom staat er `verbeter_glb.py`: dat past
dezelfde getallen direct toe op de bestaande medium-GLB uit PR #17
(geometrie-vervorming + textuur-herkleuring, normalen opnieuw berekend)
en meet voor/na. Zo is elke ingreep aantoonbaar gedaan in plaats van
alleen als parameter genoteerd. Zodra bpy beschikbaar is, is `sculpt.py`
de bron om opnieuw te bakken; de GLB-route is dan de controle.

Gemeten op `stoffel-medium.glb` (zie `metingen-verbetering.json`):

| meting | voor | na | verschil |
|---|---|---|---|
| koepel boven zijrand | 1.544 | 1.285 | -16.8% |
| randhoogte zij | 0.556 | 0.342 | -38.5% |
| zon span x | 1.027 | 1.548 | +50.7% |
| planeetring r mediaan | 0.78 | 0.672 | -13.8% |
| planeet span x mediaan | 0.431 | 0.495 | +14.8% |
| schildbruin mediaan | 0.353/0.165/0.059 | 0.463/0.208/0.071 | ~+30% licht |
| randoranje mediaan | 0.882/0.478/0.012 | 0.808/0.467/0.078 | minder verzadigd |
| huidgroen mediaan | 0.725/0.741/0.024 | 0.663/0.749/0.027 | groener (R omlaag) |
| iris+pupil px | 17634 | 32816 | +86.1% |

Voor/na-renders (voor, zij, achter, 45°, boven) zijn gemaakt onder
identiek licht en identieke camera/framing; binaire renders en de
na-GLB kunnen via de snapshot-push niet mee (UTF-8-only) en staan als
losse bestanden bij de oplevering aan Hans.

## Eerlijke grenzen

- De GLB-route vervormt een gebakken mesh; de definitieve vorm hoort uit
  een nieuwe bake van `sculpt.py` te komen. Kleine naden waar medaillons
  verplaatst zijn, zijn in de renders te beoordelen.
- Zon +40% en planeten naar binnen brengen zonrand en planeetbinnenrand
  dicht bij elkaar; de zon ligt hoger als schijf, zoals de bron toont.
- Geen test op fysieke telefoon/WebKit; geen rig/animatie in deze ronde.

#!/usr/bin/env python3
"""Controleer de drie proef-verbeteringen aan de metingen en invarianten.
Gebruik: test_verbetering.py METINGEN.json [NA.glb]"""
import json
import struct
import sys

m = json.load(open(sys.argv[1]))
v, n = m["voor"], m["na"]


def pct(key):
    return (n[key] / v[key] - 1) * 100


checks = [
    ("koepel 12-18% lager", -18 <= pct("koepel_boven_zijrand") <= -12),
    ("rand 35-45% dunner", -45 <= pct("randhoogte_zij") <= -35),
    ("zon ~40% groter (masker benadert)", 25 <= pct("zon_span_x") <= 55),
    ("planeetring 15-20% naar binnen", -20 <= pct("planeetring_r_mediaan") <= -10),
    ("planeten 10-15% groter", 8 <= pct("planeet_span_x_mediaan") <= 20),
    ("iris ~+30% diameter (oppervlak +55..+90%)", 55 <= pct("iris_plus_pupil_px") <= 90),
    ("schildbruin lichter", sum(n["schildbruin_mediaan"]) > sum(v["schildbruin_mediaan"]) * 1.2),
    ("huid groener (R omlaag t.o.v. G)",
     n["huidgroen_mediaan"][0] / n["huidgroen_mediaan"][1]
     < v["huidgroen_mediaan"][0] / v["huidgroen_mediaan"][1]),
    ("randoranje minder verzadigd", n["randoranje_mediaan"][2] > v["randoranje_mediaan"][2]),
]

if len(sys.argv) > 2:
    d = open(sys.argv[2], "rb").read()
    assert d[:4] == b"glTF", "geen GLB"
    ln = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20 + ln])
    checks.append(("3 meshes behouden (Huid/Ogen/Schild)", len(g["meshes"]) == 3))
    checks.append(("geen rig toegevoegd", "skins" not in g))

failed = [name for name, ok in checks if not ok]
for name, ok in checks:
    print(("OK  " if ok else "FAIL"), name)
sys.exit(1 if failed else 0)

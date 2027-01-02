"""sheet.py SCULPTDIR GLBDIR PR12DIR OUTDIR [OLDDIR SMALLDIR]   the comparison panels in renders/.

Source | sculpt | GLB | silhouette; with OLDDIR also source | previous round | now | GLB licht | GLB medium."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from compare import H as HERE
from compare import SHEET, V, load, sheet_mask

FONT = ImageFont.load_default(22)


def panel(items, height, path):
    ims = [(t, i.convert("RGB").resize((round(i.width * height / i.height), height), r)) for t, i, r in items]
    c = Image.new("RGB", (sum(i.width for _, i in ims) + 8 * (len(ims) - 1), height + 38), "white")
    x, d = 0, ImageDraw.Draw(c)
    for t, i in ims:
        c.paste(i, (x, 38))
        d.text((x + 8, 7), t, "black", font=FONT)
        x += i.width + 8
    c.save(path, quality=90)


def overlay(d, n):
    _, m = load(d, n)
    s = sheet_mask(V[n]["crop"])
    m = np.asarray(Image.fromarray(m).resize(s.shape[::-1]))
    o = np.full(s.shape + (3,), 255, np.uint8)
    o[s & m], o[s & ~m], o[~s & m] = (200, 200, 200), (220, 60, 40), (40, 90, 220)
    return Image.fromarray(o)


def main(hi, lo, old, out, before=None, small=None):
    L, N = Image.LANCZOS, Image.NEAREST
    os.makedirs(out, exist_ok=True)
    for n, h in (("voor", 760), ("zij", 480), ("achter", 640), ("boven", 640)):
        panel([("bron", SHEET.crop(V[n]["crop"]), L), ("sculpt", load(hi, n)[0], L), ("GLB medium", load(lo, n)[0], L), ("rood: alleen bron, blauw: alleen model", overlay(hi, n), N)], h, f"{out}/vergelijk-{n}.jpg")
    friends = Image.open(HERE + "/../../references/four-friends-portrait.jpg").crop((0, 740, 424, 1164))
    panel([("bron (portret, andere pose en licht)", friends, L), ("sculpt 45", load(hi, "45")[0], L), ("GLB medium 45", load(lo, "45")[0], L)], 640, f"{out}/vergelijk-45.jpg")
    panel([("bron", SHEET.crop(V["gezicht"]["crop"]), L), ("sculpt", load(hi, "gezicht")[0], L), ("GLB medium", load(lo, "gezicht")[0], L)], 760, f"{out}/vergelijk-gezicht.jpg")
    panel([("bron", SHEET.crop(V["voor"]["crop"]), L), ("dit voorstel (GLB medium)", load(lo, "voor")[0], L), ("PR 12 (detail.glb, zelfde camera en licht)", load(old, "voor")[0], L)], 700, f"{out}/naast-pr12-voor.jpg")
    if before:
        for n, h in (("gezicht", 560), ("zijkop", 560), ("voor", 560), ("zij", 340), ("achter", 520), ("boven", 520), ("45", 560)):
            src = friends if n == "45" else SHEET.crop(V[n]["crop"])
            panel([("bron" if n != "45" else "bron (andere pose en licht)", src, L), ("vorige ronde", load(before, n)[0], L), ("nu", load(hi, n)[0], L), ("nu, GLB licht", load(small, n)[0], L), ("nu, GLB medium", load(lo, n)[0], L)], h, f"{out}/ronde3-{n}.jpg")


if __name__ == "__main__":
    main(*sys.argv[1:7])

"""Borealis (or, with the word tualu, the beach of Tualu) beside its source: colour per region (mean and bright tenth), ΔE, edges of the horizon and the great tree.
usage: borealis_evidence.py render.(png|jpg) [out.jpg] [earlier render]. Regions were fixed on the painting before tuning."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import ROOT

REGIONS = dict(sky_top=(450, 10, 560, 60), sky=(300, 120, 420, 190), milky_way=(480, 120, 560, 180), violet_band=(300, 240, 500, 262), last_light=(360, 276, 440, 290), far_grass=(300, 300, 500, 318), lit_grass=(300, 350, 560, 400),
               front_grass=(330, 430, 500, 500), dusk_grass=(180, 310, 300, 330), bark_shade=(8, 130, 50, 230), bark_lit=(62, 220, 84, 290), leaves=(300, 20, 420, 60), flowers_left=(110, 450, 230, 500), flowers_right=(500, 462, 690, 500))

# the beach of Tualu, upper left of the same sheet; twelve were fixed on the painting before the tuning, palm and hill were added with the first render of the new beach
TUALU = dict(sky_top=(440, 4, 560, 24), sky=(300, 60, 420, 90), sky_low=(300, 130, 380, 150), sky_gold=(300, 205, 370, 225), by_the_sun=(370, 180, 386, 220), cloud=(470, 80, 560, 120), sea_far=(240, 252, 340, 262), sea=(250, 290, 350, 310), sea_near=(430, 315, 600, 330), foam=(300, 334, 560, 350),
             sand_far=(250, 380, 560, 400), sand_near=(250, 430, 560, 460), palm=(30, 95, 62, 130), hill=(600, 200, 660, 235))

def lab(c):
    c = np.asarray(c, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]
    f = np.where(c > .008856, np.cbrt(c), 7.787 * c + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def main():
    tualu = "tualu" in sys.argv; sys.argv = [a for a in sys.argv if a != "tualu"]
    src = Image.open(ROOT / "references/four-landscapes.jpg").convert("RGB").crop((0, 0, 768, 512) if tualu else (768, 512, 1536, 1024)); ims = [src] + [Image.open(a).convert("RGB").resize(src.size, Image.LANCZOS) for a in ([sys.argv[3]] if len(sys.argv) > 3 else []) + [sys.argv[1]]]
    A = [np.asarray(i).astype(float) for i in ims]; rows = []
    for k, (x0, y0, x1, y1) in (TUALU if tualu else REGIONS).items():
        q = [a[y0:y1, x0:x1].reshape(-1, 3) for a in A]; m = [c.mean(0) for c in q]; h = [c[c.sum(1) >= np.percentile(c.sum(1), 90)].mean(0) for c in q]; d = [float(np.linalg.norm(lab(m[0]) - lab(x))) for x in m[1:]]; rows.append(d)
        print(f"{k:14s}", *[str(x.round().astype(int).tolist()).ljust(17) for x in m], "ΔE", *[f"{x:5.1f}" for x in d], " bright", *[str(x.round().astype(int).tolist()) for x in h])
    print("mean ΔE", np.mean(rows, 0).round(1).tolist())
    if len(sys.argv) > 2:
        w, h = src.size; o = Image.new("RGB", (w * len(ims) + 8 * (len(ims) - 1), h + 30), (20, 24, 24)); d = ImageDraw.Draw(o); f = ImageFont.load_default(18)
        for i, (im, t) in enumerate(zip(ims, ["supplied illustration", "before", "now"] if len(ims) > 2 else ["supplied illustration", "now"])):
            o.paste(im, (i * (w + 8), 30)); d.text((i * (w + 8) + 8, 5), t, fill=(255, 216, 119), font=f)
        o.save(sys.argv[2], quality=88)


if __name__ == "__main__":
    main()

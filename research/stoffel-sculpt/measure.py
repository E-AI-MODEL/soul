"""measure.py OUT.json NAME=DIR ...   silhouette against the sheet, colour patches, and each GLB against the sculpt (first NAME)."""
import json
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion
from skimage.color import deltaE_ciede2000, rgb2lab
from skimage.metrics import structural_similarity

from colors import measure
from compare import V, load, sheet_mask

VIEWS = ("voor", "zij", "achter", "boven")


def iou(a, b):
    return round(float((a & b).sum() / (a | b).sum()), 4)


def main(out, sets):
    res, first = {}, None
    for name, d in sets:
        r = res[name] = dict(silhouet_iou={}, kleur_dE2000={})
        for n in VIEWS:
            _, m = load(d, n)
            s = sheet_mask(V[n]["crop"])
            r["silhouet_iou"][n] = iou(s, np.asarray(Image.fromarray(m).resize(s.shape[::-1])))
        p = measure(d, ["voor", "zij", "achter"])
        r["kleur_dE2000"] = dict(gemiddeld=round(float(np.mean([x["dE"] for x in p.values()])), 1), mediaan=round(float(np.median([x["dE"] for x in p.values()])), 1), vlakken={k: x["dE"] for k, x in p.items()})
        if first is None:
            first = d
            continue
        r["tegen_sculpt"] = {}
        for n in (*VIEWS, "45"):
            (a, ma), (b, mb) = load(first, n), load(d, n)
            ma = np.asarray(Image.fromarray(ma).resize(b.size))
            a, b = np.asarray(a.resize(b.size, Image.LANCZOS)) / 255, np.asarray(b) / 255
            k = binary_erosion(ma & mb, iterations=3)
            ss = structural_similarity(a, b, channel_axis=2, data_range=1, full=True)[1].mean(2)
            r["tegen_sculpt"][n] = dict(iou=iou(ma, mb), ssim=round(float(ss[k].mean()), 4), dE=round(float(deltaE_ciede2000(rgb2lab(a), rgb2lab(b))[k].mean()), 2))
    json.dump(res, open(out, "w"), indent=1)
    for k, r in res.items():
        print(k, r["silhouet_iou"], "dE", r["kleur_dE2000"]["gemiddeld"], r.get("tegen_sculpt", ""))


if __name__ == "__main__":
    main(sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]])

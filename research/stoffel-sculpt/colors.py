"""colors.py DIR [view ...]   median colour of named patches: sheet vs render, CIEDE2000."""
import json, sys
import numpy as np
from PIL import Image
from skimage.color import deltaE_ciede2000, rgb2lab
from compare import SHEET, V, load
# patch centre in sheet pixels and half size, hand-picked on flat areas inside each part;
# a second centre is given where the same part sits elsewhere in the render
PATCH = {
 "voor": {"kruin": (259,118,8), "voorhoofd": (259,155,8), "wenkbrauw": (207,127,6), "wang": (182,214,7), "kin": (259,255,8), "oogwit": (186,172,3),
          "iris": (211,189,3), "keel": (259,290,8), "buik boven": (236,345,8), "buik onder": (236,380,7), "voorpoot": (150,365,10), "voet": (160,412,5), "teen": (164,433,4), "rand": (130,330,4)},
 "zij": {"achterhoofd": (925,170,12), "wang": (1030,205,6), "kaak": (1010,235,8), "hals": (945,290,8), "rand midden": (760,352,6), "rand voor": (915,290,6,906,248), "schildsteen": (650,300,5), "buik": (740,385,6), "voorpoot": (890,380,10), "achterpoot": (640,385,10), "teen": (922,432,4,939,434)},
 "achter": {"achterhoofd": (222,535,14), "rand": (240,728,6), "achterpoot": (150,755,10), "staart": (223,765,5)},
}
def measure(d, names):
    out = {}
    for n in names:
        r, _ = load(d, n)
        x0, y0, x1, _ = V[n]["crop"]; k = r.width / (x1 - x0)
        for p, (x, y, h, *o) in PATCH[n].items():
            a = np.median(np.asarray(SHEET.crop((x-h, y-h, x+h+1, y+h+1))).reshape(-1, 3), 0)
            x, y = o or (x, y)
            b = np.median(np.asarray(r.crop([int(v) for v in ((x-h-x0)*k, (y-h-y0)*k, (x+h+1-x0)*k, (y+h+1-y0)*k)])).reshape(-1, 3), 0)
            e = float(deltaE_ciede2000(rgb2lab(a / 255), rgb2lab(b / 255)))
            out[f"{n}/{p}"] = dict(bron=a.astype(int).tolist(), render=b.astype(int).tolist(), dE=round(e, 1))
    return out
if __name__ == "__main__":
    m = measure(sys.argv[1], sys.argv[2:] or list(PATCH))
    for k, v in m.items(): print(f"{k:22}", v["bron"], v["render"], v["dE"])
    print("gemiddeld", round(np.mean([v["dE"] for v in m.values()]), 1))

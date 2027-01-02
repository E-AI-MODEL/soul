"""compare.py DIR OUT.jpg view ... [--min IOU ...]   source crop | render | silhouette overlay, same camera pixels"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(H + "/views.json"))
SHEET = Image.open(H + "/../../references/stoffel-reference.jpg").convert("RGB")
BG = np.array([237, 198, 175])

def sheet_mask(rect):
    a = np.asarray(SHEET.crop(rect)).astype(int)
    m = (np.ptp(a, axis=2) > 82) | (a.max(2) < 100)
    lab, n = nd.label(m)
    k = lab == 1 + np.bincount(lab.ravel())[1:].argmax()
    return nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(k, iterations=2)), iterations=2)

def load(d, n):
    im = Image.open(f"{d}/{n}.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (*BG, 255))
    bg.alpha_composite(im)
    m = np.asarray(Image.open(f"{d}/{n}-masker.png").convert("RGBA"))[..., 3] > 127
    return bg.convert("RGB"), m

if __name__ == "__main__":
    d, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    low = {}
    if "--min" in names:
        k = names.index("--min")
        names, low = names[:k], dict(zip(names, map(float, names[k + 1 :])))
    rows = []
    for n in names:
        r, m = load(d, n)
        if n == "45":
            rows.append(r); continue
        src = SHEET.crop(V[n]["crop"]).resize(r.size, Image.LANCZOS)
        sm = sheet_mask(V[n]["crop"])
        mm = np.asarray(Image.fromarray(m).resize(sm.shape[::-1]))
        o = np.full(sm.shape + (3,), 255, np.uint8)
        o[sm & mm] = (200, 200, 200); o[sm & ~mm] = (220, 60, 40); o[~sm & mm] = (40, 90, 220)
        iou = (sm & mm).sum() / (sm | mm).sum()
        print(n, "IoU", round(iou, 4))
        assert iou >= low.get(n, 0), f"{n}: silhouet onder {low.get(n)}"
        ov = Image.fromarray(o).resize(r.size, Image.NEAREST)
        w = Image.new("RGB", (r.width * 3, r.height)); [w.paste(i, (k * r.width, 0)) for k, i in enumerate((src, r, ov))]
        rows.append(w)
    W = max(r.width for r in rows); c = Image.new("RGB", (W, sum(r.height for r in rows))); y = 0
    for r in rows: c.paste(r, (0, y)); y += r.height
    c.save(out, quality=90)

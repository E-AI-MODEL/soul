"""Measures the same-view render against the illustrations. usage: compare.py render.png out_dir
The render is made from the map's own camera (common.HERO), 1536 x 1024, no painted texture anywhere in it.
Geometry is compared with references/world-map.jpg; colour and contrast with references/world-panorama.jpg,
because the map is a sepia drawing of the same land."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import layout as L
from common import *

REF = ROOT / "references"
MAP = np.asarray(Image.open(REF / "world-map.jpg").convert("RGB"), np.float32) / 255
PAN = np.asarray(Image.open(REF / "world-panorama.jpg").convert("RGB"), np.float32) / 255


def lab(c):
    c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / (.9505, 1, 1.089)
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def project(p):
    a = np.radians(HERO["pitch"]); d = np.asarray(p, float) - HERO["pos"]; f = 512 / np.tan(np.radians(HERO["vfov"] / 2))
    z = -d[..., 2] * np.cos(a) - d[..., 1] * np.sin(a); u = d[..., 1] * np.cos(a) - d[..., 2] * np.sin(a)
    return np.stack([768 + f * d[..., 0] / z, 512 - f * u / z], -1)


def boxes():
    """Landmark boxes: as painted (read off the map on a pixel grid) and as built (projected vertices of the finished model)."""
    z = np.load(WORK / "height.npz"); s = np.load(WORK / "surface.npz"); h = z["h"]; X, Z = grid(1024); P = np.stack([X, h, Z], -1)
    idx = json.loads((WORK / "landmarks.json").read_text()); raw = (WORK / "landmarks.bin").read_bytes()

    def mesh(place):
        return np.concatenate([np.frombuffer(raw, np.float32, e["p"][1], e["p"][0]).reshape(-1, 3) for k, e in idx.items() if k.endswith("|" + place)])

    def land(mask):
        return P[mask]

    lake = lambda l: np.array([[l["c"][0] + np.cos(a) * l["r"][0], l["h"], l["c"][1] + np.sin(a) * l["r"][1]] for a in np.linspace(0, 6.28, 60)])
    k = s["i_king"][0]; cr = np.array([[k[0] + dx * .84 * k[3], k[1] + dy * k[3], k[2]] for dx, dy in ((-1, .4), (1, .4), (0, 0), (0, 1))])
    isl = np.hypot(X - L.ISLAND["c"][0], (Z - L.ISLAND["c"][1]) * 1.25) < 9
    import camp as C
    here = lambda p: np.array(p, float) + np.array([L.CAMP[0], 0, L.CAMP[1]])
    fall = np.concatenate([here(f) + (s * w, 0, 0) for f, w in ((C.FALL, 1.25), (C.FALL2, 1.95)) for s in (-1, 1)])
    sl = C.SETS_BOX() if hasattr(C, "SETS_BOX") else None
    return {
        "waterval van het kamp": ((464, 586, 492, 642), fall), "glijbaan van het kamp": ((464, 561, 563, 640), here(sl)),
        "Gletsjer van Sculptor": ((70, 163, 545, 300), land(z["genv"] > 1.2)), "Runevaar": ((688, 131, 1138, 226), land(z["mesa"] > .35)),
        "Telios": ((1090, 535, 1500, 660), land(z["vrel"] > .05)), "Rotsbogen van Grus": ((252, 262, 498, 346), mesh("boog")),
        "Koningsboom": ((818, 396, 938, 468), cr), "walvis": ((348, 817, 434, 885), mesh("walvis")[mesh("walvis")[:, 1] > 0]),
        "bovenste meer": ((1368, 174, 1456, 202), lake(L.LAKE_HI)), "onderste meer": ((1208, 268, 1378, 322), lake(L.LAKE_LO)),
        "Tualu": ((84, 812, 208, 856), land(isl & (h > .0))),
    }


def main(render, out):
    out = Path(out); out.mkdir(exist_ok=True, parents=True); R = np.asarray(Image.open(render).convert("RGB"), np.float32) / 255
    rep = {"landmarks": {}, "coast": {}, "colour": {}}
    im = Image.fromarray((MAP * 255).astype(np.uint8)); im2 = Image.fromarray((R * 255).astype(np.uint8)); d1, d2 = ImageDraw.Draw(im), ImageDraw.Draw(im2)
    for k, (a, pts) in boxes().items():
        q = project(pts); b = (*q.min(0), *q.max(0)); a = np.array(a, float); b = np.array(b)
        off = np.hypot(*((a[:2] + a[2:]) / 2 - (b[:2] + b[2:]) / 2)); ix = np.clip(np.minimum(a[2:], b[2:]) - np.maximum(a[:2], b[:2]), 0, None).prod()
        rep["landmarks"][k] = {"offset_px": round(float(off), 1), "offset_pct_of_width": round(float(off) / 15.36, 2), "width_ratio": round(float((b[2] - b[0]) / (a[2] - a[0])), 2), "height_ratio": round(float((b[3] - b[1]) / (a[3] - a[1])), 2), "iou": round(float(ix / ((a[2:] - a[:2]).prod() + (b[2:] - b[:2]).prod() - ix)), 2)}
        for d in (d1, d2):
            d.rectangle([*a], outline=(255, 60, 200), width=3); d.rectangle([*b], outline=(40, 255, 255), width=3)
    # coast: the built waterline (height 0) against the painted one, which layout.py traces along the sand on a pixel grid
    z = np.load(WORK / "height.npz"); h = ndi.zoom(z["h"], 2, order=1); X, Z = grid(h.shape[0]); mk = h > 0; mk[:, :] = ndi.binary_fill_holes(mk)
    e = mk ^ ndi.binary_erosion(mk); q = project(np.stack([X[e], 0 * X[e], Z[e]], -1)); tr = project(np.column_stack([L.coast[:, 0], 0 * L.coast[:, 0], L.coast[:, 1]]))
    tr = tr[(tr[:, 0] > 20) & (tr[:, 0] < 720) & (tr[:, 1] > 300)]; from scipy.spatial import cKDTree
    dist = cKDTree(q).query(tr)[0]; rep["coast"] = {"median_px": round(float(np.median(dist)), 1), "p90_px": round(float(np.percentile(dist, 90)), 1), "max_px": round(float(dist.max()), 1)}
    for d in (d1, d2):
        d.line([tuple(p) for p in tr], fill=(255, 60, 200), width=3)
    for p in q[(q[:, 0] > 0) & (q[:, 0] < 760) & (q[:, 1] > 280) & (q[:, 1] < 1000)]:
        for d in (d1, d2):
            d.point(tuple(p), fill=(40, 255, 255))
    # colour: the same piece of country in both pictures. (x0, y0, x1, y1) in the panorama, then in the render
    reg = {"zee": ((420, 860, 700, 1000), (430, 860, 700, 1000)), "vlakte": ((720, 300, 1120, 380), (790, 300, 1110, 380)), "sparren": ((400, 350, 560, 440), (400, 340, 560, 420)),
           "zuiderbos": ((600, 690, 1150, 850), (600, 690, 1150, 850)), "Eloria": ((420, 60, 640, 200), (480, 40, 660, 200)), "Runevaar": ((740, 100, 1060, 180), (760, 140, 1080, 215)),
           "Gletsjer": ((220, 130, 440, 230), (220, 175, 440, 260)), "Berg en Dal": ((1180, 150, 1500, 340), (1120, 170, 1500, 360)), "Telios": ((1160, 580, 1450, 660), (1160, 570, 1450, 645))}
    lp, lr = lab(PAN), lab(R)
    for k, (a, b) in reg.items():
        A, B = lp[a[1]:a[3], a[0]:a[2]].reshape(-1, 3), lr[b[1]:b[3], b[0]:b[2]].reshape(-1, 3)
        rep["colour"][k] = {"ref_Lab": A.mean(0).round(0).tolist(), "render_Lab": B.mean(0).round(0).tolist(), "dE": round(float(np.linalg.norm(A.mean(0) - B.mean(0))), 1), "contrast_ref": round(float(A[:, 0].std()), 1), "contrast_render": round(float(B[:, 0].std()), 1)}
    A, B = lp[120:960, 60:1480, 0], lr[120:960, 60:1480, 0]
    rep["tone"] = {"ref_p5_50_95": np.percentile(A, [5, 50, 95]).round(0).tolist(), "render_p5_50_95": np.percentile(B, [5, 50, 95]).round(0).tolist()}
    W = Image.new("RGB", (3072, 1024)); W.paste(im, (0, 0)); W.paste(im2, (1536, 0)); W.resize((2048, 683), 3).save(out / "registratie.jpg", quality=86)
    W.paste(Image.fromarray((PAN * 255).astype(np.uint8)), (0, 0)); W.paste(Image.open(render).convert("RGB"), (1536, 0)); W.resize((2048, 683), 3).save(out / "naast-panorama.jpg", quality=88)
    # detail crops at equal scale: panorama above, render below
    crops = [(130, 130, 530, 370), (700, 70, 1100, 310), (1130, 100, 1530, 340), (440, 300, 840, 540), (300, 480, 700, 720), (1100, 480, 1500, 720)]
    C = Image.new("RGB", (6 * 404 - 4, 484)); P_, R_ = Image.fromarray((PAN * 255).astype(np.uint8)), Image.open(render).convert("RGB")
    for i, b in enumerate(crops):
        C.paste(P_.crop(b), (i * 404, 0)); C.paste(R_.crop(b), (i * 404, 244))
    C.save(out / "uitsneden.jpg", quality=86)
    (out / "meting.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    for g in ("landmarks", "colour"):
        for k, v in rep[g].items():
            print(f"{k:22s}", *(f"{a}={b}" for a, b in v.items()))
    print(rep["coast"], rep["tone"])


if __name__ == "__main__":
    main(*sys.argv[1:3])

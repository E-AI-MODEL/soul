"""The outline of the Koningsboom as rendered (test/outline.mjs) beside the outline in the supplied map. python outline.py <out.jpg> <name=folder>..."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from common import ROOT

S = 300   # height of the tree in the comparison


def fit(m):
    """the same height, standing on the same foot; the trunk in the middle"""
    ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.max() + 1; h = y1 - y0
    foot = np.nonzero(m[int(y1 - .16 * h):int(y1 - .08 * h)])[1]; cx = np.median(foot); k = S / h; out = np.zeros((S, 4 * S), bool)
    Y, X = np.mgrid[:S, :4 * S]; sy, sx = (y0 + (Y + .5) / k).astype(int).clip(0, m.shape[0] - 1), (cx + (X - 2 * S + .5) / k).astype(int); ok = (sx >= 0) & (sx < m.shape[1])
    out[ok] = m[sy[ok], sx[ok]]
    return out


def painted():
    im = Image.open(ROOT / "references/world-map.jpg").convert("RGB").crop((812, 392, 944, 466)).resize((1320, 740), Image.LANCZOS); a = np.asarray(im).astype(float)
    dark = a[..., 0] < 148; dark = ndi.binary_closing(dark, iterations=7); lab, n = ndi.label(dark); big = np.argmax(ndi.sum(dark, lab, range(1, n + 1))) + 1; m = ndi.binary_fill_holes(lab == big)
    # the lit trunk is as light as the paper and grass grows at its foot: both sides of it traced by hand, (row, left, right) in this enlargement
    T = np.array([(470, 520, 870), (500, 560, 830), (540, 595, 810), (594, 610, 810), (640, 600, 820), (680, 580, 840), (720, 555, 875)]); Y, X = np.mgrid[:740, :1320]
    m = ndi.binary_closing(np.pad(m, 40), iterations=22)[40:-40, 40:-40] & (Y < 560) | (Y >= 470) & (Y <= 720) & (X > np.interp(Y, T[:, 0], T[:, 1])) & (X < np.interp(Y, T[:, 0], T[:, 2]))
    return im, m


def numbers(m):
    w = m.any(0).nonzero()[0]; rows = np.array([np.ptp(r.nonzero()[0]) + 1 if r.any() else 0 for r in m])
    return (w.max() - w.min() + 1) / S, 1 - rows.argmax() / S, rows[int(.84 * S):int(.90 * S)].mean() / S


im, src = painted(); ref = fit(src); tiles = [("kaart", ref)]; w, y, t = numbers(ref); print(f"{'painted':10s} width {w:.2f}  widest at {y:.2f}  trunk {t:.2f}   (heights of the tree)")
for a in sys.argv[2:]:
    name, d = a.split("="); ms = [fit(np.asarray(Image.open(f"{d}/k{i}.png").convert("L")) < 128) for i in range(8)]; io = [(m & ref).sum() / (m | ref).sum() for m in ms]; n = np.mean([numbers(m) for m in ms], 0)
    print(f"{name:10s} width {n[0]:.2f}  widest at {n[1]:.2f}  trunk {n[2]:.2f}   overlap with the painted outline {np.mean(io):.2f} (from {min(io):.2f} to {max(io):.2f} over 8 sides)"); tiles.append((name, ms[0]))
sheet = Image.new("RGB", (S * 2 * len(tiles), S + 20), (255, 255, 255))
for k, (n, m) in enumerate(tiles):
    q = np.full((S, 2 * S, 3), 255, np.uint8); q[ref[:, S:3 * S]] = (236, 190, 110); q[m[:, S:3 * S]] = (q[m[:, S:3 * S]] * .45).astype(np.uint8); sheet.paste(Image.fromarray(q), (2 * S * k, 10))
sheet.save(sys.argv[1], quality=88)

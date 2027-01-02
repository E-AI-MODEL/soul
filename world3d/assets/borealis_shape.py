"""Borealis beside its source, shape only: outlines and places of the painted landmarks, without judging colour (that is borealis_evidence.py).
usage: borealis_shape.py render [earlier render] [marks.jpg]. All numbers are in hundredths of the picture's width or height; rules are the same for every picture."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from common import ROOT

W, H = 768, 512


def picture(path=None):
    im = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS) if path else Image.open(ROOT / "references/four-landscapes.jpg").convert("RGB").crop((768, 512, 1536, 1024))
    return np.asarray(im).astype(float)


def tree(a):
    """everything in the upper left that is not night sky, in one piece with the trunk"""
    r, g, b = (ndi.median_filter(a[..., k], 5) for k in range(3)); m = b - np.maximum(r, g) < 24; m[215:] = False; m[:, 450:] = False; m = ndi.binary_closing(np.pad(m, 4, mode='edge'), iterations=2)[4:-4, 4:-4]
    def pieces(m, least):
        l, n = ndi.label(m); return np.isin(l, 1 + np.flatnonzero(ndi.sum(m, l, range(1, n + 1)) > least))
    return ~pieces(~pieces(m, 120), 60)


def dark(a, x0, x1, y0):
    """the crown of an umbrella tree: the widest piece between x0 and x1 that is not sky, above the coloured band of the horizon"""
    r, g, b = (ndi.median_filter(a[y0:245, x0:x1, k], 5) for k in range(3)); m = ndi.binary_opening(b - np.maximum(r, g) < 24, iterations=1); l, n = ndi.label(m); q = l == 1 + int(np.argmax(ndi.sum(m, l, range(1, n + 1)))); yy, xx = np.nonzero(q)
    return dict(middle=(x0 + (xx.min() + xx.max()) / 2) / W, top=(y0 + yy.min()) / H, width=(np.ptp(xx) + 1) / W)


def skyline(a):
    """height of the far hills: the strongest step from light to dark under the glow, column by column"""
    y = ndi.gaussian_filter(a @ [.34, .46, .20], (1, 2)); out = []
    for x in range(330, 560, 10):
        d = np.diff(y[262:302, x]); out.append((262 + int(d.argmin())) / H)
    return np.array(out)


def stream(a):
    """the line the Milky Way follows: a weighted fit through its brightest haze"""
    b = ndi.gaussian_filter(a.sum(2), 7)[:215, 380:700]; q = np.clip(b - np.percentile(b, 82), 0, None); yy, xx = np.mgrid[:215, 380:700]; w = q / q.sum(); mx, my = (w * xx).sum(), (w * yy).sum(); cxx, cyy, cxy = (w * (xx - mx) ** 2).sum(), (w * (yy - my) ** 2).sum(), (w * (xx - mx) * (yy - my)).sum(); t = .5 * np.arctan2(2 * cxy, cxx - cyy); wide = np.sqrt(max(cxx * np.sin(t) ** 2 + cyy * np.cos(t) ** 2 - 2 * cxy * np.sin(t) * np.cos(t), 0))
    return dict(x=mx / W, y=my / H, slope=float(np.degrees(t)), width=wide * 2 / W, contrast=float(np.percentile(b, 97) / np.median(ndi.gaussian_filter(a.sum(2), 7)[100:215, 180:380])))


def flowers(a, yellow=False):
    """share of violet (or yellow flower) in blocks of the meadow"""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = (b > 1.12 * g) & (r > 1.05 * g) & (r + b > 170); return np.array([[m[y:y + 32, x:x + 48].mean() for x in range(0, W, 48)] for y in range(352, 512, 32)])


def light(a):
    y = ndi.gaussian_filter1d((a @ [.30, .59, .11])[330:, 200:600].mean(1), 4); k = int(y.argmax()); half = np.flatnonzero(y > .5 * (y.max() + y.min())); return dict(brightest=(330 + k) / H, top=(330 + half.min()) / H, bottom=(330 + half.max()) / H)


def main():
    files = [f for f in sys.argv[1:] if not f.endswith("marks.jpg")]; A = [picture()] + [picture(f) for f in files[1:] + files[:1]]; name = ["painted"] + (["before"] if len(files) > 1 else []) + ["now"]; row = lambda t, v, f="{:9.1f}": print(f"{t:44s}" + "".join(f.format(q) for q in v)); print(" " * 44 + "".join(f"{n:>9s}" for n in name))
    M = [tree(a) for a in A]; row("great tree: overlap with the painted outline, %", [100 * (m & M[0]).sum() / (m | M[0]).sum() for m in M])
    d = ndi.distance_transform_edt(~(M[0] ^ ndi.binary_erosion(M[0]))); row("great tree: outline away from it, mean %", [100 * d[m ^ ndi.binary_erosion(m)].mean() / W for m in M])
    row("great tree: right edge of the trunk at .41", [100 * np.flatnonzero(m[210]).max() / W if m[210].any() else np.nan for m in M]); row("great tree: reach of the upper limb", [100 * np.nonzero(m[20:80].any(0))[0].max() / W for m in M]); row("great tree: reach of the lower limb", [100 * np.nonzero(m[95:140].any(0))[0].max() / W for m in M]); row("great tree: open sky inside its frame, %", [100 * (1 - m[:150, :430].mean()) for m in M])
    for t, x0, x1, y0 in (("left umbrella tree", 100, 250, 205), ("right umbrella tree", 585, 768, 150)):
        q = [dark(a, x0, x1, y0) for a in A]; [row(f"{t}: {k}", [100 * p[k] for p in q]) for k in ("middle", "top", "width")]
    S = [skyline(a) for a in A]; row("far hills: height of their edge, mean", [100 * s.mean() for s in S]); row("far hills: away from the painted edge, mean", [100 * np.abs(s - S[0]).mean() for s in S]); row("far hills: highest point", [100 * s.min() for s in S])
    q = [stream(a) for a in A]; [row(f"Milky Way: {k}", [p[k] * (1 if k in ("slope", "contrast") else 100) for p in q]) for k in q[0]]
    q = [flowers(a) for a in A]; row("violet flowers: same blocks, correlation", [np.corrcoef(p.ravel(), q[0].ravel())[0, 1] for p in q], "{:9.2f}"); row("violet flowers: share of the meadow, %", [100 * p.mean() for p in q])
    q = [light(a) for a in A]; [row(f"lit grass: {k}", [100 * p[k] for p in q]) for k in q[0]]
    out = [f for f in sys.argv[1:] if f.endswith("marks.jpg")]
    if out:
        o = []
        for a, m in zip(A, M):
            b = a.copy(); b[ndi.binary_dilation(m ^ ndi.binary_erosion(m))] = (90, 255, 120); b[ndi.binary_dilation(M[0] ^ ndi.binary_erosion(M[0])) & ~m] = (255, 90, 90); o += [b, np.zeros((H, 8, 3))]
        Image.fromarray(np.hstack(o[:-1]).astype(np.uint8)).save(out[0], quality=88)


if __name__ == "__main__":
    main()

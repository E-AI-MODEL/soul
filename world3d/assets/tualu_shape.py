"""Where things stand in the sunset over Tualu, painted and rendered: lines and outlines, no colour. usage: tualu_shape.py render [earlier]
All numbers are per cent of the width or the height of the picture."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from common import ROOT

W, H = 768, 512


def measure(im):
    a = np.asarray(im).astype(float); l = a @ [.3, .59, .11]; r, g, b = (ndi.gaussian_filter(a[..., k], 1.2) for k in range(3)); s = ndi.gaussian_filter(l, 1.2); out = {}
    q = (l > 242) & (np.mgrid[:H, :W][0] < 250); lab, n = ndi.label(q); k = 1 + int(np.argmax(ndi.sum(q, lab, range(1, n + 1)))) if n else 0; y, x = np.nonzero(lab == k); out["sun across"], out["sun down"], out["sun width"] = 100 * x.mean() / W, 100 * y.mean() / H, 100 * np.sqrt(4 * len(x) / np.pi) / W
    d = np.median((b - r)[:, 250:350], 1); out["horizon"] = 100 * (200 + np.argmax(d[206:296] - d[200:290]) + 3) / H
    sand = np.median((r - b)[:, 470:570], 1); out["edge of the sand"] = 100 * (320 + np.argmax(sand[320:400] > 75)) / H
    dark = s < 118; dark[:, :340] = False; dark[:, 745:] = False; dark[int(out["horizon"] * H / 100) + 2:] = False; dark[:165] = False; lab, n = ndi.label(ndi.binary_opening(dark, iterations=2)); k = 1 + int(np.argmax(ndi.sum(dark, lab, range(1, max(n, 1) + 1)))); m = lab == k; c = np.nonzero(m.any(0))[0]; c = c if len(c) else np.array([0]); top = np.array([m[:, v].argmax() for v in c])
    out["island left"], out["island right"], out["island top"], out["island top across"] = 100 * c[0] / W, 100 * c[-1] / W, 100 * top.min() / H, 100 * c[top.argmin()] / W
    green = (g > r * .95) & (g > b * 1.25) & (s < 170); out["leaves, upper third"] = 100 * green[:170].mean(); out["leaves, lower left"] = 100 * green[250:430, :170].mean(); out["leaves, lower right"] = 100 * green[260:470, 640:].mean()
    return out, green


src = Image.open(ROOT / "references/four-landscapes.jpg").convert("RGB").crop((0, 0, W, H)); M = [measure(im) for im in [src] + [Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS) for f in sys.argv[1:][::-1]]]
for k in M[0][0]:
    print(f"{k:22s}", *[f"{m[0][k]:7.1f}" for m in M])
t = np.s_[:170]; print(f"{'same place for a leaf':22s}   100.0", *[f"{100 * (M[0][1][t] & m[1][t]).sum() / max(1, (M[0][1][t] | m[1][t]).sum()):7.1f}" for m in M[1:]])

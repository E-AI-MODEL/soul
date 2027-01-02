"""Leaf, needle and frond cut-outs, drawn leaf by leaf. Near-neutral colour: each plant brings its own green."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

from common import WORK

S = 1024  # drawn size of one cell, stored at 512
COLS, ROWS = 4, 2


def leaf(dr, x, y, a, ln, wd, lum, warm=0.0, curl=0.0, vein=True):
    """one leaf: two halves in different light, pointed, with a pale midrib"""
    ca, sa = math.cos(a), math.sin(a)
    t = np.linspace(0, 1, 11)
    prof = np.sin(np.pi * t ** 0.72) * (1 - 0.25 * t)
    bend = curl * ln * t * t
    def P(u, v):
        return (x + u * ca - v * sa, y + u * sa + v * ca)
    mid = [P(ln * k, b) for k, b in zip(t, bend)]
    up = [P(ln * k, b + wd * p) for k, b, p in zip(t, bend, prof)]
    lo = [P(ln * k, b - wd * p) for k, b, p in zip(t, bend, prof)]
    def c(l):
        l = max(0, min(1.15, l))
        return tuple(int(max(0, min(255, 255 * v))) for v in (l * (0.93 + 0.16 * warm), l, l * (0.80 - 0.22 * warm)))
    light = 0.10 * (1 if sa * 0.6 - ca * 0.2 < 0 else -1)
    # brushed from the stalk to the tip: deep where it starts, light along the edge that catches the sun
    dr.polygon(up + lo[::-1], fill=c(lum - .05) + (255,))
    for k in range(10):
        g = -.15 + .27 * (k / 9) ** .8
        for e, s in ((up, light), (lo, -light)):
            dr.polygon([mid[k], mid[k + 1], e[k + 1], e[k]], fill=c(lum + s + g) + (255,))
            if vein and wd > 14 and k % 2 and k < 9:
                dr.line([mid[k], tuple(.25 * a + .75 * b for a, b in zip(mid[k + 1], e[k + 1]))], fill=c(lum + s + g + .09) + (255,), width=3)
    if vein:
        dr.line(mid, fill=c(lum + 0.16) + (255,), width=max(2, int(wd * 0.10)))


def cluster(seed, n, size, aspect, fill=0.40, twig=True):
    """a spray of leaves growing out of the middle; the ones at the back are darker"""
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if twig:
        for k in range(9):
            a = k / 9 * 2 * math.pi + rng.uniform(-.3, .3)
            r = S * rng.uniform(.25, .40)
            dr.line([(S / 2, S / 2), (S / 2 + r * .5 * math.cos(a + .1), S / 2 + r * .5 * math.sin(a + .1)), (S / 2 + r * math.cos(a), S / 2 + r * math.sin(a))], fill=(84, 66, 42, 255), width=9)
    for i in range(n):
        q = i / n
        a = rng.uniform(0, 2 * math.pi)
        r = S * fill * math.sqrt(rng.random()) * (1.0 - .18 * q) * (1 + .13 * math.sin(a * 5 + seed))
        x, y = S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)
        d = a + rng.normal(0, .65) + (.35 if math.cos(a) > 0 else -.35)
        ln = size * rng.uniform(.75, 1.2)
        leaf(dr, x - ln * .35 * math.cos(d), y - ln * .35 * math.sin(d), d, ln, ln * aspect, .38 + .50 * q + rng.uniform(-.07, .09), rng.uniform(-.25, .8), rng.uniform(-.15, .15))
    return im


def conifer():
    """a fir bough seen from above: a stem on the left, side twigs, needles"""
    rng = np.random.default_rng(5)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    def twig(x, y, a, ln, lum, w=7):
        n = int(ln / 6.5)
        for i in range(n):
            t = i / n
            px, py = x + ln * t * math.cos(a), y + ln * t * math.sin(a) + 10 * math.sin(t * 2)
            nl = 40 * (1 - t * .55) + 8
            for s in (-1, 1):
                na = a + s * (1.0 - .35 * t) + rng.normal(0, .09)
                l = max(0, min(1, lum + rng.uniform(-.13, .13) + .18 * t))
                c = (int(255 * l * .93), int(255 * l), int(255 * l * .84), 255)
                dr.line([(px, py), (px + nl * math.cos(na), py + nl * math.sin(na))], fill=c, width=w)
    dr.line([(0, S / 2), (S * .9, S / 2)], fill=(96, 72, 48, 255), width=18)
    sp = []
    for i in range(10):
        t = i / 10
        for s in (-1, 1):
            sp.append((S * (.02 + .80 * t), s, S * (.43 * (1 - t) ** .75 + .07) * (.75 + .25 * min(1, t * 8)), rng.uniform(.40, .72)))
    sp.sort(key=lambda q: q[3])
    for x, s, ln, lum in sp:
        twig(x, S / 2, s * (1.02 - .15 * x / S), ln, lum)
    twig(S * .3, S / 2, 0, S * .66, .74, 8)
    return im


def frond(seed, palm):
    """a palm leaf or fern: leaflets from a curved rib; stem on the left"""
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    n = 46 if palm else 21
    for i in range(n):
        t = (i + .5) / n
        x = S * (.03 + .93 * t)
        env = math.sin(math.pi * min(1, t * .93 + .07) ** .75)
        ln = S * (.44 * env + .03)
        for s in (-1, 1):
            a = s * ((.82 if palm else 1.18) - .45 * t) + rng.normal(0, .03)
            lum = .52 + .36 * t + (.12 if s < 0 else -.02) + rng.uniform(-.06, .06)
            leaf(dr, x, S / 2, a, ln, 12 if palm else ln * .062 + 7, lum, .35, -s * .14, vein=palm)
    dr.line([(0, S / 2), (S * .97, S / 2)], fill=(150, 142, 82, 255), width=15)
    return im


def flowers():
    rng = np.random.default_rng(12)
    im = cluster(41, 120, 120, .30, .38)
    dr = ImageDraw.Draw(im)
    for i in range(64):
        a, r = rng.uniform(0, 2 * math.pi), S * .40 * math.sqrt(rng.random())
        x, y = S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)
        R = rng.uniform(34, 52); lum = .72 + .28 * i / 64; a0 = rng.uniform(0, 2)
        for k in range(5):
            b = a0 + k * 2 * math.pi / 5
            px, py = x + R * .62 * math.cos(b), y + R * .62 * math.sin(b)
            l = lum * (1.0 - .10 * (k % 2)); q = R * .56
            # blue above red: the shader reads this as petal
            dr.ellipse([px - q, py - q, px + q, py + q], fill=(int(250 * l), int(150 * l), int(215 * l), 255))
        q = R * .24
        dr.ellipse([x - q, y - q, x + q, y + q], fill=(250, 214, 90, 255))
    return im


def tuft():
    rng = np.random.default_rng(21)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for i in range(95):
        q = i / 95
        x = S * (.5 + rng.normal(0, .12)); lean = (x / S - .5) * 1.6 + rng.normal(0, .22)
        h = S * rng.uniform(.5, .95) * (1 - .25 * q)
        w = rng.uniform(9, 17)
        pts = [(x + lean * h * .55 * t * t, S - 2 - h * t) for t in np.linspace(0, 1, 8)]
        l = .42 + .5 * q + rng.uniform(-.05, .08)
        L_ = [(p[0] - w * (1 - t), p[1]) for p, t in zip(pts, np.linspace(0, 1, 8))]; R_ = [(p[0] + w * (1 - t), p[1]) for p, t in zip(pts, np.linspace(0, 1, 8))]
        c = (int(255 * min(1, l)), int(255 * min(1, l)), int(190 * min(1, l)), 255)
        dr.polygon(L_ + R_[::-1], fill=c)
    return im


CELLS = [cluster(3, 290, 118, .31), cluster(8, 230, 140, .33), conifer(), frond(3, True), frond(4, False), cluster(15, 420, 74, .32, .42), flowers(), tuft()]


def main():
    A = np.zeros((ROWS * 512, COLS * 512, 4), np.uint8)
    for i, im in enumerate(CELLS):
        im = im.resize((512, 512), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32)
        # bleed colour into the empty part so that mipmaps carry no dark halo
        solid = a[..., 3] > 120
        idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
        rgb = a[..., :3][idx[0], idx[1]]
        rgb = np.where(solid[..., None], a[..., :3], ndi.gaussian_filter(rgb, (3, 3, 0)))
        r, c = divmod(i, COLS)
        A[r * 512:r * 512 + 512, c * 512:c * 512 + 512] = np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(A)
    im.save(WORK / "foliage.png")
    im.save(WORK / "foliage.webp", quality=74, alpha_quality=72, method=6, exact=True)
    bg = Image.new("RGBA", im.size, (70, 90, 60, 255)); bg.alpha_composite(im); bg.convert("RGB").resize((1024, 512)).save(WORK / "foliage_preview.png")
    print("foliage", (WORK / "foliage.webp").stat().st_size)


if __name__ == "__main__":
    main()

"""The Vlaktes van Borealis as the night illustration paints them (lower right of references/four-landscapes.jpg, and lio-stars.jpg):
grass in real blades, drifts of violet flowers, long leaves in the corners, and the great tree at the left with its leaning trunk,
fluted bark, limbs and palmate leaves. Places are read off the painting and set in the world through one fixed eye."""
import json
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import layout as L
from common import *
from foliage_atlas import S, leaf
from mesh import *
from plants import limbs

OUT = ROOT / "source/public/assets/wereld"
# ---- the eye: west of the Koningsboom, looking over the plain, with the horizon at .57 of the height as painted
HEAD, EYE, UP, FOV, HORIZON = math.radians(99), np.array([2.89, -2.93]), .78, 50.0, .57
F, R = np.array([math.sin(HEAD), -math.cos(HEAD)]), np.array([math.cos(HEAD), math.sin(HEAD)])
T_ = math.tan(math.radians(FOV / 2))
H = np.load(WORK / "height.npz")["H"]
ground = lambda x, z: np.maximum(sample(H, np.asarray(x, float), np.asarray(z, float)), 0)
G0 = float(ground(*EYE)); EYE3 = np.array([EYE[0], G0 + UP, EYE[1]])
KING, KG, SIZE = L.KING, float(ground(*L.KING)), 7.2


def painted(u, v, z):
    """a point of the painting (0..1 from the top left, for a 3:2 picture) at depth z, in the world"""
    a = EYE + F * z + R * (u - .5) * 2 * T_ * 1.5 * z
    return np.array([a[0], EYE3[1] + (HORIZON - v) * 2 * T_ * z, a[1]])


def seen(p):
    d = np.asarray(p, float) - EYE3; z = d[..., 0] * F[0] + d[..., 2] * F[1]; q = np.maximum(z, 1e-3)
    return .5 + (d[..., 0] * R[0] + d[..., 2] * R[1]) / (2 * T_ * 1.5 * q), HORIZON - d[..., 1] / (2 * T_ * q), z


# ---- leaves and flowers, drawn one by one; neutral green, real violet
def palmate(dr, rng, x, y, a, ln, lum):
    """one leaf of the great tree: five to seven pointed leaflets from one point, the middle one longest"""
    n = 7
    for k in sorted(range(n), key=lambda k: -abs(k - 3)):
        q = (k - 3) / 3; leaf(dr, x, y, a + q * 1.35 + rng.normal(0, .05), ln * (1 - .42 * abs(q) ** 1.3) * rng.uniform(.93, 1.07), ln * .155, lum + .10 * (1 - abs(q)) + rng.uniform(-.05, .05), rng.uniform(.1, .7), rng.uniform(-.12, .12))


def spray(seed):
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    tw = [(S * .5, S * .5)]
    at = []
    for i in range(24):   # boughs to both sides of one twig that runs from left to right, the leaves hanging from it
        q = (i + .5) / 24; x = S * (.12 + .74 * q) + rng.normal(0, S * .02); y = S * (.30 + .10 * math.sin(q * 3 + seed)) + S * (rng.uniform(-.16, .34)) * math.sin(math.pi * (q * .8 + .14))
        dr.line([(x - S * .05, S * (.33 + .10 * math.sin(q * 3 + seed))), (x, y)], fill=(92, 66, 40, 255), width=8); at.append((x, y, math.pi / 2 - (q - .5) * 1.5 + rng.normal(0, .45)))
    at = [at[k] for k in rng.permutation(len(at))]; at.sort(key=lambda p: -p[1] + rng.normal(0, 60))
    for i, (x, y, a) in sorted(enumerate(at), key=lambda q: -q[0]):   # outer leaves behind, inner ones on top
        palmate(dr, rng, x, y, a, S * rng.uniform(.12, .17), .50 + .50 * (1 - i / 24))
    return im


def violets(seed):
    """a stand of small violet flowers among grass"""
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for i in range(46):
        x = S * (.5 + rng.normal(0, .17)); h = S * rng.uniform(.25, .7); b = (x / S - .5) * 1.1 + rng.normal(0, .2); l = rng.uniform(.34, .75); w = rng.uniform(5, 10)
        p = [(x + b * h * .5 * t * t, S - h * t) for t in np.linspace(0, 1, 7)]; c = tuple(int(255 * l * k) for k in (.80, .92, .42)) + (255,)
        dr.polygon([(q[0] - w * (1 - t), q[1]) for q, t in zip(p, np.linspace(0, 1, 7))] + [(q[0] + w * (1 - t), q[1]) for q, t in zip(p, np.linspace(0, 1, 7))][::-1], fill=c)
    heads = sorted([(S * (.5 + rng.normal(0, .23)), S * rng.uniform(.10, .74)) for _ in range(20)], key=lambda q: q[1])
    for x, y in heads:
        x = min(max(x, S * .1), S * .9); dr.line([(S / 2 + (x - S / 2) * .5, S), (x, y)], fill=(84, 92, 44, 255), width=6)
    for j, (x, y) in enumerate(heads):
        tone = rng.random(); base = np.array([176, 128, 226]) * (1 - tone) + np.array([240, 176, 220]) * tone
        for k in range(6):
            a, r = rng.uniform(0, 6.28), rng.uniform(0, 36); cx, cy = x + r * math.cos(a), y + r * .75 * math.sin(a); l = .62 + .40 * (1 - (cy - y + 50) / 100) + rng.uniform(-.06, .06); q = rng.uniform(13, 19); a0 = rng.uniform(0, 1.5)
            for m in range(4):
                b = a0 + m * math.pi / 2; px, py = cx + q * .8 * math.cos(b), cy + q * .8 * math.sin(b)
                dr.ellipse([px - q * .78, py - q * .78, px + q * .78, py + q * .78], fill=tuple(int(min(255, v * (l - .06 * (m % 2)))) for v in base) + (255,))
            dr.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 226, 150, 255))
    return im


def grass(seed, yellow=0):
    """a stand of fine blades that bend to all sides, the front ones lighter"""
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); n = 210
    for i in range(n):
        q = i / n; x = S * rng.uniform(.03, .97); b = rng.normal(0, .42); h = S * rng.uniform(.38, .96) * (1 - .35 * q) * (1 - .80 * abs(x / S * 2 - 1) ** 2.2); w = rng.uniform(5, 11); l = .30 + .58 * q + rng.uniform(-.08, .10)
        t = np.linspace(0, 1, 9); p = [(x + b * h * .6 * k ** 1.8, S - h * k * (1 - .16 * abs(b) * k)) for k in t]
        for k in range(8):
            s = l * (.45 + .68 * t[k]); c = tuple(int(255 * min(1, s * f)) for f in (.97, 1, .62)) + (255,)
            wa, wb = w * (1 - t[k] ** 1.5), w * (1 - t[k + 1] ** 1.5); dr.polygon([(p[k][0] - wa, p[k][1]), (p[k][0] + wa, p[k][1]), (p[k + 1][0] + wb, p[k + 1][1]), (p[k + 1][0] - wb, p[k + 1][1])], fill=c)
    return im


def atlas():
    A = np.zeros((1024, 1024, 4), np.uint8)
    for i, im in enumerate((spray(3), spray(8), violets(5), grass(2))):
        a = np.asarray(im.resize((512, 512), Image.LANCZOS)).astype(np.float32); solid = a[..., 3] > 120
        idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); rgb = a[..., :3][idx[0], idx[1]]; rgb = np.where(solid[..., None], a[..., :3], ndi.gaussian_filter(rgb, (3, 3, 0)))
        r, c = divmod(i, 2); A[r * 512:r * 512 + 512, c * 512:c * 512 + 512] = np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(A); im.save(OUT / "weide.webp", quality=78, alpha_quality=75, method=6, exact=True); print("weide.webp", (OUT / "weide.webp").stat().st_size // 1024, "KiB")
    bg = Image.new("RGBA", im.size, (40, 50, 70, 255)); bg.alpha_composite(im); bg.convert("RGB").save(WORK / "meadow_atlas.png")


def quv(cell, u, v):
    c, r = {"spray": (0, 0), "sprayB": (1, 0), "violet": (0, 1), "grass": (1, 1)}[cell]; e = .01
    return np.stack([(c + e + (1 - 2 * e) * np.asarray(u, float)) / 2, (r + e + (1 - 2 * e) * np.asarray(v, float)) / 2], -1)


# ---- meshes, one unit high
SOLID = (.75, .985)   # a spot of the grass cell that is always covered


def blades(seed, n=17, wide=.42, segs=3, fat=1.0):
    rng = np.random.default_rng(seed); m = Mesh()
    for i in range(n):
        a, d = rng.uniform(0, 6.28), wide * math.sqrt(rng.random()); b = np.array([math.cos(a) * d, 0, math.sin(a) * d]); t = rng.uniform(0, 6.28); out = np.array([math.cos(t), 0, math.sin(t)]); side = np.array([-out[2], 0, out[0]])
        h = rng.uniform(.55, 1.05); w = rng.uniform(.016, .030) * fat; bend = rng.uniform(.10, .42); P, N, C = [], [], []
        for s in range(segs + 1):
            q = s / segs; c = b + out * bend * h * q ** 1.9 + np.array([0, h * q * (1 - .22 * bend * q) - .04 * (s == 0), 0]); k = w * (1 - q ** 1.6)
            for e in ((-1, 1) if s < segs else (0,)):
                P.append(c + side * k * e); N.append(unit(np.array([0, .75, 0]) + out * (.15 + .5 * q) + side * e * .3)); C.append((.25 + .75 * q, q * q, rng.uniform(.2, .8) if s == 0 else C[-1][2], 1))
        I = [(k, k + 1, k + 2) if j == 0 else (k + 1, k + 3, k + 2) for s in range(segs - 1) for k in (2 * s,) for j in (0, 1)] + [(2 * segs - 2, 2 * segs - 1, 2 * segs)]
        m.add(P, N, np.tile(SOLID, (len(P), 1)), C, I)
    return m


def stand(cell, n, seed, w=1.0):  # seed: the first angle
    """upright cards through one middle, for what stands farther off"""
    rng = np.random.default_rng(int(seed * 10)); m = Mesh()
    for i in range(n):
        a = i * math.pi / n + seed; u = np.array([math.cos(a), 0, math.sin(a)]) * .5 * w; o = np.array([-u[2], 0, u[0]]) * rng.uniform(-.4, .4)
        P = [o - u - [0, .05, 0], o + u - [0, .05, 0], o + u + [0, .95, 0], o - u + [0, .95, 0]]
        m.add(P, unit((o[0] * .4, 1, o[2] * .4)), quv(cell, [0, 1, 1, 0], [1, 1, 0, 0]), [(.30, 0, .5, 1)] * 2 + [(1, 1, .5, 1)] * 2, [(0, 1, 2), (0, 2, 3)])
    return m


def strap(seed, n=15):
    """the long arched leaves in the lower corners of the painting"""
    rng = np.random.default_rng(seed); m = Mesh(); K = 7
    for i in range(n):
        a = i * 2.39996 + seed; d = np.array([math.cos(a), 0, math.sin(a)]); side = np.array([-d[2], 0, d[0]]); ln = rng.uniform(.75, 1.15); up = rng.uniform(.9, 1.5) if i > 4 else 1.7; wd = rng.uniform(.045, .070); tint = rng.uniform(.25, .9)
        P, N, C = [], [], []
        for s in range(K + 1):
            q = s / K; c = d * ln * (.10 + .78 * q * (.35 + .65 * q)) + np.array([0, ln * (up * .62 * q - (up * .62 - .42) * .92 * q * q) - .03 * (s == 0), 0]); k = wd * (math.sin(math.pi * min(1, q * .86 + .14) ** .8) ** .8 + .02)
            for e in (-1, 0, 1):
                P.append(c + side * k * e + np.array([0, .022 * abs(e), 0])); N.append(unit(np.array([0, .8, 0]) + side * e * -.55 + d * .25)); C.append((.25 + .75 * q - .12 * (e == 0), .35 * q * q, tint, 1))
        I = [t for s in range(K) for e in (0, 1) for k in (3 * s + e,) for t in ((k, k + 3, k + 1), (k + 1, k + 3, k + 4))]
        m.add(P, N, np.tile(SOLID, (len(P), 1)), C, I)
    return m


# ---- the great tree, in the world; stored in heights of the Koningsboom, standing exactly where that stands
def fluted(m, pts, r, seg, rings, deep=.16, twist=1.0, seed=0, v0=0.0):
    """a trunk or limb with the grooves and ribs of the painted bark, turning slowly around it"""
    pts = np.asarray(pts, float); t = np.linspace(0, 1, len(pts)); q = np.linspace(0, 1, rings); P = catmull(pts, 24); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); P = np.stack([np.interp(q * s[-1], s, P[:, k]) for k in range(3)], 1)
    rr = np.interp(np.interp(q * s[-1], s, np.linspace(0, 1, len(s))), t, r); T = unit(np.gradient(P, axis=0)); u = basis(T[0])[:, 0]; a = np.arange(seg + 1) / seg * 2 * np.pi; L_ = q * s[-1]; V, N, U, C = [], [], [], []
    for i in range(rings):
        u = unit(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; b = a + twist * L_[i]
        g = .40 * np.sin(b * 4 + 1.3 * np.sin(L_[i] * 1.1 + seed)) + .36 * np.sin(b * 11 + 2.1 + 1.7 * np.sin(L_[i] * .8)) + .30 * np.sin(b * 19 + seed + 1.2 * np.sin(L_[i] * 1.7)); g = np.sign(g) * np.abs(g) ** .8
        V.append(P[i] + d * (rr[i] * (1 + deep * g))[:, None]); N.append(d); U.append(np.stack([a / (2 * np.pi) * max(1, round(rr[i] * 5)) if False else a / (2 * np.pi) * (3 if r[0] > .4 else 1), np.full(seg + 1, v0 + L_[i] * .22)], 1)); C.append(np.column_stack([np.clip(.62 + .42 * g, .12, 1), 0 * a, .15 + 0 * a, 0 * a + 1]))
    I = [x for i in range(rings - 1) for j in range(seg) for k in (i * (seg + 1) + j,) for x in ((k, k + 1, k + seg + 1), (k + 1, k + seg + 2, k + seg + 1))]
    V = np.concatenate(V); n = normals(V, np.array(I)); flip = np.sign((n * np.concatenate(N)).sum(1, keepdims=True)); m.add(V, n * np.where(flip == 0, 1, flip), np.concatenate(U), np.concatenate(C), I)
    return P, rr


def great_tree(seed=6):
    rng = np.random.default_rng(seed); wood, leaves = Mesh(), Mesh(); Z = float(seen([KING[0], KG, KING[1]])[2]); W = 2 * T_ * 1.5 * Z / 768   # one pixel of the painting, at the tree
    px = lambda *a: [painted(x / 768, y / 512, Z + d) for x, y, d in a]
    foot = np.array([KING[0], KG - .25, KING[1]])
    trunk = [foot, *px((56, 296, 0), (36, 250, 0), (31, 200, 0), (42, 160, -.1), (66, 126, -.2), (96, 104, -.35))]
    r = np.array([74, 56, 46, 43, 43, 36, 23]) * W; fluted(wood, trunk, r, 44, 46, .085, .55, 1)
    arms = [(px((72, 124, -.2), (106, 102, -.35), (140, 86, -.6), (180, 66, -.9), (214, 54, -1.2), (260, 55, -1.5), (294, 50, -1.7)), (25, 19, 15, 11.5, 8, 4.5, 2.0)),
            (px((120, 98, -.4), (152, 104, -.2), (176, 97, .0), (206, 89, .3), (240, 100, .5), (268, 112, .7)), (10, 9, 8, 6.5, 4, 1.8)),
            (px((88, 110, -.2), (112, 78, .3), (140, 50, .9), (186, 28, 1.5), (236, 18, 2.1), (310, 20, 2.6), (372, 26, 3.0)), (16, 13, 10, 7.5, 5.5, 3.5, 1.5)),
            (px((50, 150, 0), (70, 96, .5), (78, 50, .9), (74, -10, 1.3), (96, -90, 1.6), (150, -170, 1.9)), (30, 24, 20, 17, 11, 4)),
            (px((40, 160, 0), (30, 110, -.5), (10, 66, -1.0), (-40, 20, -1.5), (-120, -20, -1.9), (-200, -40, -2.2)), (28, 22, 18, 14, 9, 3.5)),
            (px((36, 165, 0), (10, 130, .8), (-40, 100, 1.9), (-110, 70, 3.0), (-200, 50, 4.0)), (26, 20, 15, 10, 4)),
            (px((60, 130, -.1), (70, 80, -.9), (60, 30, -1.9), (90, -40, -3.0), (130, -110, -4.0)), (24, 19, 15, 10, 4))]
    lines = []
    for k, (p, rr) in enumerate(arms):
        lines.append(fluted(wood, p, np.array(rr) * W, 16, 22, .10, .8, k + 2))
    for k, (x, y, d, w) in enumerate([(104, 318, -.5, 17), (152, 322, -.2, 14), (64, 330, -1.3, 17), (20, 326, -1.1, 18), (120, 312, 1.1, 14), (-30, 318, .2, 18), (40, 312, 1.3, 16)]):   # roots that run out into the grass
        e = painted(x / 768, .6, Z + d); e[1] = ground(e[0], e[2]) - .07; a = foot + [0, .95, 0] + (e - foot) * [.25, 0, .25]; fluted(wood, [a, a * .45 + e * .55 + [0, -.13, 0], a * .2 + e * .8 + [0, -.02, 0], e], np.array([w * 1.25, w, w * .62, 3]) * W, 9, 9, .12, .6, k)
    # twigs by EZ-Tree along the outer half of every limb; what would close the open sky of the painting is left out
    tw = json.loads((WORK / "trees.json").read_text()); grown = [np.array(b, float) for b in tw["twig"]["branches"] + tw["twigB"]["branches"]]; hi = max(b[:, 1].max() for b in grown)
    free = lambda p: (lambda u, v, z: not (z > .5 and -.12 < v < .60 and u > (-.05 if v > -.01 else .50)))(*seen(p)) or min(np.linalg.norm(P[len(P) * 6 // 10:] - p, axis=1).min() for P, _ in lines[:3]) < .36
    tips = []
    for n, (P, rr) in enumerate(lines):
        for i in range(7 if n < 3 else 13):
            q = .62 + .38 * (i + .5) / 7 if n < 3 else .50 + .50 * (i + .5) / 13; at = P[int(q * (len(P) - 1))]; d = unit(P[min(len(P) - 1, int(q * (len(P) - 1)) + 1)] - P[max(0, int(q * (len(P) - 1)) - 1)]); o = unit(d * rng.uniform(.4, .9) + unit(rng.normal(size=3) + [0, .35, 0]) * .8); ln = (.62 if n < 3 else 1.15) * rng.uniform(.7, 1.2); M = basis(o)
            piece = [b for b in (tw["twig"] if i % 2 else tw["twigB"])["branches"]]
            for j, b in enumerate(piece):
                b = np.array(b, float); q3 = at + (b[:, [0]] * M[:, 0] + b[:, [2]] * M[:, 1] + b[:, [1]] * M[:, 2]) / hi * ln
                if not all(free(x) for x in q3[::2]):
                    continue
                tube(wood, q3[::2] if len(q3) > 4 else q3, np.maximum(b[:, 3][::2] if len(q3) > 4 else b[:, 3], .0) / hi * ln * 1.0 + .006, 3, (.6, 0, .2, 1), 1.2, 1); tips.append((q3[-1], n)); tips.append((q3[len(q3) // 2], n))
    hand = []
    for (x, y, d) in ((300, 48, -1.7), (322, 62, -1.7), (286, 40, -1.6), (262, 44, -1.5), (272, 112, .7), (290, 104, .7), (254, 90, .6), (236, 84, .5), (284, 118, .7), (374, 18, 3.0), (396, 30, 3.0), (414, 36, 3.1), (350, 18, 2.8), (388, 56, 3.0), (330, 30, 2.7), (306, 12, 2.5), (200, 22, 1.5), (230, 14, 2.0), (262, 20, 2.1), (284, 26, 2.3), (170, 34, 1.2), (215, 36, 1.3), (246, 32, -1.3), (276, 60, -1.6), (222, 78, .4), (262, 104, .6), (320, 44, -1.6), (338, 52, -1.5), (344, 24, 2.7), (362, 38, 2.9), (378, 44, 3.0), (306, 58, -1.7), (322, 20, 2.6), (366, 60, 3.0)):
        hand += [] if x > 385 else [(painted((x + rng.uniform(-7, 7)) / 768, (y + rng.uniform(-5, 5)) / 512, Z + d + o), 9) for o in (-.2, .1)]
    ends = np.concatenate([P[len(P) // 2:] for P, _ in lines[:3]])
    for c, _ in hand[::2]:   # every spray hangs on a twig of a painted limb
        a = ends[np.linalg.norm(ends - c - [0, .06, 0], axis=1).argmin()]; fluted(wood, [a, (a + c) / 2 + [0, .06, 0], c], np.array([.030, .020, .008]), 5, 5, 0, 0, 1)
    mid = np.array([KING[0], KG + 4.6, KING[1]])
    for c, n in tips + hand:
        if n < 9 and not free(c):
            continue
        if n < 3 and rng.random() > (.22 if seen(c)[0] > .02 else .6):
            continue
        for k in range(1):
            p = c + rng.normal(0, .12 if n < 3 else .26, 3); out = unit(unit(p - mid) + [0, .25, 0]); ao = float(np.clip(.45 + .42 * (np.linalg.norm(p - mid) / 4.5), .3, 1)); s = rng.uniform(.38, .56) if n < 3 or n == 9 else rng.uniform(.55, .85)
            d = unit(out * .4 + rng.normal(0, .45, 3) + unit(EYE3 - p) * .55); B = basis(d); rl = rng.uniform(-.45, .45); d = unit(d * [1, .35, 1]); B = np.stack([unit(np.cross([0, 1, 0], d)), np.zeros(3), d], 1); B[:, 1] = np.cross(d, B[:, 0]); u, v = B[:, 0] * math.cos(rl) + B[:, 1] * math.sin(rl), -B[:, 0] * math.sin(rl) + B[:, 1] * math.cos(rl); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * s / 2; e = p + q[:, :1] * u + q[:, 1:] * v + d * np.array([[0.], [.0], [.10], [.10]]) * s
            leaves.add(e, [unit(out + (x - p) * .8 / s + d * .3) for x in e], quv("spray" if rng.random() < .5 else "sprayB", [0, 1, 1, 0] if rng.random() < .5 else [1, 0, 0, 1], [1, 1, 0, 0]), [(ao * k2, 1, rng.uniform(.2, .9), 1) for k2 in (.8, .8, 1, 1)], [(0, 1, 2), (0, 2, 3)])
    for m in (wood, leaves):
        m.p = [(p - [KING[0], KG, KING[1]]) / SIZE for p in m.p]
    return leaves, wood


# ---- where it grows
def records(x, z, size, rng, turn=None):
    x, z, size = np.asarray(x, float), np.asarray(z, float), np.asarray(size, float); n = len(x)
    e = np.stack([(x + 200) / 400, (ground(x, z) + 10) / 60, (z + 200) / 400, size / 16, rng.random(n) if turn is None else np.full(n, turn), rng.random(n), np.zeros(n), np.ones(n)], 1)
    return (np.clip(e, 0, 1) * 65535).round().astype("<u2")


def sow():
    rng = np.random.default_rng(11); river, _ = L.river3(L.RIVER)[:, [0, 2]], 0; swamp = L.SWAMP; out = {}
    def dry(x, z):
        d, _ = polyline_dist(x[None], z[None], river); return (d[0] > 1.25) & (ground(x, z) > .55) & (ground(x, z) < 3.4) & (np.hypot(x - KING[0], z - KING[1]) > .9) & (np.hypot((x - swamp[0]) / 1.9, z - swamp[1]) > 17)
    def ring(c, r0, r1, n, pw=.5):
        r = r0 + (r1 - r0) * rng.random(n) ** pw; a = rng.uniform(0, 2 * np.pi, n); x, z = c[0] + np.cos(a) * r, c[1] + np.sin(a) * r; k = dry(x, z); return x[k], z[k]
    day = np.array([6.4, 15.0]); TALL = EYE - F * 3
    near = [ring(EYE, .5, 4.6, 3100, .62), ring(TALL, .5, 3.4, 1500, .62)]; x, z = np.concatenate([a[0] for a in near]), np.concatenate([a[1] for a in near]); out["gras"] = records(x, z, rng.uniform(.095, .165, len(x)), rng)
    far = [ring(EYE, 2.2, 11, 6200, .66), ring(EYE, 9, 40, 4200, .6), ring(day, 9, 22, 700, .7)]; x, z = np.concatenate([a[0] for a in far]), np.concatenate([a[1] for a in far]); d = np.hypot(x - EYE[0], z - EYE[1]); out["halm"] = records(x, z, np.clip(.135 + d * .0095, .15, .42) * rng.uniform(.8, 1.2, len(x)), rng)
    # the violet drifts, where the painting has them: (u from, u to, v from, v to, how many)
    at = []
    for u0, u1, v0, v1, n in ((.00, .24, .705, .775, 60), (.10, .40, .865, .965, 62), (.84, 1.0, .775, .84, 42), (.62, .90, .895, .965, 44), (.30, .74, .655, .70, 26), (-.35, .0, .70, .95, 40), (1.0, 1.35, .72, .95, 40), (.50, .57, .84, .95, 9), (.14, .5, .76, .84, 22), (.55, .85, .78, .88, 22)):
        u, v = rng.uniform(u0, u1, n), rng.uniform(v0, v1, n); z = UP / ((v - HORIZON) * 2 * T_); p = np.array([painted(a, b, c) for a, b, c in zip(u, v, z)]); at.append(p[:, [0, 2]])
    c = ring(EYE, 3, 24, 190, .7); at.append(np.stack(c, 1))
    for s, d, n in ((-.55, 1.7, 20), (.62, 2.0, 24), (-.15, 2.9, 14)):   # the same drifts for a tall screen, which looks from farther back
        at.append(TALL + F * d + R * s + rng.normal(0, .22, (n, 2)))
    p = np.concatenate(at); p = p[dry(p[:, 0], p[:, 1])]; out["viool"] = records(p[:, 0], p[:, 1], rng.uniform(.10, .175, len(p)) * np.clip(np.hypot(*(p - EYE).T) * .09 + .72, .8, 1.5), rng)
    q = [painted(u, .9, z) for u, z in ((.035, 1.95), (.115, 2.25), (-.06, 2.5), (.965, 2.0), (.90, 2.5), (1.06, 2.5), (1.2, 2.3), (-.2, 2.2))]; out["lelie"] = records([a[0] for a in q], [a[2] for a in q], np.array([.62, .44, .6, .58, .40, .6, .5, .6]), rng)
    out["nacht"] = records([KING[0]], [KING[1]], [SIZE], rng, 0.0)
    blob, index, n = [], {}, 0
    for k, a in out.items():
        a = a[np.argsort(a[:, 2])]; blob.append(a.tobytes()); index[k] = [n, len(a)]; n += len(a)
    (OUT / "weide.bin").write_bytes(b"".join(blob)); print(index, "weide.bin", (OUT / "weide.bin").stat().st_size // 1024, "KiB")
    at = lambda u, v: (painted(u, v, 1) - EYE3)
    a, b = at(.50, .50), at(.96, .0); z = UP / ((.745 - HORIZON) * 2 * T_); pool = painted(.60, .745, z)
    (OUT / "weide.json").write_text(json.dumps({"plants": index, "eye": EYE3.round(3).tolist(), "tall": [*(EYE - F * 3).round(3).tolist()], "aim": (EYE3 + np.array([F[0], (HORIZON - .5) * 2 * T_, F[1]]) * 40).round(3).tolist(), "glow": unit(at(.475, .565)).round(4).tolist(), "way": unit(np.cross(a, b)).round(4).tolist(), "along": unit(a).round(4).tolist(), "last": unit([*(F * -.10 + R * .85)[:1], .42, (F * -.10 + R * .85)[1]]).round(4).tolist(), "pool": [round(float(pool[0]), 2), round(float(pool[2]), 2), 2.9]}))
    print((OUT / "weide.json").read_text())


if __name__ == "__main__":
    atlas(); sow()
    lf, wd = great_tree(); save_meshes("meadow", {"gras.leaf": blades(1, 13, segs=2), "grasL.leaf": blades(4, 7, segs=2, fat=1.6), "halm.leaf": stand("grass", 2, .4, 1.5), "halmL.leaf": stand("grass", 1, .4, 1.7), "viool.leaf": stand("violet", 3, .2), "lelie.leaf": strap(2), "nacht.leaf": lf, "nacht.wood": wd})

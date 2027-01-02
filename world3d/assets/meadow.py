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
# ---- the eye: south-east of the Koningsboom, looking north over the plain that the map names, with the horizon at .57 of the height as painted
HEAD, EYE, UP, FOV, HORIZON = L.PLAIN["head"], L.PLAIN["eye"], .34, 50.0, .57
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


def spot(u, v):
    """where the line of sight through a point of the painting meets the ground"""
    z = np.geomspace(.7, 70, 400); a = EYE[:, None] + np.outer(F, z) + np.outer(R, (u - .5) * 2 * T_ * 1.5 * z); k = EYE3[1] + (HORIZON - v) * 2 * T_ * z < ground(*a); i = int(k.argmax()) if k.any() else -1; return a[:, i]


# ---- leaves and flowers, drawn one by one; neutral green, real violet
def palmate(dr, rng, x, y, a, ln, lum):
    """one leaf of the great tree: five to seven pointed leaflets from one point, the middle one longest"""
    n = 7
    for k in sorted(range(n), key=lambda k: -abs(k - 3)):
        q = (k - 3) / 3; leaf(dr, x, y, a + q * 1.35 + rng.normal(0, .05), ln * (1 - .42 * abs(q) ** 1.3) * rng.uniform(.93, 1.07), ln * .155, lum + .10 * (1 - abs(q)) + rng.uniform(-.05, .05), rng.uniform(.1, .7), rng.uniform(-.12, .12))


def hand(seed):
    """one leaf of the great tree by itself, its stalk at the middle of the lower edge"""
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); c = (S * .5, S * .70); dr.line([(S * .5, S), c], fill=(120, 110, 60, 255), width=22)
    for k in sorted(range(7), key=lambda k: -abs(k - 3)):
        q = (k - 3) / 3; leaf(dr, *c, -math.pi / 2 + q * 1.62 + rng.normal(0, .05), S * .66 * (1 - .36 * abs(q) ** 1.5) * rng.uniform(.93, 1.04), S * .140, .74 + .16 * (1 - abs(q)) + rng.uniform(-.05, .05), rng.uniform(.2, .7), rng.uniform(-.14, .14) + q * .10)
    return im


def spray(seed):
    """a bough end full of leaves, for the depth of the crown"""
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); at = []
    for i in range(15):
        r, a = S * .30 * math.sqrt(rng.random()), rng.uniform(0, 6.28); x, y = S * .5 + r * math.cos(a), S * .46 + r * math.sin(a); dr.line([(S / 2, S * .46), (x, y)], fill=(92, 66, 40, 255), width=10); at.append((x, y, a * .5 + math.pi / 2 * .5 + rng.normal(0, .5)))
    for i, (x, y, a) in enumerate(at):
        palmate(dr, rng, x, y, a, S * rng.uniform(.17, .22), .42 + .42 * i / 15)
    return im


def yellow(seed):
    """low yellow flowers in loose heads, as they stand in both lower corners"""
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); heads = [(S * rng.uniform(.14, .86), S * rng.uniform(.12, .62)) for _ in range(9)]
    for x, y in heads:
        dr.line([(S / 2 + (x - S / 2) * .4, S), (x, y)], fill=(78, 92, 30, 255), width=16)
        for k in (.35, .6): leaf(dr, S / 2 + (x - S / 2) * (.4 + .6 * k), S + (y - S) * k, rng.uniform(-3.1, 0), S * .15, S * .03, .5, .4)
    for x, y in sorted(heads, key=lambda q: q[1]):
        for k in range(7):
            a, r = rng.uniform(0, 6.28), rng.uniform(0, S * .055); cx, cy = x + r * math.cos(a), y + r * .7 * math.sin(a); q = rng.uniform(26, 40); l = .80 + .2 * (k / 6); dr.ellipse([cx - q, cy - q * .8, cx + q, cy + q * .8], fill=(int(250 * l), int(204 * l), int(36 * l), 255)); dr.ellipse([cx - q * .4, cy - q * .5, cx + q * .3, cy + q * .05], fill=(255, 236, 96, 255))
    return im


def moss(seed):
    """short growth on the mound: little leaves and blades"""
    rng = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for i in range(70):
        q = i / 70; x = S * rng.uniform(.10, .90); y = S * (1 - rng.uniform(.0, .72) * (1 - .6 * q)); leaf(dr, x, min(y + S * .1, S), -math.pi / 2 + rng.normal(0, .7), S * rng.uniform(.14, .26), S * rng.uniform(.022, .045), .34 + .52 * q, rng.uniform(.1, .6), rng.uniform(-.2, .2))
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
        tone = rng.random(); base = np.array([(168, 118, 206), (200, 132, 200), (232, 158, 196), (150, 132, 214)][rng.choice(4, p=[.28, .34, .30, .08])], float) * (.9 + .15 * tone)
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
        q = i / n; x = S * rng.uniform(.03, .97); b = rng.normal(0, .42); h = S * rng.uniform(.42, .96) * (1 - .35 * q) * (1 - .70 * abs(x / S * 2 - 1) ** 3.4) * rng.uniform(.72, 1); w = rng.uniform(5, 11); l = .30 + .58 * q + rng.uniform(-.08, .10)
        t = np.linspace(0, 1, 9); p = [(x + b * h * .6 * k ** 1.8, S - h * k * (1 - .16 * abs(b) * k)) for k in t]
        for k in range(8):
            s = l * (.45 + .68 * t[k]); c = tuple(int(255 * min(1, s * f)) for f in (.97, 1, .62)) + (255,)
            wa, wb = w * (1 - t[k] ** 1.5), w * (1 - t[k + 1] ** 1.5); dr.polygon([(p[k][0] - wa, p[k][1]), (p[k][0] + wa, p[k][1]), (p[k + 1][0] + wb, p[k + 1][1]), (p[k + 1][0] - wb, p[k + 1][1])], fill=c)
    return im


def atlas():
    A = np.zeros((1024, 1024, 4), np.uint8)
    four = Image.new("RGBA", (S, S)); [four.paste(q.resize((S // 2, S // 2), Image.LANCZOS), (i % 2 * S // 2, i // 2 * S // 2)) for i, q in enumerate((hand(3), hand(9), yellow(4), moss(6)))]
    for i, im in enumerate((four, spray(8), violets(5), grass(2))):
        a = np.asarray(im.resize((512, 512), Image.LANCZOS)).astype(np.float32); solid = a[..., 3] > 120
        idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); rgb = a[..., :3][idx[0], idx[1]]; rgb = np.where(solid[..., None], a[..., :3], ndi.gaussian_filter(rgb, (3, 3, 0)))
        r, c = divmod(i, 2); A[r * 512:r * 512 + 512, c * 512:c * 512 + 512] = np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(A); im.save(OUT / "weide.webp", quality=78, alpha_quality=75, method=6, exact=True); print("weide.webp", (OUT / "weide.webp").stat().st_size // 1024, "KiB")
    bg = Image.new("RGBA", im.size, (40, 50, 70, 255)); bg.alpha_composite(im); bg.convert("RGB").save(WORK / "meadow_atlas.png")


def quv(cell, u, v):
    if cell in (q := {"hand": (0, 0), "handB": (1, 0), "yellow": (0, 1), "moss": (1, 1)}):
        return np.stack([(q[cell][k] + .012 + .976 * np.asarray(a, float)) / 4 for k, a in ((0, u), (1, v))], -1)
    c, r = {"spray": (1, 0), "violet": (0, 1), "grass": (1, 1)}[cell]; e = .01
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
        a = i * 2.39996 + seed; d = np.array([math.cos(a), 0, math.sin(a)]); side = np.array([-d[2], 0, d[0]]); ln = rng.uniform(.75, 1.15); up = rng.uniform(.9, 1.5) if i > 4 else 1.7; wd = rng.uniform(.070, .105); tint = rng.uniform(.25, .9)
        P, N, C = [], [], []
        for s in range(K + 1):
            q = s / K; c = d * ln * (.10 + .78 * q * (.35 + .65 * q)) + np.array([0, ln * (up * .62 * q - (up * .62 - .42) * .92 * q * q) - .03 * (s == 0), 0]); k = wd * (math.sin(math.pi * min(1, q * .86 + .14) ** .8) ** .8 + .02)
            for e in (-1, 0, 1):
                P.append(c + side * k * e + np.array([0, .022 * abs(e), 0])); N.append(unit(np.array([0, .8, 0]) + side * e * -.55 + d * .25)); C.append((.25 + .75 * q - .12 * (e == 0), .35 * q * q, tint, 1))
        I = [t for s in range(K) for e in (0, 1) for k in (3 * s + e,) for t in ((k, k + 3, k + 1), (k + 1, k + 3, k + 4))]
        m.add(P, N, np.tile(SOLID, (len(P), 1)), C, I)
    return m


# ---- the great tree, in the world; stored in heights of the Koningsboom, standing exactly where that stands
def pnoise(x, y, px, py, seed=0):
    """gradient noise that repeats after px by py"""
    g = np.random.default_rng(900 + seed).random((py, px)) * 2 * np.pi; x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - i, y - j; u, v = (t * t * t * (t * (t * 6 - 15) + 10) for t in (fx, fy))
    d = lambda a, b: np.cos(g[(j + b) % py, (i + a) % px]) * (fx - a) + np.sin(g[(j + b) % py, (i + a) % px]) * (fy - b)
    return (d(0, 0) * (1 - u) + d(1, 0) * u) * (1 - v) + (d(0, 1) * (1 - u) + d(1, 1) * u) * v


def bark_tile(n=512):
    """the painted bark: long cords that swell, fork and close again between narrow dark grooves. Red: how light it is; green and blue: which way it leans"""
    u, v = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n); w = pnoise(u * 3, v * 2, 3, 2, 1) * .8 + pnoise(u * 7, v * 4, 7, 4, 2) * .25
    a = np.abs(pnoise(u * 10 + w * .9, v * 1 + w * .1, 10, 1, 3)); b = np.abs(pnoise(u * 23 + w * 1.7, v * 3, 23, 3, 4)); c = np.abs(pnoise(u * 53 + w * 3.0, v * 8, 53, 8, 5)); d = pnoise(u * 60, v * 60, 60, 60, 6)
    cord = np.clip(a * 3.4, 0, 1) ** .55; fine = np.clip(b * 3.6, 0, 1) ** .6; hair = np.clip(c * 3.6, 0, 1) ** .7; h = .50 * cord + .32 * fine * (.5 + .5 * cord) + .14 * hair + .05 * d
    k = ndi.gaussian_filter(h, 1.0, mode="wrap"); gx, gy = ((np.roll(k, -1, x) - np.roll(k, 1, x)) * n / 2 * .060 for x in (1, 0)); open_ = ndi.gaussian_filter(h, 9, mode="wrap"); light = np.clip(.18 + .92 * (h - h.min()) / np.ptp(h) + 1.1 * (h - open_), .04, 1)
    Image.fromarray((np.stack([light, np.clip(.5 + gx * .5, 0, 1), np.clip(.5 + gy * .2, 0, 1)], -1) * 255).round().astype(np.uint8)).save(OUT / "schors-oud.webp", quality=72, method=6); print("schors-oud.webp", (OUT / "schors-oud.webp").stat().st_size // 1024, "KiB")


def cords(m, pts, r, seg, rings, deep=.10, ribs=9, rep=1, twist=.5, seed=0, foot=None, mossy=None):
    """a trunk or limb: ribs that wander, join and part again; the bark tile lies over them at its true scale. foot(direction, height) widens it at the ground"""
    pts = np.asarray(pts, float); P = catmull(pts, 24); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, 1, rings) * s[-1]; rr = np.interp(np.interp(q, s, np.linspace(0, 1, len(s))), np.linspace(0, 1, len(pts)), r); P = np.stack([np.interp(q, s, P[:, k]) for k in range(3)], 1)
    T = unit(np.gradient(P, axis=0)); u = basis(T[0])[:, 0]; a = np.arange(seg + 1) / seg * 2 * np.pi; f = a / (2 * np.pi); V, N, U, C = [], [], [], []; along = np.r_[0, np.cumsum(np.diff(q) / (2 * np.pi * np.maximum((rr[1:] + rr[:-1]) / 2, r[0] * .25)))] * rep
    for i in range(rings):
        u = unit(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; y = q[i] / r[0] * .55; b = f * ribs + twist * y
        g = np.clip(np.abs(pnoise(b + .5 * pnoise(f * 3, np.full_like(f, y * .5), 3, 64, seed + 20), np.full_like(f, y * .55), ribs, 64, seed + 10)) * 3.2, 0, 1) ** .7 - .55; g = g + .35 * pnoise(f * 3 + 1, np.full_like(f, y * .4), 3, 64, seed + 30)
        R_ = rr[i] * (1 + deep * g); R_ = R_ if foot is None else R_ + foot(d, P[i], g)
        x = P[i] + d * np.reshape(R_, (-1, 1)); V.append(x); N.append(d); U.append(np.stack([f * rep + .12 * twist * along[i], np.full(seg + 1, along[i])], 1)); mo = np.zeros(seg + 1) if mossy is None else mossy(x, d); C.append(np.column_stack([np.clip(.70 + .55 * g, .16, 1), 0 * a, mo, 0 * a + 1]))
    I = [x for i in range(rings - 1) for j in range(seg) for k in (i * (seg + 1) + j,) for x in ((k, k + 1, k + seg + 1), (k + 1, k + seg + 2, k + seg + 1))]
    V = np.concatenate(V); n = normals(V, np.array(I)).reshape(rings, seg + 1, 3); n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1]); n = n.reshape(-1, 3); flip = np.sign((n * np.concatenate(N)).sum(1).sum()); m.add(V, n * flip, np.concatenate(U), np.concatenate(C), I)
    return P, rr


# the clusters of leaves read off the painting: middle and half size in its pixels, how much of the last light they catch, depth next to the trunk
TUFTS = [(402, 36, 20, 11, 1, 1.2), (383, 62, 15, 7, 1, 1.2), (356, 39, 11, 9, .95, 1.1), (378, 20, 12, 8, .75, 1.4), (322, 42, 14, 12, 1, .9), (284, 26, 16, 9, .8, .8), (262, 20, 16, 8, .55, .6), (301, 11, 16, 8, .5, 1.2), (332, 57, 9, 6, .8, .9), (344, 14, 12, 6, .5, 1.5), (302, 52, 9, 5, .5, .8),
         (306, 112, 12, 8, 1, .5), (286, 127, 12, 6, 1, .5), (275, 100, 12, 7, .7, .5), (252, 84, 16, 5, .45, .3), (250, 121, 6, 5, .7, .4), (216, 108, 9, 3, .35, .3), (292, 100, 8, 5, .8, .5),
         (108, 24, 20, 9, .55, -1.2), (46, 9, 22, 7, .35, -.9), (84, 6, 16, 6, .35, -.6), (166, 9, 20, 6, .42, -.5), (203, 8, 22, 6, .35, .2), (10, 8, 14, 7, .3, -.4), (134, 9, 12, 6, .4, -.9), (232, 9, 16, 6, .4, .3), (64, 20, 10, 5, .3, -1.0),
         (148, 48, 7, 5, .30, 1.6), (128, 66, 8, 5, .30, 1.7), (172, 42, 8, 6, .25, 1.6), (20, 84, 16, 5, .35, .8), (8, 64, 12, 7, .25, 1.0), (40, 42, 10, 6, .2, 1.4), (421, 2, 8, 3, .8, 1.6), (437, 4, 6, 3, .8, 1.7), (210, 26, 10, 5, .25, 1.4), (240, 38, 8, 4, .25, 1.3),
         (24, 24, 18, 8, .28, .9), (70, 4, 20, 5, .3, .5), (120, 2, 20, 4, .35, .4), (186, 2, 22, 4, .35, .6), (258, 6, 18, 5, .4, 1.0), (318, 3, 18, 4, .45, 1.2), (276, 12, 16, 6, .45, 1.3), (366, 5, 14, 4, .55, 1.6), (150, 20, 12, 6, .28, 1.2), (186, 20, 12, 5, .28, 1.3), (338, 28, 12, 6, .8, 1.0)]


def great_tree(seed=6):
    rng = np.random.default_rng(seed); wood, leaves = Mesh(), Mesh(); Z = float(seen([KING[0], KG, KING[1]])[2]); W = 2 * T_ * 1.5 * Z / 768   # one pixel of the painting, at the tree
    at = lambda x, y, d: painted(x / 768, y / 512, Z + d); px = lambda *a: np.array([at(*q) for q in a]); foot = at(20, 300, 0); foot[1] = KG - .12
    # the foot spreads into roots: widest to the right, as painted, and towards the reader
    lobes = [(R, 1.10, 5), (unit(R * .55 - F), .42, 7), (unit(-R * .5 - F), .40, 6), (-R, .55, 5), (unit(F + R * .4), .45, 6), (unit(F - R * .7), .4, 6)]
    def flare(d, p, g):
        h = max(p[1] - KG, 0); return sum(w * 1.25 * math.exp(-h / .36) * np.clip(d[:, 0] * o[0] + d[:, 2] * o[1], 0, 1) ** k for o, w, k in lobes) * (1 + .5 * g) + .10 * math.exp(-h / .5)
    mossy = lambda x, d: np.clip(.95 - (x[:, 1] - KG) / .55, 0, 1) * np.clip(.55 - (d[:, 0] * R[0] + d[:, 2] * R[1]) * .55, .12, 1)
    trunk = np.array([foot, *px((20, 270, 0), (21, 240, 0), (27, 205, 0), (44, 172, -.05), (70, 141, -.12), (103, 113, -.2), (134, 93, -.3))]); cords(wood, trunk, np.array([57, 55, 54, 55, 51, 43, 30, 20]) * W, 96, 74, .20, 15, 3, .35, 1, flare, mossy)
    arms = [(px((84, 130, -.12), (110, 108, -.22), (140, 90, -.3), (170, 75, -.3), (204, 58, -.2), (226, 50, .0), (262, 52, .3), (300, 52, .6), (345, 50, .9), (382, 44, 1.2)), (34, 27, 21, 17, 12, 8, 5, 3.6, 2.4, 1.0), 30),
            (px((80, 150, .0), (112, 138, .05), (142, 122, .1), (164, 106, .15), (192, 97, .2), (218, 98, .3), (244, 106, .4), (272, 113, .5), (302, 112, .5)), (26, 22, 17, 12, 9, 6.6, 4.6, 3.0, 1.0), 28),
            (px((190, 66, -.25), (214, 52, -.1), (238, 34, .2), (262, 22, .6), (300, 14, 1.1), (350, 12, 1.5)), (9, 8, 5.5, 4, 2.6, 1.0), 14),
            (px((66, 145, .1), (80, 112, .1), (84, 80, .1), (92, 48, .0), (106, 16, -.2), (128, -40, -.4), (160, -120, -.5)), (24, 20, 14, 10, 9, 7, 2), 24),
            (px((76, 130, .3), (100, 100, .5), (110, 76, .8), (132, 52, 1.1), (164, 34, 1.3), (205, 20, 1.5), (250, 0, 1.7), (300, -40, 1.9)), (17, 13, 10, 7, 5.5, 4.5, 3, 1.2), 20),
            (px((54, 150, .2), (58, 112, .4), (52, 72, .7), (42, 34, .9), (26, -10, 1.1), (10, -90, 1.3)), (22, 16, 11, 9, 7, 2), 18),
            (px((40, 158, .0), (44, 118, .1), (34, 76, .3), (14, 46, .6), (-24, 28, .9), (-90, 10, 1.3), (-170, -10, 1.6)), (24, 14, 10, 8, 7, 5, 2), 18),
            (px((34, 165, .3), (36, 120, .9), (20, 90, 1.5), (-20, 66, 2.0), (-80, 50, 2.5), (-150, 50, 2.9)), (20, 13, 10, 8, 5, 2), 14),
            (px((56, 148, -.2), (62, 104, -.5), (58, 56, -1.0), (70, 10, -1.5), (100, -50, -2.0), (150, -130, -2.4)), (22, 15, 11, 9, 7, 2), 18),
            (px((62, 140, .3), (78, 90, 1.0), (96, 40, 1.9), (140, -20, 2.7), (210, -80, 3.3)), (18, 13, 10, 7, 2), 14)]
    lines = [cords(wood, p, np.array(rr) * W, 18 if k < 2 else 12 if k < 6 else 10, n, .09, 7, 1, .5, k + 2) for k, (p, rr, n) in enumerate(arms)]
    roots = [(at(168, 324, -.1), 17), (at(118, 330, -.9), 12), (at(40, 332, -1.5), 14), (at(-60, 322, -.5), 15), (at(60, 306, 1.4), 12)]
    for k, (e, w) in enumerate(roots):   # roots that run out and go under the grass
        e[1] = float(ground(e[0], e[2])) - .06; o = unit((e - foot) * [1, 0, 1]); a = foot + o * .42; a[1] = KG + .34; side = np.array([-o[2], 0, o[0]]) * .10 * (-1) ** k; cords(wood, [a, a * .55 + e * .45 + side - [0, .11, 0], a * .22 + e * .78 - [0, .05, 0], e], np.array([w * 1.1, w * .8, w * .5, 2]) * W, 12, 12, .12, 7, 1, .4, k + 15, None, mossy)
    # the mound with moss at the foot, left in the painting
    M0, MR, MF, MH = L.MOUND["c"], *L.MOUND["r"], L.MOUND["h"]; gx, gz = np.meshgrid(np.linspace(-1.15, 1.15, 25), np.linspace(-1.15, 1.15, 21)); x, z = M0[0] + R[0] * gx * MR + F[0] * gz * MF, M0[1] + R[1] * gx * MR + F[1] * gz * MF; y = ground(x, z) + mound(x, z) - .05 * (gx ** 2 + gz ** 2 > 1); P = np.stack([x, y, z], -1).reshape(-1, 3); I = np.array([q for j in range(20) for i in range(24) for k in (j * 25 + i,) for q in ((k, k + 1, k + 25), (k + 1, k + 26, k + 25))]); n = normals(P, I); n *= np.sign(n[:, 1:2].sum()); wood.add(P, n, np.stack([gx, gz], -1).reshape(-1, 2) * .5, np.column_stack([np.clip(.55 + .45 * n[:, 1], .2, 1), 0 * P[:, 0], 0 * P[:, 0] + 1, 0 * P[:, 0] + 1]), I if (np.cross(P[I[0][1]] - P[I[0][0]], P[I[0][2]] - P[I[0][0]])[1] > 0) else I[:, ::-1])
    pts = np.concatenate([P[len(P) // 3:] for P, _ in lines]); thick = np.concatenate([r[len(r) // 3:] for _, r in lines]); last = unit([*(F * -.10 + R * .85)[:1], .42, (F * -.10 + R * .85)[1]])
    def twig(c, k=1.0):
        d = pts - c; i = (np.linalg.norm(d, axis=1) + .8 * np.maximum(d[:, 1], 0) - thick).argmin(); a = pts[i]; n = np.linalg.norm(c - a); cords(wood, [a, (a + c) / 2 + [0, .16 * n, 0] + unit(np.cross(c - a, EYE3 - a)) * .10 * n, c], np.array([min(.026, thick[i] * .8), .016, .007]) * k, 5, 5, 0, 3, 1, 0, 1); return a
    def one(p, out, light, s, fine=True):
        """one palmate leaf, hanging from its stalk, turned partly to the light and partly to the reader"""
        d = unit(out * [1, .35, 1] + [0, -.45, 0] + rng.normal(0, .35, 3)); n = unit(unit(EYE3 - p) * .75 + last * .55 + [0, .35, 0] + rng.normal(0, .38, 3)); w = unit(np.cross(d, n)); n = np.cross(w, d); h = s * .5; cell = "hand" if rng.random() < .5 else "handB"; tone = rng.uniform(.2, .95); k = np.clip(light + rng.normal(0, .10), .14, 1)
        if fine:   # a leaf with a bend over its length and its halves raised
            q = [p - w * h, p + w * h, p - w * h + d * s * .55 + n * s * .05, p + d * s * .55 - n * s * .05, p + w * h + d * s * .55 + n * s * .05, p - w * h * .96 + d * s - n * s * .17, p + w * h * .96 + d * s - n * s * .17]; leaves.add(q, [unit(n + w * e * .35 + d * f) for e, f in ((0, -.2), (0, -.2), (-1, 0), (0, 0), (1, 0), (-.6, .5), (.6, .5))], quv(cell, [0, 1, 0, .5, 1, 0, 1], [1, 1, .45, .45, .45, 0, 0]), [(k * f, 1, tone, 1) for f in (.7, .7, .95, .9, .95, 1, 1)], [(0, 1, 3), (0, 3, 2), (1, 4, 3), (2, 3, 5), (3, 6, 5), (3, 4, 6)])
        else:
            q = [p - w * h, p + w * h, p + w * h + d * s - n * s * .12, p - w * h + d * s - n * s * .12]; leaves.add(q, [n, n, unit(n + d * .4), unit(n + d * .4)], quv(cell, [0, 1, 1, 0], [1, 1, 0, 0]), [(k * f, 1, tone, 1) for f in (.75, .75, 1, 1)], [(0, 1, 2), (0, 2, 3)])
    for x, y, a, b, light, d in TUFTS:
        c = at(x - a * .25, y - b * .35, d); a0 = twig(c); out = unit(c - a0 + (R[0] * .25, 0, R[1] * .25))
        for i in range(max(3, round(a * b / (9 if light > .6 else 4)))):
            t, r = rng.uniform(0, 6.28), math.sqrt(rng.random()); p = at(x - 6 + a * .72 * r * math.cos(t), y - 11 + b * .72 * r * math.sin(t), d + rng.normal(0, .22)); one(p, unit(unit(p - c) + out * .8), light, rng.uniform(.34, .46) if light > .6 else rng.uniform(.32, .46))
    # the rest of the crown, outside the picture: overhead, behind the reader's left shoulder and on the far side
    mid = at(40, -60, .3); top = .0
    for i in range(150):
        a, e = i * 2.39996, math.acos(1 - 1.25 * (i + .5) / 150); c = mid + np.array([math.cos(a) * math.sin(e) * 3.7, math.cos(e) * 2.0, math.sin(a) * math.sin(e) * 3.7]) * rng.uniform(.72, 1.0); u, v, z = seen(c)
        if z > .3 and -.06 < u < 1.3 and -.05 < v < .7 or z < .3 and np.linalg.norm(c - EYE3) < 2.2:
            continue
        twig(c, 1.3); out = unit(c - mid)
        for k in range(8):
            one(c + rng.normal(0, .30, 3), unit(out + rng.normal(0, .5, 3)), rng.uniform(.3, .7), rng.uniform(.34, .48), False)
        for k in range(2):
            p = c + rng.normal(0, .2, 3); n = unit(out + rng.normal(0, .5, 3)); B = basis(n) * .46; q = [p - B[:, 0] - B[:, 1], p + B[:, 0] - B[:, 1], p + B[:, 0] + B[:, 1], p - B[:, 0] + B[:, 1]]; leaves.add(q, n, quv("spray", [0, 1, 1, 0], [1, 1, 0, 0]), (.38, 1, rng.uniform(.2, .8), 1), [(0, 1, 2), (0, 2, 3)])
    print("tree: wood", wood.tris(), "leaves", leaves.tris())
    for m in (wood, leaves):
        m.p = [(p - [KING[0], KG, KING[1]]) / SIZE for p in m.p]
    return leaves, wood


def mound(x, z):
    """the low hill at the foot of the tree: its height above the ground"""
    d = np.stack([np.asarray(x, float) - L.MOUND["c"][0], np.asarray(z, float) - L.MOUND["c"][1]], -1); a, b = d @ R / L.MOUND["r"][0], d @ F / L.MOUND["r"][1]; q = np.clip(1 - a * a - b * b, 0, 1); return L.MOUND["h"] * q ** .62 * (1 + .30 * noise(d[..., 0] * 2.6, d[..., 1] * 2.6, 5) + .14 * noise(d[..., 0] * 7, d[..., 1] * 7, 6))


# ---- where it grows
def records(x, z, size, rng, turn=None):
    x, z, size = np.asarray(x, float), np.asarray(z, float), np.asarray(size, float); n = len(x)
    e = np.stack([(x + 200) / 400, (ground(x, z) + mound(x, z) + 10) / 60, (z + 200) / 400, size / 16, rng.random(n) if turn is None else np.full(n, turn), rng.random(n), np.zeros(n), np.ones(n)], 1)
    return (np.clip(e, 0, 1) * 65535).round().astype("<u2")


def sow():
    rng = np.random.default_rng(11); river, _ = L.river3(L.RIVER)[:, [0, 2]], 0; swamp = L.SWAMP; out = {}
    def dry(x, z):
        d, _ = polyline_dist(x[None], z[None], river); return (d[0] > 1.25) & (ground(x, z) > .55) & (ground(x, z) < 3.4) & (np.hypot(x - KING[0], z - KING[1]) > .9) & (np.hypot((x - swamp[0]) / 1.9, z - swamp[1]) > 17)
    def ring(c, r0, r1, n, pw=.5):
        r = r0 + (r1 - r0) * rng.random(n) ** pw; a = rng.uniform(0, 2 * np.pi, n); x, z = c[0] + np.cos(a) * r, c[1] + np.sin(a) * r; k = dry(x, z); return x[k], z[k]
    day = np.array([6.4, 15.0]); TALL = EYE + F * L.PLAIN["tall"][0] + R * L.PLAIN["tall"][1]; hill = lambda p: mound(p[:, 0], p[:, 1]) > .03
    def wedge(r0, r1, n, pw=.5):   # most of it where the reader looks
        r = r0 + (r1 - r0) * rng.random(n) ** pw; a = rng.uniform(-.98, .98, n); return keep(EYE[0] + F[0] * np.cos(a) * r + R[0] * np.sin(a) * r, EYE[1] + F[1] * np.cos(a) * r + R[1] * np.sin(a) * r)
    def keep(x, z): k = dry(x, z); return x[k], z[k]
    near = [wedge(.45, 4.2, 4600, .60), ring(EYE, .5, 3.2, 500, .62), wedge(4, 7, 900), ring(TALL, .22, 1.7, 900, .7)]; x, z = (np.concatenate([a[k] for a in near]) for k in (0, 1)); out["gras"] = records(x, z, rng.uniform(.060, .105, len(x)), rng)
    far = [wedge(1.6, 10, 6400, .60), wedge(9, 44, 4600, .62), ring(EYE, 1.5, 9, 900), ring(day, 9, 22, 700, .7)]; x, z = (np.concatenate([a[k] for a in far]) for k in (0, 1)); d = np.hypot(x - EYE[0], z - EYE[1]); out["halm"] = records(x, z, np.clip(.072 + d * .0105, .08, .24) * rng.uniform(.88, 1.14, len(x)), rng)
    a = rng.uniform(0, 6.28, 420); r = np.sqrt(rng.random(420)) * .97; m = L.MOUND["c"] + np.outer(np.cos(a) * r * L.MOUND["r"][0], R) + np.outer(np.sin(a) * r * L.MOUND["r"][1], F); out["mos"] = records(m[:, 0], m[:, 1], rng.uniform(.10, .20, 420), rng)
    # flowers, where the painting has them: (u from, u to, v from, v to, how many)
    def patch(rows, lift=0):
        return np.array([spot(rng.normal((u0 + u1) / 2, (u1 - u0) / 4), rng.normal((v0 + v1) / 2, (v1 - v0) / 4)) for u0, u1, v0, v1, n in rows for _ in range(n)])
    p = patch([(.00, .12, .71, .80, 40), (.09, .21, .74, .80, 14), (.13, .23, .87, .92, 20), (.20, .38, .905, .965, 24), (.64, .78, .92, .965, 20), (.72, .87, .88, .945, 22), (.84, .94, .84, .90, 14), (.87, 1.0, .77, .835, 30), (.86, .97, .70, .73, 24), (.25, .75, .655, .70, 22), (-.3, .0, .72, .95, 40), (1.0, 1.3, .74, .95, 40)])
    c = wedge(5, 24, 90, .7); t = np.concatenate([TALL + F * d + R * q + rng.normal(0, .14, (n, 2)) for q, d, n in ((-.42, 1.5, 18), (.45, 1.7, 20))]); p = np.concatenate([p, np.stack(c, 1), t]); p = p[dry(p[:, 0], p[:, 1])]; d = np.hypot(*(p - EYE).T); out["viool"] = records(p[:, 0], p[:, 1], rng.uniform(.064, .096, len(p)) * np.clip(d * .11 + .80, .9, 1.9), rng)
    p = patch([(.02, .16, .86, .93, 26), (.86, .97, .87, .93, 30), (.06, .14, .80, .84, 8), (.90, 1.0, .80, .85, 8)]); a = rng.uniform(0, 6.28, 30); p = np.concatenate([p, L.MOUND["c"] + np.outer(np.cos(a) * .8 * L.MOUND["r"][0], R) + np.outer(np.sin(a) * .8 * L.MOUND["r"][1], F)]); out["geel"] = records(p[:, 0], p[:, 1], rng.uniform(.075, .12, len(p)) * np.where(hill(p), 1.5, 1), rng)
    q = [TALL + F * d + R * s for d, s in ((.66, -.40), (.70, .33))] + [spot(u, v) for u, v in ((.02, .97), (.075, .99), (-.05, .93), (.985, .96), (.93, .985), (1.05, .92), (1.2, .95), (-.2, .95))]; out["lelie"] = records([a[0] for a in q], [a[1] for a in q], np.array([.20, .18, .30, .21, .30, .30, .21, .32, .30, .36]), rng)
    out["nacht"] = records([KING[0]], [KING[1]], [SIZE], rng, 0.0); out["nacht"][0, 5] = round(.85 * 65535)   # its own shade of green, whatever else is sown
    blob, index, n = [], {}, 0
    for k, a in out.items():
        a = a[np.argsort(a[:, 2])]; blob.append(a.tobytes()); index[k] = [n, len(a)]; n += len(a)
    (OUT / "weide.bin").write_bytes(b"".join(blob)); print(index, "weide.bin", (OUT / "weide.bin").stat().st_size // 1024, "KiB")
    at = lambda u, v: (painted(u, v, 1) - EYE3)
    a, b = at(.50, .47), at(.885, .0); pool = spot(.54, .745)
    (OUT / "weide.json").write_text(json.dumps({"plants": index, "eye": EYE3.round(3).tolist(), "aim": (EYE3 + np.array([F[0], (HORIZON - .5) * 2 * T_, F[1]]) * 40).round(3).tolist(), "glow": unit(at(.52, .565)).round(4).tolist(), "way": unit(np.cross(a, b)).round(4).tolist(), "along": unit(a).round(4).tolist(), "last": unit([*(F * -.10 + R * .85)[:1], .42, (F * -.10 + R * .85)[1]]).round(4).tolist(), "pool": [round(float(pool[0]), 2), round(float(pool[1]), 2), 2.3]}))
    print((OUT / "weide.json").read_text())


if __name__ == "__main__":
    atlas(); bark_tile(); sow()
    lf, wd = great_tree(); save_meshes("meadow", {"gras.leaf": blades(1, 13, segs=2), "grasL.leaf": blades(4, 7, segs=2, fat=1.6), "halm.leaf": stand("grass", 2, .4, 1.5), "halmL.leaf": stand("grass", 1, .4, 1.7), "viool.leaf": stand("violet", 3, .2), "geel.leaf": stand("yellow", 3, .6), "mos.leaf": stand("moss", 2, .9, 1.3), "lelie.leaf": strap(2), "nacht.leaf": lf, "nacht.wood": wd})

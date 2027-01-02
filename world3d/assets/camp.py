"""Kamp Otterstroom, after references/kamp-otterstroom.jpg and four-landscapes.jpg (upper right).
Local axes: u east, v south, origin in the middle of the pool; y is world height. No characters here."""
import json
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import layout as L
from common import *
from mesh import *
from plants import curve
from water import ribbon

CU, CV = L.CAMP
_H = np.load(WORK / "height.npz")["H"]
g = lambda u, v: float(sample(_H, CU + u, CV + v))
P = L.POOL_H
SETS = {}


def M_(k):
    return SETS.setdefault(k, Mesh())


DOCK = dict(a=np.array([-5.75, 7.4]), b=np.array([-4.35, 1.75]), y=.92, w=2.0)
TREE = (-7.9, -2.0, 11.5)
TOWER_L = (-7.1, -5.6)
TOWER_R = (4.9, -7.2)
TENT = (-13.1, -4.3)
FIRE = (-9.5, -3.9)
FALL = [(-.35, 5.55, -8.6), (-.3, 5.42, -7.5), (-.3, 5.30, -6.95), (-.3, 4.5, -6.62), (-.3, 3.1, -6.42), (-.28, 2.2, -6.28), (-.25, 1.96, -6.12)]
FALL2 = [(-.2, 2.02, -6.1), (-.1, 2.0, -5.5), (0, 1.95, -5.12), (.05, 1.5, -4.86), (.1, .9, -4.66), (.1, .42, -4.5)]


def rope(pts, r=.035, seg=5):
    tube(M_("rope"), pts, r, seg, vscale=3.2, urep=1)


def sag(a, b, d=.16, r=.032):
    rope(curve(a, b, (0, -d, 0), 7), r)


def coil(u, v, y, R, turns=2.6, r=.034):
    t = np.linspace(0, turns * 2 * np.pi, int(turns * 11))
    rope(np.stack([u + np.cos(t) * (R + r * .6), y + t / (2 * np.pi) * r * 1.9, v + np.sin(t) * (R + r * .6)], 1), r)


def post(u, v, y0, y1, r=.11, wood="wood", coilat=None, top=True):
    tube(M_(wood), curve((u, y0, v), (u, y1, v), (0, 0, 0), 5, .012, int(abs(u * 31 + v * 17) * 10)), np.array([1.04, 1, .98, 1, .97]) * r, 9, vscale=.5, cap=True, lump=.10)
    if coilat is not None:
        coil(u, v, coilat, r)


def deck(a, b, w, y, board=.30, seed=0, thick=.075, over=.0):
    """boards laid across a walkway from a to b"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; ln = np.hypot(*d); d /= ln; n = np.array([-d[1], d[0]])
    rng = np.random.default_rng(seed); k = int(ln / board)
    ya, yb = (y, y) if np.isscalar(y) else y
    for i in range(k):
        t = (i + .5) / k; c = a + d * ln * t
        W = w * rng.uniform(.97, 1.05); rot = math.atan2(n[0], n[1]) + rng.uniform(-.016, .016)
        box(M_("wood"), (c[0] + n[0] * rng.uniform(-.03, .03), ya + (yb - ya) * t + rng.uniform(-.006, .006), c[1] + n[1] * rng.uniform(-.03, .03)), (ln / k * .93, thick, W), rot_y(rot), .016, (1, 0, rng.random(), 1), .55, seed * 50 + i)
    for s in (-.34, .34):
        q = n * w * s
        beam(M_("wood"), (a[0] + q[0], ya - .12, a[1] + q[1]), (b[0] + q[0], yb - .12, b[1] + q[1]), .12, .15, col=(.6, 0, .3, 1), seed=seed)


def rail(a, b, y, h=.62, step=1.15, r=.065, seed=0):
    a, b = np.asarray(a, float), np.asarray(b, float); ln = np.hypot(*(b - a)); k = max(1, round(ln / step))
    ya, yb = (y, y) if np.isscalar(y) else y
    prev = None
    for i in range(k + 1):
        t = i / k; c = a + (b - a) * t; yy = ya + (yb - ya) * t
        post(c[0], c[1], yy - .14, yy + h, r, coilat=yy + h - .17)
        if prev is not None:
            p, py = prev
            sag((p[0], py + h - .12, p[1]), (c[0], yy + h - .12, c[1]), .09); sag((p[0], py + h * .5, p[1]), (c[0], yy + h * .5, c[1]), .09)
        prev = (c, yy)


def lantern(u, y, v, s=1.0):
    """hangs from y"""
    m = M_("metal")
    rope([(u, y, v), (u, y - .16 * s, v)], .016)
    y -= .16 * s
    a = np.arange(7) / 6 * 2 * np.pi
    def ring(r, h):
        return np.stack([u + np.cos(a) * r * s, np.full(7, y - h * s), v + np.sin(a) * r * s], 1)
    def skin(msh, r0, h0, r1, h1, c=(1, 0, 0, 1)):
        A, B = ring(r0, h0), ring(r1, h1)
        for i in range(6):
            q = np.array([A[i], A[i + 1], B[i + 1], B[i]]); n = np.cross(q[1] - q[0], q[3] - q[0]) * 1.0
            o = np.array([math.cos((a[i] + a[i + 1]) / 2), 0, math.sin((a[i] + a[i + 1]) / 2)]); n = unit(n); n = n if n @ o + n[1] * .01 > 0 or abs(n @ o) < .2 else -n
            msh.add(q, n, [(0, 0), (.3, 0), (.3, .3), (0, .3)], c, [(0, 1, 2), (0, 2, 3)])
    skin(m, .015, 0, .06, .05); skin(m, .06, .05, .17, .13); skin(m, .17, .13, .15, .16)
    skin(M_("glow"), .115, .16, .135, .28); skin(M_("glow"), .135, .28, .095, .42)
    skin(m, .13, .42, .14, .46); skin(m, .14, .46, .04, .52)
    for i in range(6):
        tube(m, [ring(.125, .15)[i], ring(.147, .28)[i], ring(.105, .43)[i]], .011 * s, 4)


def slide(path, r=.33, colors=("rood", "geel"), run=.62, tail=None):
    """a closed tube slide in coloured sections with a collar at every joint"""
    p = catmull(path, 14); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = int(L_[-1] / run)
    at = lambda s: np.array([np.interp(s, L_, p[:, k]) for k in range(3)])
    for i in range(n):
        s0, s1 = L_[-1] * i / n, L_[-1] * (i + 1) / n
        c = colors[(i // 2) % len(colors)] if tail is None or i < n - tail else "blauw"
        q = np.stack([at(s) for s in np.linspace(s0, s1 + .01, 6)])
        tube(M_(c), q, r, 16, vscale=.4)
        d = unit(at(min(s0 + .02, L_[-1])) - at(max(s0 - .02, 0)))
        tube(M_(c), np.stack([at(s0) - d * .035, at(s0) - d * .034, at(s0) + d * .034, at(s0) + d * .035]), [r, r + .05, r + .05, r], 16)
    d = unit(at(L_[-1]) - at(L_[-1] - .05)); e = at(L_[-1])
    tube(M_("donker"), np.stack([e - d * .30, e - d * .02]), [.02, r * .93], 16)
    tube(M_("blauw" if tail else colors[0]), np.stack([e - d * .05, e - d * .04, e + d * .03, e + d * .035]), [r * .9, r + .055, r + .055, r * .9], 16)
    return p


def tower(u, v, top, s=1.7, canopy=True, seed=0, legs=None):
    h = s / 2
    for i, (a, b) in enumerate(((-h, -h), (h, -h), (h, h), (-h, h))):
        y0 = g(u + a, v + b) - .3
        post(u + a, v + b, y0, top + (1.75 if canopy else .8), .10, coilat=top - .28)
    for a, b in (((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h))):
        base = max(g(u + a[0], v + a[1]), g(u + b[0], v + b[1])) + .15
        if top - base > 1.2:
            beam(M_("wood"), (u + a[0], base, v + a[1]), (u + b[0], top - .2, v + b[1]), .07, .09, col=(.8, 0, .4, 1), seed=seed)
            beam(M_("wood"), (u + b[0], base, v + b[1]), (u + a[0], top - .2, v + a[1]), .07, .09, col=(.8, 0, .2, 1), seed=seed + 1)
        beam(M_("wood"), (u + a[0], top - .16, v + a[1]), (u + b[0], top - .16, v + b[1]), .11, .15, seed=seed + 2)
        for q in (.34, .62):
            sag((u + a[0], top + q, v + a[1]), (u + b[0], top + q, v + b[1]), .05)
    deck((u - h - .1, v), (u + h + .1, v), s + .25, top, .24, seed)
    if canopy:
        Y = top + 1.55; n = 8; R = s * .92
        A = np.arange(n * 4 + 1) / (n * 4) * 2 * np.pi
        for i in range(n):
            a0, a1 = A[i * 4], A[i * 4 + 4]
            Pp, N, T, C, I = [], [], [], [], []
            for j in range(5):
                q = j / 4; rr = R * (1 - q) + .03; y = Y + 1.05 * (q ** 1.35)
                for k in range(5):
                    a = a0 + (a1 - a0) * k / 4; sg = 1 - .045 * (1 - abs(k - 2) / 2) * (1 - q)
                    Pp.append((u + math.cos(a) * rr * sg, y, v + math.sin(a) * rr * sg)); N.append(unit((math.cos(a), .75, math.sin(a)))); T.append((k / 4, q)); C.append((1, .1 * (1 - q), i % 2, 1))
            I = [x for j in range(4) for k in range(4) for x in ((j * 5 + k, j * 5 + k + 1, j * 5 + k + 5), (j * 5 + k + 1, j * 5 + k + 6, j * 5 + k + 5))]
            M_("doek").add(Pp, N, T, C, I)
            Pp, N, T, C = [], [], [], []
            for k in range(5):
                a = a0 + (a1 - a0) * k / 4; dn = .16 + .13 * math.sin(math.pi * k / 4)
                for w in (0, 1):
                    Pp.append((u + math.cos(a) * (R + .02), Y - dn * w, v + math.sin(a) * (R + .02))); N.append((math.cos(a), .1, math.sin(a))); T.append((k / 4, w)); C.append((.9, .35 * w, i % 2, 1))
            M_("doek").add(Pp, N, T, C, [x for k in range(4) for x in ((k * 2, k * 2 + 1, k * 2 + 2), (k * 2 + 1, k * 2 + 3, k * 2 + 2))])
        tube(M_("wood"), [(u, Y + .9, v), (u, Y + 1.4, v)], [.05, .02], 6, cap=True)


def banner(a, b, y, h, cell, seed=0):
    """hangs between two points; cells 0 purple paw, 1 red flame"""
    a, b = np.asarray(a, float), np.asarray(b, float); n = unit((-(b - a)[1], 0, (b - a)[0])); Pp, N, T, C, I = [], [], [], [], []
    W, H = 6, 8
    for j in range(H + 1):
        for i in range(W + 1):
            q, r = i / W, j / H; c = a + (b - a) * q
            dy = r * h + (.18 * h * (1 - abs(q * 2 - 1)) * r if cell == 0 else -.10 * h * math.cos(q * 4 * np.pi) * r)
            w = .05 * math.sin(q * 7 + seed) * r
            Pp.append((c[0] + n[0] * w, y - dy, c[1] + n[2] * w)); N.append(n); T.append((cell * .5 + .5 * (.02 + .96 * q), .02 + .96 * r)); C.append((1, r, 0, 1))
    for j in range(H):
        for i in range(W):
            k = j * (W + 1) + i; I += [(k, k + 1, k + W + 1), (k + 1, k + W + 2, k + W + 1)]
    M_("vaan").add(Pp, N, T, C, I)


def rocks():
    """the step the stream falls over: big worn stones, packed, mossy on top"""
    R = M_("steen")
    rows = [  # u, y, v, size
        (-2.15, 3.9, -7.5, (1.35, 1.75, 1.25)), (1.65, 3.8, -7.55, (1.45, 1.75, 1.3)), (-3.9, 3.3, -7.6, (1.5, 1.5, 1.3)), (3.5, 3.1, -7.2, (1.4, 1.6, 1.3)), (-.3, 3.9, -8.35, (1.6, 1.25, 1.15)), (-.3, 2.6, -7.75, (1.4, 2.1, .5)),
        (-1.75, 1.9, -6.35, (.95, 1.45, .9)), (-2.9, 1.8, -6.2, (1.15, 1.35, 1.0)), (2.55, 1.6, -6.1, (1.15, 1.45, 1.05)), (-4.5, 2.0, -6.4, (1.1, 1.3, 1.0)), (-5.5, 2.7, -7.6, (1.2, 1.2, 1.2)),
        (0, 1.05, -5.65, (2.1, .84, .75)), (-1.75, .75, -5.05, (.85, .95, .7)), (1.75, .75, -5.05, (.85, 1.0, .75)), (-2.95, .6, -4.75, (.8, .85, .7)), (3.05, .6, -4.7, (.9, .95, .75)), (-2.45, .35, -4.2, (.5, .45, .45)), (2.5, .35, -4.15, (.5, .5, .5)),
        (4.55, .8, -5.0, (1.05, 1.05, .9)), (5.9, 1.3, -5.7, (1.1, 1.1, 1.0)), (6.4, 2.2, -7.3, (1.3, 1.4, 1.2)), (4.9, 3.2, -8.9, (1.6, 1.3, 1.2)), (2.9, 4.2, -9.2, (1.6, 1.3, 1.2)), (-3.1, 4.4, -9.3, (1.6, 1.25, 1.2)),
    ]
    for i, (u, y, v, s) in enumerate(rows):
        if 1.2 < abs(u) < 3.2 and v > -8:
            u += .95 if u > 0 else -.6     # room for a broad fall
        stone(R, (u, y, v), s, 11 + i * 7, 3, .15, 8, M=rot_y(i * 1.7), moss=1.0)
    # boulders around the pool, big ones where the reader lands
    rng = np.random.default_rng(6)
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 46, endpoint=False)):
        a += rng.uniform(-.05, .05); u, v = math.cos(a) * 5.35, math.sin(a) * 3.75 - .12
        if v < -3.0 and abs(u) < 2.5:
            continue
        if np.hypot(u + 4.6, v - 2.6) < 1.15:      # the landing stage
            continue
        if min(np.hypot(L.river3(L.RIVER)[:, 0] - CU - u, L.river3(L.RIVER)[:, 2] - CV - v)) < 1.25 and abs(u) > 3.6:  # in- and outflow
            continue
        s = rng.choice([.34, .48, .66, .85], p=[.3, .32, .24, .14]) * rng.uniform(.9, 1.15)
        k = 1 + rng.uniform(.0, .12)
        stone(R, (u * k, max(g(u * k, v * k), P - .25) + s * .12, v * k), (s * 1.15, s * .86, s), 200 + i, 2 if s < .5 else 3, .13, 5, M=rot_y(rng.uniform(0, 6)), moss=.9)
        if rng.random() < .55:
            k = 1 + .16 + rng.uniform(0, .1); a += rng.uniform(-.1, .1); s *= rng.uniform(.35, .6); u, v = math.cos(a) * 5.35 * k, math.sin(a) * 3.75 * k
            stone(R, (u, g(u, v) + s * .2, v), (s * 1.1, s * .8, s), 300 + i, 2, .15, 6, moss=.8)
    for i, (u, v, s) in enumerate(((-7.4, 3.35, .62), (-6.75, 4.5, .40), (-2.75, 4.2, .42), (-2.3, 4.75, .45), (-9.4, 2.9, .5), (-11.6, 2.0, .42), (-6.5, -1.0, .55), (-9.3, -.95, .42), (-13.2, -1.9, .5), (-15, 1.4, .6), (-17.2, -2.9, .5), (-18.9, .5, .62))):
        stone(R, (u, max(g(u, v), .2) + s * .18, v), (s * 1.2, s * .85, s), 400 + i, 3, .13, 5, moss=.9)


def SETS_BOX():
    """corners of the right-hand tower and its slide, for compare.py"""
    u, v = TOWER_R
    return [(u - 1.7, 5.35, v), (u + 1.3, 7.6, v), (u - 1.9, P, v + 5), (u + 1.3, P, v + 5)]


def sign():
    """the camp sign, hung from the diving board"""
    c = np.array([-6.30, 2.28, -.10]); yaw = -.10; R = rot_y(yaw)
    W, H, D = 1.30, .78, .085
    n = 40; a = np.arange(n) / n * 2 * np.pi
    def outline(q):
        x, y = math.cos(q), math.sin(q)
        r = (abs(x) ** 3.4 + abs(y) ** 3.4) ** (-1 / 3.4)
        return x * r * W / 2 * (1 + .02 * math.sin(q * 5)), y * r * H / 2 * (1 + .04 * math.sin(q * 3 + 1))
    O = np.array([outline(q) for q in a])
    f = np.vstack([[0, 0], O]); T = np.stack([.5 + f[:, 0] / W * .98, .5 - f[:, 1] / H * .98], 1)
    for z, s in ((D / 2, 1), (-D / 2, -1)):
        Pp = np.column_stack([f, np.full(len(f), z)]) @ R.T + c
        m = M_("bord") if s > 0 else M_("wood")
        m.add(Pp, R @ np.array([0, 0, s]), T, (1, 0, .5, 1), [(0, i + 1, (i + 1) % n + 1) for i in range(n)])
    Pp, N = [], []
    for (x, y), q in zip(np.vstack([O, O[:1]]), np.append(a, a[0])):
        for z in (D / 2, -D / 2):
            Pp.append(R @ np.array([x, y, z]) + c); N.append(R @ unit((math.cos(q), math.sin(q), 0)))
    M_("wood").add(Pp, N, np.array(Pp)[:, [0, 1]], (.9, 0, .6, 1), [x for i in range(n) for x in ((i * 2, i * 2 + 1, i * 2 + 2), (i * 2 + 1, i * 2 + 3, i * 2 + 2))])
    for s in (-.42, .42):
        k = R @ np.array([s, H * .44, 0]) + c
        rope([k + (0, -.05, 0), (c[0] + s * .55, 3.42, c[2] - .1)], .024)


def diving_tree():
    u, v, h = TREE
    y = 3.55
    # the board: three long planks out over the water, and a little platform against the trunk
    tip = np.array([-3.75, -.35]); root = np.array([-8.2, -1.0])
    d = unit(np.append(tip - root, 0))[:2]; n = np.array([-d[1], d[0]])
    for i in (-1, 0, 1):
        a, b = root + n * i * .27, tip + n * i * .27 - d * (.10 * abs(i))
        beam(M_("wood"), (a[0], y, a[1]), (b[0], y + .10, b[1]), .255, .085, bevel=.02, col=(1, 0, .55 + .2 * i, 1), seed=90 + i)
    for t in (.18, .42, .93):
        c = root + (tip - root) * t
        beam(M_("wood"), (c[0] - n[0] * .46, y - .075 + .1 * t, c[1] - n[1] * .46), (c[0] + n[0] * .46, y - .075 + .1 * t, c[1] + n[1] * .46), .10, .09, seed=95)
    c = root + (tip - root) * .36
    post(c[0] + n[0] * .32, c[1] + n[1] * .32, g(*c) - .3, y - .03, .13, coilat=2.9); coil(c[0] + n[0] * .32, c[1] + n[1] * .32, 1.15, .13, 4)
    post(c[0] - n[0] * .36, c[1] - n[1] * .36, g(*c) - .3, y + .75, .11, coilat=y + .45)
    beam(M_("wood"), (c[0] + n[0] * .3, 2.35, c[1] + n[1] * .3), (c[0] + d[0] * 1.1, y - .06, c[1] + d[1] * 1.1), .10, .12, seed=99)
    sag((c[0] - n[0] * .36, y + .66, c[1] - n[1] * .36), (u + .3, y + .9, v + .3), .12); sag((c[0] - n[0] * .36, y + .36, c[1] - n[1] * .36), (u + .3, y + .6, v + .3), .12)
    # ladder up to it
    a = np.array([root[0] + .25, root[1] + 1.35]); b = np.array([root[0] + .45, root[1] + .42])
    gy = g(*a) - .1; w = .34
    for s in (-1, 1):
        beam(M_("wood"), (a[0] + s * w, gy, a[1]), (b[0] + s * w, y + .55, b[1]), .075, .10, seed=70 + s)
        coil(a[0] + s * w + .0, a[1] - .1, gy + .42, .065, 2.5, .026)
    for i in range(9):
        t = (i + .7) / 9.6; q = a + (b - a) * t
        beam(M_("wood"), (q[0] - w - .07, gy + (y + .45 - gy) * t, q[1]), (q[0] + w + .07, gy + (y + .45 - gy) * t, q[1]), .085, .05, col=(1, 0, .3 + .5 * (i % 2), 1), seed=75 + i)
    lantern(-5.15, y - .03, -.55, .95)
    sign()


def tent():
    u, v = TENT; yaw = .62; R = rot_y(yaw); y0 = g(u, v); m = M_("zeil")
    W, H, D = 1.35, 1.75, 1.55
    def W2(x, y, z):
        return R @ np.array([x, y, z]) + np.array([u, y0, v])
    for s in (-1, 1):  # roof sheets with a soft sag and a turned-up hem
        Pp, T, C, I = [], [], [], []
        for j in range(7):
            q = j / 6
            for k in range(7):
                z = -D + 2 * D * k / 6
                sg = .11 * math.sin(math.pi * q) * (1 - .4 * abs(z) / D); x = s * (W * 1.16 * q - sg)
                Pp.append(W2(x, H * (1 - q) - sg * .6 + .02 - .05 * math.sin(math.pi * k / 6) * (1 - q), z * (1 + .07 * (1 - q)))); T.append((k / 3, q)); C.append((1 - .35 * q, 0, (k % 2) * .2, 1))
        I = [x for j in range(6) for k in range(6) for x in ((j * 7 + k, j * 7 + k + 1, j * 7 + k + 7), (j * 7 + k + 1, j * 7 + k + 8, j * 7 + k + 7))]
        m.add(Pp, R @ unit((s * .8, .62, 0)), T, C, I)
    # back wall and two open flaps
    m.add([W2(-W, 0, -D + .06), W2(W, 0, -D + .06), W2(0, H, -D + .06)], R @ np.array([0, 0, 1.]), [(0, 0), (1, 0), (.5, 1)], (.35, 0, 0, .2), [(0, 1, 2)])
    for s in (-1, 1):
        Pp = [W2(s * W * 1.0, 0, D), W2(s * W * .52, .02, D + .20), W2(s * W * .30, H * .62, D + .06), W2(0, H, D), W2(s * W * .5, H * .5, D - .02)]
        m.add(Pp, R @ unit((-s * .3, .1, 1)), [(0, 0), (1, 0), (1, .6), (1, 1), (.3, .5)], (1, 0, .2, 1), [(0, 1, 4), (1, 2, 4), (2, 3, 4)])
    for z in (-D, D):
        for s in (-1, 1):
            tube(M_("wood"), [W2(s * W * 1.1, -.1, z * 1.02), W2(-s * .16, H + .24, z * 1.02)], .04, 6, cap=True)
    tube(M_("wood"), [W2(0, H + .03, -D * 1.1), W2(0, H + .03, D * 1.1)], .045, 6, cap=True)
    for s in (-1, 1):
        for z in (-1, 1):
            rope([W2(s * W * 1.12, .12, z * D), W2(s * W * 1.75, -.02, z * D * 1.15)], .014)
    # bedding, a crate, a barrel-like stump, lantern
    box(m, W2(0, .09, -.1), (1.5, .14, 2.1), R, .06, (.55, 0, .9, .5))
    for i, (x, z, s, a) in enumerate(((1.95, .6, .55, .2), (2.05, -.25, .46, -.3), (1.98, .55, .40, .6))):
        q = W2(x, 0, z); yy = g(q[0], q[2]) + s / 2 + (.55 if i == 2 else 0); MM = rot_y(yaw + a)
        for t in (-.33, 0, .33):
            for ax in (0, 1):
                off = np.array([0, t * s, 0])
                for sd in (-1, 1):
                    o = np.array([sd * s * .46, 0, 0]) if ax == 0 else np.array([0, 0, sd * s * .46])
                    box(M_("wood"), np.array([q[0], yy, q[2]]) + MM @ (o + off), (.05, s * .30, s * .96) if ax == 0 else (s * .96, s * .30, .05), MM, .012, (1, 0, .2 + t, 1), .8, i * 9)
        box(M_("wood"), np.array([q[0], yy, q[2]]), (s * .88, s * .9, s * .88), MM, .01, (.5, 0, 0, .6))
    q = W2(0, H - .12, D * .92); lantern(q[0], q[1], q[2], .7)


def fire():
    u, v = FIRE; y = g(u, v)
    for i in range(11):
        a = i / 11 * 2 * np.pi
        stone(M_("steen"), (u + math.cos(a) * .52, y + .05, v + math.sin(a) * .52), (.17, .14, .15), 500 + i, 2, .15, 5)
    for i in range(6):
        a = i / 6 * 2 * np.pi + .2
        tube(M_("schors"), [(u + math.cos(a) * .36, y + .04, v + math.sin(a) * .36), (u - math.cos(a) * .05, y + .36, v - math.sin(a) * .05)], .055, 7, cap=True, col=(.5, 0, .0, 1), vscale=2)
    for a in (.5, 2.3, 3.9, 5.2):
        c = np.array([u + math.cos(a) * 1.35, v + math.sin(a) * 1.35]); t = np.array([-math.sin(a), math.cos(a)]) * .48; yy = g(*c) + .15
        tube(M_("schors"), [(c[0] - t[0], yy, c[1] - t[1]), (c[0] + t[0], yy, c[1] + t[1])], .16, 10, cap=True, vscale=1)


def build():
    # landing stage
    a, b, y, w = DOCK["a"], DOCK["b"], DOCK["y"], DOCK["w"]
    deck(a, b, w, y, .27, 3)
    d = unit(np.append(b - a, 0))[:2]; n = np.array([-d[1], d[0]])
    ln = np.hypot(*(b - a))
    for t in (.12, .44, .74, .985):
        for s in (-1, 1):
            c = a + (b - a) * t + n * s * (w / 2 + .09)
            post(c[0], c[1], g(*c) - .5, y + (.52 if t < .9 else .60), .13 if t < .9 else .17, coilat=y + .22)
    for s in (-1, 1):
        q = [a + (b - a) * t + n * s * (w / 2 + .09) for t in (.12, .44, .74, .985)]
        for i in range(3):
            sag((q[i][0], y + .36, q[i][1]), (q[i + 1][0], y + .36, q[i + 1][1]), .15, .036)
    rocks()
    ribbon(M_("val"), catmull(FALL, 7), np.linspace(1.12, 1.42, 7 * (len(FALL) - 1) + 1), 7, share=(0, .1), arch=.10)
    ribbon(M_("val"), catmull(FALL2, 7), np.linspace(1.75, 2.15, 7 * (len(FALL2) - 1) + 1), 7, share=(.1, .2), arch=.08)
    # left tower, its slide, the boardwalk with the banners
    u, v = TOWER_L; yt = g(u, v) + 2.75
    tower(u, v, yt, 1.55, False, 5)
    a = np.linspace(0, 1, 30)
    th = -.2 + a * 2 * np.pi * 1.42
    hx, hz = u + 2.05, v + .42
    hel = [(u + .75, yt + .36, v + .2)] + [(hx + math.cos(np.pi + t) * .98 * 1.0, yt + .32 - 2.35 * q, hz + math.sin(np.pi + t) * -.98) for t, q in zip(th[1::3], a[1::3])]
    end = hel[-1]
    slide(hel + [(hx + .55, P + .62, hz + 1.55), (hx + .95, P + .34, hz + 2.55)], .31)
    post(hx, hz, g(hx, hz) - .3, yt + 1.25, .11, coilat=yt + .7); lantern(hx + .0, yt + 1.22, hz + .22, 1.05)
    beam(M_("wood"), (hx, yt + 1.2, hz - .1), (hx, yt + 1.2, hz + .35), .06, .06)
    wy = 1.52
    w0, w1 = np.array([u + .9, v + 1.55]), np.array([-2.0, -4.95])
    deck(w0, w1, .95, (wy + .2, wy + .15), .26, 21)
    dd = unit(np.append(w1 - w0, 0))[:2]; nn = np.array([-dd[1], dd[0]])
    for s in (-1, 1):
        rail(w0 + nn * s * .5, w1 + nn * s * .5, (wy + .2, wy + .15), .60, 1.1, .06, 30 + s)
    for t in (.1, .5, .9):
        c = w0 + (w1 - w0) * t; post(c[0], c[1], min(g(*c), .2) - .4, wy, .10)
    p1, p2, p3 = w0 + (w1 - w0) * .30 - nn * .5, w0 + (w1 - w0) * .62 - nn * .5, w0 + (w1 - w0) * .97 - nn * .5
    for c, h in ((p1, 3.55), (p2, 3.35), (p3, 3.05)):
        post(c[0], c[1], wy, h, .075, coilat=h - .25)
    sag((p1[0], 3.42, p1[1]), (p2[0], 3.22, p2[1]), .03); sag((p2[0], 3.22, p2[1]), (p3[0], 2.92, p3[1]), .05); sag((hx, yt + 1.05, hz), (p1[0], 3.48, p1[1]), .22)
    banner(p1 + (p2 - p1) * .12, p1 + (p2 - p1) * .88, 3.34, 1.05, 0); banner(p2 + (p3 - p2) * .12, p2 + (p3 - p2) * .88, 3.08, .68, 1, 2)
    # right tower on the rocks with the red canopy; its slide winds down to the water
    u, v = TOWER_R; yt = 5.35
    tower(u, v, yt, 1.9, True, 8)
    hx, hz = u - .2, v + 2.35; th = a * 2 * np.pi * 1.55; n0 = np.pi * 1.5
    hel = [(u - .1, yt + .36, v + .75)] + [(hx + math.cos(n0 + t) * 1.12, yt + .22 - 3.65 * q, hz + math.sin(n0 + t) * 1.12) for t, q in zip(th[2::3], a[2::3])]
    slide(hel + [(hx - .8, P + .72, hz + 1.9), (hx - 1.35, P + .34, hz + 2.65)], .33, tail=6)
    post(hx, hz, g(hx, hz) - .3, yt - .1, .11)
    lantern(u - 1.05, yt + 1.35, v + .95, 1.1); lantern(u + .95, yt + 1.35, v + 1.05, .9)
    walk0, walk1 = np.array([u - .95, v - .3]), np.array([1.75, -8.5])
    deck(walk0, walk1, .9, (yt, 5.45), .26, 41); rail(walk0 + (0, .5), walk1 + (0, .5), (yt, 5.45), .6, 1.0, .06, 42)
    diving_tree(); tent(); fire()


def bake(sets):
    """light that reaches every vertex: 20 rays of sky, 5 of sun, against the whole camp and the ground"""
    import bpy  # noqa: F401  (brings mathutils)
    from mathutils.bvhtree import BVHTree
    V, F, k = [], [], 0
    for n, m in sets.items():
        if n in ("val", "glow", "rope"):
            continue
        p, _, _, _, i = m.arrays(); V.append(p); F.append(i + k); k += len(p)
    us, vs = np.meshgrid(np.arange(-16, 14, .5), np.arange(-15, 10, .5)); hh = sample(_H, CU + us, CV + vs)
    tp = np.stack([us, hh, vs], -1).reshape(-1, 3); w = us.shape[1]; q = np.arange(len(tp)).reshape(us.shape)
    V.append(tp); F.append(np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[:-1, 1:]], -1).reshape(-1, 3), np.stack([q[:-1, 1:], q[1:, :-1], q[1:, 1:]], -1).reshape(-1, 3)]) + k)
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)
    rng = np.random.default_rng(1)
    i = np.arange(20) + .5; ph = np.arccos(1 - i / 20 * .96); th = np.pi * (1 + 5 ** .5) * i
    hemi = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1)
    sunr = unit(SUN + rng.normal(0, .045, (5, 3)))
    for n, m in sets.items():
        if n in ("val", "glow"):
            continue
        p, nr, t, c, ix = m.arrays(); nr = unit(nr); ao = np.ones(len(p)); su = np.ones(len(p))
        two = n in ("doek", "vaan", "zeil")
        for a in range(len(p)):
            N = nr[a]; o = p[a] + N * .03; hit = tot = 0
            for d in hemi:
                e = d - 2 * min(0, d @ N) * N if d @ N < 0 else d
                r = T.ray_cast(o.tolist(), e.tolist(), 5.0)
                tot += 1; hit += 0 if r[0] is None else 1 - min(r[3] / 5, 1) ** .6
            ao[a] = 1 - hit / tot
            if (N @ SUN > -.05) or two:
                su[a] = np.mean([T.ray_cast((p[a] + d * .05).tolist(), d.tolist(), 30)[0] is None for d in sunr])
        c = c.copy(); c[:, 0] *= np.clip(ao * 1.12, .08, 1); c[:, 3] *= su
        m.p, m.n, m.t, m.c, m.i, m.k = [p], [nr], [t], [c], [ix], len(p)


def cloth_art():
    """banners and the sign: drawn here after the illustration, no crops of the artwork"""
    S = 2
    im = Image.new("RGB", (1024 * S // 2, 512 * S), (90, 50, 150)); d = ImageDraw.Draw(im); k = S
    d.rectangle([0, 0, 256 * k - 1, 512 * k], fill=(96, 54, 158)); d.rectangle([10 * k, 10 * k, 246 * k, 500 * k], outline=(232, 190, 70), width=7 * k)
    def paw(cx, cy, s, f):
        d.ellipse([cx - 42 * s, cy - 8 * s, cx + 42 * s, cy + 62 * s], fill=f)
        for x, y, r in ((-52, -22, 17), (-20, -50, 19), (20, -50, 19), (52, -22, 17)):
            d.ellipse([cx + (x - r) * s, cy + (y - r * 1.25) * s, cx + (x + r) * s, cy + (y + r * 1.25) * s], fill=f)
    paw(128 * k, 235 * k, 1.45 * k, (244, 196, 62))
    d.rectangle([256 * k, 0, 512 * k, 512 * k], fill=(206, 52, 36))
    fl = [(-78, 70), (-96, -30), (-52, 14), (-38, -92), (0, -20), (38, -92), (52, 14), (96, -30), (78, 70), (0, 128)]
    d.polygon([((384 + x * 1.05) * k, (250 + y * 1.35) * k) for x, y in fl], fill=(246, 184, 56)); d.polygon([((384 + x * .5) * k, (280 + y * .65) * k) for x, y in fl], fill=(226, 92, 40))
    d.rectangle([266 * k, 10 * k, 502 * k, 502 * k], outline=(246, 184, 56), width=7 * k)
    a = np.asarray(im.resize((512, 512), Image.LANCZOS)).astype(float)
    yy, xx = np.mgrid[0:512, 0:512]; a *= (.93 + .07 * np.sin(xx * 2.1) * np.sin(yy * 2.1))[..., None]
    sg = Image.new("RGB", (1664, 1024), (206, 116, 54)); px = np.asarray(sg).astype(float)
    X, Y = np.meshgrid(np.arange(1664) / 1664, np.arange(1024) / 1024)
    gr = fbm(X * 3, Y * 46 + 2.2 * fbm(X * 2, Y * 2, 1.0, 2, seed=5), 1.0, 4, seed=55); px *= (1 + .20 * gr)[..., None]
    for q in (.335, .665):
        px *= (1 - .55 * np.exp(-((Y - q - .006 * np.sin(X * 9)) / .004) ** 2))[..., None]
    sg = Image.fromarray(px.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(sg)
    font = lambda s: ImageFont.truetype(str(HERE.parent / "node_modules/@expo-google-fonts/alegreya-sans/800ExtraBold/AlegreyaSans_800ExtraBold.ttf"), s)
    def carve(xy, t, f):
        for o, c in ((7, (250, 190, 116)), (-4, (38, 20, 10)), (0, (62, 33, 17))):
            d.text((xy[0] + o * .6, xy[1] + o), t, font=f, fill=c, anchor="mm")
    carve((975, 285), "Kamp", font(310)); carve((832, 560), "Otterstroom", font(290))
    for j, c in enumerate(((36, 92, 190), (70, 150, 226), (36, 92, 190))):
        pts = [(360 + i * 9, 815 + j * 42 + 34 * math.sin(i / 11 + j * .8) * math.sin(math.pi * i / 78)) for i in range(79)]
        d.line(pts, fill=c, width=26 - 5 * j, joint="curve")
    def paw2(cx, cy, s):
        d.ellipse([cx - 42 * s, cy - 8 * s, cx + 42 * s, cy + 62 * s], fill=(62, 33, 17))
        for x, y, r in ((-52, -22, 17), (-20, -50, 19), (20, -50, 19), (52, -22, 17)):
            d.ellipse([cx + (x - r) * s, cy + (y - r * 1.25) * s, cx + (x + r) * s, cy + (y + r * 1.25) * s], fill=(62, 33, 17))
    paw2(1290, 830, 1.35)
    for i in range(8):
        b = i * math.pi / 4; d.ellipse([452 + 62 * math.cos(b) - 27, 270 + 62 * math.sin(b) - 27, 452 + 62 * math.cos(b) + 27, 270 + 62 * math.sin(b) + 27], outline=(62, 33, 17), width=9)
    d.ellipse([430, 248, 474, 292], fill=(62, 33, 17))
    out = ROOT / "source/public/assets/wereld"
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out / "vaandels.webp", quality=84, method=6)
    sg.resize((768, 472), Image.LANCZOS).save(out / "bord.webp", quality=86, method=6)


def planting():
    """ferns at the water, flowers, grass, and the tall trees of the backdrop"""
    rng = np.random.default_rng(91); I = {}
    river = L.river3(L.RIVER)[:, [0, 2]] - L.CAMP
    def put(k, u, v, s, dy=0.0, rot=None, y=None):
        I.setdefault(k, []).append((CU + u, (g(u, v) if y is None else y) + dy, CV + v, s, rng.uniform(0, 6.28) if rot is None else rot, rng.random(), 7.0 + rng.random() * .6, 1.0))
    put("tall", TREE[0], TREE[1], TREE[2], -.15, .4)
    for u, v, s in ((-4.6, -11.6, 9.5), (-9.9, -9.4, 9), (-13.4, -6.8, 8.6), (2.4, -12.2, 7.4), (9.2, -7.4, 6.6), (11.2, -3.6, 6.4), (-.9, -14.6, 10.5), (-17.6, -2.9, 7.8), (-7.2, -14.0, 10), (14.6, -7.0, 6.6), (-13.2, -12.2, 10), (-18.2, -8.8, 9.5), (-3.0, -17.5, 10), (9.6, -.6, 7.4), (-21.5, -5.2, 7.5)):
        put("tall", u, v, s * rng.uniform(.92, 1.08), -.12)
    # the wood closes behind the rocks; lower to the north-east, where Uliya's spruce looks over it
    for _ in range(900):
        u, v = rng.uniform(-19, 15), rng.uniform(-21, -10.4); hs = 10.0 if u < 2 else 8.6
        if all(np.hypot(CU + u - q[0], CV + v - q[2]) > 2.2 for q in I["tall"]) and np.hypot(CU + u - L.SPRUCE[0], CV + v - L.SPRUCE[1]) > 6.5 and not (abs(CU + u - L.SPRUCE[0]) < 7.5 and -1 < CV + v - L.SPRUCE[1] < 14) and len(I["tall"]) < 58:
            put("tall", u, v, hs * rng.uniform(.8, 1.1), -.12)
    def free(u, v, pad=0.0):
        d = DOCK; t = np.clip(((u - d["a"][0]) * (d["b"] - d["a"])[0] + (v - d["a"][1]) * (d["b"] - d["a"])[1]) / np.sum((d["b"] - d["a"]) ** 2), 0, 1); c = d["a"] + (d["b"] - d["a"]) * t
        return np.hypot(u - c[0], v - c[1]) > 1.05 + pad and np.hypot((u) / 5.15, v / 3.75) > 1 and np.min(np.hypot(*(river - (u, v)).T)) > 1.0 + pad and np.hypot(u - TENT[0], v - TENT[1]) > 2.0 and np.hypot(u - FIRE[0], v - FIRE[1]) > 1.6 and g(u, v) > .2 and float(polyline_dist(np.array([[CU + u]]), np.array([[CV + v]]), L.CAMP + np.array(L.APPROACH))[0][0, 0]) > .9 + pad * 2
    for _ in range(5200):
        u, v = rng.uniform(-22, 13), rng.uniform(-13, 10.5); q = min(abs(np.hypot(u / 5.3, v / 3.9) - 1) * 4.4, np.min(np.hypot(*(river - (u, v)).T)) - 1.0)
        if not free(u, v):
            continue
        r = rng.random(); rocky = abs(u) < 6 and -10 < v < -4.4
        if r < .070 * math.exp(-q * .55) + (.030 if v < -2.5 else .010) and not (abs(u + .1) < 2.1 and -9 < v < -4):
            put("fern", u, v, rng.uniform(.55, 1.05) * (1.15 if v < 0 else 1), (.35 if rocky else -.03))
        elif r < .07 and q > .5 and not rocky and free(u, v, .5):
            put("shrubN", u, v, rng.uniform(.55, 1.1) * (.55 if v > 2.5 and u > -8 else 1), -.06)
        elif r < .088 and q < 3 and not rocky and free(u, v, .25):
            put("bloomN", u, v, rng.uniform(.45, .8), -.05)
        elif r < .62 and v > -6 and not rocky:
            put("tuft", u, v, rng.uniform(.18, .42), -.02)
    # where the reader stands: ferns and blossom that frame the view
    for k, u, v, s in (("fern", -6.95, 3.95, .95), ("fern", -7.25, 5.0, .9), ("bloomN", -3.25, 4.1, .42), ("fern", -3.3, 4.65, .9), ("fern", -3.1, 3.55, .7), ("bloomN", -6.95, 4.55, .5), ("fern", -2.6, 5.2, .8), ("fern", -8.9, -.75, 1.0), ("fern", -6.9, -1.45, .9), ("shrubN", -9.9, -1.2, 1.0), ("fern", 3.7, -5.1, .9), ("fern", -3.6, -5.5, .8)):
        put(k, u, v, s)
    put("twig", -2.0, 2.2, 1.9, 0, 2.75, 4.9); put("twig", -7.2, 2.9, 1.9, 0, .30, 3.16); put("twig", -7.4, 1.2, 2.2, 0, .15, 3.9); put("twig", -4.9, .4, 1.7, 0, 1.2, 4.5); put("twig", -2.6, 3.4, 1.5, 0, 2.4, 3.95)
    out = ROOT / "source/public/assets/wereld"; blob, idx, n = [], {}, 0
    for k, r in I.items():
        b = np.array(r); b = b[~L.on_shore(b[:, 0], b[:, 2])]; e = np.stack([(b[:, 0] + 200) / 400, (b[:, 1] + 10) / 60, (b[:, 2] + 200) / 400, b[:, 3] / 16, b[:, 4] / (2 * np.pi) % 1, b[:, 5], b[:, 6] / 10, b[:, 7]], 1)
        blob.append((np.clip(e, 0, 1) * 65535).round().astype("<u2").tobytes()); idx[k] = [n, len(b)]; n += len(b)
    (out / "kamp.bin").write_bytes(b"".join(blob))
    (out / "kamp.json").write_text(json.dumps({"plants": idx, "fire": [CU + FIRE[0], g(*FIRE), CV + FIRE[1]], "lamps": LAMPS}))
    print(idx)


LAMPS = []


def main():
    import time
    t = time.time(); build(); print("built", round(time.time() - t, 1), {k: m.tris() for k, m in SETS.items()})
    bake(SETS); print("baked", round(time.time() - t, 1))
    for m in SETS.values():
        m.p = [p + np.array([CU, 0, CV], np.float32) for p in m.p]
    save_meshes("camp", SETS); cloth_art(); planting()


if __name__ == "__main__":
    main()

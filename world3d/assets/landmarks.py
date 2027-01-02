"""The recognisable places you see from the air: Rotsbogen van Grus, Spar van Uliya, the whale at Tualu.
Mesh names are material|place, so that each place can rise at its own moment."""
import json

import numpy as np

import layout as L
from common import *
from mesh import *
from plants import curve

_H = np.load(WORK / "height.npz")["H"]
G = lambda x, z: float(sample(_H, x, z))
S = {}


def M_(mat, place):
    return S.setdefault(f"{mat}|{place}", Mesh())


def block(m, c, size, seed, M=np.eye(3)):
    """a hewn stone: a box with worn edges and chipped corners"""
    V, F = ico(3); q = np.abs(V).max(1, keepdims=True); d = V / q; e = 7.0
    P = V / ((np.abs(V) ** e).sum(1, keepdims=True) ** (1 / e)); s = np.asarray(size) / 2
    P = P * (1 + .050 * noise(V[:, 0] * 2.1 + seed, V[:, 1] * 2.1 + V[:, 2] * 1.7) + .022 * noise(V[:, 0] * 6 + seed, V[:, 2] * 6 + V[:, 1] * 5, 3))[:, None] * s
    P = P @ np.asarray(M).T; N = normals(P, F); joint = np.clip((np.abs(V[:, 1]) - .80) / .16, 0, 1)
    ao = np.clip(.82 + .18 * N[:, 1], .4, 1) * (1 - .55 * joint); mo = np.clip((N[:, 1] - .45) * 1.5 + .5 * noise(P[:, 0] * 2 + seed, P[:, 2] * 2), 0, 1) * .45
    m.add(P + np.asarray(c), N, P[:, [0, 2]] + P[:, 1:2] * .4, np.stack([ao, 0 * ao, mo, 0 * ao + 1], 1), F)


def arch():
    x, z = L.ARCH; m = M_("steen", "boog"); R = 4.9; n = 13
    # a ring of cut blocks with open joints, standing on two courses of footing stones, as on the map
    rng = np.random.default_rng(4); foot = 1.5
    for k in range(n):
        a = math.pi * (k + .5) / n; r = math.atan2(math.sin(a) * 1.0, math.cos(a)); RR = R + rng.uniform(-.07, .10)
        c = np.array([x + math.cos(a) * RR, 1.0 + foot + math.sin(a) * RR * 1.30, z + rng.uniform(-.08, .08)]); r = math.atan2(math.sin(a) * 1.18, math.cos(a)) + rng.uniform(-.03, .03)
        B = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1.]]); arc = math.pi * R / n * (1 + .24 * math.cos(a) ** 2)
        block(m, c, (1.62 * rng.uniform(.94, 1.06), arc * .93, 1.95 * rng.uniform(.95, 1.05)), 30 + k, B)
    for sx in (-1, 1):
        y = G(x + sx * R, z) - .3; top = 1.0 + foot - .1
        for j in range(2):
            h = (top - y) / 2; block(m, (x + sx * (R + .05 + rng.uniform(-.06, .06)), y + h * (j + .5), z), (1.95 - .15 * j, h * .95, 2.2 - .15 * j), 60 + j + sx, rot_y(rng.uniform(-.06, .06)))
    for i, (px, h) in enumerate(((266, 3.6), (284, 2.0), (305, 4.4), (323, 2.0), (437, 1.9), (458, 4.2), (478, 3.0), (491, 1.9))):
        a, b = px2w(px, 322 + (i % 3) * 5, 1.5)
        stone(m, (a, G(a, b) + h * .42, b), (.34 + h * .17, h * .62, .34 + h * .14), 80 + i, 3, .10, 8, M=rot_y(i * 1.3), moss=.5)


def spruce():
    x, z = L.SPRUCE; y = G(x, z); p = "spar"; bark = M_("schors", p)
    t = np.linspace(0, 1, 16)
    tube(bark, np.column_stack([x + .12 * np.sin(t * 5), y - .2 + 13.5 * t, z + 0 * t]), (2.3 - 1.25 * t + 1.5 * np.exp(-t * 8)) * (1 - .72 * np.clip((t - .62) / .22, 0, 1)), 18, vscale=.35, urep=4, lump=.35)
    for i in range(10):
        a = i * .628 + .2; r = 4.2 + 1.3 * (i % 3)
        tube(bark, curve((x + math.cos(a) * 1.0, y + 1.25, z + math.sin(a) * 1.0), (x + math.cos(a) * r, y - .12, z + math.sin(a) * r), (0, -.38, 0), 6), np.linspace(.52, .12, 6), 8, vscale=.5)
    w = M_("hout", p); glow = M_("glow", p)
    for lev, (yy, R) in enumerate(((3.5, 3.9), (6.0, 3.2))):
        a0, a1 = (.1, 3.5) if lev == 0 else (.9, 4.1)   # balconies towards the south, where the reader is
        k = 20
        for i in range(k):
            a = a0 + (a1 - a0) * (i + .5) / k; d = np.array([math.cos(a), 0, math.sin(a)])
            box(w, np.array([x, y + yy, z]) + d * (R * .74), (R * .80, .12, R * (a1 - a0) / k * .9), rot_y(-a), .02, (1, 0, (i * .37) % 1, 1), .5, i)
        prev = None
        for i in range(9):
            a = a0 + (a1 - a0) * i / 8; c = np.array([x + math.cos(a) * R * 1.1, y + yy, z + math.sin(a) * R * 1.1])
            tube(w, [c - (0, .2, 0), c + (0, .78, 0)], .055, 6, cap=True)
            beam(w, c - (0, .05, 0), (x + math.cos(a) * .8, y + yy - 1.0, z + math.sin(a) * .8), .09, .09)
            if prev is not None:
                for h in (.38, .74):
                    beam(w, prev + (0, h, 0), c + (0, h, 0), .05, .06)
            prev = c
        for a, s in ((1.45, 1.0), (2.35, .72), (.75, .66)):   # door and windows with a warm light inside
            d = np.array([math.cos(a), 0, math.sin(a)]); r = 2.3 - 1.25 * (yy + .8) / 13.5 + .18
            hh = 1.15 if s == 1.0 and lev == 0 else .68; c = np.array([x, y + yy + .1 + hh * .5 + (0 if hh > 1 else .28), z]) + d * r
            box(glow, c, (.08, hh, .55 * s), rot_y(-a), .01); box(w, c + d * .05, (.06, hh, .05), rot_y(-a), .01)
            for o in (-1, 1):
                sd = np.array([-d[2], 0, d[0]]); box(w, c + sd * o * .31 * s + d * .05, (.12, hh + .16, .09), rot_y(-a), .02)
            box(w, c + (0, hh * .5 + .05, 0) + d * .05, (.14, .10, .78 * s), rot_y(-a), .02)
    for i in range(17):   # stairs curl around the trunk
        a = 3.3 - i * .145; yy = y + .12 + 3.3 * i / 16; r = 3.1
        box(w, (x + math.cos(a) * r, yy, z + math.sin(a) * r), (1.0, .10, .42), rot_y(-a), .02, (1, 0, (i * .37) % 1, 1), .6, i)
        if i % 3 == 0:
            tube(w, [(x + math.cos(a) * 3.57, yy - .1, z + math.sin(a) * 3.57), (x + math.cos(a) * 3.57, yy + .7, z + math.sin(a) * 3.57)], .045, 5)


def whale():
    x, z = L.WHALE; m = M_("walvis", "walvis")
    stock = curve((0, -1.0, .5), (0, 2.35, 0), (0, 0, .22), 9); t = np.linspace(0, 1, 9)
    Pp, N, T, C, I = [], [], [], [], []
    for i, c in enumerate(stock):
        w, d = 1.15 - .72 * t[i] ** .8, 1.0 - .78 * t[i] ** .9
        for k in range(17):
            a = k / 16 * 2 * np.pi; Pp.append(c + (math.cos(a) * w, 0, math.sin(a) * d)); N.append(unit((math.cos(a) / w, .12, math.sin(a) / d))); T.append((k / 4, t[i] * 2)); C.append((.55 + .45 * t[i], 0, 0, 1))
    for i in range(8):
        for k in range(16):
            q = i * 17 + k; I += [(q, q + 17, q + 1), (q + 1, q + 17, q + 18)]
    m.add(Pp, N, T, C, I)
    for s in (-1, 1):   # each fluke sweeps out, back and a little down
        Pp, T, C, I = [], [], [], []; U, V = 16, 8
        for side in (1, -1):
            for i in range(U + 1):
                q = i / U
                ks = np.array([0, .2, .45, .7, .88, 1.0])
                lead = np.array([s * 3.0 * q, np.interp(q, ks, [1.35, 1.72, 2.35, 2.95, 3.22, 3.16]), 0]); trail = np.array([s * 3.0 * q, np.interp(q, ks, [2.60, 3.10, 3.58, 3.66, 3.44, 3.16]), 0])
                for j in range(V + 1):
                    r = j / V; p = lead + (trail - lead) * r; th = .30 * (1 - q) ** .7 * math.sin(math.pi * min(1, r * .9 + .05)) ** .8 + .006
                    Pp.append(p + (0, 0, side * th + .35 * q * q)); T.append((q, r)); C.append((1, 0, .15 if side > 0 else 0, 1))
        o = (U + 1) * (V + 1)
        for sd in range(2):
            for i in range(U):
                for j in range(V):
                    a = sd * o + i * (V + 1) + j; I += [(a, a + 1, a + V + 1), (a + 1, a + V + 2, a + V + 1)] if (sd == 0) == (s > 0) else [(a, a + V + 1, a + 1), (a + 1, a + V + 1, a + V + 2)]
        Pp, F = np.array(Pp), np.array(I); n_ = normals(Pp, F); sg = np.sign((n_[:o, 2]).mean()) or 1
        n_[:o] *= sg; n_[o:] *= -np.sign(n_[o:, 2].mean()) or 1
        m.add(Pp, n_, T, C, F)
    R = rot_y(-.22)   # both flukes show from the air and from the water beside Tualu
    m.p = [p @ R.T * np.array([1.15, 1.42, 1.15]) + np.array([x, 0, z]) for p in m.p]; m.n = [n @ R.T for n in m.n]


if __name__ == "__main__":
    arch(); spruce(); whale()
    for k, m in S.items():
        p = m.arrays()
        if k.startswith("steen|") or k.startswith("hout|") or k.startswith("schors|"):   # simple ground shade
            pass
    save_meshes("landmarks", S)

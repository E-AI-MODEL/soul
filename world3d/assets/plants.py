"""The plants of SOUL. Each is unit height (1.0) so that an instance scale is its height in world units."""
import json
import math

import numpy as np

from common import WORK, noise
from mesh import *


def trunk(m, pts, r0, r1, seg=7, flare=0.9, vs=3.0, col=(.75, 0, 0, 1)):
    n = len(pts)
    t = np.linspace(0, 1, n)
    r = r0 + (r1 - r0) * t ** .8 + r0 * flare * np.exp(-t * n * .9)
    tube(m, pts, r, seg, colf=lambda P: np.column_stack([np.clip(.55 + .45 * P[:, 1] / .5, .5, 1) * col[0], np.zeros(len(P)), np.full(len(P), col[2]), np.full(len(P), .8)]), vscale=vs, urep=2, lump=.18)


def curve(a, b, sag, n=6, wob=0.0, seed=0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n)[:, None]
    p = a + (b - a) * t + np.asarray(sag) * (4 * t * (1 - t))
    if wob:
        rng = np.random.default_rng(seed)
        p[1:-1] += rng.normal(0, wob, (n - 2, 3))
    return p


def crown(leaf, wood, clumps, cell, cards, size, seed, center, hull=True, branch_from=None, br=.012, tint=(.2, .8), sub=0, core=.74):
    """leaf masses on branches. The dark hull inside each mass keeps the sky from shining through."""
    rng = np.random.default_rng(seed)
    center = np.asarray(center, float)
    top = max(c[1] + r for c, r in clumps); bot = min(c[1] - r for c, r in clumps)
    for c, r in clumps:
        c = np.asarray(c, float)
        out = unit(c - center + np.array([0, .25, 0]) * r)
        tn = rng.uniform(*tint)
        def nrm(p, c=c, out=out):
            return unit(unit(p - c) * .52 + out * .80 + np.array([0, .26, 0]))
        def ao(p, c=c, r=r):
            h = (p[1] - bot) / (top - bot)
            own = (p[1] - c[1]) / r * .5 + .5
            ex = np.linalg.norm((p - center)) / max(np.linalg.norm(c - center) + r, 1e-6)
            return float(np.clip(.16 + .42 * h + .30 * own + .25 * (ex - .55), .08, 1))
        if branch_from is not None:
            b0 = np.asarray(branch_from(c), float)
            tube(wood, curve(b0, c, (0, -.10 * np.linalg.norm(c - b0), 0), 4), np.linspace(br * 1.6, br * .5, 4), 5, (.45, 0, 0, .5), 3, 1)
        if hull:
            V, F = ico(sub)
            P = c + V * r * core * np.array([1, .88, 1])
            leaf.add(P, [nrm(p) for p in P], cuv(cell, .5 + (.27 if core < .7 else .15) * V[:, 0], .5 + (.27 if core < .7 else .15) * V[:, 2]), [(ao(p) * (.34 if core < .7 else .55), .35, tn, 1) for p in P], F)
        for i in range(cards):
            y = 1 - (i + .5) / cards * 1.62
            a = i * 2.39996 + rng.uniform(-.4, .4)
            s = math.sqrt(max(0, 1 - y * y))
            d = unit(np.array([math.cos(a) * s, y, math.sin(a) * s]) + rng.normal(0, .12, 3))
            face = unit(d + rng.normal(0, .42, 3))
            card(leaf, c + d * r * .74, face, size * r * rng.uniform(.88, 1.16), cell, rng.uniform(0, 6.28), nrm, ao, 1, float(np.clip(tn + rng.uniform(-.15, .15), 0, 1)))


def broad(hi, seed=1, wide=False, cell="leafA"):
    rng = np.random.default_rng(seed); fine = cell == "fine"
    leaf, wood = Mesh(), Mesh()
    h0 = .30 if not wide else .26
    lean = rng.uniform(-.03, .03, 2)
    trunk(wood, curve((0, -.04, 0), (lean[0], .56, lean[1]), (.03, 0, .02), 6 if hi else 4), .046 if not wide else .056, .020, 9 if hi else 5)
    n = (11 if not wide else 13) if hi else (7 if not wide else 8)
    R, H = (.27, .30) if not wide else (.40, .20)
    if fine:
        R, H = .25, .33
    cy = .66 if not wide else .68
    n = (19 if not wide else 22) if hi else (12 if not wide else 14)
    cl = [((lean[0] + rng.uniform(-.05, .05), cy + H * .74, lean[1]), .13)]
    for i in range(n - 1):   # layered shelves of leaves, large below and outside, small on top
        q = (i + .5) / (n - 1); y = .80 - 1.45 * q; a = i * 2.39996 + seed + rng.uniform(-.3, .3)
        s = math.sqrt(max(.08, 1 - y * y)) * rng.uniform(.70, 1.20)
        cl.append(((math.cos(a) * R * s, cy + y * H * (1 if y > 0 else .60) + rng.uniform(-.03, .03), math.sin(a) * R * s), rng.uniform(.085, .15) * (1.0 if not wide else 1.06)))
    crown(leaf, wood, cl, cell, 23 if hi else 6, 1.16 if hi else 1.75, seed, (0, cy - .14, 0), branch_from=(lambda c: (lean[0] * .5, h0 + .12 * (c[1] - .4), lean[1] * .5)) if hi else None, br=.014, sub=1 if hi else 0, core=.63 if hi else .74)
    return leaf, wood


def shrub(hi, seed, cell="leafB"):
    rng = np.random.default_rng(seed)
    leaf = Mesh()
    cl = [((0, .52, 0), .44)] + [((math.cos(a) * .46, .32 + rng.uniform(-.05, .1), math.sin(a) * .46), rng.uniform(.28, .40)) for a in (seed, seed + 2.2, seed + 4.1)]
    crown(leaf, None, cl if hi else cl[:3], cell, 26 if hi else 6, 1.02 if hi else 1.3, seed, (0, .1, 0), sub=1 if hi else 0, core=.60 if hi else .74)
    return leaf


def conifer(hi, seed=1, tiers=None, per=None):
    rng = np.random.default_rng(seed)
    leaf, wood = Mesh(), Mesh()
    trunk(wood, [(0, -.03, 0), (.004, .3, 0), (0, .96, .004)], .030, .006, 7 if hi else 5, flare=.5)
    tiers, per = (tiers, per) if tiers else (15, 9) if hi else (9, 7)
    for i in range(tiers):
        q = i / (tiers - 1)
        y = .13 + .80 * q ** .93
        R = (.285 * (1 - q) ** .90 + .030) * (1 + .10 * math.sin(i * 2.1 + seed))
        k = max(5, round(per * (1 - .45 * q)))
        for j in range(k):
            a = (j + .5 * (i % 2)) / k * 2 * math.pi + rng.uniform(-.17, .17)
            d = np.array([math.cos(a), 0, math.sin(a)]); side = np.array([-d[2], 0, d[0]])
            r = R * rng.uniform(.86, 1.14); w = r * (.52 if hi else .62)
            drop = r * (.46 - .30 * q); rise = r * .09
            sg = (0, .5, 1) if hi else (0, 1)
            P, N, T, C = [], [], [], []
            for s in sg:
                mid = d * r * s + np.array([0, y + rise * s - drop * s * s + .030 * (1 - s), 0])
                for e in (-1, 1):
                    p = mid + side * w * e * (.9 if s else .75) + np.array([0, -.22 * w, 0])
                    P.append(p); N.append(unit(d * (.35 + .5 * s) + side * e * .35 + np.array([0, .62, 0])))
                    T.append(cuv("fir", s, .5 + .47 * e))
                    C.append((np.clip(.20 + .55 * s + .30 * q, 0, 1), .25 + .5 * s, .35 + .4 * s + rng.uniform(-.12, .12), 1))
            I = []
            for s in range(len(sg) - 1):
                I += [(2 * s, 2 * s + 2, 2 * s + 1), (2 * s + 1, 2 * s + 2, 2 * s + 3)]
            leaf.add(P, N, T, np.clip(C, 0, 1), I)
    # a narrow dark body behind the boughs
    a = np.arange(7) / 7 * 2 * np.pi
    P = [(math.cos(t) * .125, .13, math.sin(t) * .125) for t in a] + [(0, .93, 0)]
    leaf.add(P, [unit((p[0], .05, p[2])) for p in P], cuv("fir", np.full(8, .35), np.full(8, .52)), [(.16, .1, .3, 1)] * 7 + [(.5, .1, .3, 1)], [(i, 7, (i + 1) % 7) for i in range(7)])
    for s in (0, 1.57):
        for q in (0, math.pi):
            pass
    card(leaf, np.array([0, .955, 0]), (1, .1, .3), .085, "fir", 1.57, lambda p: unit((p[0], .5, p[2])), lambda p: 1.0, .6)
    return leaf, wood


def limbs(name, top, bend, girth, keep=0.0):
    """branches grown by EZ-Tree (trees.mjs), made one high and bent to an outline; each is a line of points with a thickness"""
    t = json.loads((WORK / "trees.json").read_text())[name]; hi = max(p[1] for b in t["branches"] for p in b); out = []
    lines = []
    for b in t["branches"]:   # a piece that goes on where another ends is one branch with it
        on = next((l for l in lines if l[-1] == b[0]), None)
        if on is None:
            lines.append([list(p) for p in b])
        else:
            on += [list(p) for p in b[1:]]
    for b in lines:
        q = np.array(b, float) / hi * top
        if q[0, 3] * girth >= keep:
            out.append((bend(q[:, :3]), q[:, 3] * girth))
    return out


def bark(wood, lines, seg, flare=0.0, dark=(.85, 0, .2, 1)):
    for k, (P, r) in enumerate(lines):
        if seg <= 5 or seg == 8 and lines[0][1][0] > .1:   # the far forms: every other ring, the ends kept
            o = np.unique(np.r_[np.arange(0, len(P), 2), len(P) - 1]); P, r = P[o], r[o]
        n = max(4, round(seg * min(1, (r[0] / lines[0][1][0]) ** .5)))
        if k == 0:
            q = np.array([.2, .45, .72])[:, None]; P = np.vstack([P[:1] - [0, .05, 0], P[:1], P[0] + (P[1] - P[0]) * q, P[1:]]); r = np.concatenate([r[:1], r[:1], r[0] + (r[1] - r[0]) * q[:, 0], r[1:]]); r = r + lines[0][1][0] * flare * np.exp(-np.maximum(P[:, 1], 0) / .055)
        tube(wood, P, np.maximum(r, .0035), n, dark, 3.0, 4 if k == 0 else 2 if r[0] > .03 else 1, lump=.30 if k < 8 else 0)


def reach(lines, c, low=.0):
    """where a mass of leaves holds on: the nearest point of a branch that lies lower and nearer to the trunk"""
    best, at = 1e9, None
    for P, r in lines[1:]:
        d = np.linalg.norm(P - c, axis=1) + 2.5 * np.maximum(P[:, 1] - c[1] + low, 0) + 1.2 * np.maximum(np.hypot(P[:, 0], P[:, 2]) - np.hypot(c[0], c[2]), 0); k = int(d.argmin())
        if d[k] < best:
            best, at = d[k], P[k]
    return at


# the Koningsboom as the map paints it (crop 780-960, 380-500 of world-map.jpg), in heights of the tree:
# distance from the trunk, upper edge of the crown, lower edge
KING = np.array([(0, 1.0, .44), (.24, .94, .36), (.40, .87, .29), (.59, .75, .26), (.71, .64, .29), (.81, .54, .32), (.92, .42, .38)])


def king(seed=3, far=False):
    """the Koningsboom: a short trunk as wide as a house, a few great limbs, a crown of round masses in layers"""
    rng = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh(); up = lambda d: np.interp(d, KING[:, 0], KING[:, 1]); lo = lambda d: np.interp(d, KING[:, 0], KING[:, 2])
    def bend(p):
        d = np.hypot(p[:, 0], p[:, 2]); e = .86 * (1 - np.exp(-d * 2.0)); k = e / np.maximum(d, 1e-6); y = .25 * np.minimum(p[:, 1] / .12, 1) + (up(e) - .10 - .25) * np.clip((p[:, 1] - .12) / .88, 0, 1) ** .62
        return np.column_stack([p[:, 0] * k, np.where(d > .1, np.maximum(y, np.minimum(lo(e) + .01, .24 + e * .5)), y), p[:, 2] * k])
    L = limbs("king", 1, bend, 4.5, .050 if far else .015); bark(wood, L, 8 if far else 15, .34)
    for i in range(9):
        a = i * .7 + rng.uniform(-.2, .2); ln = rng.uniform(.25, .32); tube(wood, [(math.cos(a) * q * ln, h, math.sin(a) * q * ln) for q, h in ((.12, .17), (.40, .105), (.58, .050), (.80, .012), (1.0, -.030))], (.030, .046, .040, .026, .008), 4 if far else 8, (.8, 0, .2, 1), 3, 1)
    cl = []
    for n, edge, r0 in ((56, 1, .134), (18, 0, .088)):   # the outside of the crown, then its hanging rim
        for i in range(n):
            d = (.85 * math.sqrt((i + .4) / n)) if edge else rng.uniform(.52, .84); a = i * 2.39996 + seed + (0 if edge else 1.1); r = r0 * rng.uniform(.86, 1.16) * (1 - .20 * d)
            y = up(d + r * .5) - r * .72 if edge else lo(d) + r * .70
            cl.append(((math.cos(a) * d, y + rng.uniform(-.012, .012), math.sin(a) * d), r))
    crown(leaf, wood, cl, "leafA", 9 if far else 32, 1.55 if far else 1.0, seed, (0, .22, 0), branch_from=None if far else lambda c: reach(L, c), br=.010, tint=(.15, .85), sub=0 if far else 1)
    return leaf, wood


def acacia(name="acacia", seed=1, far=False):
    """the umbrella trees of the night plain: a trunk that forks low, limbs that spread, a thin flat crown"""
    rng = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh(); top = lambda d: 1.0 - .30 * (d / .80) ** 2.4
    def bend(p):
        d = np.hypot(p[:, 0], p[:, 2]); e = .72 * (1 - np.exp(-d * 2.3)); k = e / np.maximum(d, 1e-6)
        return np.column_stack([p[:, 0] * k, np.minimum(p[:, 1] * .92, top(e) - .13), p[:, 2] * k])
    L = limbs(name, 1, bend, 2.7, .022 if far else .008); bark(wood, L, 5 if far else 8, .7, (.7, 0, .1, 1)); lf = Mesh(); n = 21; cl = []
    for i in range(n):
        d = .70 * math.sqrt((i + .3) / n); a = i * 2.39996 + seed; r = rng.uniform(.125, .16)
        cl.append(((math.cos(a) * d, top(d) - .075 + rng.uniform(-.02, .02), math.sin(a) * d * .94), r))
    crown(lf, wood, cl, "fine", 4 if far else 9, 1.95 if far else 1.5, seed, (0, .45, 0), branch_from=None if far else lambda c: reach(L, c), br=.008, sub=0)
    p, nn, t, c, i = lf.arrays(); mid = top(np.hypot(p[:, 0], p[:, 2])) - .075; p[:, 1] = mid + (p[:, 1] - mid) * .56
    leaf.add(p, nn, t, c, i)
    return leaf, wood


def dead(name="dead", seed=4, far=False):
    """a tree of the forgotten swamp: a bent trunk on spread roots, forks like antlers, no leaf"""
    wood = Mesh(); L = limbs(name, 1, lambda p: np.column_stack([p[:, 0] * .92, p[:, 1], p[:, 2] * .92]), 2.5, .020 if far else .010)
    L = [(P, np.maximum(r, .0075)) for P, r in L]; bark(wood, L, 5 if far else 8, .6, (.85, 0, .9, 1))
    for i in range(7):
        a = i * .9 + seed; ln = .17 + .07 * math.sin(i * 2.3 + seed); w = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-w[2], 0, w[0]]) * .03 * math.sin(i * 1.7)
        tube(wood, [w * .03 + [0, .11, 0], w * .08 + [0, .045, 0] + s, w * ln * .7 + [0, .012, 0] - s, w * ln + [0, -.035, 0]], (.040, .032, .020, .008), 3 if far else 6, (.6, 0, .9, 1), 4, 1)
    return wood


def spar():
    """the crown of Uliya's spruce; trunk and house are in landmarks.py"""
    leaf, wood = conifer(True, 5, 9, 11); l2, _ = conifer(True, 9, 9, 9)
    leaf.merge(l2, rot_y(.35) * 1.0, (0, .02, 0), .97)
    for seed, up, wide in ((13, .050, .86), (21, -.035, .80)):   # shorter boughs between the tiers, so the dark inside never shows as a band
        l3, _ = conifer(True, seed, 9, 11); l3.p = [p * (wide, 1, wide) for p in l3.p]; leaf.merge(l3, rot_y(seed * .1), (0, up, 0), .97)
    leaf.p = [p * (1.42, 1, 1.42) for p in leaf.p]   # a skirt as wide as a house
    return leaf, wood


def palm(hi, seed=1):
    rng = np.random.default_rng(seed)
    leaf, wood = Mesh(), Mesh()
    top = np.array([.16, .80, .04])
    tube(wood, curve((0, -.04, 0), top, (-.055, 0, 0), 8), np.linspace(.034, .018, 8) + np.r_[.018, np.zeros(7)], 7, (.8, .0, .5, 1), 9, 1)
    n = 15 if hi else 12
    for i in range(n):
        a = i * 2.39996 + seed; el = .85 - 1.15 * (i / n)
        ln = rng.uniform(.36, .46); d = np.array([math.cos(a), 0, math.sin(a)]); side = np.array([-d[2], 0, d[0]])
        P, N, T, C, I = [], [], [], [], []
        K = 5 if hi else 4
        for s in range(K + 1):
            q = s / K
            c = top + d * ln * q * (1 - .18 * q * q) + np.array([0, ln * (math.tan(el * .8) * q * .55 - .78 * q * q), 0])
            for e in (-1, 0, 1):
                P.append(c + side * e * .085 + np.array([0, -.030 * abs(e), 0])); N.append(unit(np.array([0, 1, 0]) + d * q * .8 + side * e * .5))
                T.append(cuv("palm", q, .5 + .36 * e)); C.append((.45 + .55 * q, .3 + .7 * q, .45, 1))
        for s in range(K):
            for e in (0, 1):
                k = s * 3 + e
                I += [(k, k + 3, k + 1), (k + 1, k + 3, k + 4)]
        leaf.add(P, N, T, C, I)
    return leaf, wood


def fern(seed=1, fronds=11):
    rng = np.random.default_rng(seed); leaf = Mesh()
    for i in range(fronds):
        a = i * 2.39996 + seed; d = np.array([math.cos(a), 0, math.sin(a)]); side = np.array([-d[2], 0, d[0]])
        ln = rng.uniform(.75, 1.05); up = rng.uniform(.75, 1.25) * (1.15 if i < 4 else .85)
        P, N, T, C, I = [], [], [], [], []
        for s in range(5):
            q = s / 4
            c = d * ln * q * .92 + np.array([0, .04 + up * q - (.45 + .35 * up) * q * q, 0])
            for e in (-1, 1):
                P.append(c + side * e * .235 * (1 - .15 * q)); N.append(unit(np.array([0, 1, 0]) + d * (q - .2) * .8 + side * e * .3))
                T.append(cuv("fern", q, .5 + .44 * e)); C.append((.25 + .75 * q, .2 + .8 * q, .3 + .4 * (i % 3) / 2, 1))
        for s in range(4):
            k = s * 2
            I += [(k, k + 2, k + 1), (k + 1, k + 2, k + 3)]
        leaf.add(P, N, T, C, I)
    return leaf


def tuft(seed=1, n=4):
    leaf = Mesh(); rng = np.random.default_rng(seed)
    for i in range(n):
        a = i * math.pi / n + seed; u = np.array([math.cos(a), 0, math.sin(a)]) * .5; o = np.array([-u[2], 0, u[0]]) * rng.uniform(-.25, .25)
        P = [o - u, o + u, o + u + (0, 1, 0), o - u + (0, 1, 0)]
        leaf.add(P, unit((o[0], 1, o[2])), cuv("tuft", [0, 1, 1, 0], [1, 1, 0, 0]), [(.35, 0, .5, 1)] * 2 + [(1, 1, .6, 1)] * 2, [(0, 1, 2), (0, 2, 3)])
    return leaf


def rock(seed, sub):
    m = Mesh()
    stone(m, (0, 0, 0), (1, .78, .9), seed, sub, .2, 9, moss=.6)
    return m


def tall(seed=1):
    """a forest giant: a long bare trunk with roots, limbs that fork high up, a wide broken crown"""
    rng = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh()
    pts = curve((0, -.02, 0), (.02, .66, .01), (.012, 0, -.01), 9); t = np.linspace(0, 1, 9)
    tube(wood, pts, .036 * (1 - .55 * t) + .030 * np.exp(-t * 16), 14, vscale=7, urep=3, lump=.28, colf=lambda P: np.column_stack([np.full(len(P), .85), 0 * P[:, 0], np.clip(.9 - P[:, 1] * 3, 0, 1), np.full(len(P), .8)]))
    for i in range(7):
        a = i * .9 + .3; r = rng.uniform(.085, .125)
        tube(wood, curve((math.cos(a) * .020, .050, math.sin(a) * .020), (math.cos(a) * r, -.012, math.sin(a) * r), (0, -.008, 0), 5), np.linspace(.020, .006, 5), 7, (.7, 0, .9, 1), 7, 1)
    cl = [((.02, .90, .01), .12)]
    for i in range(17):
        q = (i + .5) / 17; y = .93 - .30 * q ** .9; a = i * 2.39996 + seed
        R = .10 + .17 * math.sin(min(1, q * 1.15) * math.pi * .62)
        cl.append(((math.cos(a) * R * rng.uniform(.8, 1.2), y + rng.uniform(-.02, .02), math.sin(a) * R * rng.uniform(.8, 1.2)), rng.uniform(.070, .105)))
    crown(leaf, wood, cl, "leafA", 24, 1.05, seed, (0, .55, 0), branch_from=lambda c: (.018, .55 + .32 * (c[1] - .55), .008), br=.010, sub=1)
    return leaf, wood


def twig(seed=1):
    """a leafy branch, unit length along x, that hangs into the view"""
    rng = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh()
    main_ = curve((0, 0, 0), (1, -.10, 0), (0, .07, .03), 9)
    tube(wood, main_, np.linspace(.020, .005, 9), 7, (.7, .1, .4, .8), 8, 1)
    for i in range(17):
        t = .04 + .96 * i / 16; b = np.array([np.interp(t, np.linspace(0, 1, 9), main_[:, k]) for k in range(3)])
        s = 1 if i % 2 else -1; e = b + np.array([.12, -.07 - rng.uniform(0, .06), s * rng.uniform(.07, .17)])
        tube(wood, curve(b, e, (0, .02, 0), 4), np.linspace(.007, .003, 4), 4, (.7, .4, .4, .8), 8, 1)
        for k in range(4):
            c = b + (e - b) * (.35 + .28 * k) + rng.normal(0, .016, 3)
            card(leaf, c, unit((rng.normal(0, .5), .75, rng.normal(0, .7) + .35)), rng.uniform(.10, .165), "fine" if k % 2 else "leafA", rng.uniform(0, 6.28), lambda p: unit((rng.normal(0, .3), 1, rng.normal(0, .3))), lambda p: .92, 1.2, rng.uniform(.3, .8))
    return leaf, wood


def far(seed, cell, R, H, cy, n, r, cards=3, h0=.5, tr=.05):
    """the same tree for the far distance: a handful of leaf masses, the outline kept"""
    rng = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh()
    tube(wood, curve((0, -.04, 0), (0, h0, 0), (.02, 0, .01), 3), (tr * 1.5, tr, tr * .5), 4, (.6, 0, 0, .8), 3, 1)
    cl = [((0, cy + H * .66, 0), r * 1.1)]
    for i in range(n - 1):
        q = (i + .5) / (n - 1); y = .62 - 1.15 * q; a = i * 2.39996 + seed; k = math.sqrt(max(.15, 1 - y * y)) * rng.uniform(.82, 1.08)
        cl.append(((math.cos(a) * R * k, cy + y * H * (1 if y > 0 else .6), math.sin(a) * R * k), r * rng.uniform(.9, 1.15)))
    crown(leaf, None, cl, cell, cards, 1.95, seed, (0, cy - .14, 0), sub=0)
    return leaf, wood


def main():
    out = {}
    def put(k, pair):
        out[k + ".leaf"] = pair[0]
        if pair[1] is not None:
            out[k + ".wood"] = pair[1]
    put("broad", broad(False, 1)); put("wide", broad(False, 4, True, "leafB")); put("conifer", conifer(False, 2)); put("round", broad(False, 11, False, "fine"))
    put("acacia", acacia("acacia", 3)); put("acaciaB", acacia("acaciaB", 8)); put("acaciaL", acacia("acacia", 3, True)); put("acaciaBL", acacia("acaciaB", 8, True)); put("palm", palm(False, 2)); put("blossom", broad(False, 7, False, "flower"))
    out["shrub.leaf"] = shrub(False, 2); out["dead.wood"] = dead("dead", 4); out["deadB.wood"] = dead("deadB", 9); out["deadL.wood"] = dead("dead", 4, True); out["deadBL.wood"] = dead("deadB", 9, True); out["rock.stone"] = rock(3, 1)
    put("king", king()); put("kingL", king(far=True)); put("spar", spar())
    put("broadL", far(1, "leafA", .25, .28, .66, 6, .175)); put("wideL", far(4, "leafB", .37, .18, .68, 7, .185)); put("roundL", far(11, "fine", .25, .28, .66, 6, .175)); put("blossomL", far(7, "flower", .25, .28, .66, 6, .175))
    put("tallL", far(3, "leafA", .22, .20, .80, 7, .125, 4, .72, .030)); put("coniferL", conifer(False, 2, 6, 6))
    lf, _ = far(5, "leafB", .30, .16, .44, 2, .40, 5); out["shrubL.leaf"] = lf
    save_meshes("plants", out)
    near = {}
    def putn(k, pair):
        near[k + ".leaf"], near[k + ".wood"] = pair
    putn("broadN", broad(True, 1)); putn("wideN", broad(True, 4, True, "leafB")); putn("coniferN", conifer(True, 2))
    putn("tall", tall(3)); putn("twig", twig(2))
    near["shrubN.leaf"] = shrub(True, 2); near["fern.leaf"] = fern(1); near["tuft.leaf"] = tuft(1); near["bloomN.leaf"] = shrub(True, 5, "flower")
    save_meshes("plants_near", near)


if __name__ == "__main__":
    main()

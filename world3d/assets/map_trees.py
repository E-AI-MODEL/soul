"""Trees, shrubs and firs in the shape of references/world-map.jpg: round tufts in loose umbrellas on a forked trunk, and firs of short curved boughs.
plants.py puts them in the plant files; run by itself this writes their leaves, pluk.webp.

One tuft is one square that the vertex shader turns to the camera (position = its middle, colour.a = half its size * 2).
One bough is one strip that the shader turns around its own axis (position = a point on the axis, normal = the axis, colour.a = its width * 2)."""
import math
import pathlib

import numpy as np
from PIL import Image, ImageDraw

import plants as old
from common import ROOT
from mesh import Mesh, tube, unit
from plants import curve

CELL = {'pluk': (0, 0), 'bloesem': (1, 0), 'tak': (0, 1), 'kern': (1, 1), 'twijg': (2, 0), 'twijgje': (2, 1)}
def uv(cell, u, v, e=.006): c, r = CELL[cell]; return np.stack([(c + e + (1 - 2 * e) * np.asarray(u, float)) / 3, (r + e + (1 - 2 * e) * np.asarray(v, float)) / 2], -1)

V3 = lambda a: np.array([math.cos(a), 0, math.sin(a)])

def tuft(m, c, r, nrm, ao, tint, cell='pluk', wind=.5):
    m.add(np.repeat(np.asarray(c, float)[None], 4, 0), nrm, uv(cell, [0, 1, 1, 0], [1, 1, 0, 0]), np.tile([np.clip(ao, 0, 1), wind, np.clip(tint, 0, 1), min(1, r * 2)], (4, 1)), [(0, 1, 2), (0, 2, 3)])

def strip(m, pts, w, ao, tint, cell='tak', wind=.35):
    pts = np.asarray(pts, float); n = len(pts); ax = unit(np.gradient(pts, axis=0)); w = np.broadcast_to(w, n); ao = np.broadcast_to(ao, n); P, N, T, C, I = [], [], [], [], []
    for k in range(n):
        for v in (0, 1): P.append(pts[k]); N.append(ax[k]); T.append(uv(cell, k / (n - 1), v)); C.append((ao[k], wind * k / (n - 1), tint, min(1, w[k] * 2)))
    for k in range(n - 1): I += [(2 * k, 2 * k + 1, 2 * k + 2), (2 * k + 1, 2 * k + 3, 2 * k + 2)]
    m.add(P, N, T, C, I)

def bark(w, pts, r, seg, flare=0.): # warm wood that shows; darker where the crown covers it
    r = np.asarray(r, float) * (1 + flare * np.exp(-np.linspace(0, 1, len(r)) * 7)); tube(w, pts, r, seg, colf=lambda P: np.column_stack([np.clip(1.15 - .75 * P[:, 1], .45, 1), 0 * P[:, 0], 0 * P[:, 0], np.clip(1.25 - .9 * P[:, 1], .4, 1)]), vscale=3, urep=2 if seg > 5 else 1, lump=.2 if seg > 5 else 0)

def leaf_tree(level, seed=1, wide=False, cell='pluk'):
    """level 0 near, 1 middle, 2 far. Umbrellas of tufts: one on top, a ring, a wide lower ring that hangs over the forked limbs"""
    g = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh(); W = 1.24 if wide else 1.; h = .30 if not wide else .25
    rings = [(0, .0, .875, .150), (4, .205 * W, .775, .150), (6 if not wide else 7, .345 * W, .600, .145)] if level < 2 else [(0, .0, .86, .165), (3, .20 * W, .77, .165), (5, .335 * W, .60, .165)]
    if wide: rings = [(a, b, c - .10 * (1 - k * .35), d * 1.08) for k, (a, b, c, d) in enumerate(rings)]
    sch = []
    for n, R, y, r in rings:
        for i in range(max(1, n)): a = (i + .5 * (n == 4)) / max(1, n) * 2 * math.pi + seed + g.uniform(-.25, .25); k = g.uniform(.88, 1.12) if n else 0; sch.append((np.array([math.cos(a) * R * k, y + g.uniform(-.035, .035), math.sin(a) * R * k]), r * g.uniform(.9, 1.1)))
    per, size = ((46, .046), (13 if not wide else 12, .072), (6, .105))[level]; mid = np.array([0, .50, 0])
    for c, r in sch:
        tn = g.uniform(.15, .85); out = unit(c - mid)
        tuft(leaf, c - [0, r * .22, 0], r * (.72 if level < 2 else .82), unit(out + [0, .2, 0]), .30 + .22 * (c[1] - .5), tn * .5, 'kern')   # the shade inside an umbrella
        for i in range(per):   # the upper side of a flat dome, denser along its rim
            q = (i + .5) / per; e = math.sqrt(q); a = i * 2.39996 + seed; d = np.array([math.cos(a) * e, 0, math.sin(a) * e]) * r * 1.02; up = math.sqrt(max(0, 1 - q * .96)) * r * .62 - (.16 * r if q > .8 else 0)
            p = c + d + [0, up - r * .12, 0] + g.normal(0, r * .035, 3); n = unit(unit(p - c + [0, r * .25, 0]) * .55 + out * .45 + [0, .35, 0])
            tuft(leaf, p, size * g.uniform(.84, 1.18) * (1.08 if wide else 1), n, .50 + .46 * (1 - q) + .22 * (c[1] - .6) + g.uniform(-.05, .05), tn + g.uniform(-.14, .14), cell)
    lean = g.uniform(-.02, .02, 2); t0 = np.array([lean[0], h, lean[1]])
    lim = [s for s in sch[1:]]
    if level == 2: bark(wood, curve((0, -.04, 0), (0, .62, 0), (.02, 0, .01), 3), (.046, .034, .014), 4, .5); return leaf, wood
    bark(wood, curve((0, -.04, 0), t0, (.014, 0, .008), 6 if level == 0 else 3), np.linspace(.050, .036, 6 if level == 0 else 3) * (1.1 if wide else 1), 10 if level == 0 else 5, .85)
    for k, (c, r) in enumerate(lim if level == 0 else lim[4:]):   # every umbrella hangs on its own limb: first out, then up
        e = c - [0, r * .15, 0]; pts = [t0 - [0, .03, 0], t0 + (e - t0) * [.50, .36, .50], e] if level else curve(t0 - [0, .04, 0], e, (e[0] * .16, -.045, e[2] * .16), 6)
        bark(wood, pts, (.024, .017, .007) if level else np.linspace(.026, .009, 6), 3 if level else 7)
        if level == 0:
            for s in (-1, 1):
                b = pts[3]; side = np.array([-e[2], 0, e[0]]) / max(1e-6, math.hypot(e[0], e[2])) * s; bark(wood, curve(b, e + side * r * .62 + [0, .02, 0], (0, -.018, 0), 4), np.linspace(.012, .005, 4), 4)
    if level == 0:
        for i in range(6): a = i * 1.05 + seed; L = g.uniform(.085, .125); bark(wood, curve((math.cos(a) * .03, .055, math.sin(a) * .03), (math.cos(a) * L, -.018, math.sin(a) * L), (0, -.012, 0), 4), np.linspace(.024, .006, 4), 5)
    return leaf, wood

def bush(level, seed=2):
    """a low mound: a few domes that run into one another under a single skin of loose sprigs, with small sprigs over it close by"""
    g = np.random.default_rng(seed); leaf = Mesh(); dom = [(np.array([.02, .40, 0]), .46)] + [(np.array([math.cos(a) * .44, .24 + g.uniform(-.03, .05), math.sin(a) * .44]), g.uniform(.34, .40)) for a in (seed, seed + 2.1, seed + 4.2)]
    def skin(want):   # points on the outside of all domes together, evenly spread; the normal is that of the whole mound
        P = []
        for c, r in dom:
            for i in range(400): y = 1 - (i + .5) / 400 * 1.30; q = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996 + seed; P.append(c + np.array([math.cos(a) * q, y, math.sin(a) * q]) * r)
        P = np.array([p for p in P if all(np.linalg.norm(p - c) > r * .985 for c, r in dom) and p[1] > .03]); pick = [int(P[:, 1].argmax())]; d = np.linalg.norm(P - P[pick[0]], axis=1)
        while len(pick) < want: k = int(d.argmax()); pick.append(k); d = np.minimum(d, np.linalg.norm(P - P[k], axis=1))
        P = P[pick]; w = [np.exp(-((np.linalg.norm(P - c, axis=1) / r) ** 2) * 1.6)[:, None] for c, r in dom]; N = sum(a * (P - c) / r for a, (c, r) in zip(w, dom)) / sum(w); return P, N / np.linalg.norm(N, axis=1)[:, None]
    for c, r in dom[:4 if level < 2 else 3]: tuft(leaf, c - [0, r * .12, 0], r * .74, unit(c * [1, 0, 1] + [0, .5, 0]), .26, .3, 'kern', .1)
    for want, size, lift, cell in (((118, .185, .93, 'twijg'), (112, .105, 1.03, 'twijgje')), ((36, .30, .92, 'twijg'),), ((24, .36, .92, 'twijg'),))[level]:
        for p, n in zip(*skin(want)):
            q = p * lift + g.normal(0, size * .10, 3); tuft(leaf, q, size * g.uniform(.82, 1.18), unit(n + [0, .25, 0]), .40 + .44 * max(0, n[1]) + .18 * p[1] + g.uniform(-.07, .07), np.clip(.5 + .22 * math.sin(p[0] * 7 + seed) + g.uniform(-.2, .2), 0, 1), cell, .4)
    return leaf

def fir(level, seed=2):
    """tiers of short boughs that hang a little and turn up at the tip, a narrow body between them, a trunk that shows at the foot"""
    g = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh(); tiers, per = ((12, 9), (9, 6), (6, 5))[level]
    bark(wood, [(0, -.04, 0), (.003, .3, 0), (0, .93, 0)], (.030, .020, .005), (7, 5, 5)[level], .5)
    strip(leaf, [(0, .10, 0), (0, .92, 0)], (.20, .03) if level < 2 else (.24, .05), (.22, .40), .25, 'kern', 0)
    for i in range(tiers):
        q = i / (tiers - 1); y = .17 + .735 * q ** .95; R = (.262 * (1 - q) ** .86 + .040) * (1 + .07 * math.sin(i * 2.3 + seed)); n = max(4, round(per * (1 - .42 * q)))
        for j in range(n):
            a = (j + .5 * (i % 2)) / n * 2 * math.pi + g.uniform(-.12, .12); r = R * g.uniform(.90, 1.12); d = np.array([math.cos(a), 0, math.sin(a)]); w = (.105 - .048 * q) * (1, 1.14, 1.45)[level] * g.uniform(.92, 1.1); y0 = y + .012 + g.uniform(-.008, .008)
            pts = [d * r * .10 + [0, y0 + .02, 0], d * r * .62 + [0, y0 - r * .16, 0], d * r + [0, y0 - r * .10, 0]] if level == 0 else [d * r * .10 + [0, y0 + .015, 0], d * r + [0, y0 - r * .16, 0]]
            b = .42 + .30 * q + g.uniform(-.05, .05); strip(leaf, pts, w, (b * .55, b + .12, b + .30) if level == 0 else (b * .6, b + .28), np.clip(.45 + g.uniform(-.25, .25), 0, 1))
    tuft_top = [(0, .87, 0), (0, 1.0, 0)]; strip(leaf, tuft_top, (.060, .050), (.8, 1.), .6, 'tak', .1)
    return leaf, wood

def spar(seed=5):
    """the crown of Uliya's spruce in the boughs of the other firs; its outline is that of plants.spar, and trunk and house are in landmarks.py"""
    g = np.random.default_rng(seed); o, wood = old.spar(); P = np.vstack(o.p); R = np.hypot(P[:, 0], P[:, 2]); y0 = float(np.quantile(P[:, 1], .01)); leaf = Mesh(); tiers = 15
    edge = lambda y: float(np.quantile(R[np.abs(P[:, 1] - y) < .05], .93)) if (np.abs(P[:, 1] - y) < .05).any() else .02
    strip(leaf, [(0, y0 + .15, 0), (0, .95, 0)], (edge(y0 + .15) * 1.0, .03), (.20, .40), .2, 'kern', 0)
    for i in range(tiers):
        q = i / (tiers - 1); y = y0 + .115 + (.955 - y0 - .115) * q ** .92; r0 = max(.035, edge(y) * (1 - .1 * q)); n = max(5, round(22 * (1 - .68 * q)))
        for j in range(n):
            a = (j + .5 * (i % 2)) / n * 2 * math.pi + g.uniform(-.10, .10); r = r0 * g.uniform(.86, 1.10); d = V3(a); w = (.118 - .060 * q) * g.uniform(.90, 1.12); h = y + g.uniform(-.012, .012); b = .42 + .26 * q + g.uniform(-.06, .06)
            strip(leaf, [d * r * .12 + [0, h + .03, 0], d * r * .48 + [0, h - r * .03, 0], d * r * .80 + [0, h - r * .11, 0], d * r + [0, h - r * .08, 0]], w, (b * .5, b, b + .16, b + .30), np.clip(.45 + g.uniform(-.25, .25), 0, 1), wind=.2)
    strip(leaf, [(0, .90, 0), (0, 1.0, 0)], (.050, .045), (.8, 1.), .6, 'tak', .1); return leaf, wood

def pad(leaf, g, c, r, out, per, size, ao, tn, flat=.40, cell='pluk', wind=.3, shade=.52):
    """a flat cushion of leaves, as the map lays them over one another: rounded above, nearly level below"""
    for k in range(3 if per > 12 else 1): a = k * 2.094 + tn * 6; tuft(leaf, c + np.array([math.cos(a), 0, math.sin(a)]) * r * (.42 if per > 12 else 0) - [0, r * .06, 0], r * (.44 if per > 12 else .62), unit(out + [0, .1, 0]), ao * shade, tn * .4, 'kern' if shade < .6 else 'twijg', .2)
    for i in range(per):
        q = (i + .5) / per; e = math.sqrt(q); a = i * 2.39996 + tn * 9; p = c + np.array([math.cos(a) * e, 0, math.sin(a) * e]) * r + [0, math.sqrt(max(0, 1 - q)) * r * flat, 0] + g.normal(0, r * .04, 3)
        tuft(leaf, p, size * g.uniform(.72, 1.34), unit(unit(p - c + [0, r * .16, 0]) * .55 + out * .30 + [0, .45, 0]), ao + .30 * (1 - q) + g.uniform(-.05, .05), tn + g.uniform(-.15, .15), cell, wind)

def spline(P, n):
    """a smooth line through points"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, len(P) - 1 - 1e-6, n); k = t.astype(int); u = (t - k)[:, None]; a, b, c, d = Q[k], Q[k + 1], Q[k + 2], Q[k + 3]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)

def king(far=False, seed=3):
    """the Koningsboom of the map: limbs that rise together from a flared foot, part low and arch outward, and a thin, wide parasol of leaf cushions on top of them. Open underneath"""
    g = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh(); up = lambda d: float(np.interp(d, old.KING[:, 0], old.KING[:, 1])); L = []; seg, n = (4, 6) if far else (11, 15); V = lambda a, d, y: np.array([math.cos(a) * d, y, math.sin(a) * d])
    col = lambda P: np.column_stack([np.clip(1.15 - .55 * P[:, 1], .6, 1), 0 * P[:, 0], .1 + 0 * P[:, 0], np.clip(1.25 - .5 * P[:, 1], .6, 1)]); wd = lambda p, r, s: tube(wood, p, r, s, colf=col, vscale=3, urep=2 if s > 6 else 1, lump=.22 if s > 6 else 0)
    wd(spline([(0, -.05, 0), (0, .12, 0), (.005, .30, 0)], 3 if far else 6), np.linspace(.150, .085, 3 if far else 6), 6 if far else 14)
    for i in range(8):   # a limb is one line from root to crown
        a = i * .7854 + g.uniform(-.16, .16); b = a + g.uniform(-.22, .22); far_ = (.66, .40)[i % 2] * g.uniform(.94, 1.08); e = V(b, far_, up(far_) - .135)
        p = spline([V(a, .245, -.05), V(a, .160, .020), V(a, .115, .12), V(a, .125, .225), V(a, .20 if i % 2 == 0 else .145, .325), V(b, far_ * .58, .37 if i % 2 == 0 else .48), e], n); r = np.interp(np.linspace(0, 1, n), [0, .17, .34, .5, .67, .84, 1], [.026, .060, .066, .056, .044, .027, .012]); wd(p, r, seg); L.append((p, r))
        for s, t, ln in ((-1, .62, 1.), (1, .70, .9), (-1, .84, .7)) if not far else ():   # and forks twice or three times on the way
            k = int(t * (n - 1)); c = b + s * g.uniform(.34, .52); d = min(.80, far_ * g.uniform(1.0, 1.2)) * (1 if ln > .8 else .96); q = V(c, d, up(d) - .125); m = (p[k] + q) / 2 + [0, -.045 * ln, 0]; pts = spline([p[k], m, q], 7); rr = np.linspace(r[k] * .72, .007, 7); wd(pts, rr, 6); L.append((pts, rr))
    for i in range(48):   # cushions spread like seeds in a sunflower, so they never lie in floors; smaller and lower towards the rim
        q = (i + .35) / 48; d = .880 * math.sqrt(q) * g.uniform(.96, 1.04); a = i * 2.39996 + seed + g.uniform(-.10, .10); R = (.160 - .058 * q) * g.uniform(.86, 1.20); c = V(a, d, up(d) - R * .42 - .075 * q + g.uniform(-.022, .016)); out = unit(V(a, d + .02, .30))
        pad(leaf, g, c, R, out, 9 if far else 30, .080 if far else .050, .44 + .14 * up(d), g.uniform(.15, .85))
        if not far and d > .1:   # a thin branch to the nearest limb that lies lower and further in
            b0 = old.reach([(None, None)] + L, c); wd(curve(b0, c, (0, -.05 * np.linalg.norm(c - b0), 0), 4), np.linspace(.0095, .004, 4), 4)
    return leaf, wood

def tall(level, seed=3):
    """the giants around the camp: their own bare trunk and roots (plants.tall), with the same leaf cushions above"""
    g = np.random.default_rng(seed); keep, old.crown = old.crown, (lambda leaf, wood, cl, *a, **k: cl_.extend(cl)); cl_ = []
    try: _, wood = old.tall(seed)
    finally: old.crown = keep
    leaf = Mesh()
    for c, r in cl_:
        c = np.asarray(c, float); out = unit(c - [0, .62, 0]); b = np.array([.018, .55 + .32 * (c[1] - .55), .008])
        if level == 0: tube(wood, curve(b, c, (0, -.10 * np.linalg.norm(c - b), 0), 4), np.linspace(.016, .005, 4), 5, (.45, 0, 0, .5), 3, 1)
        pad(leaf, g, c, r * 1.18, out, 58 if level == 0 else 5, r * (.265 if level == 0 else .74), .50 + .6 * (c[1] - .62), g.uniform(.2, .8), .62, shade=.80)
    if level: wood = Mesh(); tube(wood, curve((0, -.04, 0), (.02, .74, .01), (.012, 0, -.01), 3), (.045, .030, .012), 4, (.6, 0, 0, .8), 3, 1)
    return leaf, wood

def atlas(out, n=256, k=4):
    """six cells: a ball of small round leaves, the same in blossom, a fir bough with a round tip, plain shade, and two loose sprigs without an outline of their own. Grey-green: each plant brings its own colour"""
    N = n * k; sheet = Image.new('RGBA', (3 * n, 2 * n))
    def put(cell, im):
        a = np.asarray(im, float); al = a[..., 3:] / 255; rgb = a[..., :3].copy(); m = al[..., 0] > .5
        for _ in range(1): rgb[~m] = rgb[m].mean(0)   # no dark fringe in the smaller mip levels
        im = Image.merge('RGBA', [*Image.fromarray(rgb.astype('uint8')).split(), im.split()[3]]).resize((n, n), Image.LANCZOS); sheet.paste(im, (CELL[cell][0] * n, CELL[cell][1] * n))
    def ball(seed, pink):
        g = np.random.default_rng(seed); im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); d.ellipse([N * .10, N * .10, N * .90, N * .90], fill=(92, 98, 74, 255) if not pink else (150, 84, 112, 255)); d.ellipse([N * .17, N * .12, N * .83, N * .74], fill=(160, 166, 128, 255) if not pink else (196, 130, 152, 255))   # no dark slit between two leaves
        for i in range(250):   # small oval leaves, shingled from the rim to the top, each with one lighter half
            q = i / 250; a = g.uniform(0, 6.283); e = math.sqrt(g.random()) * .385 * (1 - .25 * q) if i > 60 else g.uniform(.34, .40); x, y = (.5 + math.cos(a) * e) * N, (.5 + math.sin(a) * e - .05 * q) * N; t = a + g.normal(0, .5); L, B = N * g.uniform(.060, .078), N * g.uniform(.030, .038); l = .58 + .22 * q + .20 * (.5 - y / N) + g.uniform(-.05, .05)
            col = (lambda l: (int(232 * l), int(240 * l), int(186 * l), 255)) if not pink else (lambda l: (int(min(255, 262 * l)), int(182 * l), int(213 * l), 255)); k = np.linspace(0, 6.283, 15); u, v = np.cos(k) * L, np.sin(k) * B; X, Y = x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t); up = v * math.cos(t) + u * math.sin(t) * .3 < 0
            d.polygon(list(zip(X, Y)), fill=col(l - .05)); d.polygon([(x + (X[n] - x) * .9, y + (Y[n] - y) * .9) for n in range(15) if up[n]] + [(x, y)], fill=col(l + .05)) if up.sum() > 2 else None
        return im
    put('pluk', ball(3, False)); put('bloesem', ball(5, True))
    g = np.random.default_rng(7); im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); mid = lambda t: .50 + .10 * math.sin(t * math.pi) - .15 * max(0, t - .55) ** 1.3 * 2.2; half = lambda t: (.20 + .17 * min(1, t * 1.8)) * math.sqrt(max(.03, 1 - max(0, (t - .66) / .34) ** 2))
    for i in range(900):   # short needles along a bent twig, shingled towards a round tip
        t = (i / 900) ** .9; s = g.uniform(-1, 1); h = half(t); x = .01 + t * .86; y = mid(t) + s * h * .80; L = .060 + .02 * g.random(); a = .15 + s * .75 - .35 * max(0, t - .6); l = .44 + .26 * g.random() + .20 * (-s * .5 + .5) * .9 + .12 * t
        c = (int(228 * min(1, l)), int(240 * min(1, l)), int(196 * min(1, l)), 255); d.line([(x * N, y * N), ((x + L * math.cos(a)) * N, (y + L * math.sin(a)) * N)], fill=c, width=int(N * .020)); e = ((x + L * math.cos(a)) * N, (y + L * math.sin(a)) * N); q = N * .010; d.ellipse([e[0] - q, e[1] - q, e[0] + q, e[1] + q], fill=c)
    put('tak', im)
    im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); g = np.random.default_rng(9); d.ellipse([N * .07, N * .07, N * .93, N * .93], fill=(104, 112, 84, 255))
    for i in range(70): a = i / 70 * 6.283; r = N * .05; x, y = N * (.5 + .42 * math.cos(a)), N * (.5 + .42 * math.sin(a)); d.ellipse([x - r, y - r, x + r, y + r], fill=(104, 112, 84, 255))
    for i in range(160): a, e, r = g.uniform(0, 6.283), math.sqrt(g.random()) * .40, N * .045; x, y, l = N * (.5 + math.cos(a) * e), N * (.5 + math.sin(a) * e), g.uniform(.34, .50); d.ellipse([x - r, y - r, x + r, y + r], fill=(int(232 * l), int(240 * l), int(190 * l), 255))
    put('kern', im)
    def sprig(seed, n_, reach_, L0):   # pointed leaves that lie outward in all directions: ragged at the rim, no light side, so that neighbours run into each other
        g = np.random.default_rng(seed); im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); d.ellipse([N * .24, N * .24, N * .76, N * .76], fill=(112, 120, 88, 255))
        for i in range(n_):
            q = i / n_; a = i * 2.39996 + g.normal(0, .3); e = reach_ * math.sqrt(1 - q) * g.uniform(.80, 1.12); x, y = (.5 + math.cos(a) * e) * N, (.5 + math.sin(a) * e) * N; t = a + g.normal(0, .55); L, B = N * L0 * g.uniform(.8, 1.2), N * L0 * g.uniform(.38, .50); l = .62 + .20 * q + g.uniform(-.07, .07)
            k = np.linspace(0, 1, 9); u, v = (k - .35) * L * 1.5, np.sin(k * math.pi) ** .6 * B * (1 - .2 * k); side = lambda w: list(zip(x + u * math.cos(t) - w * math.sin(t), y + u * math.sin(t) + w * math.cos(t))); col = lambda l: (int(232 * l), int(240 * l), int(178 * l), 255)
            d.polygon(side(v) + side(-v)[::-1], fill=col(l - .035)); d.polygon(side(v) + side(v * .06)[::-1], fill=col(l + .04))
        return im
    put('twijg', sprig(21, 330, .41, .062)); put('twijgje', sprig(34, 110, .38, .098)); sheet.save(out, 'WEBP', quality=86, method=6, alpha_quality=92); print('pluk.webp', pathlib.Path(out).stat().st_size, 'bytes')


if __name__ == '__main__':
    atlas(ROOT / 'source/public/assets/wereld/pluk.webp')

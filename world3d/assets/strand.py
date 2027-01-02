"""The beach of Tualu as the sunset illustration paints it (upper left of references/four-landscapes.jpg): a ringed palm that leans in from the left,
fronds overhead, broad leaves with hibiscus and white flowers in both corners, shells on the sand and worn rocks in the surf.
Everything is a mesh of its own, placed in the world through one fixed eye; the water and the sand are the land's and the sea's own."""
import json
import math

import numpy as np
from PIL import Image, ImageDraw

import layout as L
from common import *
from foliage_atlas import leaf
from mesh import *

OUT = ROOT / "source/public/assets/wereld"
HEAD, EYE, UP, HORIZON, T_ = L.SHORE["head"], L.SHORE["eye"], .38, .482, math.tan(math.radians(25))
F, R = np.array([math.sin(HEAD), -math.cos(HEAD)]), np.array([math.cos(HEAD), math.sin(HEAD)])
H = np.load(WORK / "height.npz")["H"]
ground = lambda x, z: sample(H, np.asarray(x, float), np.asarray(z, float))
EYE3 = np.array([EYE[0], float(ground(*EYE)) + UP, EYE[1]]); SUN3 = unit([math.sin(HEAD + .032), .086, -math.cos(HEAD + .032)]); W = lambda z: 2 * T_ * 1.5 * z / 1536   # one pixel of the painting, drawn 1536 wide, at depth z


def at(x, y, z):
    """a point of the painting (pixels of a 1536 by 1024 picture) at depth z"""
    a = EYE + F * z + R * (x / 1536 - .5) * 2 * T_ * 1.5 * z; return np.array([a[0], EYE3[1] + (HORIZON - y / 1024) * 2 * T_ * z, a[1]])


def spot(x, y):
    """where the line of sight through that point meets the sand"""
    z = np.geomspace(.5, 30, 600); a = np.array([at(x, y, k) for k in z]); k = a[:, 1] < np.maximum(ground(a[:, 0], a[:, 2]), 0); i = int(k.argmax()); return a[i], float(z[i])


def atlas():
    """two leaves: a long leaflet of a palm and a broad leaf with its veins, both with the stalk at the lower edge"""
    rng = np.random.default_rng(3); S = 1024; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    leaf(dr, S * .25, S * .995, -math.pi / 2, S * .98, S * .135, .72, .35, .02)
    t = np.linspace(0, 1, 40); prof = np.sin(np.pi * t ** .62) ** .9 * (1 - .18 * t); c = S * .75
    for e, l in ((-1, .74), (1, .60)):
        for k in range(39):
            y0, y1 = S * (.99 - .97 * t[k]), S * (.99 - .97 * t[k + 1]); g = l + .10 * math.sin(t[k] * 40) * (1 - t[k]) + .10 * t[k]; dr.polygon([(c, y0), (c, y1), (c + e * S * .235 * prof[k + 1], y1), (c + e * S * .235 * prof[k], y0)], fill=tuple(int(255 * min(1, g * f)) for f in (.97, 1, .74)) + (255,))
        for k in range(2, 30, 3):
            y0 = S * (.99 - .97 * t[k]); j = min(39, k + 9); dr.line([(c, y0), (c + e * S * .12 * prof[j], S * (.99 - .97 * t[min(39, k + 4)])), (c + e * S * .225 * prof[j], S * (.99 - .97 * t[j]))], fill=(236, 246, 170, 255), width=7); dr.line([(c, y0 + 14), (c + e * S * .225 * prof[j], S * (.99 - .97 * t[j]) + 14)], fill=(110, 140, 74, 255), width=6)
    dr.line([(c, S), (c, S * .03)], fill=(244, 250, 190, 255), width=11)
    a = np.asarray(im.resize((512, 512), Image.LANCZOS)).astype(np.float32); solid = a[..., 3] > 120
    from scipy import ndimage as ndi
    i = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True); Image.fromarray(np.dstack([a[..., :3][i[0], i[1]], a[..., 3]]).clip(0, 255).astype(np.uint8)).save(OUT / "strand.webp", quality=80, method=6, exact=True); print("strand.webp", (OUT / "strand.webp").stat().st_size // 1024, "KiB")


def quad(m, kind, p, d, n, ln, wd, bend=.18, light=.8, tone=.5, sway=.5, steps=3, fold=.12):
    """one leaf: from p along d, its face to n, with a bend over its length and a fold along the middle"""
    d = unit(d); w = unit(np.cross(d, n)); n = np.cross(w, d); P, N, U, C = [], [], [], []
    for s in range(steps + 1):
        q = s / steps; c = p + d * ln * q - n * ln * bend * q * q
        for e in (-1, 0, 1):
            P.append(c + w * wd * .5 * e + n * wd * fold * abs(e)); N.append(unit(n + w * e * -.45 + d * bend * q)); U.append(((.25 if kind == "frond" else .75) + e * .243, .995 - .985 * q)); C.append((light * (.72 + .28 * q), sway * (.4 + .6 * q), tone, 1))
    m.add(P, N, U, C, [t for s in range(steps) for e in (0, 1) for k in (3 * s + e,) for t in ((k, k + 1, k + 3), (k + 1, k + 4, k + 3))])


def frond(m, line, ln, wd, n=24, light=.8, seed=0, face=(0, 1, 0), rib=.02, steps=2):
    """a palm leaf: a curved rib with a comb of leaflets to both sides, hanging a little"""
    rng = np.random.default_rng(seed); P = catmull(np.asarray(line, float), 4); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = unit(np.gradient(P, axis=0)); pick = lambda A, q: np.array([np.interp(q * s[-1], s, A[:, k]) for k in range(3)])
    tube(m, P, np.linspace(rib, rib * .2, len(P)), 4, (light * .8, .2, .9, 1), 0, 0); u0, u1 = m.t[-1].copy() * 0 + [.25, .5], None; m.t[-1] = u0.astype(np.float32)
    for i in range(n):
        q = .06 + .94 * (i + .5) / n; p, t = pick(P, q), unit(pick(T, q)); up = unit(np.asarray(face, float) - t * (np.asarray(face, float) @ t)); side = np.cross(t, up); k = ln * (math.sin(math.pi * min(1, q * .80 + .17)) ** .7)
        for e in (-1, 1):
            d = unit(side * e * (1.0 - .50 * q) + t * (.55 + .75 * q) - np.array([0, .30, 0]) + rng.normal(0, .05, 3)); quad(m, "frond", p, d, unit(up + side * e * .35 + rng.normal(0, .08, 3)), k * rng.uniform(.9, 1.08), wd * rng.uniform(.85, 1.15), .16, light * rng.uniform(.82, 1.12), rng.uniform(.15, .9), .6, steps, .10)


class Paint(Mesh):
    """a mesh that carries its own colour: here the vertex colour is the paint, not the light"""
    def sheet(self, P, colour, N=None):
        r, c = P.shape[:2]; I = np.array([t for i in range(r - 1) for j in range(c - 1) for k in (i * c + j,) for t in ((k, k + 1, k + c), (k + 1, k + c + 1, k + c))]); P = P.reshape(-1, 3); n = normals(P, I) if N is None else N; col = np.broadcast_to(colour, (len(P), 4)) if np.ndim(colour) < 2 else np.asarray(colour).reshape(-1, 4); self.add(P, n, np.zeros((len(P), 2)), col, I)


def trunk(m, pts, r, rings=21, seg=26):
    """a palm trunk: every year's ring widens towards its upper rim and steps back into a narrow groove"""
    P = catmull(np.asarray(pts, float), 30); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.sort(np.r_[[(i + o) / rings for i in range(rings) for o in (0, .45, .84, .95)], 1]); n = len(q); P = np.stack([np.interp(q * s[-1], s, P[:, k]) for k in range(3)], 1); T = unit(np.gradient(P, axis=0)); rr = np.interp(q, np.linspace(0, 1, len(r)), r); u = basis(T[0])[:, 0]; a = np.arange(seg + 1) / seg * 2 * np.pi; V, C = [], []; rng = np.random.default_rng(4); tone = rng.uniform(.86, 1.08, rings + 2); ca, sa = np.cos(a), np.sin(a)
    for i in range(n):
        u = unit(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); d = ca[:, None] * u + sa[:, None] * w; k, j = i % 4, i // 4; wave = noise(ca * 1.4 + j * .9, sa * 1.4 + 4); g = (.975, 1.0, 1.03, .985)[k] + .018 * noise(ca * 3 + j * 2.1, sa * 3 + 7) * (k == 2); V.append(P[i] + d * rr[i] * np.reshape(g, (-1, 1)) + T[i] * (wave * rr[0] * .17)[:, None]); c = np.array([(.60, .38, .22), (.74, .49, .29), (.90, .64, .40), (.34, .20, .115)][k]) * tone[j]; fib = 1 + .45 * noise(a * 9 + j * 3.3, np.full(seg + 1, j * 1.7)); fib[-1] = fib[0]; C.append(np.column_stack([c * fib[:, None], np.zeros(seg + 1)]))
    m.sheet(np.array(V), np.array(C)); m.n[-1] = m.n[-1] * np.sign((m.n[-1] * (np.array(V) - P[:, None]).reshape(-1, 3)).sum())


def wood(seed=9):
    """the wooded back of the island as the painting has it: where each crown stands, in the form that flock.ts reads; the crowns are the world's own shrubs"""
    rng = np.random.default_rng(seed); c, rad = L.ISLAND["c"], L.ISLAND["r"]; out = []
    for _ in range(9000):
        a, q = rng.uniform(0, 6.283), math.sqrt(rng.random()); o = np.array([math.cos(a), math.sin(a)]); x, z = c + o * q * rad * 1.1; g = float(ground(x, z)); side, front = float(o @ R) * q, float(o @ F) * q; s = rng.uniform(.62, 1.05)
        if g < .06 or front > .25 or side < -.86 or any(math.hypot(x - p[0], z - p[2]) < .36 for p in out):
            continue
        rise = 1.6 * max(0, 1 - abs(side - .04) ** 1.25) * max(0, 1 - max(0, -front) ** .8 * 1.3); out.append((x, g - .12 + rise, z, s, rng.uniform(0, 6.28), rng.random(), 0, .55 + .45 * np.clip(.5 - side, 0, 1)))
    b = np.array(out); e = np.stack([(b[:, 0] + 200) / 400, (b[:, 1] + 10) / 60, (b[:, 2] + 200) / 400, b[:, 3] / 16, b[:, 4] / (2 * np.pi), b[:, 5], b[:, 6] / 10, b[:, 7]], 1); (OUT / "strand.bin").write_bytes((np.clip(e, 0, 1) * 65535).round().astype("<u2").tobytes()); print("wood:", len(out), "crowns")


def conch(m, c, size, axis, up, turns=4.2, tall=1.5, seed=0):
    """a spiral shell: a tube that grows as it winds around its axis, with painted bands"""
    A = basis(axis, up); n, k = 78, 12; t = np.linspace(0, 1, n); g = np.exp(-.52 * turns * (1 - t)); th = t * turns * 2 * np.pi; a = np.arange(k + 1) / k * 2 * np.pi; rng = np.random.default_rng(seed); V, C = [], []
    for i in range(n):
        o = np.array([math.cos(th[i]), math.sin(th[i]), 0]); z = (1 - g[i]) * tall; r = .46 * g[i]; rib = 1 + .06 * math.cos(th[i] * 5)
        ring = o * (.50 * g[i]) + np.outer(np.cos(a) * r * rib, o) + np.outer(np.sin(a) * r * 1.25, [0, 0, 1]) + [0, 0, z]; V.append(c + size * ring @ A.T)
        band = .5 + .5 * np.sin(a * 4 + .5 * math.sin(th[i] * 3)); stripe = .5 + .5 * math.sin(th[i] * 5.0 + 1); w = np.clip(-.05 + 1.1 * (.35 + .65 * stripe) * band ** 1.5, 0, 1)[:, None]; C.append(np.column_stack([np.array([.97, .84, .70]) * (1 - w) + np.array([.62, .24, .08]) * w, np.zeros(k + 1)]))
    m.sheet(np.array(V), np.array(C)); mid = np.array(V).mean(1, keepdims=True); m.n[-1] = m.n[-1] * np.sign((m.n[-1] * (np.array(V) - mid).reshape(-1, 3)).sum())


def scallop(m, c, size, d, up):
    """a flat ribbed shell, open towards d"""
    B = basis(d, up); k, n = 23, 5; V, C = [], []
    for i in range(n):
        q = (i + .15) / (n - .85)
        row = []; col = []
        for j in range(k):
            a = (j / (k - 1) - .5) * 2.5; rib = j % 2; row.append(c + size * (B[:, 2] * q * math.cos(a) + B[:, 0] * q * math.sin(a) * 1.05 + B[:, 1] * (.30 * math.sin(math.pi * min(1, q * .9 + .08)) + .035 * rib * q))); w = .55 * (1 - rib) + .25 * (i % 2); col.append((*(np.array([.97, .88, .78]) * (1 - w) + np.array([.82, .52, .36]) * w), 0))
        V.append(row); C.append(col)
    m.sheet(np.array(V), np.array(C)); m.n[-1] = m.n[-1] * np.sign((m.n[-1] @ B[:, 1]).sum())


def flower(m, c, size, face, colour, petals=5, wide=.62, heart=(.95, .75, .15), pistil=True, seed=0, ruffle=.07):
    """an open flower of separate curved petals, each darker towards the heart"""
    B = basis(face, (0, 1, 0)); light, deep = (np.array(v) for v in colour)
    for p in range(petals):
        a = p * 2 * math.pi / petals + seed; o = B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a); w = np.cross(B[:, 2], o); V, C = [], []
        for i in range(6):
            q = i / 5; wd = wide * (math.sin(math.pi * min(1, .06 + q * .86)) ** .95) * (1 if i else .35); row, col = [], []
            for j in range(5):
                e = j / 2 - 1; row.append(c + size * (o * (.06 + .94 * q) * (1 - .10 * abs(e) * q) + w * (e * wd * .62 + .10 * q) + B[:, 2] * (.34 * q - .46 * q * q + .07 * abs(e) + ruffle * math.sin(e * 7 + p * 2.1) * q)))
                k = np.clip(.02 + q * 1.05, 0, 1) ** .8 * (1 - .16 * (j == 2)) ; col.append((*(deep * (1 - k) + light * k), .6))
            V.append(row); C.append(col)
        m.sheet(np.array(V), np.array(C)); m.n[-1] = m.n[-1] * np.sign((m.n[-1] @ B[:, 2]).sum())
    if pistil:
        s = Mesh(); tube(s, [c, c + size * (B[:, 2] * .35 + B[:, 1] * .05), c + size * (B[:, 2] * .72 + B[:, 1] * .16)], (.05 * size, .035 * size, .05 * size), 5, (*heart, 0)); m.merge(s)
    else:
        s = Mesh(); tube(s, [c, c + size * B[:, 2] * .10], (.16 * size, .05 * size), 6, (*heart, 0), cap=True); m.merge(s)


def bush(m, c, r, n, size, seed, lean=(0, 0, 0), light=.85):
    """broad leaves from a few stems, the lowest lying out over the sand, all partly to the reader"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        a, e = i * 2.39996 + seed, 1 - 1.02 * (i + .5) / n; o = np.array([math.cos(a) * math.sqrt(max(0, 1 - e * e)), e, math.sin(a) * math.sqrt(max(0, 1 - e * e))]); p = c + o * r * rng.uniform(.35, .95); d = unit(o * [1, .55, 1] + [0, .12, 0] + np.asarray(lean) + rng.normal(0, .25, 3)); f = unit(unit(EYE3 - p) * .6 + [0, .75, 0] + o * .25 + rng.normal(0, .22, 3)); s = size * rng.uniform(.75, 1.2)
        quad(m, "broad", p, d, f, s, s * .56, rng.uniform(.10, .32), light * np.clip(.50 + .5 * (o[1] * .5 + .5) + rng.normal(0, .08), .25, 1.1), rng.uniform(.1, .95), .35, 3, .10)


def build():
    green, paint, rock = Mesh(), Paint(), Mesh(); rng = np.random.default_rng(5); Z = 3.5; w = W(Z)
    # ---- the palm at the left
    base = at(38, 560, Z); base[1] = float(ground(base[0], base[2])) - .1
    trunk(paint, [base, at(46, 500, Z), at(62, 410, Z), at(92, 300, Z - .03), at(148, 180, Z - .08), at(225, 70, Z - .15), at(318, -28, Z - .25), at(360, -70, Z - .3)], np.array([84, 76, 70, 66, 60, 54, 48, 44]) * w)
    top = at(352, -60, Z - .28); fr = lambda *a: [top] + [at(*q) for q in a]; over = unit([F[0] * -.35, 1, F[1] * -.35]); seenup = unit(unit(EYE3 - top) + [0, .9, 0])
    for k, (pts, ln, n) in enumerate([(fr((470, -62, 3.1), (620, -28, 3.0), (760, 52, 2.9), (880, 180, 2.85)), 108, 36), (fr((410, -20, 3.1), (510, 60, 3.0), (575, 180, 2.95), (604, 335, 2.95)), 88, 34), (fr((345, 10, 3.3), (338, 100, 3.3), (352, 200, 3.3), (372, 300, 3.3)), 70, 28), (fr((270, -60, 3.4), (150, -30, 3.3), (60, 50, 3.3), (0, 170, 3.2)), 92, 30),
                                        (fr((450, -150, 3.6), (620, -170, 4.0), (800, -120, 4.3), (960, -20, 4.6)), 110, 20), (fr((330, -190, 3.0), (300, -330, 2.5), (260, -380, 1.9)), 110, 18), (fr((250, -170, 3.9), (110, -220, 4.5), (-60, -190, 5.0), (-200, -60, 5.4)), 110, 18), (fr((420, -190, 3.9), (480, -300, 4.6), (560, -330, 5.4)), 110, 18), (fr((200, -40, 3.0), (60, -30, 2.7), (-90, 40, 2.4), (-200, 160, 2.2)), 90, 18)]):
        frond(green, pts, ln * w, 32 * w, n, .95 if k < 4 else .7, k, seenup if k < 4 else over, .020)
    # the leaves that hang in from a second palm at the right
    far = at(1660, -70, 3.0)
    for k, (pts, ln) in enumerate([([far, at(1540, -18, 2.9), at(1420, 30, 2.8), at(1310, 110, 2.75), at(1226, 210, 2.7)], 92), ([far, at(1630, 40, 2.8), at(1560, 130, 2.7), at(1500, 220, 2.7), at(1470, 330, 2.7)], 72), ([far, at(1760, -20, 2.9), at(1880, 80, 2.9), at(1960, 220, 2.9)], 90), ([far, at(1700, -200, 3.4), at(1800, -280, 4.2)], 100)]):
        frond(green, pts, ln * W(2.8), 32 * W(2.8), 30, .95, k + 20, seenup, .016)
    b2 = at(1800, 560, 3.2); b2[1] = float(ground(b2[0], b2[2])) - .1; trunk(paint, [b2, at(1790, 380, 3.2), at(1750, 180, 3.15), at(1690, 20, 3.05), far], np.array([66, 58, 52, 48, 42]) * W(3.1), 26, 14)
    # ---- young palms and undergrowth behind, at the left
    for k, (x, y, z, s, n) in enumerate([(200, 430, 4.6, 190, 9), (350, 500, 5.2, 170, 9), (90, 330, 4.7, 200, 8), (430, 560, 5.6, 110, 8), (250, 540, 4.4, 130, 8), (1590, 640, 4.3, 170, 8), (1480, 600, 4.9, 80, 7)]):
        c = at(x, y, z)
        for j in range(n):
            a = j * 2 * math.pi / n + k; o = np.array([math.cos(a), 0, math.sin(a)]) ; s1 = s * W(z) * (.8 + .3 * ((j * 7) % 3) / 2); frond(green, [c, c + o * s1 * .38 + [0, s1 * .30, 0], c + o * s1 * .78 + [0, s1 * .30, 0], c + o * s1 * 1.08 + [0, s1 * .02, 0]], s1 * .34, s1 * .105, 11, .62, k * 10 + j, (0, 1, 0), .010, 1)
    for k, (x, y, z, r, n, s) in enumerate([(130, 560, 4.2, 130, 50, 90), (330, 540, 4.9, 110, 46, 72), (20, 400, 4.6, 130, 30, 100), (430, 560, 5.3, 75, 34, 52), (230, 380, 5.2, 90, 30, 70)]):
        bush(green, at(x, y, z), r * W(z), n, s * W(z), k + 40, light=.72)
    # ---- the two flowering bushes in the corners
    for k, (x, y, z, r, n, s, l) in enumerate([(105, 690, 2.55, 165, 62, 112, .95), (60, 560, 2.8, 115, 30, 110, .85), (240, 620, 2.9, 80, 26, 88, .9), (40, 800, 2.3, 95, 30, 92, .9), (1475, 775, 2.35, 125, 50, 100, .95), (1530, 640, 2.7, 105, 34, 98, .85), (1420, 850, 2.15, 55, 14, 74, .9)]):
        bush(green, at(x, y, z), r * W(z), n, s * W(z), k + 60, light=l)
    PINK, WHITE = ((.99, .40, .48), (.66, .04, .18)), ((1.0, .98, .93), (1.0, .70, .10))
    for x, y, z, r, c, k in ((212, 592, 2.25, 84, PINK, 1), (1455, 738, 2.02, 84, PINK, 4), (76, 696, 2.1, 47, WHITE, 2), (22, 634, 2.15, 40, WHITE, 3)):
        p = at(x, y, z); pink = c is PINK; flower(paint, p, r * W(z), unit(unit(EYE3 - p) + [.0, .28, 0] + np.array([R[0], 0, R[1]]) * (.25 if x < 700 else -.25)), c, 5, .56 if pink else .50, (.98, .78, .20), pink, k * 1.3, .07 if pink else .02)
    # ---- shells on the sand
    flat = lambda x, y: spot(x, y)
    for x, y, r, dx, tall, k in ((125, 925, 84, 1.0, 1.15, 1), (1352, 965, 60, 1.0, 1.9, 2), (262, 826, 42, 1.0, 1.9, 3), (1262, 826, 30, -1.0, 1.5, 4), (1462, 996, 13, 1.0, 1.5, 5), (60, 984, 17, 1.0, 1.4, 6)):
        p, z = flat(x, y); s = r * W(z); d = unit(np.array([R[0], 0, R[1]]) * dx + np.array([F[0], 0, F[1]]) * -.25 + [0, -.10, 0]); conch(paint, p + [0, s * .62, 0], s, d, (0, 1, 0), 3.6 if k == 1 else 4.6, tall, k)
    for x, y, r, k in ((312, 966, 56, 0), (1246, 940, 46, 1)):
        p, z = flat(x, y); scallop(paint, p + [0, .006, 0], r * W(z), unit([-F[0] + R[0] * .3, 0, -F[1] + R[1] * .3]), (0, 1, 0))
    wood()
    # ---- rocks in the surf
    for k, (x, y, a, b) in enumerate(((372, 660, 92, 52), (470, 636, 62, 40), (530, 640, 48, 34), (600, 630, 30, 11), (300, 640, 70, 62), (1350, 696, 105, 56), (1235, 694, 52, 26), (1300, 700, 30, 12), (1440, 690, 70, 46))):
        p, z = flat(x, y); z = min(z, 9.0); q = at(x, y, z); g = float(ground(q[0], q[2])); rx, ry = a * W(z), b * W(z) * 1.25; stone(rock, [q[0], max(g, 0) + ry * .22, q[2]], (rx, ry, rx * .8), k + 3, 2, .13, 6, moss=.25)
    for n, q in (("green", green), ("paint", paint), ("rock", rock)):
        print(n, q.tris(), "triangles")
    paint.c = [np.clip(c, 0, 1) for c in paint.c]
    save_meshes("strand", {"groen": green, "verf": paint, "rots": rock})
    print({"eye": EYE3.round(3).tolist(), "aim": (EYE3 + np.array([F[0], (HORIZON - .5) * 2 * T_, F[1]]) * 40).round(3).tolist(), "sun": SUN3.round(4).tolist()})


if __name__ == "__main__":
    atlas(); build()

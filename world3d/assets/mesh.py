"""A small mesh kit: tubes, cards, boards, stones. Every vertex: position, normal, uv, colour.
Colour channels: r = ambient light reaching it (0..1), g = how far wind moves it, b = spare (variation / tint mask), a = sunlight share."""
import json
import math

import numpy as np

from common import WORK, noise


class Mesh:
    def __init__(self):
        self.p, self.n, self.t, self.c, self.i, self.k = [], [], [], [], [], 0

    def add(self, p, n, t, c, i):
        p = np.asarray(p, np.float32).reshape(-1, 3); m = len(p)
        self.p.append(p); self.n.append(np.broadcast_to(np.asarray(n, np.float32), (m, 3)))
        self.t.append(np.broadcast_to(np.asarray(t, np.float32), (m, 2)))
        self.c.append(np.broadcast_to(np.asarray(c, np.float32), (m, 4)))
        self.i.append(np.asarray(i, np.int64).reshape(-1, 3) + self.k); self.k += m

    def arrays(self):
        return [np.concatenate(v) for v in (self.p, self.n, self.t, self.c, self.i)]

    def merge(self, o, M=None, off=(0, 0, 0), s=1.0):
        if not o.p:
            return
        p, n, t, c, i = o.arrays()
        if M is not None:
            p, n = p @ np.asarray(M).T, n @ np.asarray(M).T
        self.add(p * s + np.asarray(off), n, t, c, i)

    def tris(self):
        return sum(len(i) for i in self.i)


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def basis(d, up=(0, 1, 0)):
    """columns: side, up, forward = d"""
    d = unit(d); s = np.cross(up, d)
    if np.linalg.norm(s) < 1e-4:
        s = np.cross((1, 0, .01), d)
    s = unit(s)
    return np.stack([s, np.cross(d, s), d], 1)


def tube(m, pts, r, seg=8, col=(1, 0, 0, 1), vscale=1.0, urep=1.0, cap=False, lump=0.0, colf=None):
    pts = np.asarray(pts, float); n = len(pts)
    r = np.broadcast_to(np.asarray(r, float), (n,))
    T = unit(np.gradient(pts, axis=0))
    u = basis(T[0])[:, 0]
    rings, nor, uv = [], [], []
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    a = np.arange(seg + 1) / seg * 2 * np.pi
    for i in range(n):
        u = unit(u - T[i] * (u @ T[i])); v = np.cross(T[i], u)
        d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
        k = 1 + lump * np.array([noise(np.array([math.cos(q) * 1.7 + 5]), np.array([math.sin(q) * 1.7 + L[i] * .5]))[0] for q in a]) if lump else 1
        rings.append(pts[i] + d * (r[i] * np.reshape(k, (-1, 1)) if lump else r[i])); nor.append(d); uv.append(np.stack([a / (2 * np.pi) * urep, np.full(seg + 1, L[i] * vscale)], 1))
    idx = [(i * (seg + 1) + j, i * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j) for i in range(n - 1) for j in range(seg)] + \
          [(i * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j) for i in range(n - 1) for j in range(seg)]
    P = np.concatenate(rings)
    m.add(P, np.concatenate(nor), np.concatenate(uv), col if colf is None else colf(P), idx)
    if cap:
        for e, s in ((0, -1), (n - 1, 1)):
            ring = rings[e][:-1]
            tri = [(0, j + 1, (j + 1) % seg + 1) if s > 0 else (0, (j + 1) % seg + 1, j + 1) for j in range(seg)]
            m.add(np.vstack([pts[e][None], ring]), T[e] * s, np.vstack([[.5, .5], .5 + .1 * np.stack([np.cos(a[:-1]), np.sin(a[:-1])], 1)]), col if colf is None else colf(np.vstack([pts[e][None], ring])), tri)


CELL = {"leafA": (0, 0), "leafB": (1, 0), "fir": (2, 0), "palm": (3, 0), "fern": (0, 1), "fine": (1, 1), "flower": (2, 1), "tuft": (3, 1)}


def cuv(cell, u, v):
    c, r = CELL[cell]
    e = 0.012
    return np.stack([(c + e + (1 - 2 * e) * np.asarray(u)) / 4, (r + e + (1 - 2 * e) * np.asarray(v)) / 2], -1)


def card(m, c, d, size, cell, roll, nrm, ao, wind=1.0, tint=0.5, sun=1.0):
    """a square spray facing d; the normals come from the crown, not the card, so a crown is lit as one rounded mass"""
    B = basis(d); cr, sr = math.cos(roll), math.sin(roll)
    u, v = B[:, 0] * cr + B[:, 1] * sr, -B[:, 0] * sr + B[:, 1] * cr
    q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * size / 2
    P = c + q[:, :1] * u + q[:, 1:] * v
    N = np.stack([nrm(p) for p in P])
    m.add(P, N, cuv(cell, [0, 1, 1, 0], [1, 1, 0, 0]), [(ao(p), wind, tint, sun) for p in P], [(0, 1, 2), (0, 2, 3)])


_ICO = {}


def ico(sub):
    if sub in _ICO:
        return _ICO[sub]
    t = (1 + 5 ** .5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [tuple(unit(v)) for v in V]
    for _ in range(sub):
        mid, G = {}, []
        def mp(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                V.append(tuple(unit((np.array(V[a]) + np.array(V[b])) / 2))); mid[k] = len(V) - 1
            return mid[k]
        for a, b, c in F:
            x, y, z = mp(a, b), mp(b, c), mp(c, a)
            G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    _ICO[sub] = (np.array(V), np.array(F))
    return _ICO[sub]


def normals(P, F):
    n = np.zeros_like(P)
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    for k in range(3):
        np.add.at(n, F[:, k], fn)
    return unit(n)


def box(m, c, size, M=np.eye(3), bevel=0.02, col=(1, 0, 0, 1), uvs=1.0, seed=0):
    """a board with real chamfers; the grain runs along the longest side"""
    s = np.asarray(size, float) / 2; b = min(bevel, s.min() * .45)
    M = np.asarray(M, float); c = np.asarray(c, float)
    ax = int(np.argmax(s)); off = (seed * .377) % 1, (seed * .713) % 1
    P, N, T, I, k = [], [], [], [], 0
    corner = {}
    for a in range(3):
        o = [x for x in range(3) if x != a]
        for sg in (-1, 1):
            q = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3); p[a] = sg * s[a]; p[o[0]] = u * (s[o[0]] - b); p[o[1]] = v * (s[o[1]] - b)
                n = np.zeros(3); n[a] = sg
                corner[(a, sg, u, v)] = k + len(q)
                q.append(p); N.append(n)
                l = ax if ax != a else o[0]; w = [x for x in range(3) if x not in (a, l)][0]
                T.append(((p[w] * uvs + off[0]), (p[l] * uvs * .5 + off[1])))
            P += q
            flip = (sg > 0) == (a != 1)
            I += [(k, k + 1, k + 2), (k, k + 2, k + 3)] if flip else [(k, k + 2, k + 1), (k, k + 3, k + 2)]
            k += 4
    def cid(a, sg, sgn):
        o = [x for x in range(3) if x != a]
        return corner[(a, sg, sgn[o[0]], sgn[o[1]])]
    P = np.array(P)
    def face(ids, out):
        for t in ([ids[0], ids[1], ids[2]], [ids[0], ids[2], ids[3]]) if len(ids) == 4 else ([ids[0], ids[1], ids[2]],):
            n = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
            I.append(tuple(t) if n @ out > 0 else (t[0], t[2], t[1]))
    for a in range(3):
        for b2 in range(a + 1, 3):
            e = 3 - a - b2
            for sa in (-1, 1):
                for sb in (-1, 1):
                    f = lambda se: {a: sa, b2: sb, e: se}
                    out = np.zeros(3); out[a] = sa; out[b2] = sb
                    face([cid(a, sa, f(-1)), cid(a, sa, f(1)), cid(b2, sb, f(1)), cid(b2, sb, f(-1))], out)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                f = {0: sx, 1: sy, 2: sz}
                face([cid(0, sx, f), cid(1, sy, f), cid(2, sz, f)], np.array([sx, sy, sz], float))
    m.add(P @ M.T + c, np.array(N) @ M.T, T, col, I)


def beam(m, a, b, w, h=None, **kw):
    a, b = np.asarray(a, float), np.asarray(b, float)
    B = basis(b - a)
    box(m, (a + b) / 2, (w, h or w, np.linalg.norm(b - a)), B, **kw)


def stone(m, c, size, seed=0, sub=2, rough=.16, cuts=7, flat=1.0, M=np.eye(3), moss=0.0, sink=.25):
    """a boulder: a sphere cut by random planes, then worn and pitted"""
    rng = np.random.default_rng(seed)
    V, F = ico(sub)
    d = V.copy(); r = np.ones(len(V))
    for _ in range(cuts):
        n = unit(rng.normal(size=3)); h = rng.uniform(.62, .9)
        k = d @ n
        r = np.where(k > 1e-3, np.minimum(r, h / np.maximum(k, 1e-3)), r)
    r = r * .8 + .2 * np.sort(r)[len(r) // 2]
    r *= 1 + rough * 1.5 * noise(d[:, 0] * 1.6 + seed, d[:, 1] * 1.6 + d[:, 2] * 1.3) + rough * .6 * noise(d[:, 0] * 4 + seed, d[:, 2] * 4 + d[:, 1] * 3, 3)
    P = d * r[:, None] * np.asarray(size, float)
    P = P @ np.asarray(M).T
    N = normals(P, F)
    h = P[:, 1] / max(1e-6, P[:, 1].max())
    ao = np.clip(.52 + .48 * (h + sink) / (1 + sink), .25, 1) * np.clip(.7 + .3 * N[:, 1], .3, 1)
    mo = np.clip((N[:, 1] - .35) * 1.7 + .6 * noise(P[:, 0] * 2.1 + seed, P[:, 2] * 2.1), 0, 1) * moss
    m.add(P + np.asarray(c), N, P[:, [0, 2]], np.stack([ao, 0 * ao, mo, ao * 0 + 1], 1), F)


def save_meshes(name, meshes):
    """raw arrays plus an index; pack.mjs turns them into quantised, meshopt-compressed GLB"""
    blob, meta, off = [], {}, 0
    for k, m in meshes.items():
        arr = m.arrays() if isinstance(m, Mesh) else m
        e = {}
        for nm, a, ty in zip(("p", "n", "t", "c", "i"), arr, (np.float32, np.float32, np.float32, np.float32, np.uint32)):
            a = np.ascontiguousarray(a, ty); b = a.tobytes()
            e[nm] = [off, int(a.size)]; off += len(b); blob.append(b)
        meta[k] = e
        print(f"  {k}: {len(arr[0])} verts, {len(arr[4])} tris")
    (WORK / f"{name}.bin").write_bytes(b"".join(blob))
    (WORK / f"{name}.json").write_text(json.dumps(meta))

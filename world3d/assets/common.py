"""Shared projection, noise and raster helpers for the SOUL world.

The painted map is an oblique view, not a plan. `px2w` inverts that view: a map pixel plus a height gives the one
world point that is drawn at that pixel. Everything in the world is placed with it, so the real geometry lands on
its own painting when seen from HERO. (The px2w idea comes from blueprintEAI film.py, MIT; there the input was a plan.)

World axes: x east, y up, z south. 1 unit is roughly 2.5 m. Map pixels are references/world-map.jpg, 1536 x 1024.
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = ROOT / "world3d" / ".work"
WORK.mkdir(exist_ok=True)

HERO = {"pos": [0.0, 100.0, 128.0], "pitch": 38.0, "vfov": 35.0, "aspect": 1.5}
_P = math.radians(HERO["pitch"])
_TV = math.tan(math.radians(HERO["vfov"] / 2))
_FWD = np.array([0.0, -math.sin(_P), -math.cos(_P)])
_UP = np.array([0.0, math.cos(_P), -math.sin(_P)])
_POS = np.array(HERO["pos"])


def px2w(px, py, h=0.0):
    nx = (np.asarray(px, float) - 768) / 768 * _TV * HERO["aspect"]
    ny = (512 - np.asarray(py, float)) / 512 * _TV
    dx, dy, dz = nx, _FWD[1] + ny * _UP[1], _FWD[2] + ny * _UP[2]
    t = (h - _POS[1]) / dy
    return _POS[0] + dx * t, _POS[2] + dz * t


def w2px(x, y, z):
    rel = np.stack([np.asarray(x, float) - _POS[0], np.asarray(y, float) - _POS[1], np.asarray(z, float) - _POS[2]])
    d = rel[1] * _FWD[1] + rel[2] * _FWD[2]
    u = rel[1] * _UP[1] + rel[2] * _UP[2]
    return 768 + rel[0] / d / (_TV * HERO["aspect"]) * 768, 512 - u / d / _TV * 512


SUN_AZ, SUN_EL = math.radians(62), math.radians(41)  # azimuth from north towards east
SUN = np.array([math.sin(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL), -math.cos(SUN_AZ) * math.cos(SUN_EL)])

# the raster every terrain layer lives on
X0, X1, Z0, Z1, N = -150.0, 150.0, -165.0, 85.0, 2048
DX, DZ = (X1 - X0) / N, (Z1 - Z0) / N


def grid(n=N):
    xs = X0 + (np.arange(n) + 0.5) * (X1 - X0) / n
    zs = Z0 + (np.arange(n) + 0.5) * (Z1 - Z0) / n
    return np.meshgrid(xs.astype(np.float32), zs.astype(np.float32))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


_rng = np.random.default_rng(4711)
_ang = _rng.random((256, 256)).astype(np.float32) * 2 * np.pi
_GX, _GY = np.cos(_ang), np.sin(_ang)


def noise(x, y, seed=0):
    """gradient noise, about -0.7..0.7"""
    x = x + seed * 17.31
    y = y - seed * 9.73
    xf, yf = np.floor(x), np.floor(y)
    xi, yi = xf.astype(np.int32), yf.astype(np.int32)
    fx, fy = (x - xf).astype(np.float32), (y - yf).astype(np.float32)
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    x0, x1, y0, y1 = xi & 255, (xi + 1) & 255, yi & 255, (yi + 1) & 255
    a = _GX[y0, x0] * fx + _GY[y0, x0] * fy
    b = _GX[y0, x1] * (fx - 1) + _GY[y0, x1] * fy
    c = _GX[y1, x0] * fx + _GY[y1, x0] * (fy - 1)
    d = _GX[y1, x1] * (fx - 1) + _GY[y1, x1] * (fy - 1)
    return mix(mix(a, b, u), mix(c, d, u), v)


def fbm(x, y, f, octaves=5, gain=0.5, seed=0):
    s, a, t = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * noise(x * f, y * f, seed + o * 3.1)
        t += a
        a *= gain
        f *= 2.03
    return s / t * 1.6


def ridged(x, y, f, octaves=6, gain=0.5, seed=0):
    """sharp crests, 0..1; each octave is strongest on the crests of the one before"""
    s, a, t, w = 0, 1.0, 0, 1.0
    for o in range(octaves):
        r = 1 - np.abs(noise(x * f, y * f, seed + o * 5.7)) * 1.9
        r = np.clip(r, 0, 1) ** 2
        s = s + a * r * w
        w = np.clip(r * 1.6, 0, 1)
        t += a
        a *= gain
        f *= 2.07
    return s / t


def polyline_dist(X, Z, pts):
    """distance to a polyline, and the arc length (0..1) of the nearest point"""
    pts = np.asarray(pts, np.float32)
    seg = np.hypot(*(pts[1:] - pts[:-1]).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    best = np.full(X.shape, 1e9, np.float32)
    arc = np.zeros(X.shape, np.float32)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = b - a
        u = np.clip(((X - a[0]) * d[0] + (Z - a[1]) * d[1]) / max(1e-6, float(d @ d)), 0, 1)
        q = np.hypot(X - a[0] - u * d[0], Z - a[1] - u * d[1])
        m = q < best
        best[m] = q[m]
        arc[m] = (cum[i] + u * seg[i])[m]
    return best, arc / cum[-1]


def catmull(pts, n=16):
    """centripetal Catmull-Rom (after blueprintEAI film.py, MIT)"""
    P = [np.asarray(p, float) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t0 = 0.0
        t1 = t0 + max(np.linalg.norm(p1 - p0) ** 0.5, 1e-4)
        t2 = t1 + max(np.linalg.norm(p2 - p1) ** 0.5, 1e-4)
        t3 = t2 + max(np.linalg.norm(p3 - p2) ** 0.5, 1e-4)
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            a1 = p0 * ((t1 - t) / (t1 - t0)) + p1 * ((t - t0) / (t1 - t0))
            a2 = p1 * ((t2 - t) / (t2 - t1)) + p2 * ((t - t1) / (t2 - t1))
            a3 = p2 * ((t3 - t) / (t3 - t2)) + p3 * ((t - t2) / (t3 - t2))
            b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0))
            b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1))
            out.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    out.append(P[-2])
    return np.array(out)


def sample(layer, x, z):
    """bilinear lookup of a raster layer at world positions"""
    n = layer.shape[0]
    fx = np.clip((np.asarray(x) - X0) / (X1 - X0) * n - 0.5, 0, n - 1.001)
    fz = np.clip((np.asarray(z) - Z0) / (Z1 - Z0) * n - 0.5, 0, n - 1.001)
    i, j = fx.astype(int), fz.astype(int)
    u, v = fx - i, fz - j
    return (layer[j, i] * (1 - u) + layer[j, i + 1] * u) * (1 - v) + (layer[j + 1, i] * (1 - u) + layer[j + 1, i + 1] * u) * v


def save_json(name, obj):
    (WORK / name).write_text(json.dumps(obj))

"""Stoffel, high-poly sculpt as signed distance fields and displaced surfaces.

Every dimension is read from references/stoffel-reference.jpg: 1 unit = 100 px in
the front and side views, z = 0 at the paws. Work space is (x, f, z) with f =
forward; `save` converts to Blender (x, -f, z).  Usage: sculpt.py OUT.npz [voxel]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.ndimage import binary_dilation
from scipy.sparse import coo_matrix, diags
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

F = np.float32
TAU = 2 * np.pi
POOL = ThreadPoolExecutor(4)


# ---------------------------------------------------------------- primitives
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def blend(a, b, k):
    """Cubic smooth minimum: curvature stays continuous, so no crease lines."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h**3 * k / 6


def smax(a, b, k):
    return -smin(-a, -b, k)


def ell(p, c, r):
    """First-order exact ellipsoid distance."""
    q = p - np.asarray(c, F)
    r = np.asarray(r, F)
    a = np.sqrt(((q / r) ** 2).sum(-1)) + 1e-9
    b = np.sqrt(((q / r**2) ** 2).sum(-1)) + 1e-9
    return a * (a - 1) / b


def cone(p, a, b, ra, rb):
    a, b = np.asarray(a, F), np.asarray(b, F)
    d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gauss(x, s):
    return np.exp(-((x / s) ** 2))


# ---------------------------------------------------------------- head frame
# The side drawing lifts the face about 12 degrees above the front drawing.
# One neutral model sits in between.
PITCH = np.radians(-9.5)
PIVOT = np.array([0, 2.35, 2.45], F)
_c, _s = np.cos(PITCH), np.sin(PITCH)
ROT = np.array([[1, 0, 0], [0, _c, -_s], [0, _s, _c]], F)  # side pose -> neutral


def to_head(p):
    return (p - PIVOT) @ ROT + PIVOT


def from_head(p):
    return (np.asarray(p) - PIVOT) @ ROT.T + PIVOT


EYE_C = np.array([0.355, 2.705, 2.800], F)
EYE_R = 0.385
EYE_N = np.array([0.655, 0.755, 0.03], F)
EYE_N /= np.linalg.norm(EYE_N)
EYE_U = np.cross(np.array([0, 0, 1.0]), EYE_N).astype(F)
EYE_U /= np.linalg.norm(EYE_U)
if EYE_U[0] < 0:
    EYE_U = -EYE_U  # towards the outer corner
EYE_V = np.cross(EYE_N, EYE_U)
EYE_V = EYE_V * np.sign(EYE_V[2])


def eye_uvn(h):
    q = h - EYE_C
    return q @ EYE_U, q @ EYE_V, q @ EYE_N


def eye_angles(u, v, n):
    """Longitude (outwards) and latitude on the eyeball, so lids flare radially."""
    return np.arctan2(u, n), np.arctan2(v, np.hypot(u, n))


# Lid opening as (longitude, latitude) on the eyeball. The outline drawn in the front
# view and the one in the side view were both cast back onto the ball. The front view leads;
# beyond longitude 0.5 it hardly sees the ball edge-on, so the outer corner leans on the side view.
LID = np.array([(0.94, -0.15), (0.92, 0.12), (0.70, 0.375), (0.38, 0.545), (0.03, 0.634), (-0.30, 0.655), (-0.64, 0.585), (-0.87, 0.40), (-0.96, 0.06), (-0.91, -0.28), (-0.74, -0.51), (-0.42, -0.635), (0.0, -0.685), (0.45, -0.66), (0.80, -0.54), (0.95, -0.40)])
LID[:, 1] *= 1.10  # proef 2: oogopening ronder, minder wit aan de voorkant
_t = np.arctan2(LID[:, 1], LID[:, 0]) % TAU
_o = np.argsort(_t)
_t, _r = np.append(_t[_o], _t[_o][0] + TAU), np.append(np.hypot(*LID.T)[_o], np.hypot(*LID.T)[_o][0])
LID_R = CubicSpline(_t, _r, bc_type="periodic")
LID_TABLE = LID_R(np.linspace(0, TAU, 2049)).astype(F)


def eye_opening(u, v, n):
    """Approximate distance to the lid opening, measured along the eyeball."""
    a, b = eye_angles(u, v, n)
    t = (np.arctan2(b, a) % TAU) / TAU * 2048
    return (np.hypot(a, b) / np.interp(t, np.arange(2049), LID_TABLE) - 1) * 0.30


NOSTRIL = (0.129, 3.465, 2.676)
MOUTH_W = 0.375  # proef 3: mond iets smaller


def mouth_curves(x):
    t = np.abs(x) / MOUTH_W
    up = 2.418 + 0.030 * t**3.0 - 0.006 * gauss(t, 0.35)
    lo = 2.240 + 0.212 * t**2.4
    return up, lo


def mouth_dist(h):
    up, lo = mouth_curves(h[:, 0])
    d = np.maximum(h[:, 2] - up, lo - h[:, 2])
    return smax(smax(d, (np.abs(h[:, 0]) - MOUTH_W) * 0.6, 0.01), 2.86 + 0.30 * (h[:, 0] / MOUTH_W) ** 2 - h[:, 1], 0.05)


_ta = np.linspace(0, TAU, 2048, endpoint=False)
_a, _b = LID_TABLE[:-1] * np.cos(_ta), LID_TABLE[:-1] * np.sin(_ta)
_phi = np.arctan2(np.sin(_b), np.cos(_b) * np.sin(_a)) % TAU
_k = np.argsort(_phi)
BROW_PAD, BROW_RIDGE, BROW_STEP = 0.009, 0.026, 0.018  # proef 2: wenkbrauwboog dunner, minder streng
LID_PHI, LID_THETA = _phi[_k], np.arccos(np.cos(_b) * np.cos(_a))[_k]


def above_lid(u, v, n):
    """Direction around the eye (0 temple, pi / 2 top, pi nose) and angle beyond the lid edge.

    Polar around the gaze, so unlike longitude and latitude it has no pole over the eye where a brow would pinch.
    """
    phi = np.arctan2(v, u)
    return phi, np.arctan2(np.hypot(u, v), n) - np.interp(phi % TAU, LID_PHI, LID_THETA, period=TAU)


def brow(phi):
    """Strength of the brow: full over the eye, soft beside the nose and behind the eye."""
    return smoothstep(0.25, 1.45, phi) * smoothstep(2.90, 1.95, phi)


def crest(phi):
    """Distance from lid to brow crest: a round arch, highest over the inner half of the eye."""
    return 0.36 + 0.13 * gauss(phi - 1.85, 0.75)


def head_sdf(h):
    h = h.copy()
    h[:, 0] = np.abs(h[:, 0])
    d = ell(h, (0, 2.39, 2.550), (0.830, 0.915, 0.812))
    d = blend(d, ell(h, (0.43, 2.66, 2.31), (0.41, 0.50, 0.41)), 0.42)
    d = blend(d, ell(h, (0, 2.72, 2.23), (0.62, 0.56, 0.315)), 0.38)
    d = blend(d, ell(h, (0, 3.04, 2.625), (0.350, 0.435, 0.245)), 0.36)
    blunt = ((np.abs(h - np.array([0, 3.17, 2.605], F)) / np.array([0.300, 0.305, 0.275], F)) ** 2.7).sum(1) ** (1 / 2.7)
    d = blend(d, (blunt - 1) * 0.285, 0.26)  # a full snout with an upright front
    d = blend(d, ell(h, (0, 2.97, 2.24), (0.41, 0.45, 0.205)), 0.28)
    # brow ridge: a tapering arc above the lids
    u, v, n = eye_uvn(h)
    rho = np.sqrt(u * u + v * v + n * n)
    a, b = eye_angles(u, v, n)
    edge = eye_opening(u, v, n)
    d = blend(d, rho - (EYE_R + 0.032), 0.25)
    # lid roll, fold and brow run parallel to the opening as soft relief
    phi, gap = above_lid(u, v, n)
    close = smoothstep(EYE_R + 0.60, EYE_R + 0.15, rho)
    bw = brow(phi) * close
    lift = smoothstep(1.45, 2.40, phi)  # the inner end stays high, which keeps the look open and friendly
    pad = smoothstep(0.0, 1.3, phi) * smoothstep(3.00, 2.30, phi) * close
    d = d - BROW_PAD * (1 + 0.5 * lift) * gauss(gap - 0.30, 0.16) * pad - BROW_RIDGE * gauss(gap - crest(phi), 0.17) * bw
    d = d + BROW_STEP * gauss(gap - crest(phi) - 0.42, 0.15) * bw  # the hollow that sets the brow apart from the skull
    under = smoothstep(2.4, 3.1, phi % TAU) * smoothstep(4.6, 3.9, phi % TAU) * close
    d = d - 0.022 * gauss(gap - 0.42, 0.17) * under  # no hollow between eye and snout
    arch = smoothstep(-0.20, 0.45, phi) * smoothstep(2.40, 1.60, phi) * close
    d = d + 0.024 * gauss(gap - 0.150, 0.048) * arch  # fold
    d = d - 0.014 * gauss(gap - 0.070, 0.050) * arch  # rolled lid
    low = smoothstep(0.05, -0.35, b) * smoothstep(EYE_R + 0.3, EYE_R + 0.1, rho)
    d = d - 0.008 * gauss(edge - 0.030, 0.022) * low + 0.007 * gauss(edge - 0.085, 0.030) * low
    # cavity for the eyeball and the opening through the lids
    d = smax(d, -(np.sqrt(u * u + v * v + n * n) - EYE_R + 0.004), 0.004)
    flare = smax(edge + 0.02 - 0.16 * (rho - EYE_R - 0.05), EYE_R + 0.06 - rho, 0.06)
    flare = smax(flare, rho - EYE_R - 0.27 + 0.9 * np.maximum(0.30 - h[:, 0], 0), 0.12)
    d = smax(d, -flare, 0.10)
    d = smax(d, -smax(edge, rho - EYE_R - 0.16, 0.03), 0.016)
    # mouth, lower lip roll, cheek dimple and nostrils
    up, lo = mouth_curves(h[:, 0])
    d = smax(d, -mouth_dist(h), 0.022)
    fr = smoothstep(2.75, 3.05, h[:, 1])
    dim = np.linalg.norm(h - np.array([0.395, 3.02, 2.50], F), axis=1)
    d = d + 0.008 * gauss(dim, 0.085)
    groove = np.linalg.norm((h - np.array([0.375, 3.04, 2.60], F)) / np.array([1, 1, 1.3], F), axis=1)
    d = d - 0.040 * gauss(groove, 0.13) * smoothstep(0.06, 0.20, eye_opening(*eye_uvn(h)))  # the snout runs into the cheek without a groove
    # the smile lifts a soft cheek and ends in a short fold, not in a cut
    d = d - 0.024 * gauss(np.linalg.norm((h - np.array([0.54, 2.95, 2.41], F)) / np.array([1.2, 1, 0.9], F), axis=1), 0.19)
    w1 = np.stack([h[:, 0] - 0.402, h[:, 2] - 2.458], 1) @ np.array([0.80, 0.60], F)
    w2 = np.hypot(h[:, 0] - 0.402 - 0.80 * np.clip(w1, 0, 0.065), h[:, 2] - 2.458 - 0.60 * np.clip(w1, 0, 0.065))
    d = d + 0.017 * gauss(w2, 0.028) * smoothstep(2.7, 2.9, h[:, 1])
    d = d - 0.026 * gauss(h[:, 2] - up - 0.055, 0.050) * (1 - smoothstep(0.7, 1.0, h[:, 0] / MOUTH_W)) * fr
    lip = gauss(h[:, 2] - lo + 0.045, 0.04) * (1 - smoothstep(0.75, 1.0, h[:, 0] / MOUTH_W))
    d = d - 0.026 * lip * fr
    d = d + 0.018 * gauss(h[:, 2] - lo + 0.135, 0.05) * gauss(h[:, 0], 0.24) * fr
    nos = ell(h, NOSTRIL, (0.019, 0.06, 0.025))
    d = smax(d, -nos, 0.022)
    d = d - 0.010 * gauss(np.linalg.norm(h - np.array([NOSTRIL[0], 3.45, 2.665], F), axis=1), 0.085)
    return d


FEET = {
    # name: (foot centre, hip, hip radius, ankle, ankle radius, yaw of toes)
    "voor": ((0.91, 1.65, 0.235), (0.56, 1.24, 1.20), 0.42, (0.91, 1.58, 0.45), 0.405, 7),
    "achter": ((0.84, -0.96, 0.235), (0.66, -0.90, 0.94), 0.39, (0.815, -0.98, 0.45), 0.385, 36),
}
TOES = []
for _n, (_f, _h, _rh, _a, _ra, _yaw) in FEET.items():
    for _k in (-1, 0, 1):
        _t = np.radians(_yaw + 36 * _k)
        _r = (0.102, 0.112, 0.130) if _k else (0.120, 0.118, 0.140)
        _R = 0.395 if _k else 0.405
        TOES.append((_n, _k, (_f[0] + _R * np.sin(_t) * 0.96, _f[1] + _R * np.cos(_t), 0.118 if _k else 0.126), _r, _t))


def toe_local(p, c, t):
    q = p - np.asarray(c, F)
    s, co = np.sin(t), np.cos(t)
    return np.stack([q[:, 0] * co - q[:, 1] * s, q[:, 0] * s + q[:, 1] * co, q[:, 2]], 1).astype(F)


def toe_rim(p):
    """Distance to the edge where skin meets a nail."""
    d = np.full(len(p), 9.0, F)
    for side in (1, -1):
        for name, k, c, r, t in TOES:
            q = toe_local(p * np.array([side, 1, 1], F), c, t)
            e = ell(q, (0, 0.005, 0), (r[0] + 0.003, r[1] + 0.012, r[2] + 0.003))
            d = np.minimum(d, np.abs(e))
    return d


def legs_sdf(p):
    d = np.full(len(p), 9.0, F)
    for name, (f, hip, rh, an, ra, yaw) in FEET.items():
        leg = cone(p, hip, an, rh, ra)
        if name == "voor":  # the arm bows outwards below the shoulder
            leg = smin(leg, cone(p, hip, (0.84, 1.48, 0.90), rh, 0.405), 0.08)
            leg = smin(leg, cone(p, (0.84, 1.48, 0.90), an, 0.405, ra), 0.08)
        foot = ell(p, f, (0.445, 0.455, 0.30))
        g = smin(leg, foot, 0.10)
        # heavy skin fold above the foot, as in the paw detail
        ring = np.hypot(p[:, 0] - an[0], p[:, 1] - an[1])
        wob = 0.02 * np.sin(5 * np.arctan2(p[:, 0] - an[0], p[:, 1] - an[1]) + 1.3)
        fold = lambda z0, s, a: a * gauss(p[:, 2] - z0 - wob, s) * (ring > 0.2)
        g = g + fold(0.395, 0.018, 0.013) - fold(0.445, 0.040, 0.011) + fold(0.490, 0.016, 0.004)
        d = np.minimum(d, g)
    for name, k, c, r, t in TOES:
        q = toe_local(p, c, t)
        lump = ell(q, (0, -0.07, 0.022), (r[0] + 0.044, 0.165, r[2] + 0.036))
        d = smin(d, lump, 0.085)
        d = smax(d, -ell(q, (0, 0.005, 0), (r[0] + 0.003, r[1] + 0.012, r[2] + 0.003)), 0.022)
    return d


NECK = ((0, 2.34, 1.98), (0, 1.25, 1.12), 0.41, 0.405)


def body_sdf(p):
    """Head, neck, trunk, limbs and tail as one continuous skin."""
    q = p.copy()
    q[:, 0] = np.abs(q[:, 0])
    neck = cone(q, *NECK)
    trunk = ell(q, (0, 0.0, 1.22), (1.12, 1.55, 0.50))
    d = smin(trunk, legs_sdf(q), 0.12)
    tail = cone(q * np.array([0.92, 1, 1], F), (0, -1.48, 0.86), (0, -2.02, 0.58), 0.245, 0.022)
    d = smin(d, tail, 0.10)
    # loose collar around the neck opening
    a = np.array([0, 1.58, 1.44], F)
    ax = np.array([0, 0.72, 0.69], F)
    w = (q - a) @ ax
    rad = np.linalg.norm(q - a - w[:, None] * ax, axis=1)
    collar = np.hypot(rad - 0.455, (w - 0.03) * 0.8) - 0.080
    collar = collar + 0.25 * smoothstep(0.50, 0.34, q[:, 0]) * smoothstep(1.45, 1.65, q[:, 1])  # the neck plate lies here
    d = smin(d, collar, 0.07)
    d = smin(d, neck, 0.05)
    d = smin(d, head_sdf(to_head(q)), 0.13)
    return smax(d, -p[:, 2] + 0.004, 0.05)


def plastron_sdf(p):
    x = np.abs(p[:, 0])
    up = smoothstep(1.02, 1.50, p[:, 2]) * (p[:, 1] > 0.9)
    d = ell(p * np.stack([1 + 0.45 * up, 0 * up + 1, 0 * up + 1], 1).astype(F), (0, 0.16, 1.02), (1.06, 1.91, 0.720))
    top = p[:, 2] - (1.47 + 0.45 * np.clip(1.98 - p[:, 1], 0, 0.45) + 0.45 * x**2)
    top = np.where(p[:, 1] > 1.0, top, p[:, 2] - 1.35)
    d = smax(d, top * 0.85, 0.07)
    # the uppermost pair of plates lies over the base of the neck
    plate = smax(cone(p, *NECK) - 0.078, x - 0.46 + 0.10 * (p[:, 2] - 1.2), 0.05)
    plate = smax(plate, p[:, 2] - 1.335 - 0.35 * x**2, 0.05)
    plate = smax(plate, 1.45 - p[:, 1], 0.05)
    return smin(d, plate, 0.06)


def plastron_seams(p):
    """Distance in surface units to the nearest groove between belly plates."""
    x = np.abs(p[:, 0])
    fh = np.clip((p[:, 1] - 0.16) / 1.91, -1, 1)
    front = np.arctan2((1.10 - p[:, 2]) / 0.68, fh) - 0.10 * x**2
    phi = front + (np.arccos(fh) - front) * smoothstep(0.55, 0.95, np.arccos(fh))
    d = x.copy()
    for s in (-0.10, 0.37, 0.80, 1.20, 1.62, 2.06, 2.55):
        scale = 0.70 + 1.15 * np.abs(np.sin(np.clip(phi, 0, np.pi)))
        d = np.minimum(d, np.abs(phi - s) * scale)
    edge = np.abs(x - 0.735 * np.sqrt(np.clip(1 - ((p[:, 1] - 0.13) / 1.9) ** 2, 0.02, 1)))
    return np.minimum(d, np.where(phi > 1.0, edge, 9))


# ---------------------------------------------------------------- meshing
def evaluate(fn, p, chunk=200_000):
    return np.concatenate(list(POOL.map(fn, [p[i : i + chunk] for i in range(0, len(p), chunk)])))


def polygonise(fn, lo, hi, vox):
    """Marching cubes over a sparse band, then project vertices on the surface."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    B = 8
    nb = np.ceil((hi - lo) / (vox * B)).astype(int)
    c = np.stack(np.meshgrid(*[np.arange(n) for n in nb], indexing="ij"), -1).reshape(-1, 3)
    d = evaluate(fn, (lo + (c + 0.5) * B * vox).astype(F))
    act = (np.abs(d) < B * vox * 1.9).reshape(nb)
    vol = np.repeat(np.repeat(np.repeat(d.reshape(nb).astype(F), B, 0), B, 1), B, 2)
    vol = np.where(np.abs(vol) < 1e-3, 1e-3, vol)
    act = binary_dilation(act)
    full = np.repeat(np.repeat(np.repeat(act, B, 0), B, 1), B, 2)
    idx = np.argwhere(full)
    vol[full] = evaluate(fn, (lo + idx * vox).astype(F))
    v, f, _, _ = marching_cubes(vol, 0.0)
    v = (lo + v * vox).astype(F)
    for _ in range(2):
        n, d = gradient(fn, v, vox)
        v = v - n * np.clip(d, -vox, vox)[:, None]
    return v, f  # skimage winds outwards for a field that is negative inside


def gradient(fn, v, e):
    d = evaluate(fn, v)
    g = np.stack([evaluate(fn, v + np.eye(3, dtype=F)[i] * e) - evaluate(fn, v - np.eye(3, dtype=F)[i] * e) for i in range(3)], 1)
    return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9), d


def refine(v, f, mask):
    """Split only the triangles that touch `mask` into four, and close the seam with the rest."""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    key, first, inv = np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_index=True, return_inverse=True)
    inv = inv.reshape(3, -1).T
    cut = np.zeros(len(key), bool)
    cut[inv[mask[f].any(1)]] = True
    idx = np.full(len(key), -1)
    idx[cut] = len(v) + np.arange(cut.sum())
    new = v[e[first[cut]]].mean(1)
    m = idx[inv]
    k = (m >= 0).sum(1)
    out = [f[k == 0]]
    a, b = f[k == 3], m[k == 3]
    out += [np.c_[a[:, 0], b[:, 0], b[:, 2]], np.c_[b[:, 0], a[:, 1], b[:, 1]], np.c_[b[:, 2], b[:, 1], a[:, 2]], b]
    for i in range(3):
        r = [i, (i + 1) % 3, (i + 2) % 3]
        s1 = (k == 1) & (m[:, i] >= 0)
        a, b = f[s1][:, r], m[s1][:, r]
        out += [np.c_[a[:, 0], b[:, 0], a[:, 2]], np.c_[b[:, 0], a[:, 1], a[:, 2]]]
        s2 = (k == 2) & (m[:, i] < 0)
        a, b = f[s2][:, r], m[s2][:, r]
        out += [np.c_[a[:, 0], a[:, 1], b[:, 1]], np.c_[a[:, 0], b[:, 1], b[:, 2]], np.c_[b[:, 2], b[:, 1], a[:, 2]]]
    return np.concatenate([v, new]).astype(F), np.concatenate(out).astype(f.dtype)


def untangle(v, f, n):
    """Relax the few slivers that meshing left folded against the surface normal."""
    for _ in range(12):
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-20
        k = (fn * n[f[:, 0]]).sum(1)
        bad = k * np.sign(np.median(k)) < 0.35
        m = np.zeros(len(v), bool)
        m[f[bad]] = True
        g = f[m[f].any(1)]
        if not len(g):
            break
        i, j = g[:, [0, 1, 2]].ravel(), g[:, [1, 2, 0]].ravel()
        c = np.bincount(i, minlength=len(v)) + np.bincount(j, minlength=len(v)) + 1e-9
        a = np.stack([(np.bincount(i, v[j, x], len(v)) + np.bincount(j, v[i, x], len(v))) / c for x in range(3)], 1)
        v = np.where(m[:, None], a, v).astype(F)
    return v


def brush(v, f, weight, radius, vox):
    """Masked smooth brush: diffuses the surface over `radius`, like a sculpting tool."""
    ids = np.flatnonzero(weight > 1e-3)
    pos = np.full(len(v), -1)
    pos[ids] = np.arange(len(ids))
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e = e[(pos[e] >= 0).all(1)]
    a, b = pos[e].T
    A = coo_matrix((np.ones(2 * len(a), F), (np.r_[a, b], np.r_[b, a])), shape=(len(ids),) * 2).tocsr()
    A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)).astype(F) @ A
    w, x = weight[ids, None].astype(F), v[ids]
    for _ in range(int(0.9 * (radius / vox) ** 2)):
        x = x + w * (A @ x - x)
    v = v.copy()
    v[ids] = x
    return v


def blue_seeds(v, size, rng, n=60000):
    """Blue-noise seeds on the surface with a position dependent spacing."""
    idx = rng.permutation(len(v))[:n]
    p, s = v[idx], size[idx]
    tree = cKDTree(p)
    alive = np.ones(len(p), bool)
    for i in range(len(p)):
        if alive[i]:
            nb = tree.query_ball_point(p[i], s[i])
            alive[nb] = False
            alive[i] = True
    keep = alive
    return p[keep]


def cells(v, seeds):
    """Distance to the closest cell border and the id of the cell."""
    dist, i = cKDTree(seeds).query(v, k=3, workers=4)
    a = seeds[i[:, 0]]
    out = np.full(len(v), 9.0)
    for k in (1, 2):
        b = seeds[i[:, k]]
        out = np.minimum(out, (dist[:, k] ** 2 - dist[:, 0] ** 2) / (2 * np.linalg.norm(a - b, axis=1) + 1e-9))
    return out.astype(F), i[:, 0]


def noise3(p, freq, seed=0):
    """Smooth value noise; enough for organic variation."""
    rng = np.random.default_rng(seed)
    T = rng.random((32, 32, 32)).astype(F)
    q = p * freq + 100
    i = np.floor(q).astype(int)
    t = q - i
    t = t * t * (3 - 2 * t)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0]) * (t[:, 1] if dy else 1 - t[:, 1]) * (t[:, 2] if dz else 1 - t[:, 2])
                out = out + w * T[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out * 2 - 1


# ---------------------------------------------------------------- colour
def hexc(s):
    return np.array([int(s[i : i + 2], 16) for i in (0, 2, 4)], F) / 255


def mix(a, b, t):
    t = np.asarray(t, F)[:, None]
    return a * (1 - t) + b * t


PAL = dict(
    plooi=hexc("9a7d08"), gloed=hexc("f2b418"),
    groen=hexc("a8c408"), donker=hexc("7fa002"), net=hexc("b5c916"), geel=hexc("e8c40c"),  # proef 3: kop/poten groener, snuit goudgeel
    wang=hexc("f06a18"), wenk=hexc("a9c40f"), keel=hexc("e9c112"), mond=hexc("5a2418"),  # proef 3: wangblos sterker, mond minder zwart
    lijn=hexc("3a1c0c"), neus=hexc("6b3408"), buik=hexc("f3a90e"), naad=hexc("a8640a"),
    teen=hexc("edbe62"), steen=hexc("8a4a1c"), voeg=hexc("6b3a16"), rand=hexc("e07f14"),  # proef 3: schildbasis lichter/warmer, rand minder verzadigd
    randnaad=hexc("a85a18"), ring=hexc("ee8a08"), munt=hexc("f58a00"), muntlicht=hexc("ffa800"),
    muntgroef=hexc("d06402"), tong=hexc("f2665c"), onder=hexc("5a2a10"),
)


def skin(vox):
    lo, hi = (-1.45, -2.05, -0.03), (1.45, 3.75, 3.62)
    v, f = polygonise(body_sdf, lo, hi, vox)
    for k in (0.050, 0.035):  # lids, lips and nostrils carry fine paint edges: refine only there
        h = v.copy()
        h[:, 0] = np.abs(h[:, 0])
        h = to_head(h)
        u, w, en = eye_uvn(h)
        m = (np.abs(eye_opening(u, w, en)) < k + 0.03) & (np.sqrt(u * u + w * w + en * en) < EYE_R + 0.12)
        m |= (np.abs(mouth_dist(h)) < k) & (h[:, 1] > 2.6)
        m |= ell(h, NOSTRIL, (0.019, 0.06, 0.025)) < k
        m |= toe_rim(v) < k * 0.6
        n0 = len(v)
        v, f = refine(v, f, m)
        g, d = gradient(body_sdf, v[n0:], vox / 2)
        v[n0:] -= g * np.clip(d, -vox / 2, vox / 2)[:, None]
    q = v.copy()
    q[:, 0] = np.abs(q[:, 0])
    h = to_head(q)
    u, w, en = eye_uvn(h)
    op = eye_opening(u, w, en)
    er = np.sqrt(u * u + w * w + en * en)
    keep = smoothstep(0.02, 0.10, np.where(er < EYE_R + 0.3, op, 1.0) + 0.05 * (w < 0)) * smoothstep(0.015, 0.09, mouth_dist(h))
    keep *= smoothstep(0.03, 0.10, ell(h, NOSTRIL, (0.019, 0.06, 0.025)))
    crease = gauss(np.where(er < EYE_R + 0.3, op, 1.0) - 0.07, 0.05) * smoothstep(0.0, 0.3, w)
    face = smoothstep(2.35, 2.65, h[:, 1]) * smoothstep(1.55, 1.75, h[:, 2]) * (1 - 0.9 * crease)
    n, _ = gradient(body_sdf, v, vox)
    v = untangle(v, f, n)
    v = brush(v, f, np.clip(keep * face, 0, 1) * 0.9, 0.11, vox)
    vn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    acc = np.stack([np.bincount(f.ravel(), np.repeat(vn[:, i], 3), len(v)) for i in range(3)], 1)
    acc /= np.linalg.norm(acc, axis=1, keepdims=True) + 1e-12
    n = (acc * np.sign((acc * n).sum())).astype(F)
    eye_r = np.sqrt(u * u + w * w + en * en)
    near_eye = (op < 0.16) & (eye_r < EYE_R + 0.14)
    is_head = smoothstep(1.75, 2.0, q[:, 2] - 0.55 * (q[:, 1] - 2.4))
    in_mouth = (mouth_dist(h) < 0.006) & (h[:, 1] < 9)

    # --- masks that separate the smooth yellow face from the scaled green skin
    fwd = h[:, 1] + 0.28 * (2.45 - h[:, 2]) * (h[:, 2] < 2.45)
    eye_d = np.hypot(np.hypot(u, w) - 0, 0)
    face = smoothstep(2.48, 2.90, fwd - 0.24 * q[:, 0] + 0.05 * noise3(v, 2.5, 3))
    crown = np.clip(1.15 * smoothstep(2.66, 2.95, h[:, 2]) * gauss(h[:, 0], 0.19 + 0.10 * smoothstep(2.9, 3.3, h[:, 2])), 0, 1)
    around = gauss(np.maximum(op - 0.10, 0), 0.10) * smoothstep(EYE_R + 0.38, EYE_R + 0.10, eye_r)
    throat = gauss(q[:, 0], 0.27) * smoothstep(0.35, 0.75, n[:, 1] - 0.55 * n[:, 2]) * (q[:, 1] > 1.6) * (q[:, 2] > 1.0)
    jaw = smoothstep(0.1, 0.6, -n[:, 2] + 0.5 * n[:, 1]) * smoothstep(2.15, 2.6, q[:, 1]) * is_head
    yellow = np.clip(1 - (1 - face) * (1 - around * 0.95) * (1 - throat) * (1 - jaw), 0, 1) * (1 - 0.85 * crown)
    yellow *= 1 - 0.80 * smoothstep(0.20, 0.44, q[:, 0]) * smoothstep(2.06, 1.76, q[:, 2]) * (q[:, 1] > 1.2)

    # --- scales: blue-noise cells, larger on the back of the head than on the paws
    rng = np.random.default_rng(7)
    size = np.where(is_head > 0.5, 0.088, 0.066) * (1 + 0.28 * noise3(v, 1.7, 5))
    size = size * (1 - 0.35 * smoothstep(2.6, 3.0, q[:, 1]))
    border, cid = cells(v, blue_seeds(v, size.astype(F), rng))
    fine, _ = cells(v, blue_seeds(v, (0.042 + 0 * size).astype(F), rng))
    rough = (1 - np.clip(yellow * 1.15, 0, 1)) * (1 - 0.9 * near_eye)
    rough *= 1 - smoothstep(0.05, 0.0, q[:, 2])
    nek = smoothstep(1.15, 1.35, q[:, 1]) * gauss(q[:, 0], 0.5) * smoothstep(1.15, 1.35, q[:, 2]) * smoothstep(2.15, 1.85, q[:, 2])
    rough *= (1 - 0.85 * nek) * (1 - 0.8 * smoothstep(-1.55, -1.72, q[:, 1]))
    foot = 1 - smoothstep(0.36, 0.50, q[:, 2]) * 1.0
    rough *= 1 - 0.75 * foot
    dome = np.clip(border / 0.030, 0, 1)
    relief = 0.0065 * (dome * (2 - dome)) + 0.0035 * np.clip(fine / 0.012, 0, 1)
    wr = np.abs(noise3(v * np.array([1, 1, 2.6], F), 9, 11))
    disp = rough * relief - 0.004 * (1 - smoothstep(0, 0.12, wr)) * rough
    disp += 0.0012 * noise3(v, 38, 2) * (1 - 0.5 * yellow)
    disp[in_mouth] = 0
    disp *= smoothstep(0.0, 0.05, np.where(eye_r < EYE_R + 0.3, op, 1.0))
    v2 = untangle(v + n * disp[:, None].astype(F), f, n)

    # --- paint
    tint = np.random.default_rng(1).random(cid.max() + 1)[cid]
    base = mix(PAL["groen"], PAL["donker"], 0.40 * tint * np.clip(rough * 1.6, 0, 1) + 0.40 * (0.5 + 0.5 * noise3(v, 3, 8)))
    base = mix(base, PAL["net"], (1 - smoothstep(0.003, 0.011, border)) * (0.38 + 0.18 * is_head) * np.clip(rough, 0, 1))
    temple = smoothstep(0.60, 0.76, q[:, 0]) * smoothstep(2.34, 2.52, h[:, 2])
    phi, gap = above_lid(u, w, en)
    ridge = brow(phi)
    over = gauss(gap - crest(phi) - 0.42, 0.20) * smoothstep(EYE_R + 0.5, EYE_R + 0.2, eye_r) * ridge
    yellow = yellow * (1 - 0.90 * temple) * (1 - 0.65 * over)
    col = mix(base, PAL["geel"], yellow)
    upper = smoothstep(2.34, 2.80, h[:, 2] + 0.25 * np.maximum(q[:, 0] - 0.45, 0)) * (1 - 0.9 * gauss(h[:, 0], 0.36) * smoothstep(3.0, 2.6, h[:, 2]))
    col = mix(col, PAL["wenk"], 0.92 * yellow * upper)
    col = mix(col, PAL['wenk'], 0.75 * yellow * smoothstep(0.50, 0.80, q[:, 0]) * is_head)
    hals = smoothstep(0.62, 0.50, np.linalg.norm((q - np.array([0, 1.62, 1.44], F)) * np.array([1, 1, 0.8], F), axis=1))
    col = mix(col, PAL["wenk"], 0.5 * hals * (1 - yellow))
    cheek = np.linalg.norm((h - np.array([0.64, 2.93, 2.31], F)) / np.array([1.1, 1, 0.9], F), axis=1)
    col = mix(col, PAL["gloed"], 0.60 * gauss(cheek, 0.34) * np.clip(1 - 0.6 * rough, 0, 1))
    col = mix(col, PAL["wang"], 0.65 * gauss(cheek, 0.19))  # proef 3: wangblos iets sterker
    # the sheet paints soft warm shade in the lid fold and under the brow
    near = smoothstep(EYE_R + 0.3, EYE_R + 0.15, eye_r)
    col = mix(col, PAL["donker"], 0.34 * over)
    col = mix(col, PAL["wenk"], 0.55 * gauss(gap - crest(phi), 0.17) * ridge * near)
    col = mix(col, PAL["plooi"], near * ridge * np.clip(0.50 * gauss(gap - 0.150, 0.036), 0, 1))
    # freckles on the cheek
    rng = np.random.default_rng(5)
    fr = rng.normal([0.62, 2.44], [0.095, 0.050], (22, 2))
    face_v = np.flatnonzero((h[:, 1] > 2.7) & (n[:, 1] > 0))
    seed = h[face_v[cKDTree(h[face_v][:, [0, 2]]).query(fr)[1]]]
    dist, which = cKDTree(seed).query(h, distance_upper_bound=0.05)
    rad = np.append(rng.uniform(0.0035, 0.0065, 22), 1)[which]
    col = mix(col, PAL["neus"], 0.12 * (1 - smoothstep(0.5, 1.3, dist / rad)))
    lon, lat = eye_angles(u, w, en)
    width = 0.003 + 0.014 * smoothstep(-0.85, -0.05, lon) * smoothstep(1.00, 0.45, lon)
    liner = (1 - smoothstep(-0.003, 0.005, op - width)) * smoothstep(-0.10, 0.16, lat) * smoothstep(EYE_R + 0.060, EYE_R + 0.045, eye_r)
    col = mix(col, PAL["lijn"], np.clip(liner, 0, 1))
    nos = ell(h, NOSTRIL, (0.019, 0.06, 0.025))
    col = mix(col, PAL["neus"], 1 - smoothstep(0.0, 0.012, nos))
    col = mix(col, PAL["mond"], smoothstep(0.008, -0.004, mouth_dist(h)) * (h[:, 1] > 2.5))
    # the sheet lights the hind legs and tail as brightly as the front; the shell shades them in any real light
    hind = smoothstep(-0.20, -0.60, q[:, 1]) * smoothstep(1.35, 1.00, q[:, 2])
    col = np.clip(col * (1 + 0.17 * hind)[:, None], 0, 1)
    rgh = 0.50 + 0.08 * rough - 0.02 * yellow
    rgh = np.where(in_mouth, 0.85, rgh)
    # base surface and detail weight for the game mesh: lids, lips, nostrils and nail beds stay dense
    lid = smoothstep(EYE_R + 0.24, EYE_R + 0.10, eye_r)  # the opening is an angle, so limit it to the lid itself
    care = lid * np.maximum(gauss(np.maximum(np.abs(op) - 0.03, 0), 0.05), 0.35 * gauss(op - 0.13, 0.09) * (w > 0))
    care += gauss(np.maximum(np.abs(mouth_dist(h)) - 0.02, 0), 0.05) * smoothstep(2.70, 2.95, h[:, 1]) + gauss(np.maximum(nos, 0), 0.04)
    nail = np.min([np.linalg.norm(q - np.array(c, F), axis=1) for _, _, c, _, _ in TOES], axis=0)
    care = np.clip(care + 0.6 * gauss(np.maximum(nail - 0.14, 0), 0.05), 0, 1)
    return dict(v=v2, f=f, c=col, r=rgh, b=v + n * (0.004 * rough)[:, None].astype(F), w=care)


def plastron(vox):
    v, f = polygonise(plastron_sdf, (-1.2, -1.85, 0.3), (1.2, 2.55, 1.75), vox)
    n, _ = gradient(plastron_sdf, v, vox)
    d = plastron_seams(v)
    t = np.clip(d / 0.045, 0, 1)
    h = -0.024 * (1 - np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))) + 0.034 * (1 - np.exp(-d / 0.085)) - 0.012 + 0.0015 * noise3(v, 22, 4)
    v2 = untangle(v + n * h[:, None].astype(F), f, n)
    col = mix(PAL["buik"], PAL["naad"], 0.80 * (1 - smoothstep(0.003, 0.020, d)))
    col = col * (1 + 0.05 * noise3(v, 4, 6))[:, None]
    return dict(v=v2, f=f, c=np.clip(col, 0, 1), r=np.full(len(v), 0.48), b=v, w=np.ones(len(v)))


# ---------------------------------------------------------------- shell
def rim_z(f):
    return 0.945 + np.where(f > 0, 0.98 * (np.maximum(f, 0) / 1.87) ** 2.7, 0.020 * f**2)


PATTERN_BACK = 0.0  # sun, rings and planets slide towards the tail together; the shell itself does not change


def shell_height(x, f):
    r, t = np.hypot(x / 1.31, (f + 0.03) / 1.675), np.arctan2(x / 1.31, (f + 0.03) / 1.675)
    edge = rim_z(-0.03 + 1.90 * np.cos(t)) + 0.20
    w = r**2.0
    sink = 0.05 * gauss(r, 0.42)  # the crown sits lower so that the sun can stand proud within the drawn outline
    # Proef 1: koepelhoogte boven de rand -15% (kruin 2.63 -> 2.41) en een
    # doorlopende ronde cosinuscurve in plaats van de steile klokflank.
    # De rand zelf (r = 1) blijft exact op zijn hoogte; onderkant niet verbreed.
    return edge * w + 1.20 * (1 - w) + 1.26 * np.cos(np.clip(r, 0, 1) * np.pi / 2) ** 0.85 - sink


def dome(r, t):
    """Carapace surface; r = 1 at the inner side of the rim, t = 0 at the head."""
    x, f = 1.31 * r * np.sin(t), -0.03 + 1.675 * r * np.cos(t) - PATTERN_BACK * (1 - r**2)
    return np.stack([x, f, shell_height(x, f)], -1)


def dome_normal(r, t):
    e = 1e-3
    a = dome(r + e, t) - dome(np.maximum(r - e, -1), t)
    b = dome(r, t + e) - dome(r, t - e)
    n = np.cross(b, a)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return n * np.sign(n[..., 2:])


def grid_faces(h, w):
    a = np.arange((h - 1) * w).reshape(h - 1, w)
    b = np.roll(a, -1, 1)
    q = np.stack([a, b, b + w, a + w], -1).reshape(-1, 4)
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


RINGS = (0.46, 0.625, 0.80)  # inner, planet orbit (-15% naar binnen), outer
SUN_R, PLANET_R, SUN_LIFT = 0.539, 0.176, 1.60  # proef 1: zon +40% als verhoogde schijf, planeten +10%


def bricks(r, t, rng):
    """Concentric, staggered stone courses with irregular lengths."""
    edges = np.array([0.0, 0.30, 0.36, 0.41, 0.46, 0.52, 0.565, 0.625, 0.69, 0.75, 0.80, 0.90, 1.0])  # steenbanen volgen de nieuwe ringen
    wob = 0.006 * np.sin(7 * t + 9 * r) + 0.004 * np.sin(17 * t + 2)
    rr = r + wob
    k = np.clip(np.searchsorted(edges, rr) - 1, 0, len(edges) - 2)
    dr = np.minimum(rr - edges[k], edges[k + 1] - rr)
    dt = np.full(r.shape, 9.0)
    tint = np.zeros(r.shape)
    for c in range(len(edges) - 1):
        m = k == c
        mid = 0.5 * (edges[c] + edges[c + 1])
        n = max(8, int(TAU * mid / 0.105))
        cut = (np.arange(n) + rng.uniform(-0.26, 0.26, n)) / n * TAU + rng.uniform(0, 1)
        cut = np.sort(cut % TAU)
        a = (t[m] + 0.006 * np.sin(60 * r[m] + c)) % TAU
        j = np.searchsorted(cut, a) % n
        gap = lambda s: np.abs((a - cut[s] + np.pi) % TAU - np.pi) * r[m]
        dt[m] = np.minimum(gap(j), gap(j - 1))
        tint[m] = rng.random(n)[j]
    return np.minimum(dr, dt) * 1.45, tint


def carapace(q):
    H, W = int(820 * q), int(2000 * q)
    rng = np.random.default_rng(21)
    r, t = np.meshgrid(np.linspace(0.002, 1.02, H), np.arange(W) / W * TAU, indexing="ij")
    p, n = dome(r, t), dome_normal(r, t)
    d, tint = bricks(r, t, rng)
    flat = p.reshape(-1, 3)
    grain = (0.5 * noise3(flat, 34, 1) + 0.5 * noise3(flat, 14, 2)).reshape(r.shape)
    k = np.clip(d / 0.020, 0, 1)
    h = 0.017 * (k * (2 - k)) + 0.0035 * grain + 0.007 * (tint - 0.5)
    col = mix(PAL["steen"] * 0.94, PAL["steen"] * 1.06, tint.ravel())  # proef 3: minder contrast tussen platen
    col = mix(col, hexc("a8500f"), (0.55 * (tint.ravel() > 0.94)))
    col = mix(col, PAL["voeg"], 0.51 * (1 - smoothstep(0.002, 0.012, d.ravel())))  # proef 3: groefcontrast -40%
    col = col * (1 + 0.06 * grain.ravel())[:, None]
    # raised rings and the worn double line between planets
    for i, R in enumerate(RINGS):
        a = np.abs(r - R) * 1.45
        s = np.clip(1 - (a / 0.019) ** 2, 0, 1) ** 0.5
        h = np.maximum(h, 0.030 * s + 0.004)
        joint = np.abs(((t * 52 / TAU + i * 0.37) % 1) - 0.5) / 52 * TAU * R * 1.45
        h -= 0.006 * (s > 0) * (1 - smoothstep(0.0, 0.007, joint))
        m = (a < 0.020).ravel()
        col = np.where(m[:, None], mix(PAL["ring"], PAL["muntgroef"], 0.7 * (1 - smoothstep(0, 0.008, joint.ravel()))), col)
    # soft recess under the medallions
    v = p + n * h[..., None]
    # underside so the carapace is a closed volume
    return dict(v=v.reshape(-1, 3).astype(F), f=grid_faces(H, W), c=np.clip(col, 0, 1), r=np.full(H * W, 0.62))


# Block seams read from the top view, mirrored: angle from the head in degrees.
SEAMS = np.array([0, 11.5, 22.5, 34.5, 47, 63.5, 80, 96, 111.5, 128.5, 146.5, 163], float)
SEAMS = np.concatenate([SEAMS, [180], 360 - SEAMS[:0:-1]])


def rim(q, low=None):
    """Swept block section; low = (steps per block, section points) gives the game mesh."""
    W, H = int(1900 * q), int(190 * q)
    t = np.arange(W) / W * TAU
    if low:
        k = np.r_[0.6, np.linspace(2.2, 100 - 2.2, low[0]), 99.4] / 100
        ends = np.append(SEAMS, 360)
        t = np.radians(np.concatenate([a + (b - a) * k for a, b in zip(ends[:-1], ends[1:])]))
        W, H = len(t), low[1]
    # rounded block section: (outward, up)
    key = np.array([(-0.09, 0.005), (-0.02, 0.035), (0.04, 0.02), (0.175, -0.115), (0.228, -0.170), (0.228, -0.225), (0.200, -0.310), (0.110, -0.368), (0.030, -0.345), (-0.03, -0.27), (-0.08, -0.13), (-0.11, -0.07)])
    m = len(key)
    closed = np.vstack([key, key[:1]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
    fine = np.linspace(0, L[-1], 3000, endpoint=False)
    sec = np.stack([np.interp(fine, L, closed[:, i]) for i in (0, 1)], 1)
    w = 421
    ker = np.hanning(w) / np.hanning(w).sum()
    sec = np.stack([np.convolve(np.pad(sec[:, i], w // 2, "wrap"), ker, "valid") for i in (0, 1)], 1)
    sec = sec[(np.arange(H) / H * 3000).astype(int)]
    s = np.arange(H) / H
    sec = sec * 1.04
    sec[:, 1] = np.where(sec[:, 1] < 0, sec[:, 1] * 0.60, sec[:, 1])  # proef 1: oranje rand 40% dunner in hoogte, bovenkant blijft staan
    tt, _ = np.meshgrid(t, s)
    deg = np.degrees(tt)
    j = np.searchsorted(SEAMS, deg, side="right")
    lo = SEAMS[j - 1]
    hi = np.append(SEAMS, 360)[j]
    arc = 0.0277  # units per degree, averaged over the ellipse
    d = np.minimum(deg - lo, hi - deg) * arc
    c = dome(np.ones_like(tt), tt)
    out = np.stack([1.72 * np.sin(tt), 1.365 * np.cos(tt), 0 * tt], -1)
    out /= np.linalg.norm(out, axis=-1, keepdims=True)
    k = np.clip(d / 0.040, 0, 1)
    shrink = 1 - 0.13 * (1 - np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)))
    cen = sec.mean(0)
    sx = (cen[0] + (sec[:, 0][:, None] - cen[0]) * shrink)
    sz = (cen[1] + (sec[:, 1][:, None] - cen[1]) * shrink)
    v = c + out * sx[..., None]
    v[..., 2] += sz
    # along the flanks the lip hangs lower and curls under
    flank = (1 - np.clip(np.abs(c[..., 1]) / 1.45, 0, 1) ** 2) ** 2
    v[..., 2] -= 0.045 * flank * smoothstep(-0.06, -0.20, sz)  # flanklip volgt de dunnere rand
    flat = v.reshape(-1, 3)
    grain = noise3(flat * np.array([1, 1, 0.35]), 26, 3) * 0.6 + noise3(flat, 9, 4) * 0.4
    flat = flat + (out.reshape(-1, 3) * 0.6 + [0, 0, 0.5]) * (0.0035 * grain)[:, None]
    block = np.random.default_rng(3).random(len(SEAMS) + 1)[j].ravel()
    col = mix(PAL["rand"] * 0.90, PAL["rand"] * 1.07, block)
    top = smoothstep(0.02, -0.08, np.repeat(sec[:, 1], W)) * smoothstep(-0.30, -0.15, np.repeat(sec[:, 1], W))
    col = mix(col, hexc("d06000"), 0.45 * (1 - top))
    col = mix(col, PAL["randnaad"], 0.9 * (1 - smoothstep(0.003, 0.016, d.ravel())))
    col = col * (1 + 0.07 * grain)[:, None]
    f = grid_faces(H + 1, W)
    f = np.where(f >= H * W, f - H * W, f)
    return dict(v=flat.astype(F), f=f, c=np.clip(col, 0, 1), r=np.full(H * W, 0.60))


def underside(q):
    """Closes the shell between the rim and the trunk."""
    H, W = int(40 * q) + 4, int(360 * q)
    s, t = np.meshgrid(np.linspace(0, 1, H), np.arange(W) / W * TAU, indexing="ij")
    c = dome(np.full_like(t, 1.0), t)
    k = 1.0 - 0.45 * s
    v = np.stack([c[..., 0] * k, (c[..., 1] + 0.03) * k - 0.03, c[..., 2] - 0.15 + 0.35 * s**1.5 * 0.8], -1)
    return dict(v=v.reshape(-1, 3).astype(F), f=grid_faces(H, W)[:, ::-1], c=np.tile(PAL["onder"], (H * W, 1)), r=np.full(H * W, 0.7))


def medallion(r, t, R, sun, q, size=None):
    """Lathe with bevelled steps, following the curvature of the carapace."""
    W, H = int((900 if sun else 420) * q), int((420 if sun else 210) * q)
    if size:
        W, H = size
    a = np.arange(W) / W * TAU
    s = np.linspace(0, 1, H)
    # profile as (radius, height) in units of R, rounded through arc-length sampling
    if sun:
        K = [(1.0, -0.22), (1.025, 0.02), (1.0, 0.13), (0.95, 0.185), (0.74, 0.235), (0.705, 0.235), (0.69, 0.205), (0.67, 0.205), (0.655, 0.25), (0.45, 0.30), (0.435, 0.285), (0.42, 0.285), (0.405, 0.315), (0.22, 0.36), (0, 0.375)]
    else:
        K = [(0.97, -0.30), (1.03, 0.04), (1.0, 0.20), (0.92, 0.30), (0.74, 0.345), (0.705, 0.325), (0.68, 0.325), (0.65, 0.35), (0.44, 0.37), (0.42, 0.352), (0.395, 0.352), (0.37, 0.375), (0.2, 0.395), (0, 0.40)]
    K = np.array(K)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))])
    sm = np.linspace(0, L[-1], 4000)
    prof = np.stack([np.interp(sm, L, K[:, 0]), np.interp(sm, L, K[:, 1])], 1)
    w = 45
    ker = np.hanning(w) / np.hanning(w).sum()
    pad = np.pad(prof, ((w // 2, w // 2), (0, 0)), "edge")
    prof = np.stack([np.convolve(pad[:, i], ker, "valid") for i in (0, 1)], 1)
    prof[-1, 0] = 0
    idx = (s * 3999).astype(int)
    rho, hh = prof[idx, 0], prof[idx, 1] * R * (SUN_LIFT if sun else 1.08)
    rr, aa = np.meshgrid(rho, a, indexing="ij")
    hh = np.repeat(hh[:, None], W, 1)
    c0, n0 = dome(np.array(r), np.array(t)), dome_normal(np.array(max(r, 1e-3)), np.array(t))
    if sun:
        n0 = dome_normal(np.array(1e-3), np.array(0.0))
    tx = np.cross([0, 1.0, 0], n0)
    tx /= np.linalg.norm(tx)
    ty = np.cross(n0, tx)
    sx, sy = (1.365, 1.72 * 0.86) if sun else (1.0, 1.0)
    lx, ly = rr * np.cos(aa) * R * sx, rr * np.sin(aa) * R * sy
    pos = c0 + lx[..., None] * tx + ly[..., None] * ty
    if sun:  # drape over the crown
        x, f = pos[..., 0] * 0.96, c0[1] + (pos[..., 1] - c0[1]) * 0.974
        pos = np.stack([x, f, shell_height(x, f)], -1) * 0.75 + 0.25 * pos
    pos = pos + n0 * hh[..., None]
    flat = pos.reshape(-1, 3)
    R0, A = rr.ravel(), aa.ravel()
    gr = np.zeros(len(flat))
    col = mix(PAL["munt"], PAL["muntlicht"], smoothstep(0.62, 0.15, R0) * 0.9)
    steps = [(0.69, 0.02), (0.43, 0.02)] if sun else [(0.69, 0.022), (0.41, 0.020)]
    for g, wd in steps:
        col = mix(col, PAL["muntgroef"], 0.85 * gauss(R0 - g, wd))
    if sun:  # radial joints in the two outer bands
        for (lo, hi, cnt, off) in ((0.72, 1.05, 30, 0.0), (0.45, 0.66, 24, 0.5)):
            jj = np.abs(((A * cnt / TAU + off) % 1) - 0.5) / cnt * TAU * R0
            m = smoothstep(lo - 0.01, lo + 0.03, R0) * (1 - smoothstep(hi, hi + 0.02, R0)) * (1 - smoothstep(0.004, 0.016, jj))
            gr -= 0.006 * m
            col = mix(col, PAL["muntgroef"], 0.75 * m)
    col = mix(col, PAL["rand"], 0.55 * smoothstep(0.93, 1.02, R0))
    gr += 0.0012 * noise3(flat, 30, 5)
    flat = flat + n0 * gr[:, None]
    col = col * (1 + 0.04 * noise3(flat, 12, 9))[:, None]
    fc = grid_faces(H, W)
    # local frames flip the winding for some medallions; make normals face outwards
    i = fc[len(fc) // 3]
    nn = np.cross(flat[i[1]] - flat[i[0]], flat[i[2]] - flat[i[0]])
    if nn @ n0 < 0:
        fc = fc[:, ::-1]
    return dict(v=flat.astype(F), f=fc, c=np.clip(col, 0, 1), r=np.full(len(flat), 0.40))


def sphere(c, r, q, n=160):
    W, H = int(n * q), int(n * q / 2)
    a, b = np.meshgrid(np.linspace(0, np.pi, H), np.arange(W) / W * TAU, indexing="ij")
    v = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
    return v * r + c, grid_faces(H, W)[:, ::-1]


def toes(q):
    V, Fc, n = [], [], 0
    for side in (1, -1):
        for name, k, c, r, t in TOES:
            v, f = sphere((0, 0, 0), np.array(r), q)
            v[:, 2] *= 1 + 0.10 * (v[:, 2] > 0)
            v[:, 0] *= 1 - 0.07 * np.clip(v[:, 2] / r[2], 0, 1)
            v[:, 2] = np.maximum(v[:, 2], -c[2] + 0.003)
            s, co = np.sin(t), np.cos(t)
            w = np.stack([v[:, 0] * co + v[:, 1] * s, -v[:, 0] * s + v[:, 1] * co, v[:, 2]], 1) + c
            if side < 0:
                w[:, 0] *= -1
                f = f[:, ::-1]
            V.append(w)
            Fc.append(f + n)
            n += len(w)
    v = np.concatenate(V)
    col = np.tile(PAL["teen"], (len(v), 1)) * (1 + 0.03 * noise3(v, 9, 1))[:, None]
    return dict(v=v.astype(F), f=np.concatenate(Fc), c=np.clip(col, 0, 1), r=np.full(len(v), 0.36))


GAZE = np.array([0.16, 0.97, 0.06])  # proef 2: blik naar binnen/omhoog; iris direction in head space, per eye mirrored


def eyes(q, size=None):
    """Eyeballs with a flat iris set behind a shallow corneal step, painted per vertex."""
    V, Fc, C, n = [], [], [], 0
    for side in (1, -1):
        g = GAZE / np.linalg.norm(GAZE)
        up = np.array([0, 0, 1.0])
        rt = np.cross(g, up)
        rt /= np.linalg.norm(rt)
        up = np.cross(rt, g)
        W, H = size or (int(480 * q), int(420 * q))
        a, b = np.meshgrid(np.pi * np.linspace(0, 1, H) ** 1.35, np.arange(W) / W * TAU, indexing="ij")
        a, b = a.ravel(), b.ravel()
        rad = EYE_R * (1 + 0.020 * smoothstep(0.50, 0.30, a))
        v = (np.cos(a)[:, None] * g + np.sin(a)[:, None] * (np.cos(b)[:, None] * rt + np.sin(b)[:, None] * up)) * rad[:, None] + EYE_C
        R = np.sin(a) * EYE_R * np.sign(np.cos(a)) + 9 * (np.cos(a) < 0)
        ir, pu = 0.251, 0.157  # proef 2: iris +30% diameter (irisbreedte ~65-70% van de oogopening)
        sclera = np.tile(hexc("f4e6d8"), (len(a), 1))
        fib = 0.5 + 0.5 * np.sin(b * 37 + 3 * np.sin(b * 5)) * np.sin(b * 23 + 1)
        glow = smoothstep(0.5, -1.0, np.sin(b))  # lighter amber at the bottom
        iris = mix(hexc("461804"), hexc("dd740f"), np.clip(0.16 + 0.94 * glow * (0.65 + 0.35 * fib), 0, 1))
        iris = mix(iris, hexc("2c0c03"), smoothstep(0.205, 0.247, R) * 0.92)
        col = mix(iris, hexc("080303"), 1 - smoothstep(pu - 0.006, pu + 0.006, R))
        col = mix(col, hexc("2a0d06"), smoothstep(ir - 0.012, ir - 0.004, R))
        col = mix(col, sclera, smoothstep(ir - 0.003, ir + 0.005, R))
        # catch light sits on the same side for both eyes, as drawn
        hx = np.sin(a) * np.cos(b) * EYE_R * (1 if side > 0 else -1)
        hy = np.sin(a) * np.sin(b) * EYE_R
        for cx, cy, rr, o in ((0.046, 0.066, 0.024, 1.0), (-0.088, -0.085, 0.009, 0.55)):
            col = mix(col, hexc("fffdf8"), o * (1 - smoothstep(rr - 0.004, rr + 0.004, np.hypot(hx - cx, hy - cy))) * (a < 1.2))
        v = from_head(v)
        f = grid_faces(H, W)
        m = len(f) // 3
        e = np.cross(v[f[m, 1]] - v[f[m, 0]], v[f[m, 2]] - v[f[m, 0]])
        if e @ (v[f[m, 0]] - from_head(EYE_C)) < 0:
            f = f[:, ::-1]
        if side < 0:
            v = v * [-1, 1, 1]
            f = f[:, ::-1]
        V.append(v), Fc.append(f + n), C.append(col)
        n += len(v)
    v = np.concatenate(V).astype(F)
    return dict(v=v, f=np.concatenate(Fc), c=np.concatenate(C), r=np.full(len(v), 0.20))


def tongue(q):
    v, f = sphere((0, 0, 0), np.array([0.215, 0.30, 0.095]), q, 260)
    v[:, 2] -= 0.014 * gauss(v[:, 0], 0.030) * (v[:, 2] > 0) * smoothstep(-0.3, 0.1, v[:, 1])
    v[:, 2] += 0.25 * v[:, 0] ** 2
    v = from_head(v + [0, 3.08, 2.238])
    col = np.tile(PAL["tong"], (len(v), 1))
    return dict(v=v.astype(F), f=f, c=col, r=np.full(len(v), 0.32))


def build(vox=0.02):
    q = float(np.clip(0.0125 / vox, 0.35, 1.0))
    parts = {}
    t0 = time.time()
    parts["Huid"] = skin(vox)
    parts["Buikpantser"] = plastron(vox)
    parts["Schild"] = carapace(q)
    parts["Schildrand"] = rim(q)
    parts["Onderzijde"] = underside(1)
    parts["Zon"] = medallion(0.0, 0.0, SUN_R, True, q)
    for i in range(8):
        parts[f"Planeet{i + 1}"] = medallion(RINGS[1], i / 8 * TAU, PLANET_R * 1.42, False, q)
    parts["Tenen"] = toes(q)
    parts["Ogen"] = eyes(q)
    parts["Tong"] = tongue(q)
    print("sculpt", round(time.time() - t0, 1), "s", {k: len(p["f"]) for k, p in parts.items()})
    return parts


def save(parts, path):
    out = {}
    for k, p in parts.items():
        v = p["v"].copy()
        v[:, 1] *= -1
        out[k + "/v"] = v.astype(F)
        out[k + "/f"] = p["f"][:, ::-1].astype(np.int32)
        out[k + "/c"] = np.clip(p["c"], 0, 1).astype(F)
        out[k + "/r"] = np.asarray(p["r"], F)
        if "b" in p:
            b = p["b"].copy()
            b[:, 1] *= -1
            out[k + "/b"], out[k + "/w"] = b.astype(F), np.asarray(p["w"], F)
    np.savez(path, **out)


if __name__ == "__main__":
    save(build(float(sys.argv[2]) if len(sys.argv) > 2 else 0.02), sys.argv[1])

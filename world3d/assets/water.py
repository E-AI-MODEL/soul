"""Running and standing water as meshes. uv: across, along (world units); colour: r = foam, g = steepness, a = distance share (0 source, 1 sea)."""
import numpy as np

import layout as L
from common import *
from mesh import *

BERG_HI_FALL = [(1352, 252, 13.2), (1349, 257, 13.0), (1347, 262, 11.6), (1346, 268, 9.4), (1345, 276, 7.9)]
BERG_LO_FALL = [(1284, 322, 7.95), (1281, 326, 7.9), (1279, 334, 6.9), (1278, 347, 5.0), (1277, 362, 3.1), (1277, 374, 2.88)]


def ribbon(m, pts, width, seg=4, flow0=0.0, share=(0, 1), foam=0.0, arch=0.0):
    pts = np.asarray(pts, float); n = len(pts)
    w = np.broadcast_to(np.asarray(width, float), (n,))
    T = unit(np.gradient(pts, axis=0)); flat = T.copy(); flat[:, 1] = 0; flat = unit(flat)
    side = np.stack([-flat[:, 2], 0 * flat[:, 0], flat[:, 0]], 1)
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    steep = np.clip(np.abs(T[:, 1]) * 1.3, 0, 1)
    P, N, U, C, I = [], [], [], [], []
    for i in range(n):
        nn = np.cross(side[i], T[i]); nn = nn if nn[1] >= 0 else -nn
        for j in range(seg + 1):
            a = j / seg * 2 - 1
            P.append(pts[i] + side[i] * a * w[i] + nn * arch * (1 - a * a) * steep[i]); N.append(unit(nn + side[i] * a * arch * steep[i]))
            U.append((a * .5 + .5, flow0 + L_[i]))
            C.append((np.clip(foam + steep[i] * .6 + abs(a) ** 4 * .35, 0, 1), steep[i], w[i] / 4, share[0] + (share[1] - share[0]) * L_[i] / L_[-1]))
    for i in range(n - 1):
        for j in range(seg):
            k = i * (seg + 1) + j
            I += [(k, k + 1, k + seg + 1), (k + 1, k + seg + 2, k + seg + 1)]
    m.add(P, N, U, C, I)


def disc(m, c, r, h, n=40, rings=3, share=0.0):
    a = np.arange(n) / n * 2 * np.pi
    P, C = [(c[0], h, c[1])], [(0, 0, 1, share)]
    for k in range(1, rings + 1):
        q = k / rings
        for t in a:
            P.append((c[0] + math.cos(t) * r[0] * q, h, c[1] + math.sin(t) * r[1] * q)); C.append((1 if k == rings else 0, 0, 1, share))
    I = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for k in range(rings - 1):
        for i in range(n):
            a0, a1 = 1 + k * n + i, 1 + k * n + (i + 1) % n
            I += [(a0, a1, a0 + n), (a1, a1 + n, a0 + n)]
    P = np.array(P)
    m.add(P, (0, 1, 0), P[:, [0, 2]], C, I)


def px3(pts):
    p = np.array(pts, float); x, z = px2w(p[:, 0], p[:, 1], p[:, 2])
    return np.stack([x, p[:, 2], z], 1)


def main():
    still, run, fall = Mesh(), Mesh(), Mesh()
    for l, s in ((L.LAKE_HI, 0.0), (L.LAKE_LO, .12)):
        disc(still, l["c"], np.array(l["r"]) * 1.12, l["h"], share=s)
    ribbon(run, L.river3(L.STREAM_HI, 6), .85, share=(0, .06))
    r = L.river3(L.RIVER, 7)
    w = np.full(len(r), .98); w[-8:] = np.linspace(.98, 1.5, 8)
    ribbon(run, r, w, 4, share=(.2, 1))
    hi, lo = catmull(px3(BERG_HI_FALL), 5), catmull(px3(BERG_LO_FALL), 5)
    ribbon(fall, hi, 1.7, 5, share=(.06, .12), arch=.25)
    ribbon(fall, lo, 1.9, 5, share=(.14, .2), arch=.3)
    save_meshes("water", {"still": still, "run": run, "fall": fall})


if __name__ == "__main__":
    main()

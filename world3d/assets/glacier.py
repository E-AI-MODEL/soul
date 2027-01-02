"""Gletsjer van Sculptor close by: the map draws sharp summits with crests that fork down from them, snow on the crests and bare rock in between.
The land of the world carries the big form (it is registered on the map); this lays the crests and the gullies over it as geometry of their own,
with the snow where the crest holds it. Only seen from near the place, so the opening picture does not change."""
import numpy as np
from scipy import ndimage as ndi

import layout as L
from common import *
from mesh import *
from terrain import solve

STEP = .20


def build():
    z = np.load(WORK / "height.npz"); H, G = z["H"], z["genv"] / 9; P = [solve(px, top, foot, hw, base, 1.18) for px, top, foot, hw, base in L.GLACIER]
    x = np.arange(-104, -22, STEP); y = np.arange(-72, -24, STEP); X, Y = np.meshgrid(x, y); h = sample(H, X, Y); m = sample(G, X, Y); spike = np.zeros_like(X)
    # crests that run down from the nearest summit and fork: folds over the bearing from that summit, finer lower down
    best = np.full(X.shape, -1e9); rib = np.zeros_like(X); big = np.zeros_like(X); wx, wy = X + .9 * fbm(X, Y, .45, 3, seed=301), Y + .9 * fbm(X, Y, .45, 3, seed=302)
    for i, (top, c, rx, rz) in enumerate(P):
        dx, dy = (wx - c[0]) / rx, (wy - c[1]) / rz; r = np.hypot(dx, dy); s = top * (1 - r); a = np.arctan2(dy, dx); k = s > best
        fold = lambda n, o, t: 1 - np.abs(2 * ((a / (2 * np.pi) * n + o + t * r) % 1) - 1)
        b = fold(7, i * .37, .45); f = b * .60 + .40 * fold(17, i * .21, -.8) * smooth(.10, .40, r); spike = np.maximum(spike, top * .20 * np.clip(1 - r / .42, 0, 1) ** 1.35 * (1 + .5 * (b - .5))); f = .62 + (f - .62) * smooth(.02, .22, r); rib = np.where(k, f, rib); big = np.where(k, b, big); best = np.maximum(best, s)
    fine = ridged(X, Y, 1.1, 3, .5, seed=303); body = smooth(.04, .24, m); up = smooth(.10, .95, m); amp = body * (1.1 + 1.0 * np.sin(np.pi * np.clip(up, 0, 1) ** .7)) * smooth(0, .2, 1 - up + .08)
    h2 = h + .06 + amp * (rib - .30) * 1.15 + body * (fine - .45) * .28 + spike; h2 = np.where(body > 0, np.maximum(h2, h + .05 * body), h) - .25 * (1 - smooth(0, .08, m))
    # light: how much of the sky a point sees, and whether the sun reaches it
    gy, gx = np.gradient(h2, STEP, STEP); N = np.dstack([-gx, np.ones_like(gx), -gy]); N /= np.linalg.norm(N, axis=2, keepdims=True); ao = np.clip(1 + sum(k * (h2 - ndi.gaussian_filter(h2, s)) for s, k in ((2, .9), (6, .35), (16, .08))), .30, 1.25)
    S = np.array(json.loads((WORK.parents[1] / "source/public/assets/wereld/wereld.json").read_text())["sun"]); lit = np.ones_like(h2); jj, ii = np.mgrid[:len(y), :len(x)]
    for t in np.geomspace(.3, 16, 22):
        q = ndi.map_coordinates(h2, [jj + S[2] * t / STEP, ii + S[0] * t / STEP], order=1, mode="nearest"); lit = np.minimum(lit, smooth(.10 + .05 * t, -.06, q - h2 - S[1] * t))
    # snow: thick at the top, then only along the crests, with tongues that end in points
    snow = 1.25 * (rib - .58) + .95 * (up - .56) + .16 * fbm(X, Y, .9, 3, seed=305) + .10 * (fine - .5); h2 += .05 * smooth(-.02, .12, snow) * body
    strata = fbm(X * .3, h2 * 1.5 + .4 * X * .2, .6, 3, seed=306); M = Mesh(); keep = m > .015; idx = -np.ones(X.shape, int); idx[keep] = np.arange(keep.sum())
    a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]; ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0); flip = np.abs(h2[:-1, :-1] - h2[1:, 1:]) > np.abs(h2[:-1, 1:] - h2[1:, :-1]); a, b, c, d, flip = (v[ok] for v in (a, b, c, d, flip))
    T = np.where(flip[:, None], np.stack([a, c, b, b, c, d], 1), np.stack([a, c, d, a, d, b], 1)).reshape(-1, 3)
    M.add(np.stack([X[keep], h2[keep], Y[keep]], 1), N[keep], np.stack([X[keep] * .2, Y[keep] * .2], 1), np.stack([np.clip(ao[keep] / 1.25, 0, 1), lit[keep], np.clip(.5 + strata[keep] * .6, 0, 1), np.clip(.5 + snow[keep], 0, 1)], 1), T)
    save_meshes("gletsjer", {"berg": M})


if __name__ == "__main__":
    build()

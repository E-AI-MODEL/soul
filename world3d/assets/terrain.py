"""Height, light and colour of the land, as rasters. Nothing here samples the painted map: only positions come from it."""
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import layout as L
from common import *

T0 = time.time()


def log(*a):
    print(f"{time.time() - T0:5.1f}s", *a, flush=True)


def up(a, n=N):
    return ndi.zoom(a, n / a.shape[0], order=1, grid_mode=True, mode="nearest").astype(np.float32)


def poly_mask(px, h=1.2, blur=1.5, n=1024):
    from PIL import ImageDraw
    x, z = px2w(*np.array(px, float).T, h)
    im = Image.new("L", (n, n))
    ImageDraw.Draw(im).polygon([((a - X0) / (X1 - X0) * n, (b - Z0) / (Z1 - Z0) * n) for a, b in zip(x, z)], fill=255)
    return ndi.gaussian_filter(np.asarray(im, np.float32) / 255, blur / ((X1 - X0) / n))


def erode(h, it=130, rain=0.012, cap=0.9, k_e=0.35, k_d=0.3, evap=0.03, cell=1.0, mask=None):
    """shallow-water pipe model (Mei et al. 2007), enough passes to cut gullies and lay out scree"""
    w = np.zeros_like(h); s = np.zeros_like(h)
    fl, fr, ft, fb = (np.zeros_like(h) for _ in range(4))
    yy, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]].astype(np.float32)
    dt = 0.12
    hard = 1 if mask is None else mask
    for _ in range(it):
        w += rain * dt * 6
        t = h + w
        P = np.pad(t, 1, mode="edge")
        fl = np.maximum(0, fl + dt * 9.8 * (t - P[1:-1, :-2])); fr = np.maximum(0, fr + dt * 9.8 * (t - P[1:-1, 2:]))
        ft = np.maximum(0, ft + dt * 9.8 * (t - P[:-2, 1:-1])); fb = np.maximum(0, fb + dt * 9.8 * (t - P[2:, 1:-1]))
        out = (fl + fr + ft + fb) * dt
        k = np.minimum(1, w / np.maximum(out, 1e-6))
        fl *= k; fr *= k; ft *= k; fb *= k
        inl = np.zeros_like(h)
        inl[:, :-1] += fl[:, 1:]; inl[:, 1:] += fr[:, :-1]; inl[:-1] += ft[1:]; inl[1:] += fb[:-1]
        wm = w
        w = np.maximum(0, w + dt * (inl - fl - fr - ft - fb))
        vx = np.zeros_like(h); vz = np.zeros_like(h)
        vx[:, 1:-1] = (fr[:, :-2] - fl[:, 1:-1] + fr[:, 1:-1] - fl[:, 2:]) / 2
        vz[1:-1] = (fb[:-2] - ft[1:-1] + fb[1:-1] - ft[2:]) / 2
        wb = np.maximum((w + wm) / 2, 0.02)
        vx = np.clip(vx / wb, -6, 6); vz = np.clip(vz / wb, -6, 6)
        gz, gx = np.gradient(h, cell)
        slope = np.sqrt(gx * gx + gz * gz)
        C = cap * np.clip(slope / np.sqrt(1 + slope * slope), 0.03, 1) * np.hypot(vx, vz) * np.clip(w * 4, 0, 1) * 0.12
        e = np.where(C > s, k_e * (C - s), k_d * (C - s)) * hard
        h = h - e * dt * 6; s = s + e * dt * 6
        s = ndi.map_coordinates(s, [yy - vz * dt, xx - vx * dt], order=1, mode="nearest")
        w *= 1 - evap * dt * 6
        # loose material slides: a light thermal pass
        h += 0.06 * (ndi.uniform_filter(h, 3) - h) * np.clip(slope - 1.5, 0, 1)
    return h


def smax(a, b, k):
    return np.where(True, k * np.logaddexp(a / k, b / k), 0)


def facets(X, Z, h, where, size, seed, keep=.12):
    """rock as the map draws it: flat faces that meet in sharp edges. Points sit on crests and in gullies; between them the face is plane."""
    from scipy.interpolate import LinearNDInterpolator
    j, i = np.where(where > .02); j0, j1, i0, i1 = max(j.min() - 4, 0), j.max() + 5, max(i.min() - 4, 0), i.max() + 5; w = np.s_[j0:j1, i0:i1]
    x, z, y, k = X[w], Z[w], h[w], where[w]; c = X[0, 1] - X[0, 0]; n = max(2, int(round(size / c))); rng = np.random.default_rng(seed); P = []
    bend = ndi.gaussian_filter(y, 1.2) - ndi.gaussian_filter(y, n * .9)   # + on a crest, - in a gully
    for a in range(0, y.shape[0], n):
        for b in range(0, y.shape[1], n):
            q = np.abs(bend[a:a + n, b:b + n]) * (1 + .5 * rng.random(bend[a:a + n, b:b + n].shape)); u, v = np.unravel_index(q.argmax(), q.shape); P.append((a + u, b + v))
    for a in (0, y.shape[0] - 1):
        P += [(a, b) for b in (0, y.shape[1] - 1)]
    P = np.unique(np.array(P), axis=0); f = LinearNDInterpolator(np.column_stack([x[P[:, 0], P[:, 1]], z[P[:, 0], P[:, 1]]]), y[P[:, 0], P[:, 1]])(x, z)
    f = np.where(np.isnan(f), y, f); out = h.copy(); out[w] = mix(y, mix(f, y, keep), np.clip(k, 0, 1)); return out


def solve(px, top, foot, hw, base, lean):
    """height, centre and half axes of a mountain that is painted from `top` down to `foot`"""
    zf = float(px2w(px, foot, base)[1]); lo, hi = .2, 60.0
    for _ in range(40):
        H = (lo + hi) / 2
        if float(px2w(px, top, base + H)[1]) + H / lean < zf:
            lo = H
        else:
            hi = H
    c = np.array(px2w(px, top, base + H), float)
    return H, c, float(px2w(px + hw, foot, base)[0] - px2w(px, foot, base)[0]), H / lean


def massif(X, Z, peaks, seed, lean=1.18, arms=None, curve=1.18, rough=1.0, k0=1.02, k1=1.25):
    """Every painted summit is a pyramid of crests: two that draw its outline, one or two that come towards the reader,
    and side crests that fork off. Faces fall from the nearest crest, so light and shadow meet on the ridge."""
    rng = np.random.default_rng(seed)
    wx = X + .9 * fbm(X, Z, 0.13, 3, seed=seed) + .35 * fbm(X, Z, 0.5, 3, seed=seed + 3)
    wz = Z + .7 * fbm(X, Z, 0.13, 3, seed=seed + 9) + .30 * fbm(X, Z, 0.5, 3, seed=seed + 5)
    h = np.zeros_like(X); rel = np.zeros_like(X); cell = X[0, 1] - X[0, 0], Z[1, 0] - Z[0, 0]
    for px, top, foot, hw, base in peaks:
        H, c, rx, rz = solve(px, top, foot, hw, base, lean)
        i0, i1 = [int(np.clip((v - X[0, 0]) / cell[0], 0, X.shape[1])) for v in (c[0] - rx * 1.25 - 2, c[0] + rx * 1.25 + 2)]
        j0, j1 = [int(np.clip((v - Z[0, 0]) / cell[1], 0, X.shape[0])) for v in (c[1] - rz * 1.6 - 2, c[1] + rz * 1.35 + 2)]
        if i1 <= i0 or j1 <= j0:
            continue
        x, z = (wx[j0:j1, i0:i1] - c[0]) / rx, (wz[j0:j1, i0:i1] - c[1]) / rz
        z = np.where(z < 0, z / 1.25, z)
        f = np.zeros_like(x)

        def seg(a, b, ha, hb, k):
            nonlocal f
            d = b - a
            u = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1)
            f = np.maximum(f, ha + (hb - ha) * u - k * np.hypot(x - a[0] - u * d[0], z - a[1] - u * d[1]))

        angles = arms or [rng.uniform(-.02, .16), np.pi - rng.uniform(-.02, .16), np.pi / 2 + rng.uniform(-.5, -.1), np.pi / 2 + rng.uniform(.25, .7), -np.pi / 2 + rng.uniform(-.4, .4)]
        for a in angles:
            p, ht, steps, ln = np.zeros(2), 1.0, 5, rng.uniform(.95, 1.06)
            for t in range(steps):
                a += rng.uniform(-.20, .20)
                q = p + np.array([np.cos(a), np.sin(a)]) * ln / steps
                h2 = max(0, 1 - (t + 1) / steps) ** curve * rng.uniform(.90, 1.08)
                seg(p, q, ht, h2, k0)
                for sd in (-1, 1):
                    if rng.random() < .9 and ht > .14:
                        b = a + sd * rng.uniform(.6, 1.0); l2 = ln * rng.uniform(.20, .36)
                        m1 = p + np.array([np.cos(b), np.sin(b)]) * l2; h3 = ht * rng.uniform(.42, .60)
                        seg(p, m1, ht * .97, h3, k1); seg(m1, m1 + np.array([np.cos(b - sd * .2), np.sin(b - sd * .2)]) * l2 * .7, h3, h3 * .25, k1)
                p, ht = q, h2
        f = np.clip(f, 0, 1.02)
        h[j0:j1, i0:i1] = np.maximum(h[j0:j1, i0:i1], np.where(f > 0, f * H + base * smooth(0, .12, f), 0))
        rel[j0:j1, i0:i1] = np.maximum(rel[j0:j1, i0:i1], f)
    edge = np.clip(rel * 4, 0, 1) * rough
    h += edge * (.60 * (ridged(wx, wz, 0.36, 4, .55, seed + 20) - .4) + .50 * (ridged(X, Z, 0.9, 2, .5, seed + 21) - .4))
    return np.maximum(h, 0), rel


def build_height():
    X, Z = grid(1024)
    cell = (X1 - X0) / 1024
    # ---- the coast as a signed distance, positive inland
    c = L.coast
    ring = np.vstack([c, [[330, c[-1][1]], [330, -400], [-400, -400], [-400, c[0][1]]]])
    from PIL import ImageDraw
    im = Image.new("L", (1024, 1024))
    ImageDraw.Draw(im).polygon([((a - X0) / (X1 - X0) * 1024, (b - Z0) / (Z1 - Z0) * 1024) for a, b in ring], fill=1)
    land = np.asarray(im) > 0
    d = (ndi.distance_transform_edt(land) - ndi.distance_transform_edt(~land)).astype(np.float32) * cell
    d = ndi.gaussian_filter(d, 1.0) + 0.30 * fbm(X, Z, 0.3, 3, seed=3)
    # ---- Tualu
    ix, iz = L.ISLAND["c"]
    di = L.ISLAND["r"] * (1 + 0.16 * fbm(X, Z, 0.2, 2, seed=8)) - np.hypot(X - ix, (Z - iz) * 1.9)
    d = np.maximum(d, di)
    log("coast")
    plain = 0.13 * np.clip(d, 0, 3.4) + 0.85 * smooth(3.2, 14, d) + 0.5 * fbm(X, Z, 0.03, 4, seed=12) * smooth(6, 20, d)
    plain += 0.9 * np.clip(di, 0, 3) * 0.35
    sea = np.maximum(-7.0, 0.16 * d - 0.012 * d * d * (d < 0))
    h = np.where(d > 0, plain, sea)
    # ---- the western cliffs
    cl = np.exp(-(((X - px2w(170, 345, 3)[0]) / 21) ** 2 + ((Z - px2w(170, 345, 3)[1]) / 17) ** 2) ** 1.4)
    cliff = cl * (2.2 * smooth(1.0, 2.0, d + 0.9 * fbm(X, Z, 0.35, 4, seed=5)) + 2.6 * smooth(2.8, 4.2, d + 1.3 * fbm(X, Z, 0.25, 4, seed=6)))
    h = h + cliff
    # ---- Eloria's rolling hills
    eh = poly_mask([(-500, 30), (660, 10), (700, 110), (640, 200), (480, 225), (380, 150), (240, 150), (120, 235), (-300, 200)], 3, 7)
    h += eh * (3.6 + 4.6 * fbm(X, Z, 0.03, 4, seed=31)) * smooth(0, 14, d)
    # ---- the terraces that carry the mountain lakes
    terr = np.zeros_like(X)
    for top, px, blur in L.TERRACES:
        t = poly_mask(px, top, blur)
        t = smooth(.15, .85, t + .16 * fbm(X, Z, .22, 4, seed=36)); t = mix(t, np.floor(t * 4 + .5) / 4, .55 * (t > .02)) if blur < 5 else t
        h = np.maximum(h, mix(h, top, t)); terr = np.maximum(terr, t * (blur < 5))
    # ---- mountains
    g, grel = massif(X, Z, L.GLACIER, 50)
    b, brel = massif(X, Z, L.BERG, 70)
    genv, benv = grel * 9, brel * 9
    # ---- Runevaar: flat tops, a wall, a ledge, a wall, and long gullied skirts
    m = np.zeros_like(X)
    for i, (px, top, foot, hw, ht) in enumerate(L.MESAS):
        H, c, rx, rz = solve(px, top, foot, hw, 1.2, 1.3); w = ht / hw
        ax, az = (X - c[0]) / rx, (Z - c[1]) / rz; an = np.arctan2(az, ax)
        gul = ridged(np.cos(an) * 2.6 + .2 * fbm(X, Z, .2, 3, seed=92), np.sin(an) * 2.6, 1.0, 3, .5, seed=90 + i)
        q = np.hypot(ax, az) * (1 + .10 * fbm(X, Z, .22, 3, seed=95 + i)) ; q1 = q + (.35 - gul) * .07
        skirt = .58 * np.clip(1 - (q1 - w) / (1.02 - w), 0, 1) ** 1.55 * (1 + .55 * (gul - .45) * smooth(w, w + .18, q) * smooth(1, .7, q))
        f = np.maximum(skirt, 0) + .20 * smooth(w * 1.72 + .03, w * 1.52, q1) + .22 * smooth(w * 1.20, w * 1.02, q1)
        m = np.maximum(m, H * f)
    m += np.clip(m / 3, 0, 1) * .30 * (ridged(X, Z, 0.5, 3, seed=97) - 0.5)
    # ---- Telios: a broad cone on spreading ribs, open at the top
    V = L.VOLCANO
    H, c, rx, rz = solve(*V["px"], V["foot"], V["hw"], 1.0, 1.0)
    log("Telios height", round(H + 1, 2), "in layout", V["h"])
    vol, vrel = massif(X, Z, [(*V["px"], V["foot"], V["hw"], 1.0)], 61, 1.0, [i * 2 * np.pi / 13 + .1 * np.sin(i * 5.1) for i in range(13)], 1.5, .8, 1.7, 1.9)
    vr = np.hypot(X - c[0], Z - c[1]); cr = 1.45 * (1 + .12 * noise(X, Z, 62))
    vol = np.where(vrel > 0, np.minimum(np.maximum(vol, (H + .6) * smooth(cr * 2.1, cr * .9, vr)), H + .8 + .4 * noise(X * .9, Z * .9, 64)) - 2.2 * smooth(cr, cr * .45, vr), 0)
    log("landforms")
    h0 = np.where(d > .6, np.maximum(h, np.maximum(np.maximum(g, b), vol) * smooth(0, 5, d)), h)
    rock = np.clip(np.maximum(genv, benv) / 3, 0, 1)
    hard = 0.12 + .6 * rock + 0.5 * np.clip(vol / 3, 0, 1)
    h1 = erode(h0, 16, cell=cell, mask=np.clip(hard, 0, 1.1))
    h1 = mix(ndi.gaussian_filter(h1, 1.0), h1, 0.85)
    h = np.where(d > 1, h1, h0)
    h = np.where(m > .05, np.maximum(h, m + np.minimum(h, 1.2)), h)
    h = facets(X, Z, h, smooth(.05, .35, genv / 9), 1.0, 5, .45); h = facets(X, Z, h, smooth(.08, .4, benv / 9), 1.2, 6, .5)
    log("erosion")
    # ---- lakes
    for l in (L.LAKE_HI, L.LAKE_LO):
        cx, cz = l["c"]
        rx, rz = l["r"]
        q = np.hypot((X - cx) / rx, (Z - cz) / rz) + 0.13 * fbm(X, Z, 0.16, 3, seed=33)
        rim = l["h"] + 0.35 + 0.5 * np.clip(noise(X * 0.4, Z * 0.4, 35), 0, 1)
        ring_ = smooth(1.5, 1.12, q)
        h = mix(h, np.clip(h, rim, rim + 2.5 + 9 * np.clip(q - 1, 0, 1)), ring_)
        h = mix(h, l["h"] - 0.5 - 1.2 * np.clip(1 - q, 0, 1), smooth(1.06, 0.93, q))
    # ---- hill behind the camp, its rock step and pool
    u, v = X - L.CAMP[0], Z - L.CAMP[1]
    hill = 1.5 * np.exp(-(((u - 0.6) / 11) ** 2 + ((v + 15) / 8.5) ** 2) ** 1.3)
    # a rock step, set back so that the built cascade stands in front of it
    hill += 3.2 * smooth(-7.2, -8.6, v + 0.25 * fbm(X, Z, 0.5, 3, seed=41)) * np.exp(-((u - 0.4) / 3.4) ** 4) * smooth(-15, -9.5, v)
    h = h + hill
    # ---- running water cuts its bed
    for pts, hw in ((L.river3(L.STREAM_HI), 0.8), (L.river3(L.RIVER), 0.78)):
        dist, arc = polyline_dist(X, Z, pts[:, [0, 2]])
        seg = np.concatenate([[0], np.cumsum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 2])))])
        surf = np.interp(arc, seg / seg[-1], pts[:, 1]).astype(np.float32)
        w = hw * (1 + 0.12 * noise(X * 0.5, Z * 0.5, 44))
        h = mix(h, np.minimum(np.where(h > .12, np.maximum(h, surf + 0.16), h), surf + 0.5 + 0.25 * dist), smooth(5.0, 1.5, dist))
        h = mix(h, surf - 0.5, smooth(w * 1.25, w * 0.6, dist))
    q = np.hypot(u / 6.3, v / 4.5) + 0.10 * fbm(X, Z, 0.35, 3, seed=47)
    bank = L.POOL_H + 0.22
    near = smooth(1.75, 1.15, q) * smooth(-6, -3.2, v)
    h = mix(h, np.clip(h, bank, bank + 0.15), near * (h > 0.2))
    h = mix(h, L.POOL_H - 0.25 - 1.3 * smooth(1.0, 0.5, q), smooth(1.05, 0.94, q))
    # the meadow lies low along the stream, no trench between tent and water
    dist, _ = polyline_dist(X, Z, L.river3(L.RIVER)[:, [0, 2]])
    low = smooth(-20, -17, u) * smooth(-3, -5, u) * smooth(-7.5, -5, v) * smooth(6, 4, v)
    h = mix(h, np.minimum(h, L.POOL_H + .16 + .075 * dist), low * (h > .3))
    # the falls keep their chute open: nothing of the wall may stand in front of the water
    import water
    for f, hw in ((water.BERG_HI_FALL, 2.1), (water.BERG_LO_FALL, 2.3)):
        p = water.px3(f); p = np.vstack([p, p[-1] + (p[-1] - p[-2]) * (1, 0, 1) * 2.0]); dist, arc = polyline_dist(X, Z, p[:, [0, 2]])
        sg = np.concatenate([[0], np.cumsum(np.hypot(np.diff(p[:, 0]), np.diff(p[:, 2])))]); y = np.interp(arc, sg / sg[-1], p[:, 1]).astype(np.float32)
        h = mix(h, np.minimum(h, y - .35), smooth(hw * 1.35, hw * .8, dist))
    # swamp pan
    sx, sz = L.SWAMP
    q = np.hypot((X - sx) / 15, (Z - sz) / 7) + 0.3 * fbm(X, Z, 0.12, 3, seed=49)
    h = mix(h, 0.95 + 0.22 * fbm(X, Z, 0.25, 3, seed=50), smooth(1.1, 0.75, q))
    # shallow pools between the bare trees
    pool = smooth(.02, .30, fbm(X * .8, Z * 1.5, .16, 3, seed=52) + .10) * smooth(1.0, .7, q); h = mix(h, .45 + 0 * h, pool)
    layers = dict(d=d, terr=terr, rock=rock, genv=genv, benv=benv, mesa=m, vol=vol, eh=eh, cl=cl, vrel=vrel, vr=vr, swamp=smooth(1.1, 0.7, q))
    log("water beds")
    return h.astype(np.float32), {k: v.astype(np.float32) for k, v in layers.items()}


def detail(h, l):
    """upsample and add what the 1/3-unit grid cannot hold"""
    H = ndi.zoom(h, 2, order=3, grid_mode=True, mode="nearest").astype(np.float32)
    X, Z = grid()
    rough = up(np.clip(l["rock"] + np.clip(l["vol"] / 4, 0, 1) + l["cl"] * 0.8 + np.clip(l["mesa"] / 4, 0, 1) * 0.6, 0, 1))
    wet = smooth(0.0, 0.5, H)
    H += rough * (1 - .35 * smooth(.05, .35, up(l['genv']) / 9)) * wet * (0.26 * (ridged(X, Z, 0.7, 4, seed=101) - 0.35)) + (1 - rough) * 0.07 * fbm(X, Z, 0.9, 3, seed=103) * wet
    return H


if __name__ == "__main__":
    h, l = build_height()
    H = detail(h, l)
    np.savez(WORK / "height.npz", h=h, H=H, **l)
    log("saved", H.min(), H.max())
    gz, gx = np.gradient(H, DZ, DX)
    nrm = np.stack([-gx, np.ones_like(H), -gz]); nrm /= np.linalg.norm(nrm, axis=0)
    sh = np.clip(nrm[0] * SUN[0] + nrm[1] * SUN[1] + nrm[2] * SUN[2], 0, 1) * 0.85 + 0.15
    col = np.where(H[None] < 0, np.array([40, 110, 130])[:, None, None], np.array([220, 200, 160])[:, None, None]) * sh
    Image.fromarray(col.transpose(1, 2, 0).clip(0, 255).astype(np.uint8)).resize((1500, 1250)).save(WORK / "hill.png")

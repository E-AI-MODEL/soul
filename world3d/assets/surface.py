"""Where things grow, when they appear, how the light falls and what colour the ground has."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import layout as L
from common import *
from terrain import log, poly_mask, up

PF, PR = (np.array(v) for v in ((np.sin(L.PLAIN["head"]), -np.cos(L.PLAIN["head"])), (np.cos(L.PLAIN["head"]), np.sin(L.PLAIN["head"]))))


def on_plain(x, z):
    """across the picture (0..1) and how far off, seen from the reader's place on the Vlaktes van Borealis"""
    a, b = x - L.PLAIN["eye"][0], z - L.PLAIN["eye"][1]; d = a * PF[0] + b * PF[1]; return .5 + (a * PR[0] + b * PR[1]) / (1.399 * np.maximum(d, 1.0)), d


KINDS = ["king", "spar", "broad", "wide", "round", "conifer", "acacia", "palm", "blossom", "shrub", "rock", "dead", "tuft"]
CROWN = {"king": (0.80, .62), "spar": (.26, 1.0), "broad": (0.36, 1.0), "wide": (0.48, 0.9), "round": (.40, 1.0), "conifer": (0.24, 1.0), "acacia": (0.62, 0.8), "palm": (0.4, 0.9), "blossom": (0.42, 0.95), "shrub": (0.7, 1.0), "rock": (0.7, 0.7)}


def births(x, z):
    """seconds after the start at which the ground at x, z turns from paint into land (emergence runs 0..8)"""
    x, z = np.asarray(x, np.float32), np.asarray(z, np.float32)
    shore = px2w(230, 655)
    t = 1.0 + np.hypot(x - shore[0], z - shore[1]) * 0.0135
    for c, r, t0, k in ((px2w(330, 200, 14), 34, 1.1, .022), (px2w(930, 160, 12), 40, 1.8, .018), (px2w(1340, 200, 15), 52, 2.3, .022), (L.VOLCANO["c"], 24, 3.0, .03), (px2w(330, 110, 5), 75, 1.5, .012)):
        q = np.hypot(x - c[0], z - c[1])
        t = mix(t, t0 + q * k, smooth(r, r * 0.72, q))
    return t


def jitter(step, rng, x0=X0, x1=X1, z0=Z0, z1=Z1):
    xs, zs = np.meshgrid(np.arange(x0, x1, step), np.arange(z0, z1, step * 0.9))
    xs = xs + (np.arange(xs.shape[0]) % 2)[:, None] * step / 2
    return (xs + rng.uniform(-.38, .38, xs.shape) * step).ravel(), (zs + rng.uniform(-.38, .38, zs.shape) * step).ravel()


def scatter(H, l):
    rng = np.random.default_rng(29)
    gz, gx = np.gradient(ndi.gaussian_filter(H, 2), DZ, DX)
    slope = np.hypot(gx, gz)
    G = lambda layer, x, z: sample(layer, x, z)
    camp_forest = poly_mask([(232, 428), (300, 412), (400, 412), (480, 392), (566, 398), (690, 470), (792, 520), (706, 540), (676, 572), (560, 630), (470, 640), (240, 628), (192, 580), (206, 520), (176, 498)], 2, 1.2)
    south = poly_mask([(246, 668), (420, 676), (590, 660), (716, 604), (850, 612), (1000, 655), (1200, 712), (1360, 742), (1560, 738), (1560, 850), (1330, 890), (1120, 960), (980, 945), (760, 890), (560, 800), (400, 748), (290, 694)], 1, 1.2)
    eloria = poly_mask([(-420, 36), (640, 24), (694, 120), (632, 214), (500, 226), (420, 168), (300, 150), (170, 214), (60, 262), (-200, 215)], 5, 3)
    bergw = poly_mask([(1060, 282), (1120, 236), (1200, 176), (1300, 130), (1380, 130), (1460, 120), (1640, 110), (1640, 440), (1400, 424), (1300, 372), (1180, 338), (1100, 320)], 6, 2.5) * smooth(5.4, 3.4, l["benv"]) * 1.4 + poly_mask([(1290, 360), (1540, 380), (1540, 440), (1330, 410), (1240, 372)], 3, 3)
    bergw = np.clip(bergw, 0, 1)
    gfoot = poly_mask([(150, 262), (260, 262), (320, 290), (300, 330), (230, 336), (160, 300)], 2, 2)
    firline = poly_mask([(232, 428), (300, 410), (480, 390), (566, 396), (792, 516), (690, 560), (600, 530), (480, 480), (330, 470), (240, 452)], 2, 2)
    firs = poly_mask([(680, 612), (760, 590), (1000, 655), (1230, 712), (1230, 745), (900, 708), (700, 662)], 1, 2)
    river = L.river3(L.RIVER)[:, [0, 2]]
    out = {k: [] for k in KINDS}
    cu, cv = L.CAMP

    def clear(x, z):
        u, v = x - cu, z - cv
        q = np.hypot(u / 8.4, (v) / 6.6)
        ok = q > 1
        ok &= ~((u > -16) & (u < -6) & (v > -5.6) & (v < 1.0))          # the meadow with the tent
        ok &= ~((np.abs(u + 5) < 3.4) & (v > 1) & (v < 10.5))            # the landing stage
        ok &= ~((np.abs(u) < 5.2) & (v < -4) & (v > -11.5))               # the rocks and the fall
        ok &= polyline_dist(x[None], z[None], L.CAMP + np.array(L.APPROACH))[0][0] > 2.3
        return ok

    def add(kind, x, z, size, var=0.34, sink=0.05):
        y = G(H, x, z) - sink * size
        sea = ~((np.abs(x - cu + 5.9) < 3.4) & (z - cv > 1) & (z - cv < 15)) | (kind in ('shrub', 'tuft'))   # the way in from the shore stays open
        x, y, z, size = (np.broadcast_to(q, x.shape)[sea] for q in (x, y, z, size))
        for a in zip(x, y, z, size * (1 + rng.uniform(-var, var, len(x))), rng.uniform(0, 2 * np.pi, len(x)), rng.random(len(x))):
            out[kind].append(a)

    def common_ok(x, z, smax=1.3, dmin=2.6, rmin=1.7):
        rd, _ = polyline_dist(x[None], z[None], river)
        for a in (L.LAKE_HI, L.LAKE_LO):   # the view onto the lakes stays open, most of all from the south
            rd = np.where(np.hypot((x - a["c"][0]) / a["r"][0], (z - a["c"][1] - a["r"][1] * .35) / (a["r"][1] * 1.45)) < 1.35, 0, rd)
        rd = np.where(G(l["vol"], x, z) > .5, 0, rd)
        return (G(slope, x, z) < smax) & (G(l["d"], x, z) > dmin) & (rd[0] > rmin) & clear(x, z) & ((np.hypot(x - L.SPRUCE[0], (z - L.SPRUCE[1] - 4) * .55) > 6.8)) & \
            (np.hypot(x - L.ARCH[0], z - L.ARCH[1]) > 5) & (np.hypot((x - L.ARCH[0]) / 15, (z - L.ARCH[1]) / 5.5) > 1)

    # the two woods: firs on the painted fir line, leaf trees elsewhere
    x, z = jitter(2.75, rng)
    w = np.maximum(G(camp_forest, x, z), G(south, x, z))
    clump = fbm(x, z, 0.09, 3, seed=7)
    k = (rng.random(len(x)) < w * (0.92 + 0.5 * clump)) & common_ok(x, z)
    x, z = x[k], z[k]
    fz = np.maximum(G(firline, x, z), G(firs, x, z))
    fir = rng.random(len(x)) < np.clip(1.25 * fz + .05 + .22 * (fbm(x, z, .12, 2, seed=61) > .12), 0, .97)
    near = np.hypot(x - cu, z - cv) < 15
    add("conifer", x[fir], z[fir], np.where(near[fir], 7.2, 8.4), 0.26)
    x, z, near = x[~fir], z[~fir], near[~fir]
    # leaf trees: a few giants, many middling ones, and low ones in between
    r = rng.random(len(x)); size = np.select([r < .20, r < .68], [8.6, 6.4], 4.6) * np.where(near, .80, 1)
    kind = rng.choice(["broad", "wide", "round"], len(x), p=[.42, .33, .25])
    pink = np.zeros(len(x), bool)
    for px, py, rr in ((733, 652, 3.2), (757, 755, 3.4), (1005, 778, 3.8), (960, 770, 1.5), (1235, 820, 1.8)):   # exactly where they flower on the map
        q = px2w(px, py, 5.0); pink |= np.hypot(x - q[0], z - q[1]) < rr
    for kd in ("broad", "wide", "round"):
        m = (kind == kd) & ~pink; add(kd, x[m], z[m], size[m], .16)
    add("blossom", x[pink], z[pink], np.full(pink.sum(), 6.0), .12)
    # Eloria, and the green folds of Berg en Dal and the Gletsjer
    x, z = jitter(4.0, rng)
    k = (rng.random(len(x)) < G(eloria, x, z) * 0.95) & common_ok(x, z, 1.5) & (G(l["genv"], x, z) < 1.2)
    x, z = x[k], z[k]; r = rng.random(len(x)); size = np.select([r < .25, r < .7], [9.6, 7.6], 5.6)
    q = px2w(543, 176, 6); q2 = px2w(430, 100, 6); pink = (np.hypot(x - q[0], z - q[1]) < 5.2) | (np.hypot(x - q2[0], z - q2[1]) < 3.5)
    kind = rng.choice(["broad", "wide", "round"], len(x), p=[.4, .35, .25])
    for kd in ("broad", "wide", "round"):
        m = (kind == kd) & ~pink; add(kd, x[m], z[m], size[m], .16)
    add("blossom", x[pink], z[pink], np.full(pink.sum(), 8.0), .12)
    x, z = jitter(2.1, rng)
    k = (rng.random(len(x)) < np.maximum(G(bergw, x, z), G(gfoot, x, z)) * (0.86 + 0.7 * fbm(x, z, 0.10, 3, seed=77))) & common_ok(x, z, 1.5, 1.5)
    x, z = x[k], z[k]; r = rng.random(len(x))
    add("broad", x[r < .6], z[r < .6], np.full((r < .6).sum(), 3.7), .32); add("shrub", x[r >= .6], z[r >= .6], np.full((r >= .6).sum(), 1.9), .35)
    # the plain: umbrella trees where the panorama has them
    for px, py, s in ((775, 400, 3.4), (850, 432, 2.3), (922, 322, 4.0), (1030, 348, 4.0), (1135, 350, 2.9), (1105, 392, 2.7), (1040, 445, 3.3), (1088, 414, 2.3), (880, 474, 0), (1085, 525, 1.9),
                      (1182, 512, 2.8), (700, 400, 2.6), (1000, 585, 2.8), (560, 268, 3), (1240, 560, 2.5)):
        if s:
            a, b = px2w(np.array([px]), np.array([py]), 1.4); u, far = on_plain(a[0], b[0])
            if 2 < far < 60 and abs(u - .5) < .60:   # the painted night view decides what stands in it
                continue
            add("acacia", a, b, np.array([s * 1.45]), 0.1)
    for u, far, s in ((.212, 24, 3.7), (.323, 31, 3.0), (.384, 42, 3.3), (.461, 40, 3.2), (.415, 46, 3.4), (.631, 38, 3.2), (.700, 43, 3.1), (.777, 31, 3.2), (.910, 26, 5.7), (.975, 34, 3.2), (.846, 44, 3.3), (.255, 45, 3.2)):
        a = L.PLAIN["eye"] + PF * far + PR * (u - .5) * 2 * .4663 * 1.5 * far; add("acacia", a[:1], a[1:], np.array([s]), .05)   # as the night illustration has them
    add("king", L.KING[:1] + 0, L.KING[1:] + 0, np.array([7.2]), 0)
    add("spar", L.SPRUCE[:1] + 0, L.SPRUCE[1:] + 0, np.array([15.9]), 0); q = out["spar"][0]; out["spar"][0] = (q[0], q[1] + 8.0, *q[2:])
    # palms on Tualu and along the painted west coast
    ix, iz = L.ISLAND["c"]
    a = np.array([-3.4, -1.4, .3, 1.9, 3.5, -2.3, .9]); b = np.array([-.3, .6, -.7, .5, -.3, .5, .2])
    add("palm", ix + a, iz + b, np.array([4.8, 4.2, 6.2, 5.8, 4.6, 3.4, 5.0]), 0.05)
    a, b = px2w(np.array([206, 190, 202, 214, 200, 212, 242, 228, 330, 400]), np.array([446, 452, 512, 506, 562, 556, 626, 612, 700, 738]), .5)
    add("palm", a, b, np.full(10, 3.7), 0.2)
    # the forgotten swamp
    sx, sz = L.SWAMP
    a = np.array([-11, -7.6, -4.2, -1, 2.6, 6.2, 9.6, 12.6, -2.6, 4.2, 8, -8.8, .9]); b = np.array([.5, -1.6, 1.2, -2.2, 1.6, -1.4, .8, -1.2, 3.2, -4, 3.4, 2.8, 4.6])
    add("dead", sx + a, sz + b, np.array([4.6, 6, 5, 7, 6, 6.8, 5.2, 4.6, 4, 5, 4, 4, 3.6]), 0.1)
    r = np.random.default_rng(77); a, b = r.uniform(-15, 15, 260), r.uniform(-7, 7, 260); y = G(H, sx + a, sz + b); k = (y > .78) & (y < 1.02)   # reeds along the water's edge
    add("tuft", sx + a[k], sz + b[k], np.full(int(k.sum()), .75), .4)
    # shrubs: hems of the woods, rags across the plain, island undergrowth
    x, z = jitter(1.9, rng)
    woods = np.maximum(np.maximum(G(camp_forest, x, z), G(south, x, z)), G(eloria, x, z) * .4)
    hem = np.clip(4 * woods * (1 - woods), 0, 1)
    rags = np.clip((fbm(x * 0.55, z * 1.7, 0.085, 3, seed=15) - 0.05) * 4.0, 0, 1) * (1 - woods)
    isl = smooth(4.9, 4.1, np.hypot(x - ix, (z - iz) * 1.9))
    k = (rng.random(len(x)) < 0.55 * hem + 0.62 * rags * smooth(-150, -110, z) + .16 * woods) & (G(slope, x, z) < 1) & (G(l["d"], x, z) > 1.8) & common_ok(x, z, 1, 1.8, 1.35) & (G(l["swamp"], x, z) < .3) | (rng.random(len(x)) < isl * .9)
    k &= G(l["vol"], x, z) < .8
    # the open plain of Borealis: the map leaves it bare around its name, and the night illustration paints only grass there
    u, far = on_plain(x, z); k &= ~((far > -4) & (far < 46) & (np.abs(u - .5) < .62)) & ~((far > 0) & (far < 80) & (np.abs(u - .5) < .55) & (G(H, x, z) > 3))
    add("shrub", x[k], z[k], np.where(rags[k] > .1, 1.35, 1.0), 0.45, 0.1)
    # rocks along the tide line and at the feet of the mountains
    x, z = jitter(2.1, rng)
    d = G(l["d"], x, z)
    tide = np.exp(-((d - 1.4) / 1.2) ** 2) * np.clip(0.34 + 1.6 * fbm(x, z, 0.09, 3, seed=19), 0, 1)
    sea_ = (d < -1.5) & (d > -9) & (z > 0) & (rng.random(len(x)) < .02)
    foot = np.exp(-((G(l["benv"], x, z) + G(l["genv"], x, z) - 1.2) / .8) ** 2) * .16 * (G(l["benv"], x, z) + G(l["genv"], x, z) > .3)
    k = ((rng.random(len(x)) < tide * 1.05 + foot) & (d > -1) | sea_) & clear(x, z)
    rd, _ = polyline_dist(x[None], z[None], river)
    k &= rd[0] > 1.1
    k &= (G(l["vol"], x, z) < .3) & (G(H, x, z) < 5)
    add("rock", x[k], z[k], np.full(k.sum(), 1.15), 0.6, 0.18)
    for k in ("shrub", "rock", "tuft"):
        out[k] = [p for p in out[k] if not L.on_shore(p[0], p[2])]
    for k in ("broad", "wide", "round", "conifer", "shrub", "blossom"):   # nothing grows high on the snow
        out[k] = [p for p in out[k] if float(G(l["genv"], p[0], p[2])) < 2.6]
    return {k: np.array(v, np.float32).reshape(-1, 6) for k, v in out.items()}, dict(camp_forest=camp_forest, south=south, eloria=eloria, bergw=bergw)


def canopy(H, inst, extra=()):
    """top surface of everything that blocks light"""
    T = H.copy()
    for kind, arr in inst.items():
        if kind not in CROWN:
            continue
        rk, top = CROWN[kind]
        for x, y, z, s, _, _ in arr:
            stamp(T, x, z, rk * s, lambda q: y + s * top * (0.45 + 0.55 * np.sqrt(np.clip(1 - q * q, 0, 1))) if kind != "conifer" else y + s * (1 - 0.8 * q))
    for f in extra:
        f(T)
    return T


def stamp(T, x, z, r, f):
    r = r * 1.12
    i0, i1 = int((x - r - X0) / DX), int((x + r - X0) / DX) + 2
    j0, j1 = int((z - r - Z0) / DZ), int((z + r - Z0) / DZ) + 2
    i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, N), min(j1, N)
    if i1 <= i0 or j1 <= j0:
        return
    xs = X0 + (np.arange(i0, i1) + .5) * DX; zs = Z0 + (np.arange(j0, j1) + .5) * DZ
    q = np.hypot(xs[None] - x, zs[:, None] - z) / r
    an = np.arctan2(zs[:, None] - z, xs[None] - x); q = q * (1 + .13 * np.sin(an * 5 + x) + .10 * np.sin(an * 9 + z * 3))   # crowns are not discs
    T[j0:j1, i0:i1] = np.where(q < 1, np.maximum(T[j0:j1, i0:i1], f(q)), T[j0:j1, i0:i1])


def shift(a, dx, dz):
    return ndi.shift(a, (-dz / ((Z1 - Z0) / a.shape[0]), -dx / ((X1 - X0) / a.shape[1])), order=1, mode="nearest", prefilter=False)


def sunlight(H, T):
    """direct sun on the ground: slope, and shadow cast by land and canopy with a growing penumbra"""
    gz, gx = np.gradient(H, DZ, DX)
    inv = 1 / np.sqrt(1 + gx * gx + gz * gz)
    ndl = np.clip((-gx * SUN[0] + SUN[1] - gz * SUN[2]) * inv, 0, 1)
    hl = np.hypot(SUN[0], SUN[2]); tan = SUN[1] / hl
    vis = np.ones_like(H)
    s = 0.25
    small_T, small_H = T, H
    while s < 48:
        q = shift(small_T, SUN[0] / hl * s, SUN[2] / hl * s) - (small_H + s * tan)
        vis = np.minimum(vis, np.clip(0.5 - q / (0.16 * s + 0.12), 0, 1))
        s *= 1.11
    return ndl, .10 + .90 * vis


def skylight(H, T):
    h = H.reshape(N // 2, 2, N // 2, 2).mean((1, 3)); t = T.reshape(N // 2, 2, N // 2, 2).mean((1, 3))
    acc = np.zeros_like(h)
    for a in np.arange(12) / 12 * 2 * np.pi + .2:
        hor = np.zeros_like(h)
        for s in (0.5, 0.9, 1.5, 2.6, 4.4, 7.5, 13):
            hor = np.maximum(hor, (shift(t, np.cos(a) * s, np.sin(a) * s) - h) / s)
        acc += 1 - hor / np.sqrt(1 + hor * hor)
    return acc / 12


def col(*c):
    return np.array(c, np.float32)[None, None]


def albedo(H, l, masks, inst):
    X, Z = grid()
    U = lambda k: up(l[k])
    d, rock, mesa, vol = U("d"), U("rock"), U("mesa"), U("vol")
    gz, gx = np.gradient(H, DZ, DX)
    slope = np.hypot(gx, gz)
    n1, n2, n3 = fbm(X, Z, 0.05, 4, seed=201), fbm(X * .6, Z * 1.7, 0.35, 4, seed=202), fbm(X, Z, 1.4, 3, seed=203)
    streak = fbm(X * .35, Z * 2.2, 0.9, 3, seed=204)
    log("noise")
    c = mix(col(.70, .455, .18), col(.86, .605, .29), smooth(-.5, .5, n1 + .5 * n2)[..., None])
    c = mix(c, col(.56, .50, .15), (smooth(.0, .6, n2 + .3 * n3) * .55)[..., None])
    c = mix(c, col(.47, .41, .15), (smooth(.05, .55, streak + .5 * n1) * .42)[..., None])   # dry grass lies in long olive strokes
    c = c * (1 + .20 * streak + .12 * n3)[..., None]
    woods = np.clip(up(masks["camp_forest"]) + up(masks["south"]), 0, 1)
    shade = woods
    jung = np.clip(up(masks["eloria"]) + up(masks["bergw"]) * .9, 0, 1)
    riv, _ = polyline_dist(*grid(1024), L.river3(L.RIVER)[:, [0, 2]])
    green = np.clip(shade + jung + smooth(4.2, 1.2, up(riv) + 1.1 * n2) * .75 + smooth(.2, .7, n1 + .7 * n2) * .42, 0, 1)
    gcol = mix(col(.33, .40, .095), col(.52, .55, .16), smooth(-.4, .6, n2 + .6 * n3)[..., None])
    gcol = mix(gcol, col(.22, .27, .085), (np.clip(shade + jung, 0, 1) * .6 * smooth(-.5, .4, n1 - .3 * n3))[..., None])
    c = mix(c, gcol, green[..., None])
    # bare rock where it is steep
    rk = np.clip(rock + U("cl") * .9 + smooth(2, 5, H) * np.clip(U("eh"), 0, 1) * .3, 0, 1)
    strata = fbm(X * .25 + H * .2, Z * .25 + H * 1.3, .9, 4, seed=205)
    rc = mix(col(.37, .265, .185), col(.80, .60, .38), smooth(-.5, .6, strata * .8 + .7 * n3 + .3 * n2)[..., None])
    cool = .55 * up((l["genv"] > l["benv"]).astype(np.float32))
    rc = mix(rc, mix(col(.30, .27, .30), col(.62, .55, .52), smooth(-.4, .5, strata + n3 * .4)[..., None]), cool[..., None])
    steep = smooth(.42, .95, slope + .18 * n2 + .10 * n3) * rk
    steep = np.maximum(steep, smooth(.30, .52, up(l['benv']) / 9 + .16 * n2 + .08 * n3))
    steep = np.maximum(steep, smooth(.30, .75, slope + .2 * n2) * smooth(.02, .2, up(l['terr'])))
    steep = np.maximum(steep, smooth(.06, .2, up(l['genv']) / 9 + .06 * n2))
    c = mix(c, rc, steep[..., None])
    # grass climbs the gentler flanks of Berg en Dal
    climb = smooth(.46, .22, up(l['benv']) / 9 + .2 * n2) * smooth(1.35, .7, slope + .3 * n3) * up(np.clip(l["benv"] / 2, 0, 1)) * .9
    c = mix(c, mix(col(.34, .40, .11), col(.56, .54, .17), smooth(-.4, .5, n3 + n2)[..., None]), climb[..., None])
    # snow lies high on the Gletsjer and runs down its crests; dark rock stays bare in the gullies
    gr = up(l["genv"]) / 9; gullies = ridged(X + .6 * n2, Z * .7, .9, 3, .5, seed=207)
    face = np.clip(gx * .8 + gz * .25, -1, 1)
    sn = smooth(.34, .60, gr + .30 * n2 + .22 * (gullies - .45) + .10 * n3 - .16 * np.clip(slope - 1.3, 0, 2) + .06 * face) * smooth(.06, .2, gr)
    c = mix(c, mix(col(.80, .84, .95), col(.97, .96, .95), smooth(-.2, .5, face)[..., None]), sn[..., None])
    # Runevaar: bands of red rock
    band = fbm(X * .05, H * 1.15 + .35 * n2, 1.0, 3, seed=206)
    mc = mix(col(.56, .20, .14), col(.90, .47, .29), smooth(-.45, .5, band)[..., None]) * (1 + .15 * n3)[..., None]
    mc = mix(mc, col(.83, .55, .26), (smooth(.55, .25, slope) * .7)[..., None])
    c = mix(c, mc, smooth(.15, 1.2, mesa)[..., None])
    # Telios: ash and basalt, and lava that runs down the gullies
    vc = mix(col(.135, .105, .115), col(.37, .275, .26), smooth(-.45, .5, strata + .5 * n3)[..., None])
    c = mix(c, vc, smooth(.04, .22, up(l['vrel']) + .08 * n2)[..., None])
    V = L.VOLCANO; vr = np.hypot(X - V["c"][0], Z - V["c"][1]); lava = smooth(1.25, .7, vr)
    Hs = ndi.gaussian_filter(H, 1.6); sz, sx = np.gradient(Hs, DZ, DX)
    for a0, ln, wd in ((1.45, 11, .21), (.95, 14, .18), (.45, 17, .17), (2.15, 14, .18), (2.75, 12, .16), (.1, 9, .15), (3.1, 7, .14)):
        p = V["c"] + 1.3 * np.array([np.cos(a0), np.sin(a0)]); line = [p]; v = np.array([np.cos(a0), np.sin(a0)])
        for _ in range(int(ln / .3)):
            g = -np.array([float(sample(sx, *p)), float(sample(sz, *p))]); v = .55 * v + .45 * g / (np.hypot(*g) + .12); p = p + v / (np.hypot(*v) + 1e-6) * .3; line.append(p)
        line = np.array(line)[::2]; x0, x1 = line[:, 0].min() - 2, line[:, 0].max() + 2; z0, z1 = line[:, 1].min() - 2, line[:, 1].max() + 2
        i0, i1, j0, j1 = int((x0 - X0) / DX), int((x1 - X0) / DX), int((z0 - Z0) / DZ), int((z1 - Z0) / DZ); w = np.s_[j0:j1, i0:i1]
        dist, arc = polyline_dist(X[w], Z[w], line)
        lava[w] = np.maximum(lava[w], smooth(wd, wd * .2, dist + .10 * np.abs(n3[w])) * smooth(1, .55, arc))
    c = mix(c, col(.30, .075, .03), lava[..., None])
    # creases dark, crests light: the way the ink on the map gives rock its form
    cur = sum(k * (ndi.gaussian_filter(H, s0) - ndi.gaussian_filter(H, s0 * 2.2)) for s0, k in ((1.0, 2.6), (2.6, 1.5), (6, .7)))
    form = np.clip(steep + smooth(.15, 1.2, mesa) + smooth(.04, .2, up(l['vrel'])), 0, 1)
    c = c * (1 + np.clip(cur, -.62, .50) * form)[..., None]
    # the shore
    sand = smooth(3.1, 2.1, d + 1.1 * n2) * smooth(1.7, .95, H) * (1 - .8 * steep)
    sc = mix(col(.86, .71, .46), col(.96, .84, .60), smooth(-.5, .5, n3 + n2)[..., None])
    sc = mix(sc, col(.74, .60, .40), (smooth(.16, .02, H))[..., None])
    c = mix(c, sc, sand[..., None])
    c = mix(c, col(.62, .60, .42), smooth(.02, -.5, H)[..., None])
    # wet banks and beds
    c = mix(c, col(.34, .30, .18), (smooth(1.25, .8, up(riv)) * (H > .1) * .6)[..., None])
    sw = U("swamp")
    c = mix(c, mix(col(.27, .30, .15), col(.45, .45, .21), smooth(-.3, .4, n2)[..., None]), (sw * .92)[..., None])
    c = mix(c, col(.17, .17, .10), (sw * smooth(1.05, .82, H) * .9)[..., None])   # wet mud around the pools
    # the trodden meadow around the tent
    u, v = X - L.CAMP[0], Z - L.CAMP[1]
    tr = smooth(1.15, .5, np.hypot((u + 10.6) / 4.2, (v + 2.0) / 2.9) + .25 * n2)
    c = mix(c, col(.66, .52, .30), (tr * .75)[..., None])
    fl = smooth(1.5, 1.1, np.hypot(u / 11, (v + 3) / 10)) * smooth(1.0, 1.12, np.hypot(u / 5.2, v / 3.8)) * (v < 2.5) * (u > -9) * (1 - lava)
    fl = np.maximum(fl, smooth(4.2, 2.6, up(riv) + .8 * n2) * smooth(-27, -22, u) * smooth(9, 6, np.abs(u + 9) - 8) * smooth(9, 7, np.abs(v)))
    c = mix(c, mix(col(.20, .21, .10), col(.33, .33, .14), smooth(-.4, .5, n3 + n2)[..., None]), (fl * .85)[..., None])   # forest floor
    return np.clip(c, 0, 1), np.clip(lava, 0, 1)


if __name__ == "__main__":
    z = np.load(WORK / "height.npz")
    H = z["H"]; l = {k: z[k] for k in z.files if k != "H"}
    inst, masks = scatter(H, l)
    print({k: len(v) for k, v in inst.items()})
    T = canopy(H, inst)
    log("canopy")
    Lx, LY = L.LAKE_LO["c"]
    wl = np.where(H < 0, 0, H)
    ndl, vis = sunlight(wl, T)
    log("sun")
    # the beach is the bright seam between wood and sea
    sd = smooth(3.4, 2.0, up(l["d"])) * smooth(1.9, 1.0, H); vis = np.maximum(vis, .78 * sd)
    openp = smooth(.6, .1, up(np.clip(masks['camp_forest'] + masks['south'] + masks['eloria'] + masks['bergw'], 0, 1))) * smooth(.3, .0, up(l['vrel'])) * smooth(.6, .1, up(l['benv'])) * smooth(.6, .1, up(l['genv'])) * (up(l['mesa']) < .1)
    vis = mix(vis, np.maximum(vis, .34), openp)     # out on the plain the sky fills the shadows
    sky = skylight(wl, T)
    log("sky")
    c, lava = albedo(H, l, masks, inst)
    log("albedo")
    # instances carry the cast shadow of the land (not of their neighbours) and their birth second
    sh = np.ones_like(H); hl = np.hypot(SUN[0], SUN[2])
    s = 1.0
    while s < 48:
        sh = np.minimum(sh, np.clip(.5 - (shift(H, SUN[0] / hl * s, SUN[2] / hl * s) - (H + 2.5 + s * SUN[1] / hl)) / (.14 * s), 0, 1)); s *= 1.2
    for k, a in inst.items():
        b = births(a[:, 0], a[:, 2])
        grow = {"shrub": .5, "rock": .25, "conifer": 1.1, "palm": 1.5, "acacia": 1.7, "dead": 1.6, "king": 2.6, "spar": 3.0}.get(k, 1.2)
        inst[k] = np.column_stack([a, b + grow + a[:, 5] * .7, sample(sh, a[:, 0], a[:, 2])]).astype(np.float32)
    np.savez(WORK / "surface.npz", ndl=ndl, vis=vis, sky=sky, albedo=(c * 255).astype(np.uint8), lava=lava, **{"i_" + k: v for k, v in inst.items()})
    lin = c ** 2.2
    img = lin * (ndl * vis)[..., None] * 2.2 * col(1, .86, .62) + lin * up(sky)[..., None] * .55 * col(.7, .8, 1.0)
    Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((1500, 1250)).save(WORK / "surface.png")
    log("done")

"""Seamless grey tiles (rock, bark, wood, ground), a noise tile for water and edges, and lit cumulus sprites. All generated."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from common import ROOT, smooth, mix

OUT = ROOT / "source/public/voorproef/wereld"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(77)


def spec(n, beta, lo=1, hi=None, ax=1.0, ay=1.0):
    """tileable noise by spectrum, unit variance"""
    f = np.fft.fft2(rng.normal(size=(n, n)))
    k = np.fft.fftfreq(n) * n
    r = np.hypot(k[None] * ax, k[:, None] * ay)
    a = np.where(r > 0, 1 / np.maximum(r, 1) ** beta, 0) * (r >= lo) * (1 if hi is None else r <= hi)
    q = np.fft.ifft2(f * a).real
    return (q / q.std()).astype(np.float32)


def worley(n, cells, sy=1.0):
    p = rng.random((cells * cells, 2)) * .9 + .05
    gx, gy = np.meshgrid(np.arange(cells), np.arange(cells))
    p = (p + np.stack([gx.ravel(), gy.ravel()], 1)) / cells
    from scipy.spatial import cKDTree
    t = cKDTree(np.mod(p * [1, 1], 1), boxsize=1)
    x, y = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)
    d, i = t.query(np.stack([x.ravel(), y.ravel()], 1), k=2)
    return d[:, 0].reshape(n, n) * cells, (d[:, 1] - d[:, 0]).reshape(n, n) * cells, i[:, 0].reshape(n, n)


def norm(a, lo=1, hi=99):
    p, q = np.percentile(a, [lo, hi])
    return np.clip((a - p) / (q - p), 0, 1)


def save(name, a, q=82):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(OUT / name, quality=q, method=6)
    print(name, (OUT / name).stat().st_size // 1024, "KiB")


def main():
    n = 512
    # rock: broad hollows, grain, a few cracks
    d, e, _ = worley(n, 5)
    wx = spec(n, 1.6, 2, 30)
    crack = smooth(.0, .09, ndi.map_coordinates(e, np.mgrid[0:n, 0:n] + np.stack([wx, spec(n, 1.6, 2, 30)]) * 9, order=1, mode="wrap"))
    rock = norm(spec(n, 1.35, 2)) * .62 + norm(spec(n, .6, 20)) * .38
    save("steen.webp", rock * (.55 + .45 * crack))
    # bark: long plates with deep grooves
    g = np.abs(spec(n, 1.5, 3, 60, 1.0, 5.5))
    save("schors.webp", norm(.75 * norm(-np.exp(-g * 2.6)) + .25 * norm(spec(n, .8, 8, None, 1, 2.5))))
    # wood: growth lines along v, pores
    l = spec(n, 1.1, 4, None, 1.0, 26.0)
    save("hout.webp", .7 * norm(l) + .3 * norm(spec(n, .5, 30, None, 1, 9)))
    # ground: crumbs, blades, litter
    d, e, i = worley(n, 46)
    save("grond.webp", .45 * norm(spec(n, 1.0, 3)) + .30 * norm(spec(n, .4, 40)) + .25 * norm(rng.random(i.max() + 1)[i] * smooth(.0, .25, e)))
    a = np.dstack([norm(spec(256, 1.5, 2)), norm(spec(256, 1.0, 5)), norm(1 - np.abs(spec(256, 1.45, 2, 40)))])
    save("ruis.webp", a, 92)
    # cumulus: soft puffs painted from the back to the front, each with a sunlit shoulder and a shaded foot
    cells = []
    for s, (w, flat) in enumerate(((1.0, .5), (.78, .62), (.9, .74), (1.0, .36))):
        r = np.random.default_rng(300 + s)
        m = 512
        yy, xx = np.mgrid[0:m, 0:m].astype(np.float32) / m
        wob = .016 * spec(m, 1.5, 4); wob2 = .016 * spec(m, 1.5, 4)
        L_, Al = np.full((m, m), .5, np.float32), np.zeros((m, m), np.float32)
        puffs = []
        for k in range(330):
            a = r.uniform(-1, 1)
            top = (1 - a * a) ** .7 * flat * .60 * (.62 + .55 * np.sin(a * 5.3 + s * 2) ** 2)
            t = r.random() ** .75
            R = r.uniform(.022, .085) * (1.25 - abs(a) * .6) * (1.15 - .45 * t)
            puffs.append((t + r.normal(0, .16), .5 + a * .38 * w, .76 - t * top, R, t))
        puffs.sort(key=lambda q: -q[0])
        for _, x, y, R, t in puffs:
            dx, dy = (xx - x + wob) / R, (yy - y + wob2) / R
            q = dx * dx + dy * dy
            al = np.clip(1.25 * (1 - q), 0, 1) ** 1.3 * .82
            lum = np.clip(.60 + .30 * t + .26 * (dx * .55 - dy * .83) + .05 * r.normal(), 0, 1)
            L_ = L_ * (1 - al) + lum * al
            Al = Al + (1 - Al) * al
        low = smooth(.42, .80, yy)
        Al = Al * smooth(.80, .66, yy + wob * 1.5)
        cells.append(np.dstack([np.clip(L_ * (1.04 - .34 * low), 0, 1), low, L_, Al]))
    A = np.vstack([np.hstack(cells[:2]), np.hstack(cells[2:])])
    Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).save(OUT / "wolken.webp", quality=80, alpha_quality=85, method=6, exact=True)
    print("wolken", (OUT / "wolken.webp").stat().st_size // 1024)
    import shutil
    from common import WORK
    shutil.copy(WORK / "foliage.webp", OUT / "blad.webp")


if __name__ == "__main__":
    main()

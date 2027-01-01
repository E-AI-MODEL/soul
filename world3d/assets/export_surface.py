"""Terrain grid for pack.mjs, the baked images, and the planting list."""
import json
import struct

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import layout as L
from common import *
from surface import KINDS, births

OUT = ROOT / "source/public/voorproef/wereld"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    z = np.load(WORK / "height.npz"); s = np.load(WORK / "surface.npz")
    H = z["H"]
    h = H.reshape(1024, 2, 1024, 2).mean((1, 3)).astype(np.float32)
    X, Z = grid(1024)
    (WORK / "terrain.f32").write_bytes(h.tobytes() + births(X, Z).astype(np.float32).tobytes())
    save_json("terrain.json", {"n": 1024, "x0": X0, "z0": Z0, "dx": (X1 - X0) / 1024, "dz": (Z1 - Z0) / 1024, "camp": [float(v) for v in L.CAMP]})
    Image.fromarray(s["albedo"]).save(OUT / "land-kleur.webp", quality=84, method=6)
    sun = s["ndl"] * s["vis"]
    Image.fromarray((np.clip(sun, 0, 1) ** .6 * 255).astype(np.uint8)).save(OUT / "land-zon.webp", quality=80, method=6)
    sky = np.clip(.16 + .84 * s["sky"], 0, 1)
    d = z["d"]
    shore = np.clip(.5 + .5 * np.sign(-d) * (np.abs(d) / 24) ** .5, 0, 1)
    lava = s["lava"].reshape(1024, 2, 1024, 2).mean((1, 3))
    # grey pictures only: image chroma is stored coarsely and would leak one layer into the other
    Image.fromarray((np.hstack([sky, shore]) * 255).astype(np.uint8)).save(OUT / "land-licht.webp", quality=84, method=6)
    vx, vz = L.VOLCANO["c"]; R = 18.0
    ix, iz = np.meshgrid(vx - R + (np.arange(512) + .5) / 512 * 2 * R, vz - R + (np.arange(512) + .5) / 512 * 2 * R)
    Image.fromarray((sample(s["lava"], ix, iz) * 255).astype(np.uint8)).save(OUT / "lava.webp", quality=80, method=6)
    # instances: 8 x uint16: x, y, z, size, turn, variation, birth, shade
    blob, index, n = [], {}, 0
    for k in KINDS:
        a = s["i_" + k]
        if not len(a):
            continue
        a = a[np.argsort(a[:, 2])]
        # split by distance to the camp, so that near ones can be drawn richer
        q = np.hypot(a[:, 0] - L.CAMP[0], a[:, 2] - L.CAMP[1])
        for nm, m in ((k, q >= 27), (k + "@camp", q < 27)):
            b = a[m]
            if not len(b):
                continue
            e = np.stack([(b[:, 0] + 200) / 400, (b[:, 1] + 10) / 60, (b[:, 2] + 200) / 400, b[:, 3] / 16, b[:, 4] / (2 * np.pi), b[:, 5], b[:, 6] / 10, b[:, 7]], 1)
            blob.append((np.clip(e, 0, 1) * 65535).round().astype("<u2").tobytes()); index[nm] = [n, len(b)]; n += len(b)
    (OUT / "planten.bin").write_bytes(b"".join(blob))
    hero = dict(HERO)
    sc = {"hero": hero, "sun": SUN.tolist(), "bounds": [X0, X1, Z0, Z1], "lava": [float(vx - R), float(vz - R), 2 * R], "plants": index, "camp": [float(L.CAMP[0]), L.POOL_H, float(L.CAMP[1])],
          "places": {"volcano": [float(L.VOLCANO["c"][0]), L.VOLCANO["h"], float(L.VOLCANO["c"][1])], "whale": [float(v) for v in L.WHALE], "island": [float(v) for v in L.ISLAND["c"]], "spruce": [float(L.SPRUCE[0]), float(L.SPRUCE[1]), float(sample(H, *L.SPRUCE))]}}
    (OUT / "wereld.json").write_text(json.dumps(sc))
    for f in sorted(OUT.iterdir()):
        print(f.name, f.stat().st_size // 1024, "KiB")


if __name__ == "__main__":
    main()

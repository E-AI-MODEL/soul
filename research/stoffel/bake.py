"""Bake tileable UV albedo fields. Python, Pillow, scipy, numpy."""

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

rng = np.random.default_rng(42)
for name, col, w, h in [
    ("kop", "a4b82b", 1024, 512),
    ("huid", "a6b632", 512, 512),
    ("schild", "71351e", 1024, 512),
    ("buik", "ffbf1e", 512, 256),
    ("iris", "914113", 512, 128),
    ("rand", "f48a18", 512, 128),
]:
    v, u = np.mgrid[:h, :w]
    u = (u + 0.5) / w
    v = (v + 0.5) / h
    c = np.broadcast_to(list(bytes.fromhex(col)), (h, w, 3)).astype(float).copy()
    light = rng.normal(0, 0.026, u.shape)
    if name in ("huid", "kop", "schild"):
        a, b = {"kop": (70, 34), "huid": (44, 30), "schild": (54, 16)}[name]
        y, x = np.mgrid[-1 : b + 1, :a]
        p = np.stack((x + 0.5 * (y % 2), y), -1).reshape(-1, 2) + rng.uniform(
            -0.24, 0.24, (x.size, 2)
        )
        d, i = cKDTree(np.concatenate([p + [k * a, 0] for k in (-1, 0, 1)])).query(
            np.stack((a * u, b * v), -1), k=2
        )
        edge = d[:, :, 1] - d[:, :, 0]
        light += (
            rng.normal(0, 0.039, len(p))[i[:, :, 0] % len(p)]
            - np.exp(-edge * 16) * (0.38 if name == "schild" else 0.175)
            + 0.066 * np.exp(-(((edge - 0.14) / 0.09) ** 2))
        )
        if name == "kop":
            x = (u - 0.5) * 6.283
            mask = np.exp(-((x / 1.18) ** 4) - ((v - 0.36) / 0.394) ** 4)
            c += mask[:, :, None] * [81, 29, -5]
            c += np.exp(-(((abs(x) - 0.85) / 0.32) ** 2) - ((v - 0.367) / 0.068) ** 2)[
                :, :, None
            ] * [30, -39, -6]
            light *= 1 - 0.66 * mask
    if name == "iris":
        light += (
            0.35 * np.cos(6.283 * u)
            + rng.normal(0, 0.105, w)[None, :]
            - 0.74 * np.exp(-v * 15)
        )
    if name == "buik":
        for t in (u * 10, v * 6):
            d = abs(t - np.round(t))
            light += -0.43 * np.exp(-((d / 0.022) ** 2)) + 0.09 * np.exp(
                -(((d - 0.074) / 0.032) ** 2)
            )
    if name == "rand":
        d = abs(u * 26 - np.round(u * 26))
        light += -0.4 * np.exp(-((d / 0.023) ** 2)) + 0.08 * np.exp(
            -(((d - 0.08) / 0.04) ** 2)
        )
    Image.fromarray(
        np.clip(c * (1 + light[:, :, None]), 0, 255).astype("uint8")[::-1]
    ).save(name + ".png")

"""Bake tileable UV albedo fields. Python, Pillow, scipy, numpy."""

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

rng = np.random.default_rng(42)
for name, col, w, h in [
    ("kop", "a0b92e", 1024, 512),
    ("huid", "a1b22b", 512, 512),
    ("schild", "6b361d", 1024, 512),
    ("buik", "ffbc21", 2048, 1024),
    ("iris", "9d4e1b", 512, 128),
    ("rand", "ed760c", 512, 128),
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
            rng.normal(0, 0.029, len(p))[i[:, :, 0] % len(p)]
            - np.exp(-edge * 16) * (0.38 if name == "schild" else 0.115)
            + 0.066 * np.exp(-(((edge - 0.14) / 0.09) ** 2))
        )
        if name == "kop":
            x = (u - 0.5) * 6.283
            mask = np.exp(-((x / 1.18) ** 4) - ((v - 0.35) / 0.345) ** 4)
            c += mask[:, :, None] * [89, 26, -5]
            c += np.exp(-(((abs(x) - 0.85) / 0.32) ** 2) - ((v - 0.367) / 0.068) ** 2)[
                :, :, None
            ] * [30, -39, -6]
            light *= (1 - 0.62 * mask) * np.clip(11 * (1 - v), 0, 1)
            light *= np.clip((1 - v) * 5, 0, 1)
            c -= np.exp(-(((abs(x) - 0.59) / 0.34) ** 2) - ((v - 0.646) / 0.14) ** 2)[
                :, :, None
            ] * [28, 38, 10]
    if name == "iris":
        x = np.sin(2 * np.pi * (u - 0.5)) * np.sin(np.pi * v)
        z = -np.cos(np.pi * v)
        r = np.hypot(x, z)
        theta = np.arctan2(z, x)
        light += (
            -0.45 * z
            - 0.86 * r**6
            + 0.08 * np.cos(theta * 127 + 2 * r)
            + 0.034 * np.sin(theta * 219)
        )
    if name == "buik":
        # Longitudinal line and transverse scute boundaries follow the convex belly.
        x = np.sin(2 * np.pi * (u - 0.5)) * np.sin(np.pi * v)
        y = -np.cos(2 * np.pi * (u - 0.5)) * np.sin(np.pi * v)
        z = -np.cos(np.pi * v)
        phi = np.arctan2(y, -z)
        edge = np.minimum(abs(x), abs(abs(x) - 0.767))
        dist = phi * 4.55 / np.pi - 0.027 * x * x
        d = np.minimum(edge, np.abs(dist - np.round(dist)) * 1.13)
        d = np.minimum(d, np.minimum(abs(dist + 1.49), abs(dist + 2.49)) * 1.13)
        light += -0.48 * np.exp(-((d / 0.018) ** 2)) + 0.108 * np.exp(
            -(((d - 0.029) / 0.015) ** 2)
        )
        c += np.maximum(0, -z[:, :, None]) * [0, 13, 0]
    if name == "rand":
        d = abs(u * 26 - np.round(u * 26))
        light += -0.4 * np.exp(-((d / 0.023) ** 2)) + 0.08 * np.exp(
            -(((d - 0.08) / 0.04) ** 2)
        )
    Image.fromarray(
        np.clip(c * (1 + light[:, :, None]), 0, 255).astype("uint8")[::-1]
    ).save(name + ".png")

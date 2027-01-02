"""Common surface coordinates for sculpture, pigment, barb height and roughness."""

import numpy as np
from numpy import sin, cos, pi, exp, sqrt, abs
from pathlib import Path

tiles = {
    "head": (0, 0, 2048, 704),
    "body": (0, 704, 2048, 640),
    "eye": (0, 1344, 512, 512),
    "ear": (512, 1344, 320, 512),
}
for i in range(4):
    tiles[f"wing{i}"] = (832 + i * 304, 1344, 304, 512)
for i, n in enumerate(
    "petal foot upper lower claw velvet tongue brow pollen ivory".split()
):
    tiles[n] = (204 * i, 1856, 204, 192)


def sat(x):
    return np.clip(x, 0, 1)


def smooth(x):
    t = sat(x)
    return t * t * (3 - 2 * t)


def gauss(x, y):
    return exp(-x * x - y * y)


def mix(a, b, q):
    return np.asarray(a) + (np.asarray(b) - a) * np.asarray(q)[..., None]


# Latitude lofts. Horizontal sections through the closed, resting bird.
head_z = [-98, -92, -77, -55, -26, 4, 36, 64, 82, 91, 97]
body_z = [10, 18, 36, 70, 113, 142, 163, 178, 190, 196]


def loft(u, v, head):
    a = (u - 0.5) * 2 * pi
    if head:
        z = -0.999 * 98 * cos(pi * v)
        rx = np.interp(z, head_z, [1, 52, 87, 108, 116, 114, 106, 88, 60, 37, 1])
        ry = np.interp(z, head_z, [1, 54, 87, 104, 111, 109, 98, 78, 54, 34, 1])
        cy = 0
    else:
        z = 103 - 93 * cos(pi * v)
        rx = np.interp(z, body_z, [1, 44, 68, 85, 89, 85, 77, 66, 43, 1])
        ry = np.interp(z, body_z, [1, 56, 89, 111, 118, 111, 98, 83, 56, 1])
        cy = np.interp(z, body_z, [5, 9, 13, 16, 14, 9, 8, 7, 5, 4])
    x = rx * sin(a)
    if head:
        # Blended facial discs with recessed sockets, soft projecting cheek and chin.
        face = smooth((1.36 - abs(a)) / 0.52)
        disc = gauss((abs(x) - 48) / 46, (z + 12) / 72)
        cheek = gauss((abs(x) - 64) / 45, (z + 40) / 28)
        socket = gauss((abs(x) - 49) / 28, (z + 7) / 22)
        cy = face * (
            -15 * disc - 18 * cheek + 10 * socket - 7 * gauss(x / 35, (z + 41) / 31)
        )
        bib = sat((1.35 - abs(a)) / 0.36) * sat(
            (65 - z + 0.27 * abs(x) - 42 * exp(-((x / 21) ** 2))) / 24
        )
    else:
        bib = smooth((1.05 - abs(a) - 0.11 * sin(z * 0.036)) / 0.38)
    return a, z, rx, ry, cy, bib


def flakes(u, v, head):
    a, z, rx, ry, cy, bib = loft(u, v, head)
    # Interleaved rows with a separate phase per rank and split shafts.
    t = (z + (0.085 * abs(rx * sin(a)) if head else 10 * abs(sin(a)))) / (
        20 if head else 31
    )
    t = t + 0.07 * sin(8 * a + 1.3 * t) + 0.06 * sin(17 * a)
    best = 0
    for shift in (-1, 0, 1):
        row = np.floor(t) + shift
        p = (
            u * (33 if head else 23)
            + 0.5 * row
            + 0.07 * sin(a * 13 + t)
            + 0.055 * cos(7 * row + a * 5)
        )
        dx = (p + 0.5) % 1 - 0.5
        id = (np.floor(p + 0.5) % (33 if head else 23)) * 11 + row * 73
        h = t - row - 1.13 * dx**2 - 0.17 * sin(id * 3) - 0.045 * cos(11 * dx + id)
        val = smooth(h * 10) * (1 - 0.55 * sat(h)) * sat(1 - 3.5 * dx**2)
        pick = val > best
        if shift == -1:
            key, shaft, height = id, dx, h
        key = np.where(pick, id, key)
        shaft = np.where(pick, dx, shaft)
        height = np.where(pick, h, height)
        best = np.maximum(best, val)
    return best, key, shaft, height, bib


def plumage(u, v, head):
    a, z, rx, ry, cy, bib = loft(u, v, head)
    relief, key, dx, h, bib = flakes(u, v, head)
    x = rx * sin(a)
    fiber = sin(750 * dx + 8 * sin(h * 5 + key) + 5 * sin(dx * 31) + key)
    c = relief + 0.18 * sin(key * 2) + 0.11 * sin(key * 9) + 0.09 * sin(key)
    dark = mix([76, 29, 16], [223, 128, 67], c * 0.93 + 0.12 * sin(v * 4))
    cream = mix([187, 102, 48], [255, 224, 182], 0.41 + 0.55 * relief + 0.16 * sin(key))
    if head:
        disc = gauss((abs(x) - 48) / 60, z / 66)
        cheek = gauss((abs(x) - 76) / 20, (z + 40) / 14)
        cream = mix([238, 167, 108], [255, 235, 203], 0.1 + 0.94 * disc + 0.13 * relief)
        cream = mix(cream, [255, 125, 101], cheek * 0.84)
        cream = mix(cream, [134, 71, 39], 0.6 * gauss((abs(x) - 48) / 35, (z + 7) / 25))
        cream = mix(cream, [213, 138, 84], 0.4 * sat((-z - 61) / 25))
        bib = smooth((bib - 0.23 + 0.22 * relief + 0.19 * sin(key)) / 0.65)
        # Feathers converge down the central forehead.
        bib = np.where(
            (abs(a) < 0.6) & (z > 0),
            sat(bib + 0.47 * (1 - relief) * sat(1 - z / 85)),
            bib,
        )
    else:
        spot = gauss((dx + 0.04 * sin(key)) / 0.083, (h - 0.66) / 0.145)
        cream = mix(cream, [126, 52, 21], 0.82 * spot * sat(0.5 + sin(key) * 0.75))
        cream *= 0.8 + 0.24 * sat(z / 125)[..., None]
        bib = sat(bib + 0.17 * (relief - 0.45))
    dark = mix(dark, [169, 83, 39], smooth((abs(cos(v * pi)) - 0.83) / 0.17) * 0.95)
    if head:
        # Refine the crown in planar coordinates where longitude converges.
        X, Y = sin(a) * rx, cos(a) * ry
        row = np.floor((Y + 0.1 * X) / 17)
        u0 = (X / 17 + row * 0.5 + 0.5) % 1 - 0.5
        v0 = (Y / 17 + 0.1 * X / 17) % 1
        g = gauss(u0 / 0.32, (v0 - 0.45) / 0.42)
        tint = mix([223, 138, 76], [115, 43, 17], g)
        polar = smooth((z - 77) / 18)
        dark = mix(dark, tint, polar)
        relief = relief * (1 - polar) + polar * g
    dark *= (
        np.array([0.94, 0.88, 0.79]) - 0.24 * sat((z - 35) / 46)[..., None]
        if head
        else np.array([0.98, 0.93, 0.85])
    )
    cream *= np.array([1.06, 1.0, 0.92])
    col = mix(dark, cream, bib)
    bump = relief * (1 - 0.83 * bib if head else 1 - 0.55 * bib)
    down = sin(6 * x + 4 * sin(2 * a + z * 0.14) + 0.13 * z + sin(x * 0.83 + z * 0.18))
    return (
        col + (fiber * 6 + down * bib * 8)[..., None],
        0.8 + 0.05 * fiber,
        0.25 + 0.48 * bump + 0.05 * fiber,
    )


def paint(name, u, v):
    if name in ("head", "body"):
        return plumage(u, v, name == "head")
    x = 2 * u - 1
    y = 2 * v - 1
    if name == "eye":
        # The iris sits slightly inwards and the upper lid shades the cornea.
        X = (x + 0.153) * 1.39
        Y = y - 0.01
        r = np.hypot(X, Y)
        p = np.arctan2(Y, X)
        radial = sin(p * 111 + 1.4 * sin(27 * p) + 7 * r) + sin(p * 169 - r * 23)
        honey = (
            sat((-Y + 0.26) * 1.26) * smooth((r - 0.52) * 4) * smooth((0.916 - r) * 8)
        )
        col = mix([21, 6, 5], [221, 100, 21], honey + 0.1 * honey * radial)
        col = mix(col, [10, 5, 8], smooth((0.54 - r) * 38))
        col = mix(
            col,
            [255, 234, 216],
            smooth((r - 0.856) * 60)
            * (0.98 - 0.55 * sat(y + 0.03) ** 2 - 0.36 * sat(x) ** 4),
        )
        col = mix(
            col, [133, 136, 157], gauss((X + 0.1) / 0.53, (Y - 0.36) / 0.20) * 0.4
        )
        col = mix(
            col, [255, 252, 238], smooth((0.135 - np.hypot(X - 0.24, Y - 0.34)) * 47)
        )
        return col, 0.21, 0.45
    if name.startswith("wing") or name == "ear":
        q = 3 if name == "ear" else int(name[-1])
        veins = sin(301 * v - 52 * abs(x) + 4 * sin(21 * x) + cos(122 * v))
        lum = 0.31 + 0.66 * v - 0.19 * x * x + 0.06 * veins + 0.12 * exp(-abs(x) * 32)
        if name == "ear":
            lum += (
                0.45 * abs(x)
                + 0.15 * sin(144 * x + 5 * sin(v * 6))
                - 0.36 * gauss(x / 0.6, (v - 0.51) / 0.46)
            )
        return (
            mix(
                [73, 24, 14],
                [[161, 77, 40], [195, 96, 44], [222, 121, 63], [248, 159, 87]][q],
                lum,
            ),
            0.79,
            0.6 + 0.08 * veins + 0.13 * exp(-abs(x) * 26),
        )
    if name == "petal":
        veins = sin(41 * x + cos(6 * v))
        return (
            mix(
                [151, 0, 39],
                [255, 53, 133],
                0.21 + 1.05 * sqrt(v) + 0.08 * veins - 0.21 * x * x,
            ),
            0.57,
            0.52 + 0.05 * veins,
        )
    palette = {
        "upper": ([224, 73, 3], [255, 185, 13]),
        "lower": ([180, 43, 4], [252, 118, 9]),
        "foot": ([211, 67, 0], [255, 161, 10]),
        "claw": ([37, 10, 7], [102, 49, 26]),
        "velvet": ([15, 4, 7], [46, 12, 11]),
        "tongue": ([149, 7, 23], [250, 60, 63]),
        "brow": ([68, 27, 13], [148, 72, 31]),
        "pollen": ([240, 80, 0], [255, 208, 19]),
        "ivory": ([215, 130, 68], [255, 221, 179]),
    }
    return (
        mix(*palette[name], 0.16 + 0.84 * v - 0.12 * x * x),
        0.37 if name in ("upper", "claw") else 0.61,
        0.5,
    )


if __name__ == "__main__":
    from PIL import Image

    rng = np.random.default_rng(16)
    maps = np.zeros((2048, 2048, 5), np.uint8)
    for name, (x, y, w, h) in tiles.items():
        v, u = np.mgrid[0:h, 0:w].astype("f")
        u = sat((u - 9) / (w - 19))
        v = sat(1 - (v - 9) / (h - 19))
        rgb, rough, bump = paint(name, u, v)
        noise = rng.normal(size=u.shape) * (1 if name == "eye" else 4)
        a = maps[y : y + h, x : x + w]
        a[:, :, :3] = np.clip(rgb + noise[..., None], 0, 255)
        a[:, :, 3] = np.clip(rough * 255 + noise, 0, 255)
        a[:, :, 4] = np.clip(bump * 255 + noise, 0, 255)
    for n, z in [
        ("ink", maps[:, :, :3]),
        ("rough", maps[:, :, 3]),
        ("height", maps[:, :, 4]),
    ]:
        Image.fromarray(z).save("work/" + n + ".png")

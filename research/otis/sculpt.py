"""Otis. Field coordinates in mm, Y up. Orthographic source origin (121,209)."""

import json
from pathlib import Path

import fast_simplification as fs
import numpy as np
import trimesh as tm
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from skimage.measure import marching_cubes

from pack import save

depth = json.loads(Path("guide.json").read_text())["depth"]
hip = np.ptp(depth["35"]) / 2
neck = np.ptp(depth["95"]) / 2
skull = np.ptp(depth["155"]) / 2
stoneZ = depth["75"][1] + 9
R = Rotation.from_euler("zy", [15, -9], degrees=True).as_matrix()
O = np.array([-7.7, 150, 3])


def head(v):
    return np.asarray(v) @ R.T + O


def local(x, y, z):
    return [a * (x - O[0]) + b * (y - O[1]) + c * (z - O[2]) for a, b, c in R.T]


def ball(x, y, z, a, b, c, i, j, k):
    return (
        np.sqrt(((x - a) / i) ** 2 + ((y - b) / j) ** 2 + ((z - c) / k) ** 2) - 1
    ) * min(i, j, k)


def join(a, b, k):
    return np.minimum(a, b) - np.maximum(k - abs(a - b), 0) ** 2 / (4 * k)


def segment(x, y, z, A, B, r, s):
    u, v, w = np.subtract(B, A).astype("f")
    i, j, k = x - A[0], y - A[1], z - A[2]
    t = np.clip((i * u + j * v + k * w) / (u * u + v * v + w * w), 0, 1)
    return (
        np.sqrt((i - u * t) ** 2 + (j - v * t) ** 2 + (k - w * t) ** 2)
        - r
        - (s - r) * t
    )


def field(x, y, z):
    # Pear, neck, folded haunch, hock
    m = abs(x)
    d = ball(x, y, z, 0, 43, 0, 35, 45, hip)
    d = join(d, ball(x, y, z, 0, 90, -1, 29.6, 48, neck + 6), 15)
    d = join(d, ball(m, y, z, 30, 27, -2, 19.4, 27.8, 30), 6)
    d = join(d, ball(m, y, z, 20, 45, -14, 20, 30, 19), 8)
    d = join(d, ball(m, y, z, 32, 6, 20, 16.5, 9, 18), 4)
    for i in range(5):
        d = join(
            d,
            ball(
                m,
                y,
                z,
                19 + i * 6.5,
                4,
                34 - abs(i - 2) * 1.8,
                3.85,
                10 - abs(i - 2) * 1.4,
                11,
            ),
            0.6,
        )
    # Curved, flattened swimming tail
    path = [
        (1, 19, -25, 21),
        (-8, 15, -44, 18),
        (-30, 14, -54, 15.5),
        (-56, 14.8, -57, 14.25),
        (-78, 13, -55, 11.5),
        (-92, 12, -52, 7),
    ]
    tail = 999
    for (a, b, c, i), (e, f, g, j) in zip(path, path[1:]):
        tail = np.minimum(tail, segment(x, y * 1.13, z, (a, b, c), (e, f, g), i, j))
    d = join(d, tail, 13)
    # Elbow to wrist, sculpted around the pebble
    d = join(d, segment(m, y, z, (21, 95, 4), (28, 68, 25), 9.5, 11), 8)
    d = join(d, segment(m, y, z, (28, 68, 25), (17, 64, 40), 11, 9), 6)
    for i in range(3):
        d = join(
            d,
            segment(
                m,
                y,
                z,
                (18, 67 - i * 4, 44),
                (9 + i, 71 - i * 5, 52 - i * 2),
                3.65,
                3.0,
            ),
            0.85,
        )
    d = join(d, segment(m, y, z, (18, 69, 40), (13, 75, 45), 4, 3), 2)
    # Vault, cheeks, chin. Recessed orbits and pinnae.
    u, v, w = local(x, y, z)
    u = abs(u)
    h = ball(u, v, w, 0, 1.5, -1, 45, 43, skull + 2.5)
    h = join(h, ball(u, v, w, 20, -12.25, 14, 28.8, 19.25, 26), 8)
    h = join(h, ball(u, v, w, 0, -24, 31, 21, 10.6, 16), 4)
    h = join(h, ball(u, v, w, 11.5, -18, 46, 13.8, 10.5, 15), 0.8)
    h = join(h, ball(u, v, w, 0, -10, 37, 14, 13, 15), 3)
    h = -join(-h, ball(u, v, w, 21, 1, 34, 11.5, 10, 10), 2.2)
    h = join(h, ball(u, v, w, 21, 10, 25, 13, 7, 8), 5)
    h = join(h, ball(u, v, w, 40, 22, 0, 11.8, 13, 8), 4)
    h = -join(-h, ball(u, v, w, 41, 22, 7, 8, 9, 7), 2)
    return np.maximum(0.05 - y, join(d, h, 10))


def surface():
    axis = [
        np.arange(a, b, 1, dtype="f") for a, b in [(-105, 63), (-5, 208), (-80, 75)]
    ]
    x, y, z = [i for i in np.ix_(*axis)]
    grid = np.concatenate(
        [field(x, Y, z) for Y in np.array_split(y, 12, axis=1)], axis=1
    )
    v, f, *_ = marching_cubes(grid, 0, allow_degenerate=False)
    mesh = tm.Trimesh(v + [a[0] for a in axis], f[:, ::-1], process=False)
    tm.smoothing.filter_taubin(mesh, iterations=8)
    if mesh.volume < 0:
        mesh.invert()
    return mesh


def paint(v):
    x, y, z = v.T
    u, b, w = local(x, y, z)
    a = abs(u)
    c = np.tile([150.0, 86, 50], (len(x), 1))

    def brush(t, color):
        r = np.clip(t, 0, 1)[:, None]
        c[:] = c * (1 - r) + np.array(color) * r

    brush((y - 105) / 90, [178, 111, 74])
    brush((52 - y) / 35, [110, 55, 26])
    brush(
        (23 - abs(x) - 0.003 * (y - 60) ** 2)
        / 6
        * np.clip((z - 10) / 10, 0, 1)
        * (y < 120)
        * (z < 41),
        [238, 189, 145],
    )
    brush(
        np.minimum((z - 25) / 8, (84 - y) / 5) * np.clip((y - 50) / 5, 0, 1),
        [108, 56, 32],
    )
    brush(np.minimum((18 - y) / 7, (z - 15) / 10), [94, 48, 30])
    brush(
        np.minimum.reduce([(-b - 6 + 0.08 * a) / 4, (w - 6) / 10, (y - 100) / 7]),
        [255, 219, 179],
    )
    brush(
        np.minimum.reduce([(w - 40) / 4, (-b - 8) / 4, (26 - a) / 4, (y - 102) / 5]),
        [255, 224, 187],
    )
    brush(
        1.45 - ((a - 20) / 14) ** 2 - ((b - 1) / 13) ** 2 - ((w - 33) / 15) ** 2,
        [113, 57, 33],
    )
    brush(
        (1 - ((a - 41) / 9) ** 2 - ((b - 23) / 10) ** 2 - ((w - 4) / 9) ** 2) * 2,
        [76, 33, 18],
    )
    # Creases between toes and fingers
    brush(
        np.minimum.reduce(
            [
                (17 - y) / 7,
                (z - 28) / 8,
                (0.5 - np.cos((abs(x) - 19) * np.pi / 3.25)) * 0.45,
            ]
        ),
        [46, 19, 12],
    )
    brush(
        np.minimum.reduce(
            [
                (z - 43) / 6,
                (21 - abs(x)) / 6,
                (73 - y) / 3,
                (y - 59) / 2,
                (0.5 - np.cos((y - 70) * np.pi / 2.5)) * 0.4,
            ]
        ),
        [61, 24, 13],
    )
    brush(
        np.minimum.reduce([(y - 125) / 8, (w - 19) / 6, (b - 11) / 6, (27 - a) / 12])
        * 0.12,
        [98, 46, 25],
    )
    brush(
        np.minimum.reduce(
            [
                (z - 31) / 4,
                (12 - y) / 4,
                (y - 3) / 4,
                np.cos((abs(x) - 19) * np.pi / 3.25),
            ]
        )
        * 0.4,
        [154, 90, 62],
    )
    # Warm guard hair along temples, ear rims and the crown.
    brush(np.clip((b - 31) / 11, 0, 1) * np.clip((y - 130) / 15, 0, 1), [202, 136, 97])
    brush(
        np.clip((a - 42) / 9, 0, 1)
        * np.clip((y - 116) / 12, 0, 1)
        * np.clip((b + 6) / 10, 0, 1),
        [201, 130, 88],
    )
    # Directional root-to-tip variation at the shoulder and cheek edges.
    brush(
        np.minimum.reduce([(abs(x) - 24) / 7, (y - 78) / 10, (125 - y) / 16]) * 0.35,
        [195, 124, 78],
    )
    brush(
        np.minimum.reduce([(a - 39) / 8, (-b - 4) / 9, (w - 1) / 8, (y - 110) / 10])
        * 0.68,
        [255, 229, 192],
    )
    # Shadow in the cleft below the paired whisker pads.
    brush(
        np.minimum.reduce([(w - 40) / 6, (-b - 25) / 4, (21 - a) / 6, (y - 100) / 9])
        * 0.35,
        [141, 78, 48],
    )
    # Keep the muzzle cleft and the dark orbital fold in soft shadow.
    brush(
        np.minimum.reduce([(w - 40) / 8, (-b - 22) / 3, (19 - a) / 6, (y - 100) / 9])
        * 0.19,
        [176, 100, 54],
    )
    return c


def body(mesh, count):
    v, f = fs.simplify(mesh.vertices, mesh.faces, target_count=count, agg=5)
    m = tm.Trimesh(v, f, process=False)
    assert m.is_watertight and m.volume > 0
    # Wrap at the back, duplicating only seam vertices.
    x, y, z = v.T
    u = np.arctan2(x + np.clip((y - 110) / 40, 0, 1) * 7.7, z) / (2 * np.pi)
    uv = np.c_[u * 6, y / 52 + 0.05 * np.sin(x / 10)]
    mask = np.ptp(u[f], axis=1) > 0.5
    shifted = f[mask].copy()
    ids, idx = np.unique(shifted[u[shifted] < 0], return_inverse=True)
    shifted[u[shifted] < 0] = len(v) + idx
    faces = f.copy()
    faces[mask] = shifted
    ix = np.r_[np.arange(len(v)), ids]
    tex = uv[ix]
    tex[len(v) :, 0] += 6
    return v[ix], m.vertex_normals[ix], faces, paint(v)[ix], 0.87, tex


def details(fine):
    groups = {}
    rng = np.random.default_rng(99)

    def add(name, v, f, c):
        groups.setdefault(name, []).append((v, f, np.broadcast_to(c, v.shape)))

    def oval(center, radii, color, name="coating", space=True, detail=1, shape=None):
        m = tm.creation.icosphere(subdivisions=detail + int(fine))
        q = m.vertices.copy()
        if shape:
            shape(q)
        v = q * radii + center
        add(
            name,
            head(v) if space else v,
            m.faces,
            color(q) if callable(color) else color,
        )

    def line(ctrl, r, color, name="coating", hair=False):
        t = np.linspace(0, 1, (7 if hair else 11) if fine else (4 if hair else 7))
        s = CubicSpline(np.linspace(0, 1, len(ctrl)), ctrl)
        p = s(t)
        d = s(t, 1)
        d /= np.linalg.norm(d, axis=1)[:, None]
        a = np.cross(d, [0, 0, 1])
        a /= np.linalg.norm(a, axis=1)[:, None]
        b = np.cross(d, a)
        n = 3 if hair else (8 if fine else 5)
        angle = np.arange(n) * 2 * np.pi / n
        rad = np.interp(t, np.linspace(0, 1, len(r)), r)
        v = p[:, None, :] + rad[:, None, None] * (
            a[:, None, :] * np.cos(angle)[None, :, None]
            + b[:, None, :] * np.sin(angle)[None, :, None]
        )
        f = []
        for i in range(len(t) - 1):
            for j in range(n):
                l = i * n + j
                k = i * n + (j + 1) % n
                f.extend([[l, k, k + n], [l, k + n, l + n]])
        for j in range(1, n - 1):
            end = (len(t) - 1) * n
            f.extend([[0, j + 1, j], [end, end + j, end + j + 1]])
        add(name, head(v.reshape(-1, 3)), np.array(f), color)

    black = [41, 17, 12]
    for side in [-1, 1]:

        def p(x, y, z):
            return [x * side, y, z]

        oval(p(21, 0, 30), (10.35, 9.2, 7.5), [252, 235, 207], "gloss", detail=2)
        oval(p(20.6, -0.35, 34.6), (7.8, 8.4, 3.9), black, "gloss", detail=2)
        oval(
            p(20.5, -0.45, 35.2),
            (7.1, 7.6, 3.8),
            lambda q: np.array([83, 31, 11]) + np.maximum(0, -q[:, 1:2]) * [100, 49, 8],
            "gloss",
            detail=2,
        )
        oval(
            p(20.3, 0.15, 36.4 if fine else 36.8),
            (6.15, 6.15, 3),
            [18, 10, 10],
            "gloss",
            detail=2,
        )
        oval(
            [20.3 * side + 3, 4, 38.8 if fine else 39.2], [1.35] * 3, [255] * 3, "gloss"
        )
        oval(
            [20.3 * side - 3, -3, 38.7 if fine else 39.1],
            [0.48] * 3,
            [255, 214, 158],
            "gloss",
        )
        line(
            [
                p(10, -3, 36),
                p(13, 6.6, 35),
                p(20.5, 9.8, 33.5),
                p(27.6, 7.4, 33),
                p(32, 2.4, 31),
                p(37.4, 4, 26.8),
            ],
            [0.28, 1.12, 1.62, 1.32, 1.04, 0.035],
            black,
        )
        line(
            [p(10, 0, 34), p(15, -8, 33), p(23, -9, 32), p(30, -3, 32), p(32, 2.4, 31)],
            [0.3, 0.65, 0.85, 0.8, 0.1],
            [77, 31, 17],
        )
        line(
            [p(12, 17.5, 34.7), p(16, 20.5, 33.3), p(24, 20, 30.3), p(33, 12, 25.5)],
            [0.2, 2.18, 1.67, 0.1],
            [91, 42, 22],
        )
        line(
            [
                p(0, -23.4, 51.2),
                p(4, -26.5, 50),
                p(10, -28.3, 49.6),
                p(16, -27.65, 49.2),
                p(21, -25, 48),
            ],
            [0.43, 0.42, 0.36, 0.27, 0.03],
            [104, 46, 25],
        )
        # Fine irregular margins on the brows, tucked into the existing arch.
        if fine:
            for j in range(7):
                k = (j - 3) * 0.48
                line(
                    [
                        p(13, 17.6 + k, 34.4),
                        p(17, 20.4 + k, 34.7),
                        p(23, 20.4 + k, 31.8),
                        p(31 + j * 0.27, 14 + k, 26.9),
                    ],
                    [0.07, 0.18, 0.13, 0.015],
                    [105 + j * 3, 51 + j * 2, 28 + j],
                    "whiskers",
                    True,
                )
        for j in range(4):
            line(
                [
                    p(16, -19 + j * 1.4, 57),
                    p(30, -16 + j * 2, 54 - j),
                    p(47, -16 + j * 2.5, 45 - j),
                    p(61, -27 + j * 5, 35 - j),
                ],
                [0.26, 0.24, 0.15, 0.02],
                [121, 76, 44] if j % 2 else [239, 206, 160],
                "whiskers",
                True,
            )
        for j in range(6):
            a = 14 + j % 3 * 2
            b = -18 - j // 3 * 2
            oval(
                p(
                    a,
                    b,
                    46
                    + 15
                    * np.sqrt(1 - ((a - 11.5) / 13.8) ** 2 - ((b + 18) / 10.5) ** 2),
                ),
                [0.36, 0.29, 0.28],
                [131, 78, 49],
                detail=0,
            )

    def nose(q):
        q[:, 0] *= 1 + 0.24 * q[:, 1]

    oval(
        [0, -14.8, 58.1],
        [12, 8.2, 8],
        lambda q: np.array([90, 44, 24]) + q[:, 1:2] * [21, 15, 13],
        "leather",
        detail=2,
        shape=nose,
    )
    for side in [-1, 1]:
        oval([side * 6, -17, 64.25], [2, 1.25, 0.64], black)
    line(
        [[0, -20, 60], [0, -22, 54], [0, -23.45, 51.2]],
        [0.52, 0.49, 0.44],
        [100, 45, 22],
    )
    for j in range(22 if fine else 8):
        a = rng.normal() * 1.4
        line(
            [
                [a + 2, 34, 21],
                [a + 1, 41, 17],
                [a + 1 + rng.normal() * 3, 46 + rng.normal() * 2, 14],
            ],
            [0.29, 0.19, 0.015],
            [98 + j * 2, 51 + j, 27 + j],
            "whiskers",
            True,
        )
    oval(
        [0, 71, stoneZ],
        [12.7, 11, 10.5],
        lambda q: np.array([156, 146, 137]) + rng.normal(0, 9, (len(q), 1)),
        "stone",
        False,
        detail=2,
    )
    result = {}
    for name, parts in groups.items():
        v, f, c = zip(*parts)
        off = np.cumsum([0] + list(map(len, v)))
        faces = np.vstack([a + i for a, i in zip(f, off)])
        m = tm.Trimesh(np.vstack(v), faces, process=False)
        result[name] = (
            m.vertices,
            m.vertex_normals,
            faces,
            np.vstack(c),
            {"gloss": 0.21, "leather": 0.61}.get(name, 0.79),
            None,
        )
    v, n, f, c, r, _ = result["stone"]
    result["stone"] = v, n, f, c, r, v[:, :2] / 24 + v[:, 2:] / 85
    return result


def guard_hair(parts, count):
    """Closed tapered strands, surface normals carried into each tip.
    Only crown, ear rims and whisker-bearing cheeks receive a fringe.
    """
    rng = np.random.default_rng(311)
    v, n, f, c, *_ = parts["coat"]
    mesh = tm.Trimesh(v, f, process=False)
    center = mesh.triangles_center
    x, y, z = local(*center.T)
    crown = (y > 34) & (abs(z) < 16)
    ear = (abs(x) > 42) & (y > 12)
    cheek = (abs(x) > 40) & (z > 3) & (y < -4) & (y > -28)
    region = (crown | ear | cheek) & (center[:, 1] > 111)
    prob = mesh.area_faces * region
    idx = rng.choice(len(f), count, p=prob / prob.sum())
    weights = rng.dirichlet([1.4] * 3, count)

    def mix(data):
        return np.einsum("ij,ijk->ik", weights, data[f[idx]])

    def unit(a):
        return a / np.linalg.norm(a, axis=1, keepdims=True)

    root = mix(v)
    normal = unit(mix(n))
    x, y, z = local(*root.T)
    flow = (
        np.c_[np.sign(x) * 0.75, np.where(y > 0, -0.45, -0.22), -np.ones(count)] @ R.T
    )
    flow += rng.normal(0, 0.21, flow.shape)
    along = unit(flow - normal * (normal * flow).sum(1)[:, None])
    across = np.cross(normal, along)
    root -= normal * 0.24
    length = rng.uniform(1.35, 3.0, (count, 1))
    tip = root + length * along + normal * rng.uniform(0.48, 1.42, (count, 1))
    width = rng.uniform(0.07, 0.18, (count, 1))
    roots = np.stack(
        [root - width * across, root + width * across, root - normal * 0.23, tip],
        axis=1,
    )
    colors = mix(c) * 0.93
    ends = colors * 0.50 + np.array([255, 221, 178]) * 0.65
    tint = np.stack([colors, colors, colors, ends], axis=1)
    ids = np.array([[0, 1, 2], [1, 0, 3], [2, 1, 3], [0, 2, 3]])
    if np.linalg.det(roots[0, 1:] - roots[0, 0]) > 0:
        ids = ids[:, ::-1]
    a, b, faces, d, r, uv = parts["whiskers"]
    faces2 = ids[None, :, :] + (np.arange(count) * 4 + len(a))[:, None, None]
    parts["whiskers"] = (
        np.vstack([a, roots.reshape(-1, 3)]),
        np.vstack([b, np.repeat(normal, 4, axis=0)]),
        np.vstack([faces, faces2.reshape(-1, 3)]),
        np.vstack([d, tint.reshape(-1, 3)]),
        r,
        uv,
    )


if __name__ == "__main__":
    m = surface()
    for fine, n, title in [(False, 9300, "light"), (True, 31200, "portrait")]:
        parts = {"coat": body(m, n), **details(fine)}
        guard_hair(parts, 645 if fine else 92)
        save(parts, Path(title + ".glb"), 512 if fine else 256)
        print(title, {k: len(v[2]) for k, v in parts.items()})

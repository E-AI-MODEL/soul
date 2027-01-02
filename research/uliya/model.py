"""Generate two articulated meshes. Units here are front-sheet pixels."""

import sys, os

sys.path.insert(0, os.getcwd())
from studio import *
from plumage import *
import bmesh

low = "--low" in sys.argv
block = "--block" in sys.argv
tag = "block" if block else "small" if low else "near"


def N(n):
    return n[0] if low or block else n[1]


# Charted patches are combined by joint. The folded wing and tail have real
# free edges; head and chest detail displaces the continuous latitude loft.
class Mesh:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.uv = []

    def grid(self, tile, p, flip=False, tex=None):
        x, y, z = np.broadcast_arrays(*p)
        h, w = x.shape
        idx = np.arange(h * w).reshape(h, w) + len(self.verts)
        self.verts.extend((np.stack((x, y, z), -1).reshape(-1, 3) * k).tolist())
        faces = np.stack(
            [idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1
        ).reshape(-1, 4)
        self.faces.extend((faces[:, ::-1] if flip else faces).tolist())
        tx, ty, tw, th = tiles[tile]
        u, v = uv(w - 1, h - 1) if tex is None else tex
        self.uv.extend(
            np.stack(
                (
                    (tx + 9.5 + u * (tw - 19)) / 2048,
                    1 - (ty + 9.5 + (1 - v) * (th - 19)) / 2048,
                ),
                -1,
            )
            .reshape(-1, 2)
            .tolist()
        )

    def make(self, name):
        m = bpy.data.meshes.new(name)
        m.from_pydata(self.verts, [], self.faces)
        l = m.uv_layers.new(name="Plumage")
        for loop in m.loops:
            l.data[loop.index].uv = self.uv[loop.vertex_index]
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.000001)
        bm.to_mesh(m)
        bm.free()
        for f in m.polygons:
            f.use_smooth = True
        m.update()
        o = bpy.data.objects.new(name, m)
        C.collection.objects.link(o)
        o.data.materials.append(mat)
        return o


def uv(w, h):
    v, u = np.mgrid[0 : h + 1, 0 : w + 1]
    return u / w, v / h


def tube(mesh, tile, path, r, r2=None, n=7):
    path = np.array(path, dtype=float)
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    axis = np.array([0, 1, 0]) if abs(tangent[0, 1]) < 0.85 else np.array([1, 0, 0])
    A = np.cross(tangent, axis)
    A /= np.linalg.norm(A, axis=1)[:, None]
    B = np.cross(tangent, A)
    u, v = uv(n, len(path) - 1)
    ring = (
        path[:, None, :]
        + (A * np.array(r)[:, None])[:, None, :] * cos(u * 2 * pi)[..., None]
        + (B * np.array(r2 if r2 is not None else r)[:, None])[:, None, :]
        * sin(u * 2 * pi)[..., None]
    )
    mesh.grid(tile, ring.transpose(2, 0, 1))


H = Mesh()
B = Mesh()
for head in [True, False]:
    u, v = uv(N((84, 196) if head else (64, 138)), N((32, 66) if head else (24, 46)))
    a, z, rx, ry, cy, bib = loft(u, v, head)
    bump, key, dx, h, bib = flakes(u, v, head)
    d = (
        0
        if block
        else (
            (6.8 if head else 8) * bump * (1 - (0.94 if head else 0.65) * bib)
            + 0.55 * sin(key)
        )
        * sin(pi * v)
        * smooth((1 - abs(cos(pi * v))) / 0.2)
    )
    cap = (v == 0) | (v == 1)
    rx = np.where(cap, 0, rx + d)
    ry = np.where(cap, 0, ry + d)
    (H if head else B).grid(
        "head" if head else "body", (rx * sin(a), cy - ry * cos(a), z)
    )


def wing(sign, start, end, width, lift, tile):
    u, v = uv(N((4, 8)), N((6, 11)))
    t = 0.5 - 0.5 * cos(v * pi)
    w = (2 * u - 1) * width * (sin(v * pi) ** 0.77) * (0.67 + 0.76 * t)
    a0, z0 = start
    a1, z1 = end
    a = a0 + (a1 - a0) * t + w / 108
    z = z0 + (z1 - z0) * t + w * (a1 - a0) * 0.48 - t * sat(a) * lift * 0.8
    # Sweep around the flank. The long primaries flatten towards the tail.
    f = sqrt(sat(1 - ((z - 100) / 111) ** 2))
    r = 94 * f + lift + 4 * (1 - (2 * u - 1) ** 2) - 27 * (1 - t) ** 6 - 4 * t**4
    y = (
        16
        + (126 * f + lift - 31 * (1 - t) ** 6) * sin(a)
        + sat((a - 0.38) * 1.5) * t * (60 - 1.42 * lift) * smooth((115 - z) / 60)
    )
    B.grid(tile, (sign * r * cos(a), y, z), sign == 1)


for sign in [-1, 1]:
    for row, (count, base, down, sweep, width) in enumerate(
        [
            (7, 151, 121, 0.78, 18),
            (7, 158, 92, 0.53, 18),
            (7, 165, 61, 0.38, 16),
            (7, 170, 39, 0.2, 15),
        ]
    ):
        if block and row:
            continue
        for i in range(count):
            a = -0.81 + i * 0.226 + 0.07 * (row % 2)
            wing(
                sign,
                (a, base + 6 * cos(3 * a)),
                (
                    a + sweep,
                    base
                    - down
                    + 6 * cos(a * 3 + row)
                    + 7 * sin(i * 7.9 + row * 2)
                    + i * 1.1,
                ),
                width,
                4 + 5.1 * row,
                "wing" + str(row),
            )
    # Short overlapping coverts lead into the folded wing from the spine.
    for j in range(5):
        a = 0.33 + j * 0.23
        wing(sign, (a, 166), (a + 0.04, 125 + 7 * cos(j * 2.7)), 13, 11, "wing2")
    # Shoulder mantle at the root of the remiges, continuous with the flank.
    u, v = uv(N((20, 36)), N((10, 20)))
    t = pi * v
    a = 2 * pi * u
    B.grid(
        "wing1",
        (
            sign * (63 + 24 * cos(a) * sin(t)),
            21 + 84 * sin(a) * sin(t) - 20 * cos(t),
            99 + 62 * cos(t),
        ),
        sign > 0,
    )
    # Wisps radiate from cheek to ruff. Separate only at the silhouette.
    rng = np.random.default_rng(128)
    for i in range(N((21, 52))):
        q = rng.random()
        z = 27 - 94 * q
        a = 1.04 + 0.42 * rng.random()
        rx = np.interp(z, head_z, [1, 52, 87, 108, 116, 114, 106, 88, 60, 37, 1])
        ry = np.interp(z, head_z, [1, 54, 87, 104, 111, 109, 98, 78, 54, 34, 1])
        u, v = uv(3, 4)
        w = (2 * u - 1) * rng.uniform(1, 5) * sin(pi * v) ** 0.63
        d = -12 + v * rng.uniform(15, 21) + 3 * sin(pi * u)
        X = (rx + d) * sin(a) + 1 * v
        Y = -(ry + d) * cos(a) - 7 * sin(pi * q) ** 2 + 9 * v
        Z = z + w - (4 + q * 10) * v + 5 * sin(v * pi)
        H.grid(
            "ivory" if a < 1.32 else "wing2",
            (sign * X, Y, Z),
            sign > 0,
            (u, 0.25 + 0.75 * v),
        )
    # Short down at the lower edge of the disc.
    for i in range(N((13, 32))):
        a = rng.uniform(0.10, 1.08)
        z = rng.uniform(-84, -65)
        rx = np.interp(z, head_z, [1, 52, 87, 108, 116, 114, 106, 88, 60, 37, 1])
        ry = np.interp(z, head_z, [1, 54, 87, 104, 111, 109, 98, 78, 54, 34, 1])
        u, v = uv(3, 3)
        w = (2 * u - 1) * rng.uniform(1, 4) * sin(pi * v) ** 0.68
        X = rx * sin(a) + w + v * 5
        Y = -ry * cos(a) + 3 + v * 5
        Z = z + 4 - v * rng.uniform(11, 17)
        H.grid("ivory", (sign * X, Y, Z), sign > 0, (u, 0.86 - 0.45 * v))
    # Three forward toes curling to the floor, smaller opposed toe.
    for i in [-1, 0, 1, 2]:
        foot = sign * 38
        side = i if i != 2 else 0
        q = 1 if i == 2 else -1
        length = 53 - 6 * abs(side) if i != 2 else 35
        path = [
            [
                foot + side * (8 + 13 * t),
                -54 + q * t * length,
                16 + 3 * sin(pi * t) - 9 * t**3,
            ]
            for t in np.linspace(0, 1, 7)
        ]
        tube(
            B,
            "foot",
            path,
            [0, 10, 12, 12, 11, 8, 0],
            [0, 11, 14, 14, 12, 8, 0],
            N((8, 14)),
        )
        x, y, z = path[-1]
        tube(
            B,
            "claw",
            [
                (x, y - q * 8, 13),
                (x, y - q * 3, 12),
                (x, y + q * 2, 9),
                (x, y + q * 4, 5),
                (x, y + q * 5, 0),
            ],
            [0, 5, 4, 2, 0],
        )
    # Swept ear with pinched inner vane, small barbs along its trailing edge.
    for j in range(1 if block else 5):
        u, v = uv(N((12, 22)), N((9, 17)))
        t = v
        a = 2 * pi * u
        width = 33 if not j else 15
        taper = sin(pi * (0.19 + 0.81 * t)) ** 0.78 * (1 - 0.5 * t)
        ax = 51 + 40 * sin(t * 1.94) - (15 if sign > 0 else 21) * t**4
        if j:
            ax += (-1) ** j * (14 + j * 3) * (1 - 0.67 * t) + 7 * t**4
        xx = ax + width * taper * sin(a)
        yy = (
            -3
            + 48 * t
            - 13 * t**3
            - width * taper * cos(a) * 0.67
            + (0 if not j else 4 * j - 23)
        )
        zz = 53 + (88 - 8 * j) * t - 12 * taper * sin(a)
        H.grid("ear", (sign * xx, yy, zz), sign < 0, (0.5 + 0.5 * sin(a), v))

    # Almond-shaped corneas. Parameterize on a disc for the iris artwork.
    def lens(p, q):
        X = 48 + 30 * p
        Z = -5 + 23 * q - 3 * p - 5 * p * p
        Y = (
            -120
            + 0.54 * (X - 48)
            + 0.29 * Z
            - 10 * (1 - p * p - q * q)
            + 7 * p**2
            + 4 * sat(q)
        )
        return sign * X, Y, Z

    u, v = uv(N((36, 68)), N((8, 16)))
    p = v * cos(u * 2 * pi)
    q = v * sin(u * 2 * pi)
    H.grid("eye", lens(p, q), sign == 1, ((p + 1) / 2, (q + 1) / 2))
    # Roll the lid margin into the facial disc, also on the far side.
    u, v = uv(N((36, 68)), N((5, 10)))
    p = cos(u * 2 * pi)
    q = sin(u * 2 * pi)
    X, Y, Z = lens(p, q)
    d = sin(v * pi * 0.63)
    H.grid(
        "ivory",
        (X + sign * 10 * d * p, Y + 33 * v**1.5, Z + 13 * d * q),
        sign == 1,
        (u, 0.56 + 0.42 * d),
    )
    arc = np.linspace(-0.19, pi + 0.035, N((21, 41)))
    pts = np.stack(lens(cos(arc), sin(arc)), 1)
    pts[:, 1] -= 1
    tube(
        H,
        "velvet",
        pts,
        3.25 * sat(sin(np.linspace(0, pi, len(arc))) ** 0.58) + 0.35,
        n=N((6, 10)),
    )
    pts = np.stack(lens(cos(-arc), sin(-arc)), 1)
    tube(H, "velvet", pts, 1.12 * sin(np.linspace(0, pi, len(arc))), n=5)
    for j in range(8):
        a = 0.16 + j * 0.156
        x, y, z = lens(cos(a), sin(a))
        tube(
            H,
            "velvet",
            [
                (x, y, z),
                (x + sign * 3, y - 3, z + 1),
                (x + sign * 6, y - 5, z + 4),
                (x + sign * (8 - j * 0.48), y - 6, z + 8 + j * 0.4),
            ],
            [1.35, 1.22, 0.75, 0],
            n=5,
        )
    for j in range(3):
        path = [
            (
                sign * (36 + 36 * t),
                -100 + 26 * t + 1.6 * j,
                35 + 7 * sin(pi * t) - j * 3,
            )
            for t in np.linspace(0, 1, 8)
        ]
        tube(H, "brow", path, [0, 3, 4, 4, 3.7, 2.4, 1.5, 0])
# Overlapping rectrices.
for i in range(-3, 4):
    u, v = uv(N((5, 10)), N((6, 12)))
    t = 0.5 - 0.5 * cos(pi * v)
    x = 17 * i * (0.68 + 0.32 * t) + (2 * u - 1) * 18 * sin(pi * v) ** 0.66
    B.grid(
        "wing0",
        (
            x,
            71 + (132 - 10 * abs(i)) * t,
            82
            - 77 * t
            + 4 * abs(i)
            + 8 * (1 - (2 * u - 1) ** 2) * sin(v * pi)
            + 8 * (i % 2),
        ),
        True,
    )

# Bill with convex culmen, hooked tip, dark gape, and separate lower mandible.
u, v = uv(N((18, 34)), N((10, 20)))
q = 2 * u - 1
x = q * 21 * sqrt(1 - v * v)
y = -110 - 46 * v + 6 * q * q
z = -36 + 21 * sqrt(1 - v * v) * (1 - q * q) ** 0.68 - 5 * v**6
H.grid("upper", (x, y, z), True, (u, sat(1 - q * q - 0.36 * v)))
# U-shaped lower lip. The wide rim follows the side of the open mouth.
x = 17 * q * (1 - 0.12 * v)
y = -112 - 34 * v * (1 - 0.55 * q * q)
z = -34 - (15 + 4 * v) * (1 - q * q) ** 0.85 + 1.2 * sin(v * pi)
H.grid("lower", (x, y, z), False, (u, v))
tube(H, "lower", np.stack([x[-1], y[-1], z[-1]], 1), 2.65 * (1 - 0.68 * q[-1] ** 2))
tube(
    H,
    "velvet",
    [(0, -108, -39), (0, -116, -40), (0, -127, -40), (0, -135, -42), (0, -143, -43)],
    [0, 9, 10, 7, 0],
    [0, 15, 14, 9, 0],
    18,
)
tube(
    H,
    "tongue",
    [(0, -127, -46), (0, -133, -46), (0, -138, -46), (0, -142, -47)],
    [0, 3, 3, 0],
    [0, 9, 7, 0],
    12,
)
for sign in [-1, 1]:
    tube(
        H,
        "velvet",
        [(sign * 11, -126, -21), (sign * 10, -130, -20), (sign * 8, -134, -20)],
        [0, 2.1, 0],
    )


# Five fluted, notched petals, facing outward around the temple.
def flower(x, y, z):
    return 106 + 0.74 * x - 0.67 * y, -57 + 0.67 * x + 0.74 * y, 52 + z


tube(
    H,
    "brow",
    [
        flower(0, 39, 0),
        flower(0, 24, 0),
        flower(0, 9, 0),
        flower(0, 0, 0),
        flower(0, -5, 0),
    ],
    [0, 6, 9, 13, 0],
    n=12,
)
for i in range(5):
    u, v = uv(N((10, 20)), N((8, 16)))
    a = 2 * pi * i / 5 + 0.13
    q = 2 * u - 1
    t = 0.5 - 0.5 * cos(pi * v)
    r = 3 + 41 * t - 3 * exp(-q * q * 35) * t**6
    w = 19 * q * sin(v * pi) ** 0.73 * (0.54 + 0.7 * t)
    H.grid(
        "petal",
        flower(
            w * cos(a) + r * sin(a),
            -9 * sin(pi * t) + 5 * q * q - 5 * t + 1.1 * cos(q * 9),
            r * cos(a) - w * sin(a),
        ),
    )
for i in range(10):
    a = 2 * pi * i / 10
    x, z = 6 * cos(a), 6 * sin(a)
    tube(
        H,
        "pollen",
        [
            flower(0, 0, 0),
            flower(x, -11, z),
            flower(x, -16 + i % 3, z),
            flower(x, -18 + i % 3, z),
        ],
        [2, 1.5, 2.5, 0],
        n=6,
    )
exec(open("finish.py").read())

import bpy as b, mathutils as mu, numpy as np, os, sys
from math import *

V = mu.Vector
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
mode = sys.argv[-1]
q = {
    "master": 1.88,
    "ultra": 1.442,
    "detail": 0.82,
    "medium": 0.49,
    "licht": 0.28,
    "test": 0.62,
}[mode]
mats = {}


def mat(c):
    if c in mats:
        return mats[c]
    m = b.data.materials.new(c)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.23 if c in ["iris", "130d15"] else 0.54
    if os.path.exists(c + ".png"):
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = b.data.images.load(os.path.abspath(c + ".png"))
        tx.image.pack()
        nt.links.new(tx.outputs[0], p.inputs[0])
        if mode in ("master", "test"):
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.28
            bump.inputs["Distance"].default_value = (
                0.018 if c in ["huid", "kop"] else 0.042
            )
            nt.links.new(tx.outputs[0], bump.inputs["Height"])
            nt.links.new(bump.outputs[0], p.inputs["Normal"])
        if c in ["kop", "huid"]:
            p.inputs["Subsurface Weight"].default_value = 0.065
            p.inputs["Subsurface Scale"].default_value = 0.055
    else:
        p.inputs[0].default_value = [(x / 255) ** 2.2 for x in bytes.fromhex(c)] + [1]
    mats[c] = m
    return m


def grid(name, c, f, n=48, h=24, wrap=True):
    n = max(10, int(n * q))
    h = max(5, int(h * q))
    W = n + int(not wrap)
    vs = [f(i / n, j / h) for j in range(h + 1) for i in range(W)]
    faces = []
    uv = []
    for j in range(h):
        for i in range(n):
            k = j * W + i
            l = j * W + (i + 1) % W
            faces.append((k, l, l + W, k + W))
            uv.extend(
                [
                    (i / n, j / h),
                    ((i + 1) / n, j / h),
                    ((i + 1) / n, (j + 1) / h),
                    (i / n, (j + 1) / h),
                ]
            )
    me = b.data.meshes.new(name)
    me.from_pydata(vs, [], faces)
    me.update()
    me.uv_layers.new().data.foreach_set("uv", np.array(uv, dtype="f").ravel())
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.000001)
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    ob = b.data.objects.new(name, me)
    s.collection.objects.link(ob)
    me.materials.append(mat(c))
    return ob


def polar(u, r):
    return r * sin(tau * (u - 0.5)), -r * cos(tau * (u - 0.5))


def ball(name, c, pos, r, rot=(0, 0, 0), n=38):
    def f(u, v):
        x, y = polar(u, sin(pi * v))
        return x * r[0], y * r[1], -cos(pi * v) * r[2]

    o = grid(name, c, f, n, n // 2)
    o.location = pos
    o.rotation_euler = rot
    return o


def profile(name, c, rows, n=56, h=30):
    def f(u, v):
        t = v * (len(rows) - 1)
        i = min(int(t), len(rows) - 2)
        t -= i
        a, b, d, e = [
            np.array(rows[max(0, min(k, len(rows) - 1))])
            for k in (i - 1, i, i + 1, i + 2)
        ]
        x, y, z, rx, ry = 0.5 * (
            2 * b
            + (d - a) * t
            + (2 * a - 5 * b + 4 * d - e) * t * t
            + (3 * b - a - 3 * d + e) * t**3
        )
        X, Y = polar(u, 1)
        return x + rx * X, y + ry * Y, z

    return grid(name, c, f, n, h)


def tube(name, c, f, r, n=70):
    def pt(u, v):
        p = V(f(u))
        t = (V(f(u + 0.0001)) - V(f(u - 0.0001))).normalized()
        a = t.cross(V((0, 0, 1))).normalized()
        d = t.cross(a)
        return p + (a * cos(tau * v) - d * sin(tau * v)) * (r(u) if callable(r) else r)

    grid(name, c, pt, n, 14, False)


ball("Plastron", "buik", (0, -0.074, 0.678), (0.719, 1.182, 0.45), n=88)
profile(
    "Hals",
    "huid",
    [
        (0, -0.66, 0.58, 0, 0),
        (0, -1.04, 0.73, 0.32, 0.32),
        (0, -1.21, 1.005, 0.266, 0.29),
        (0, -1.39, 1.265, 0.288, 0.31),
        (0, -1.46, 1.54, 0.34, 0.32),
        (0, -1.5, 1.64, 0, 0),
    ],
)
profile(
    "Staart",
    "huid",
    [
        (0, 1.39, 0.33, 0, 0),
        (0, 1.27, 0.418, 0.09, 0.13),
        (0, 1.08, 0.56, 0.165, 0.25),
        (0, 0.96, 0.68, 0, 0),
    ],
)
for a in (-1, 1):
    for front in (True, False):
        y = -0.868 if front else 0.799
        x = a * (0.635 if front else 0.66)
        dy = 1 if front else -1
        profile(
            "Poot",
            "huid",
            [
                (x, y, 0.002, 0, 0),
                (x, y, 0.006, 0.235, 0.251),
                (x, y, 0.065, 0.285, 0.307),
                (x, y, 0.187, 0.291, 0.31),
                (x, y, 0.26, 0.273, 0.295),
                (x, y, 0.282, 0.263, 0.28),
                (x, y, 0.309, 0.267, 0.287),
                (x * 0.935, y + 0.045 * dy, 0.49, 0.247, 0.25),
                (
                    x * (0.76 if front else 0.71),
                    y + (0.11 if front else 0.225) * dy,
                    0.737,
                    0.232,
                    0.228,
                ),
                (x * 0.65, y + (0.108 if front else 0.27) * dy, 0.92, 0.212, 0.207),
                (x * 0.61, y + 0.30 * dy, 1, 0, 0),
            ],
            54,
            42,
        )
        for j in (-1, 0, 1):
            t = 0.055 * a + j * 0.61
            ball(
                "Teen",
                "ffcf76",
                (x + 0.277 * sin(t), y - 0.286 * cos(t), 0.079),
                (0.077, 0.086, 0.084 if j else 0.091),
                (0, 0, t),
                26,
            )


def warp(x, y, z):
    r = hypot(x, y)
    f = max(0, -y) ** 5
    return (
        x * (1 - 0.07 * r**2),
        1.265 * y + 0.237 * f,
        z + 0.64 * f - 0.07 * r**2 - 0.097 * r**4 * (1 - r**8),
    )


def dome(u, v):
    x, y = polar(u, cos(pi * v / 2))
    return warp(x, y, 0.704 + 1.079 * sin(pi * v / 2))


grid("Schild", "schild", dome, 144, 60)
grid(
    "Onderzijde",
    "824021",
    lambda u, v: warp(*polar(u, v), 0.52 + 0.184 * v**2),
    112,
    26,
)


def rim(u, v):
    x, y = polar(u, 1 + 0.071 * cos(tau * v))
    return (
        x * 0.93,
        y * 1.265 + 0.237 * max(0, -y / (1 + 0.071 * cos(tau * v))) ** 5,
        0.67
        + 0.076 * sin(tau * v)
        - 0.03 * cos(tau * v)
        + 0.64 * max(0, -y / (1 + 0.071 * cos(tau * v))) ** 5,
    )


grid("Schildrand", "rand", rim, 192, 24)
for r in [0.398, 0.628, 0.828]:
    tube(
        "Baan",
        "ef891a",
        lambda u: V(dome(u, 2 * acos(r) / pi)) + V((0, 0, 0.007)),
        0.018,
        140,
    )


def medal(i, t, r, R):
    x, y = polar(t, r)
    z = sqrt(1 - r * r)
    p = V(warp(x, y, 0.704 + 1.079 * z))

    def point(x, y):
        return V(warp(x, y, 0.704 + 1.079 * sqrt(1 - x * x - y * y)))

    normal = (point(x + 0.001, y) - p).cross(point(x, y + 0.001) - p).normalized()
    rot = normal.to_track_quat("Z", "Y").to_euler()
    for k, (w, h, off, c) in enumerate(
        [
            (1, 0.235, 0.013, "e66a0b"),
            (0.92, 0.19, 0.04, "ff9820"),
            (0.704, 0.157, 0.064, "dc5906"),
            (0.642, 0.144, 0.074, "ff9509"),
            (0.415, 0.115, 0.091, "ffc329"),
        ]
    ):
        ball(
            ("Zon" if i < 0 else "Planeet") if not k else "Emaille",
            c,
            p + normal * off * (1 if i < 0 else 0.64),
            (R * w, R * w, h * R),
            rot,
            46 if i < 0 else 28,
        )


medal(-1, 0, 0, 0.331)
for radius, height in [(0.144, 1.895), (0.224, 1.868), (0.292, 1.835)]:
    tube("Zonnereliëf", "e96d08", lambda u: (*polar(u, radius), height), 0.0085, 96)
for i in range(8):
    medal(i, i / 8, 0.635, 0.143)


# Head with connected chin, cheeks, muzzle and orbital ridges
def face(t, v):
    k = 2 * v - 1
    w = sqrt(max(0, 1 - k * k))
    x = 0.633 * w * sin(t) * (1 + 0.065 * exp(-(((v - 0.34) / 0.16) ** 2)))
    z = 1.678 + 1.15 * (v - 0.5)
    bump = lambda X, Z, W, H: exp(-(((abs(x) - X) / W) ** 2) - ((z - Z) / H) ** 2)
    y = (
        -1.52
        - 0.565 * w * cos(t)
        - max(0, cos(t))
        * (
            0.2 * bump(0, 1.59, 0.249, 0.133)
            + 0.157 * bump(0.39, 1.505, 0.21, 0.157)
            + 0.139 * bump(0.326, 2.01, 0.231, 0.16)
            - 0.076 * bump(0.322, 1.795, 0.142, 0.147)
            + 0.154 * bump(0, 1.326, 0.236, 0.123)
        )
    )
    # Upper and lower orbital folds, lip groove, dimples
    front = max(0, cos(t))
    orbit = hypot((abs(x) - 0.342) / 0.183, (z - 1.785) / 0.207)
    y -= front * (
        0.052 * exp(-(((orbit - 1.025) / 0.23) ** 2))
        + 0.052 * bump(0.48, 1.69, 0.122, 0.18)
    )
    y += front * (
        0.042 * bump(0.277, 1.505, 0.059, 0.054)
        + 0.044
        * exp(
            -(((z - 1.387 - 0.113 * (x / 0.281) ** 2) / 0.048) ** 2) - (x / 0.262) ** 8
        )
    )
    y -= front * 0.062 * bump(0, 1.483, 0.204, 0.062)
    return x, y, z


grid("Kop", "kop", lambda u, v: face(tau * (u - 0.5), v), 176, 100)


def surf(x, z, extra=0.007):
    v = 0.5 + (z - 1.678) / 1.15
    t = asin(x / face(pi / 2, v)[0])
    return (x, face(t, v)[1] - extra, z)


for a in [-1, 1]:
    t = a * 0.47
    p = V((a * 0.333, -1.926, 1.78))
    rot = (0, 0, t)

    def eye(name, c, x, y, z, rx, ry, rz):
        ball(
            name,
            c,
            p + V((x * cos(t) - y * sin(t), x * sin(t) + y * cos(t), z)),
            (rx, ry, rz),
            rot,
            52,
        )

    eye("Oogwit", "fff4df", 0, 0, 0, 0.19, 0.12, 0.199)
    eye("Iris", "iris", -a * 0.046, -0.078, -0.01, 0.132, 0.07, 0.147)
    eye("Pupil", "130d15", -a * 0.049, -0.119, -0.005, 0.092, 0.042, 0.098)
    eye("Licht", "ffffff", 0.018 - a * 0.049, -0.158, 0.047, 0.025, 0.014, 0.026)
    eye("Vonkje", "fffacf", -0.056 - a * 0.049, -0.148, -0.042, 0.011, 0.009, 0.011)

    def lid(u):
        l = pi * (1.24 * u - 0.12)
        x = 0.178 * cos(l)
        y = -0.066
        return p + V((x * cos(t) - y * sin(t), x * sin(t) + y * cos(t), 0.181 * sin(l)))

    tube("Ooglid", "402017", lid, lambda u: 0.014 * sin(pi * u) ** 0.45, 46)
    ball(
        "Neusgat",
        "874015",
        surf(a * 0.092, 1.635),
        (0.019, 0.013, 0.022),
        (0, 0, 0.4 * a),
        22,
    )


def smile(u, v, tongue=False):
    x = (2 * u - 1) * (0.121 if tongue else 0.281)
    k = x / 0.281
    z = (
        1.326
        + 0.177 * k * k
        + v * (0.105 * (1 - k * k) if not tongue else 0.047 * (1 - (x / 0.121) ** 2))
    )
    return surf(x, z, 0.017 if tongue else 0.011)


grid("Lach", "37151b", smile, 72, 16, False)
grid("Tong", "fa7861", lambda u, v: smile(u, v, True), 44, 10, False)
tube(
    "Mondhoek",
    "552016",
    lambda u: smile(u, 1),
    lambda u: 0.009 * sin(pi * u) ** 0.4,
    64,
)
print(
    "Triangles",
    sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in s.objects),
)
if mode not in ("master", "test"):
    b.ops.export_scene.gltf(
        filepath=os.path.abspath(mode + ".glb"),
        export_format="GLB",
        export_image_format="JPEG",
        export_jpeg_quality=92,
        export_yup=True,
    )
else:
    s.render.engine = "CYCLES"
    s.cycles.max_bounces = 1
    s.cycles.samples = 5 if mode == "test" else 12
    s.cycles.use_denoising = False
    s.render.resolution_x = s.render.resolution_y = 480 if mode == "test" else 800
    s.render.resolution_percentage = 100
    s.world = b.data.worlds.new("Studio")
    s.world.color = (0.53, 0.43, 0.36)
    s.view_settings.view_transform = "Khronos PBR Neutral"
    s.view_settings.look = "None"
    b.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, -0.013))
    b.context.object.data.materials.append(mat("f5cfb6"))

    def aim(o, target):
        o.rotation_euler = (V(target) - o.location).to_track_quat("-Z", "Y").to_euler()

    for pos, power, size in [
        ((-3, -4, 6), 310, 3.65),
        ((4, -3, 3), 128, 3.4),
        ((1, 3, 5), 460, 2.75),
    ]:
        b.ops.object.light_add(type="AREA", location=pos)
        o = b.context.object
        o.data.color = (1, 0.93, 0.8) if pos[1] > 0 else (1, 0.985, 0.95)
        o.data.energy = power
        o.data.shape = "DISK"
        o.data.size = size
        aim(o, (0, 0, 1))
    b.ops.object.camera_add()
    cam = s.camera = b.context.object
    cam.data.type = "ORTHO"
    for name, pos, scale in [
        ("portret", (5, -8, 3.48), 3.64),
        ("voor", (0, -9, 1.58), 2.72),
        ("zij", (-9, -0.35, 2.06), 4.15),
        ("achter", (0, 9, 3.35), 2.72),
        ("boven", (0, -0.351, 10), 4.16),
        ("onder", (0, -0.351, -10), 4.16),
    ]:
        if mode == "test" and name in ("achter", "onder"):
            continue
        if name == "onder":
            b.data.objects["Plane"].hide_render = True
        cam.location = pos
        aim(cam, (0, -0.35, 1.12))
        cam.data.ortho_scale = scale
        if name == "portret" and mode == "master":
            b.ops.wm.save_as_mainfile(
                filepath=os.path.abspath("Stoffel.blend"), compress=True
            )
        s.render.filepath = os.path.abspath(name + ".png")
        b.ops.render.render(write_still=True)
        if os.getenv("OIDN_PATH"):
            import subprocess

            subprocess.run(["python", "denoise.py", s.render.filepath], check=True)

"""Initial shape and expression studies. Blender 4.3, CPU Cycles."""

import bpy as b, os, sys, subprocess
from math import *
from mathutils import Vector as V
from pathlib import Path

out = Path(__file__).parent
name = sys.argv[-1]
owl = name == "Uliya"
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
mats = {}


def finish(o, n, c):
    o.name = n
    if c not in mats:
        m = mats[c] = b.data.materials.new(c)
        m.use_nodes = True
        shader = m.node_tree.nodes.get("Principled BSDF")
        shader.inputs[0].default_value = [
            (x / 255) ** 2.2 for x in bytes.fromhex(c)
        ] + [1]
        shader.inputs["Roughness"].default_value = (
            0.22 if c in ["1c0c10", "894019"] else 0.65
        )
    o.data.materials.append(mats[c])
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def ball(n, c, p, r, angle=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=22, location=p)
    o = b.context.object
    o.scale = r
    o.rotation_euler.y = angle
    return finish(o, n, c)


def plume(n, c, p, q, r, w, depth=0.68, tip=0.001):
    # Bent taper, broad at its base. The sides sweep around a quadratic spine.
    p, q, r = map(V, [p, q, r])
    verts = []
    faces = []
    for i in range(19):
        t = i / 18
        center = p * (1 - t) ** 2 + 2 * t * (1 - t) * q + r * t * t
        z = ((q - p) * (1 - t) + (r - q) * t).normalized()
        x = z.cross(V((0, 1, 0))).normalized()
        y = z.cross(x)
        radius = w * (sin(pi * t) ** 0.54 * (1.3 - 0.67 * t)) + tip
        for j in range(20):
            a = tau * j / 20
            verts.append(center + radius * (x * cos(a) + y * depth * sin(a)))
            if i:
                k = (i - 1) * 20 + j
                l = (i - 1) * 20 + (j + 1) % 20
                faces.append((k, l, l + 20, k + 20))
    faces.extend([tuple(reversed(range(20))), tuple(range(360, 380))])
    mesh = b.data.meshes.new(n)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = b.data.objects.new(n, mesh)
    s.collection.objects.link(o)
    return finish(o, n, c)


cream = "ffdfa2"
dark = "3b1b15"
fur = "b56229" if owl else "ef9824"
ball("Romp", fur, (0, 0, 0.794), (0.642 if owl else 0.482, 0.478, 0.73))
ball("Borst", cream, (0, -0.196, 0.78), (0.48 if owl else 0.356, 0.36, 0.606))
for a in (-1, 1):
    if owl:
        ball(
            "Vleugel", "894525", (a * 0.521, 0, 0.804), (0.235, 0.443, 0.59), -0.16 * a
        )
        for row in range(3):
            for j in range(4):
                x = a * (0.42 + 0.074 * j)
                z = 1.28 - 0.196 * row - 0.055 * j
                plume(
                    "Dekveer",
                    ["7e381a", "ad5725", "cd7336"][2 - row],
                    (x, -0.275, z),
                    (x + 0.093 * a, -0.48, z - 0.145),
                    (x + 0.053 * a, -0.387, z - 0.381),
                    0.085,
                    0.54,
                )
        for i in range(3):
            ball(
                "Teen",
                "ed8c18",
                (a * (0.21 + 0.091 * i), -0.236, 0.106),
                (0.063, 0.143, 0.089),
            )
    else:
        ball(
            "Achterpoot",
            "e48a20",
            (a * 0.436, 0.057, 0.408),
            (0.264, 0.342, 0.363),
            a * 0.22,
        )
        ball(
            "Voorpoot",
            fur,
            (a * 0.265, -0.345, 0.578),
            (0.191, 0.197, 0.497),
            a * 0.085,
        )
        for leg in range(2):
            ball(
                "Voet",
                "f7bd61",
                (a * (0.218 + 0.332 * leg), -0.423 + 0.305 * leg, 0.126),
                (0.211, 0.216, 0.12),
            )
            for k in range(4):
                ball(
                    "Teen",
                    "ffda91",
                    (
                        a * (0.081 + 0.092 * k + 0.331 * leg),
                        -0.556 + 0.333 * leg + 0.023 * (k - 1.5) ** 2,
                        0.099,
                    ),
                    (0.058, 0.112, 0.088 if leg else 0.101),
                )
if owl:
    for j in range(4):
        for i in range(-2, 3):
            x = i * 0.14 + 0.032 * (-1) ** j
            z = 1.23 - 0.208 * j

            def belly(x, z):
                return -0.196 - 0.36 * sqrt(
                    max(0.02, 1 - (x / 0.48) ** 2 - ((z - 0.78) / 0.606) ** 2)
                )

            plume(
                "Borstveer",
                "bb713a",
                (x, belly(x, z), z),
                (x + 0.02, belly(x, z - 0.055) - 0.028, z - 0.055),
                (x + 0.028, belly(x + 0.028, z - 0.127), z - 0.127),
                0.024,
                0.5,
            )
else:
    plume(
        "Staart",
        "e18a25",
        (0, 0.23, 0.27),
        (0.96, 0.41, 0.035),
        (1.19, 0.086, 0.209),
        0.063,
        0.95,
        0.046,
    )
    plume(
        "Staartpluim",
        "b35519",
        (1.061, 0.12, 0.19),
        (1.246, 0.072, 0.38),
        (1.393, 0.069, 0.169),
        0.132,
        0.84,
    )
if owl:
    for j in range(-3, 4):
        plume(
            "Staartveer",
            ["743619", "a05427", "b76229"][j % 3],
            (0.038 * j, 0.26, 0.68),
            (0.074 * j, 0.617, 0.355),
            (0.088 * j, 0.774, 0.135 + 0.014 * abs(j)),
            0.085,
            0.65,
        )
    for row in range(5):
        for j in range(13):
            a = (j - 6) * 0.198 + 0.09 * (row % 2)
            z = 1.258 - 0.165 * row
            r = sqrt(1 - ((z - 0.794) / 0.73) ** 2)
            x = 0.625 * sin(a)
            y = 0.49 * cos(a)
            plume(
                "Rugveer",
                ["8e4226", "a8552c", "b56432", "793318"][(j + row * 2) % 4],
                (x * r, y * r, z),
                (x * 1.13, y * 1.19, z - 0.093),
                (x * 1.06, y * 1.063, z - 0.264 + 0.019 * cos(j * 3)),
                0.088,
                0.64,
            )
head = b.data.objects.new("Kophouding", None)
s.collection.objects.link(head)
existing = set(s.objects)
ball("Kop", fur, (0, 0, 1.756), (0.79 if owl else 0.675, 0.559, 0.605))
if owl:
    # Shingles follow the head ellipsoid and overlap toward the nape.
    for row in range(6):
        angle = 0.39 + row * 0.296
        count = round(14 + 12 * sin(angle))
        for j in range(count):
            theta = 3.63 * ((j + 0.5 * (row % 2)) / (count - 1) - 0.5)

            def scalp(u, v, offset):
                return (
                    0.79 * sin(u) * sin(v) * offset,
                    0.559 * cos(u) * sin(v) * offset,
                    1.756 + 0.605 * cos(v) * offset,
                )

            plume(
                "Kruinveer",
                ["b5652b", "9b4924", "bf6b2e", "a25023"][(2 * row + j) % 4],
                scalp(theta, angle, 0.965),
                scalp(theta + 0.025, angle + 0.223, 1.157),
                scalp(theta + 0.041, angle + 0.467 + 0.028 * cos(3 * j), 1.032),
                0.043 + 0.031 * sin(angle),
                0.61,
            )
    for j in range(-4, 5):
        x = j * 0.065
        plume(
            "Voorhoofdveer",
            ["e69951", "ca7636", "8a421e"][j % 3],
            (x, -0.21, 2.273),
            (x * 0.95, -0.421, 2.196),
            (x * 0.80, -0.51, 2.004 + 0.028 * abs(j)),
            0.049,
            0.60,
        )
for a in (-1, 1):
    if owl:
        ball(
            "Gezichtssluier", "ffe2af", (a * 0.31, -0.315, 1.726), (0.42, 0.301, 0.402)
        )
        for j in range(4):
            plume(
                "Pluimoortje",
                ["73331b", "ac5524", "db8038", "ffc581"][j],
                (a * (0.196 + 0.066 * j), -0.01, 2.035),
                (a * (0.573 + 0.042 * j), -0.065, 2.231),
                (a * (0.515 + 0.075 * j), -0.02, 2.599 - 0.092 * j),
                0.137 - 0.014 * j,
            )
        for j in range(6):
            z = 1.99 - 0.097 * j
            plume(
                "Wangveer",
                "facc8e",
                (a * 0.42, -0.393, z),
                (a * 0.66, -0.501, z - 0.02),
                (a * (0.79 - 0.013 * j), -0.25, z - 0.132),
                0.078,
                0.64,
            )
    else:
        ball("Oor", "f6a52e", (a * 0.567, 0.015, 2.094), (0.263, 0.173, 0.284))
        ball("Binnenoor", "bb5c36", (a * 0.573, -0.07, 2.096), (0.186, 0.122, 0.207))
        ball("Wang", "f9ae38", (a * 0.349, -0.192, 1.593), (0.331, 0.334, 0.291))
    x = a * (0.31 if owl else 0.247)
    h = 1.799
    size = 0.203 if owl else 0.148
    y = -0.559 if owl else -0.497
    ball("Oogrand", dark, (x, y, h), (size * 1.11, 0.098, size * 1.21))
    ball(
        "Oogwit",
        "fff2d6",
        (x, y - 0.012, h - 0.012),
        (size * 1.072, 0.106, size * 1.138),
    )
    ball(
        "Iris",
        "894019",
        (x - 0.026 * a, y - 0.067, h - 0.019),
        (size * 0.89, 0.089, size * 0.962),
    )
    ball(
        "Pupil",
        "1c0c10",
        (x - 0.033 * a, y - 0.105, h - 0.012),
        (size * 0.634, 0.063, size * 0.73),
    )
    ball(
        "Licht",
        "ffffff",
        (x - 0.025 * a + 0.026, y - 0.164, h + 0.04),
        (0.028, 0.014, 0.028),
    )
    ball(
        "Fonkel",
        "fff9ec",
        (x - 0.025 * a - 0.041, y - 0.161, h - 0.054),
        (0.012, 0.009, 0.012),
    )
    plume(
        "Wenkbrauw",
        dark,
        (x - 0.118 * a, y + 0.006, h + size * 1.31),
        (x + 0.018 * a, y - 0.065, h + size * 1.84),
        (x + 0.143 * a, y + 0.01, h + size * 1.28),
        0.026,
    )
    if owl:
        for j in range(3):
            plume(
                "Wimper",
                dark,
                (x + a * 0.133, y - 0.059, h + 0.069 + j * 0.034),
                (x + a * 0.241, y - 0.042, h + 0.094 + j * 0.042),
                (x + a * 0.266, y - 0.027, h + 0.162 + j * 0.044),
                0.015,
            )
if owl:
    ball("Snavelholte", "451811", (0, -0.604, 1.553), (0.119, 0.093, 0.11))
    plume(
        "Ondersnavel",
        "f3770c",
        (0, -0.574, 1.542),
        (0, -0.681, 1.474),
        (0, -0.708, 1.443),
        0.092,
    )
    plume(
        "Bovensnavel",
        "ffae11",
        (0, -0.536, 1.728),
        (0, -0.809, 1.688),
        (0, -0.79, 1.542),
        0.159,
        0.73,
    )
    for j in range(7):
        t = tau * j / 7
        ball(
            "Bloemblaadje",
            ["ec196c", "ff4383"][j % 2],
            (0.619 + 0.146 * sin(t), -0.504, 2.129 + 0.146 * cos(t)),
            (0.086, 0.045, 0.147),
            t,
        )
    ball("Bloemhart", "ffb517", (0.619, -0.561, 2.129), (0.083, 0.052, 0.084))
else:
    ball("Kin", cream, (0, -0.354, 1.405), (0.299, 0.244, 0.203))
    ball("Lach", "4a1715", (0, -0.54, 1.458), (0.207, 0.114, 0.174))
    ball("Tong", "e26456", (0, -0.628, 1.365), (0.111, 0.029, 0.054))
    for a in (-1, 1):
        ball(
            "Snuit",
            "ffe6b4",
            (a * 0.135, -0.535, 1.563),
            (0.175, 0.161, 0.114),
            -0.20 * a,
        )
    ball("Neus", "7b321c", (0, -0.672, 1.644), (0.128, 0.093, 0.079))
    for i in range(13):
        t = i / 12
        x = 0.32 * (t - 0.5)
        plume(
            "Voorhoofdslok",
            ["ef941d", "ffb73a", "e68d1d"][i % 3],
            (x, -0.243, 2.214),
            (0.19 + x * 0.64, -0.343, 2.579 - 0.118 * t),
            (
                -0.306 + 0.42 * t,
                -0.26 - 0.16 * t,
                2.379 + 0.136 * sin(pi * t) - 0.2 * t,
            ),
            0.047 + 0.012 * sin(pi * t),
            1.04,
        )
    # Cheek ruffs and nape locks are tapered, curved volumes.
    for a in (-1, 1):
        for j in range(12):
            t = j / 11
            x = a * (0.569 - 0.176 * t**1.9)
            y = -0.351 + 0.643 * t
            z = 1.69 - 0.165 * sin(t * pi)
            plume(
                "Wangpluk",
                ["ed9428", "fba839", "e48724"][j % 3],
                (x * 0.92, y, z + 0.13),
                (x * 1.35, y - 0.111, z - 0.09),
                (x * 1.09, y + 0.022, z - 0.244 + 0.045 * cos(4 * j)),
                0.071,
                0.86,
            )
        for j in range(14):
            t = (j + 0.5) / 14
            x = a * (0.003 + 0.60 * t)
            y = 0.505 * sqrt(1 - (x / 0.7) ** 2)
            plume(
                "Neklok",
                "dc811d",
                (x * 0.75, y * 0.78, 2.1),
                (x * 1.13, y * 1.245, 1.84),
                (x * 1.17, y * 0.92, 1.47 - 0.063 * cos(4 * j)),
                0.072,
                0.86,
            )
        for j in range(3):
            plume(
                "Borstpluk",
                "ffda90",
                (a * (0.04 + j * 0.046), -0.525, 1.14),
                (a * (0.085 + j * 0.047), -0.583, 1.00),
                (a * (0.046 + j * 0.067), -0.539, 0.834 + j * 0.062),
                0.057,
                0.37,
            )
        for j in range(8):
            x = 0.051 * j
            plume(
                "Kuif",
                "f7a425",
                (a * x * 0.6, 0.102, 2.214),
                (a * x * 0.91, -0.071, 2.493 - 0.021 * j),
                (a * (x + 0.035), -0.087, 2.407 - 0.028 * j),
                0.061,
            )
    for j in range(22):
        theta = tau * j / 22
        dy = 0.102 * sin(theta)
        dz = 0.113 * cos(theta)
        plume(
            "Pluimhaar",
            ["d97718", "ae5217", "e88a1c"][j % 3],
            (1.055, 0.111, 0.214),
            (1.24, 0.05 + 1.95 * dy, 0.31 + 1.95 * dz),
            (1.477 + 0.066 * sin(7 * j), 0.059 + 0.56 * dy, 0.199 + 0.48 * dz),
            0.036,
            0.89,
        )
for o in set(s.objects) - existing:
    if not o.name.startswith(("Pluimhaar", "Borstpluk")):
        o.parent = head
head.rotation_euler.y = 0.201 if owl else -0.047
head.location = V((0, 0, 1.756)) - head.rotation_euler.to_matrix() @ V((0, 0, 1.756))
if not owl:
    # Voxel union followed by laplacian smoothing keeps a continuous shoulder and haunch.
    def sculpt(parts, label, size):
        b.ops.object.select_all(action="DESELECT")
        selected = [o for o in s.objects if o.name.split(".")[0] in parts]
        for o in selected:
            o.select_set(True)
        obj = b.context.view_layer.objects.active = selected[0]
        b.ops.object.join()
        b.ops.object.transform_apply(location=False, rotation=True, scale=True)
        obj.data.remesh_voxel_size = size
        obj.data.remesh_voxel_adaptivity = 0
        b.ops.object.voxel_remesh()
        mod = obj.modifiers.new("Afronding", "SMOOTH")
        mod.factor = 0.82
        mod.iterations = 32
        b.ops.object.modifier_apply(modifier=mod.name)
        obj.data.materials.clear()
        finish(obj, label, fur)

    sculpt({"Romp", "Achterpoot", "Voorpoot", "Voet", "Staart"}, "Lichaam", 0.008)
    sculpt({"Kop", "Wang", "Kin", "Oor"}, "Kop", 0.006)
s.world = b.data.worlds.new("Studio")
s.world.color = (0.37, 0.32, 0.27)
b.ops.mesh.primitive_plane_add(size=200)
finish(b.context.object, "Vloer", "efc9ab")


def aim(o):
    o.rotation_euler = (
        (V((0, 0, 1.291)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


for pos, power in [((-3, -4, 6), 331), ((3, -3, 3), 146), ((1, 3, 5), 430)]:
    b.ops.object.light_add(type="AREA", location=pos)
    o = b.context.object
    o.data.energy = power
    o.data.size = 3.5
    aim(o)
b.ops.object.camera_add(location=(0.32, -8, 2.16))
s.camera = cam = b.context.object
aim(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 3.18 if not owl else 3.04
s.render.engine = "CYCLES"
s.cycles.samples = 10
s.cycles.max_bounces = 1
s.cycles.use_denoising = False
s.render.resolution_x = s.render.resolution_y = 640
s.render.resolution_percentage = 100
s.view_settings.view_transform = "Khronos PBR Neutral"
s.render.filepath = str(out / (name + ".png"))
b.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")), compress=True)
b.ops.render.render(write_still=True)
if os.getenv("OIDN_PATH"):
    subprocess.run(["python", str(out / "denoise.py"), s.render.filepath], check=True)

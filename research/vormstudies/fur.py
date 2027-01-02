"""Grow a short, tapered coat on the underlying study meshes. Run once after studies.py."""

import bpy as b, os, random, math, subprocess
from mathutils import Vector as V
from pathlib import Path

src = Path(b.data.filepath)
s = b.context.scene
random.seed(703)
uniform = random.uniform
b.context.view_layer.update()
assert not b.data.objects.get("Vacht")
styles = {
    "Lichaam": (34000, 0.042),
    "Kop": (27500, 0.032),
    "Borst": (9000, 0.046),
    "Gezichtssluier": (5400, 0.036),
    "Snuit": (1600, 0.018),
    "Vleugel": (3500, 0.036),
    "Romp": (7400, 0.042),
    "Oor": (2300, 0.027),
    "Binnenoor": (1400, 0.024),
    "Voorhoofdslok": (210, 0.031),
    "Kuif": (98, 0.024),
    "Wangpluk": (220, 0.034),
    "Neklok": (165, 0.031),
    "Pluimhaar": (120, 0.027),
    "Kruinveer": (70, 0.027),
    "Wangveer": (160, 0.031),
    "Dekveer": (116, 0.029),
    "Borstveer": (44, 0.019),
    "Rugveer": (82, 0.026),
    "Staartveer": (80, 0.03),
    "Pluimoortje": (260, 0.029),
}
palette = {}
for ob in list(s.objects):
    key = ob.name.split(".")[0]
    if key not in styles:
        continue
    count, length = styles[key]
    me = ob.data
    m = ob.matrix_world.copy()
    norm = m.to_3x3().inverted().transposed()
    me.calc_loop_triangles()
    verts = [m @ v.co for v in me.vertices]
    ns = [(norm @ v.normal).normalized() for v in me.vertices]
    indices = [tuple(t.vertices) for t in me.loop_triangles]
    weights = [
        (verts[j] - verts[i]).cross(verts[k] - verts[i]).length for i, j, k in indices
    ]
    for i, j, k in random.choices(indices, weights=weights, k=count):
        a, beta = uniform(0, 1), uniform(0, 1)
        if a + beta > 1:
            a, beta = 1 - a, 1 - beta
        p = verts[i] * a + verts[j] * beta + verts[k] * (1 - a - beta)
        n = (ns[i] * a + ns[j] * beta + ns[k] * (1 - a - beta)).normalized()
        if p.z < 0.06:
            continue
        if key == "Kop" and p.y < -0.31 and abs(p.x) < 0.49 and p.z > 1.45:
            lengthscale = 0.36
        else:
            lengthscale = 1
        direction = V((0.72 * p.x, uniform(-0.15, 0.22), -1))
        if key == "Pluimhaar":
            direction = V((1, 0.05, -0.16))
        tangent = (direction - direction.dot(n) * n).normalized()
        d = (
            0.54 * n
            + tangent
            + V((uniform(-0.26, 0.26), uniform(-0.23, 0.23), uniform(-0.28, 0.28)))
        ).normalized()
        end = p + d * length * lengthscale * uniform(0.56, 1.58)
        u = (
            d.orthogonal().normalized()
            * uniform(0.0015, 0.0035)
            * math.sqrt(lengthscale)
        )
        v = d.cross(u)
        p -= n * 0.002
        color = ob.active_material.name
        vv, ff = palette.setdefault((color, random.randrange(3)), ([], []))
        f = len(vv)
        vv.extend((p + u, p + v * 0.866 - u * 0.5, p - v * 0.866 - u * 0.5, end))
        ff.extend(((f, f + 1, f + 3), (f + 1, f + 2, f + 3), (f + 2, f, f + 3)))
for (color, shade), (vv, ff) in palette.items():
    me = b.data.meshes.new("Haar")
    me.from_pydata(vv, [], ff)
    me.update()
    obj = b.data.objects.new("Vacht", me)
    s.collection.objects.link(obj)
    mat = b.data.materials[color].copy()
    shader = mat.node_tree.nodes.get("Principled BSDF")
    rgba = shader.inputs[0].default_value
    for i in range(3):
        rgba[i] = min(1, rgba[i] * (0.66, 1.09, 1.47)[shade])
    shader.inputs["Roughness"].default_value = 0.84
    me.materials.append(mat)
print("Strands", sum(len(v) // 4 for v, f in palette.values()), flush=True)
s.cycles.samples = 16
s.render.resolution_x = s.render.resolution_y = 740
s.render.filepath = str(src.with_suffix(".png"))
b.ops.wm.save_as_mainfile(filepath=str(src), compress=True)
b.ops.render.render(write_still=True)
if os.getenv("OIDN_PATH"):
    subprocess.run(
        ["python", str(src.parent / "denoise.py"), s.render.filepath], check=True
    )

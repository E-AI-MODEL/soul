"""Review the actual mesh surfaces without albedo, bump maps, or painted detail."""

import bpy as b, os, subprocess
from pathlib import Path
from mathutils import Vector

s = b.context.scene
path = globals().get("study", Path(b.data.filepath))
slug = path.stem
cam = s.camera
mat = b.data.materials.new("Klei")
mat.use_nodes = True
p = mat.node_tree.nodes.get("Principled BSDF")
p.inputs[0].default_value = (0.55, 0.53, 0.50, 1)
p.inputs["Roughness"].default_value = 0.58
for o in s.objects:
    if o.type not in ("MESH", "CURVE"):
        continue
    if o.name in ("Plane", "Vloer", "Research render shadow catcher"):
        o.hide_render = True
        continue
    o.data.materials.clear()
    o.data.materials.append(mat)
s.world.use_nodes = True
bg = s.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.089, 0.091, 0.102, 1)
s.render.resolution_x = s.render.resolution_y = 480
s.render.resolution_percentage = 100
s.cycles.samples = 6
s.cycles.max_bounces = 1
s.render.film_transparent = False
cam.data.ortho_scale = {"Stoffel": 4.05, "Otis": 3.15, "Uliya": 3.04, "Lio": 3.21}[slug]
target = Vector(
    (0, -0.37, 1.128)
    if slug == "Stoffel"
    else ((0, 0, 1.08) if slug == "Otis" else (0, 0, 1.29))
)
for index, xyz in enumerate([(4, -8, 3.8), (9, 0, 2.1), (4, 8, 3.2)]):
    cam.location = xyz
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(path.parent / f"{slug}-klei-{index}.png")
    b.ops.render.render(write_still=True)
    if os.getenv("OIDN_PATH"):
        subprocess.run(
            ["python", str(path.parent / "denoise.py"), s.render.filepath], check=True
        )

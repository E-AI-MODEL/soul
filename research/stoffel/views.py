"""Final review framing on the saved master. Includes a close look at the eyes."""

import bpy as b, os, subprocess
from math import pi
from mathutils import Vector

s = b.context.scene
cam = s.camera
for name, pos, scale, target in [
    ("achter", (0, 9, 3.35), 3.22, (0, -0.35, 1.15)),
    ("boven", (0, -0.424, 10), 4.09, (0, -0.424, 1.12)),
    ("ogen", (1.55, -8, 2.52), 1.53, (0, -1.62, 1.686)),
    ("onder", (0, -0.424, -10), 4.09, (0, -0.424, 1.12)),
]:
    cam.location = pos
    cam.data.ortho_scale = scale
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    if name == "boven":
        cam.rotation_euler = (0, 0, pi)
    if name == "onder":
        cam.rotation_euler = (pi, 0, 0)
        b.data.objects["Plane"].hide_render = True
        b.ops.object.light_add(type="AREA", location=(1, -2, -4))
        light = b.context.object
        light.data.energy = 360
        light.data.size = 4
        light.rotation_euler = (
            (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
        )
    if name == "ogen":
        s.cycles.samples = 24
    else:
        s.cycles.samples = 12
    s.render.filepath = os.path.abspath(name + ".png")
    b.ops.render.render(write_still=True)
    if os.getenv("OIDN_PATH"):
        subprocess.run(["python", "denoise.py", s.render.filepath], check=True)

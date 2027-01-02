"""Run the historical look study in scratch, then match the four cameras."""

import math
import os
import runpy
import shutil
from pathlib import Path

import bpy
from mathutils import Vector

root = Path.cwd()
folder = root / "research/otis/proof"
ctx = runpy.run_path(os.environ["LOOK"])
s = bpy.context.scene
for obj in s.objects:
    if obj.name == "Research render shadow catcher":
        obj.hide_render = True
s.render.resolution_x = s.render.resolution_y = 768
s.render.film_transparent = True
c = s.camera
scale = 0.011
c.data.ortho_scale = 256 * scale
for yaw in [0, 90, 180, 45]:
    a = math.radians(yaw)
    c.location = Vector((-0.176, 0, 1.1)) + Vector(
        (6 * math.sin(a), -6 * math.cos(a), 0)
    )
    c.rotation_euler = (math.pi / 2, 0, a)
    s.render.filepath = str(folder / f"previous-{yaw}.png")
    bpy.ops.render.render(write_still=True)
shutil.copyfile(
    Path(os.environ["LOOK"]).with_name("Otis.png"), folder / "previous-face.png"
)

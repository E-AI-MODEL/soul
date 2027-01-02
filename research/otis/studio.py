"""blender -b -t 4 -P studio.py"""

import json
import math
from pathlib import Path

import bpy as b
from mathutils import Vector

root = Path.cwd()
cam = json.loads(Path("baseline.json").read_text())["camera"]
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(root / "portrait.glb"))
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 24
s.cycles.use_denoising = False
s.render.film_transparent = True
s.render.resolution_x = s.render.resolution_y = cam["size"]
s.render.resolution_percentage = 100
s.view_settings.view_transform = "Standard"
world = b.data.worlds.new("Daglicht")
s.world = world
world.color = (0.43, 0.39, 0.36)


def point(o, location):
    s.collection.objects.link(o)
    o.location = location
    o.rotation_euler = (
        (Vector((0, 0, 0.10)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


for name, pos, power, size, color in [
    ("Raam", (0.31, -0.38, 0.47), 3.6, 0.26, (1, 0.93, 0.84)),
    ("Lucht", (-0.34, -0.26, 0.18), 1.25, 0.25, (0.87, 0.93, 1)),
    ("Rand", (0.06, 0.25, 0.38), 3.4, 0.18, (1, 0.8, 0.62)),
]:
    d = b.data.lights.new(name, "AREA")
    d.energy = power
    d.size = size
    d.color = color
    point(b.data.objects.new(name, d), pos)
d = b.data.cameras.new("Portret")
d.type = "ORTHO"
d.ortho_scale = cam["orthoSpan"] * 0.001
o = b.data.objects.new("Portret", d)
s.collection.objects.link(o)
s.camera = o
b.ops.file.pack_all()
for yaw in cam["yaw"]:
    a = math.radians(yaw)
    o.location = Vector((-0.016, 0, 0.1)) + Vector((math.sin(a), -math.cos(a), 0))
    o.rotation_euler = (math.pi / 2, 0, a)
    s.render.filepath = f"//proof/cycles-{yaw}.png"
    if yaw == 0:
        b.context.preferences.filepaths.save_version = 0
        b.ops.wm.save_as_mainfile(filepath=str(root / "otis.blend"), compress=True)
    b.ops.render.render(write_still=True)

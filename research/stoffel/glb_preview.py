"""Render the smallest GLB in the same portrait studio, without original character geometry."""

import bpy as b, os, subprocess

s = b.context.scene
for o in list(s.objects):
    if o.type == "MESH" and o.name != "Plane":
        b.data.objects.remove(o, do_unlink=True)
b.ops.import_scene.gltf(filepath=os.path.abspath("licht.glb"))
s.render.resolution_percentage = 70
s.render.filepath = os.path.abspath("licht.png")
b.ops.render.render(write_still=True)
if os.getenv("OIDN_PATH"):
    subprocess.run(["python", "denoise.py", s.render.filepath], check=True)

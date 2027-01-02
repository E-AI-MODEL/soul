"""Verify the standalone file after reopening it in a fresh Blender process."""

import bpy
import json
from pathlib import Path

scene = bpy.context.scene
expected = list(json.load(open("targets.json"))["views"])
maps = [
    node.image
    for node in bpy.data.materials["Aquarel"].node_tree.nodes
    if node.type == "TEX_IMAGE"
]
assert len(maps) == 3 and all(im.packed_file for im in maps)
assert sorted(o.name for o in scene.objects if o.type == "MESH") == ["Kop", "Lijf"]
for i, name in enumerate(expected, 1):
    scene.frame_set(i)
    print(i, scene.camera.name)
    assert scene.camera.name == name
scene.frame_set(4)
scene.render.filepath = str(Path("work/reopened.png").resolve())
bpy.ops.render.render(write_still=True)

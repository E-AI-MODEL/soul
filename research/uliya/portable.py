"""Pack the high-detail GLB's JPEG bakes for the portable authoring scene."""
import bpy
import json
from pathlib import Path
import struct

work = Path("work").resolve()
src = Path("uliya-near.glb").read_bytes()
end = 20 + struct.unpack_from("<I", src, 12)[0]
doc = json.loads(src[20:end])
maps = {}
for img in doc["images"]:
    view = doc["bufferViews"][img["bufferView"]]
    start = end + 8 + view.get("byteOffset", 0)
    path = work / (img["name"] + ".jpg")
    path.write_bytes(src[start:start + view["byteLength"]])
    maps[img["name"]] = path

for node in bpy.data.materials["Aquarel"].node_tree.nodes:
    if node.type == "TEX_IMAGE":
        name = Path(node.image.filepath).stem
        space = node.image.colorspace_settings.name
        node.image = bpy.data.images.load(str(maps[name]))
        node.image.colorspace_settings.name = space
        node.image.pack()
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path("Uliya.blend").resolve()), compress=True)

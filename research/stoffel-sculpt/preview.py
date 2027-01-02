"""preview.py MODEL OUTDIR view[:scale] ... [samples=N] [fit]   MODEL is the dense .npz sculpt or an exported .glb

`fit` scales and centres a foreign model to the height and place of this one before rendering."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import scene as S
S.reset()
if sys.argv[1].endswith(".glb"):
    bpy.ops.import_scene.gltf(filepath=sys.argv[1])
else:
    S.load_high(sys.argv[1])
n = 16
if "fit" in sys.argv:
    import numpy as np
    sys.argv.remove("fit")
    bpy.context.view_layer.update()
    me = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    b = np.array([o.matrix_world @ v.co for o in me for v in o.data.vertices])
    lo, hi = b.min(0), b.max(0)
    k = 3.355 / (hi[2] - lo[2])
    root = bpy.data.objects.new("Passend", None)
    bpy.context.scene.collection.objects.link(root)
    for o in bpy.context.scene.objects:
        if o.parent is None and o is not root:
            o.parent = root
    root.scale = (k,) * 3
    root.location = (-k * (lo[0] + hi[0]) / 2, -0.755 - k * (lo[1] + hi[1]) / 2, -k * lo[2])
for a in sys.argv[3:]:
    if a.startswith("samples="):
        n = int(a[8:])
        continue
    v, _, k = a.partition(":")
    S.render(v, f"{sys.argv[2]}/{v}.png", float(k or 2), n)

"""Reopen each delivered file in Blender and measure evaluated triangle counts."""

import bpy as b, os, json, collections, math
from mathutils import Vector

results = {}
for file in ["Stoffel.blend", "ultra.glb", "detail.glb", "medium.glb", "licht.glb"]:
    if file.endswith(".blend"):
        b.ops.wm.open_mainfile(filepath=os.path.abspath(file))
    else:
        b.ops.wm.read_factory_settings(use_empty=True)
        b.ops.import_scene.gltf(filepath=os.path.abspath(file))
    objects = [
        o for o in b.context.scene.objects if o.type == "MESH" and o.name != "Plane"
    ]
    count = collections.Counter(o.name.split(".")[0] for o in objects)
    for key, n in dict(
        Poot=4, Teen=12, Zon=1, Planeet=8, Baan=3, Oogwit=2, Iris=2, Pupil=2
    ).items():
        assert count[key] == n, (file, key, count[key])
    points = lambda o: [o.matrix_world @ v.co for v in o.data.vertices]
    centers = lambda name: [
        sum(points(o), Vector()) / len(o.data.vertices)
        for o in objects
        if o.name.split(".")[0] == name
    ]
    legs = centers("Poot")
    assignments = collections.Counter(
        min(range(4), key=lambda j: (v - legs[j]).length) for v in centers("Teen")
    )
    assert sorted(assignments.values()) == [3] * 4
    pos = [p for o in objects for p in points(o)]

    def spans(ps):
        return [max(v[i] for v in ps) - min(v[i] for v in ps) for i in range(3)]

    w, l, h = spans(pos)
    head = spans(points(next(o for o in objects if o.name == "Kop")))[0]
    assert all(math.isfinite(x) for v in pos for x in v)
    imgs = {
        n.image.name
        for o in objects
        for n in o.active_material.node_tree.nodes
        if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0
    }
    assert len(imgs) == 6, imgs
    results[file] = dict(
        triangles=sum(len(o.data.loop_triangles) for o in objects),
        bytes=os.path.getsize(file),
        width_height=round(w / h, 4),
        length_height=round(l / h, 4),
        head_width_fraction=round(head / w, 4),
        textures=len(imgs),
        toes_per_leg=sorted(assignments.values()),
        planets=count["Planeet"],
        sun=count["Zon"],
        orbits=count["Baan"],
    )
print(results)
with open("metingen.json", "w") as f:
    json.dump(results, f, indent=2)

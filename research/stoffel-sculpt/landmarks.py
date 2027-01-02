"""landmarks.py SCULPT.npz [OUT.json] [--glb FILE] [--min EYE MOUTH]   eye and mouth openings, iris, nostrils, rim corners and sun against landmarks.json.

The model side comes from a flat identity pass with the registered cameras, so lighting cannot influence it.
With --glb the same points are read from the exported model; the sculpt then only tells which vertices are rim and sun.
Distances are source pixels; the head is 192 pixels wide on the sheet.
"""
import json
import os
import sys
import tempfile

import bpy
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

import scene as S

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = json.load(open(HERE + "/landmarks.json"))
Z = 3


def flat(obs):
    """Eyes blue, tongue magenta, skin in its own paint, everything else green."""
    for o in obs:
        m = bpy.data.materials.new("id")
        m.use_nodes = True
        nt = m.node_tree
        e = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
        m.cycles.emission_sampling = "NONE"
        if o.name in ("Huid", "Ogen"):
            a = nt.nodes.new("ShaderNodeVertexColor")
            a.layer_name = "Kleur"
            nt.links.new(a.outputs[0], e.inputs[0])
        else:
            e.inputs[0].default_value = (1, 0, 1, 1) if o.name == "Tong" else (0, 1, 0, 1)
        m["oog"] = o.name == "Ogen"
        o.data.materials.clear()
        o.data.materials.append(m)


def load_glb(path):
    """The exported model, showing nothing but its own colour textures."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    obs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    for o in obs:
        nt = o.data.materials[0].node_tree
        src = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_socket
        e = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(src, e.inputs[0])
        nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
        o.name = o.data.materials[0].name.split(".")[0]
    return obs


def shot(view, hide=None):
    s = bpy.context.scene
    S.settings(4)
    s.cycles.use_denoising, s.cycles.max_bounces = False, 0
    S.camera(view, Z)
    f = tempfile.mktemp(".png")
    s.render.filepath = f
    bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(f).convert("RGBA")).astype(float) / 255
    os.remove(f)
    return a


def poly(points, view):
    x0, y0, x1, y1 = S.VIEWS[view]["crop"]
    im = Image.new("1", ((x1 - x0) * Z, (y1 - y0) * Z))
    ImageDraw.Draw(im).polygon([((x - x0) * Z, (y - y0) * Z) for x, y in points], fill=1)
    return np.asarray(im)


def near(a, c, t):
    return (np.abs(a[..., :3] - np.array([int(c[i : i + 2], 16) for i in (0, 2, 4)]) / 255).max(2) < t) & (a[..., 3] > 0.5)


def mean(mask, view):
    y, x = np.nonzero(mask)
    x0, y0 = S.VIEWS[view]["crop"][:2]
    return [x.mean() / Z + x0, y.mean() / Z + y0]


def shape(a, b):
    """Overlap plus the signed shift of every side, in source pixels (model minus source)."""
    box = lambda m: np.array([np.nonzero(m.any(0))[0][[0, -1]], np.nonzero(m.any(1))[0][[0, -1]]]).ravel() / Z
    d = box(b) - box(a)
    return dict(iou=round(float((a & b).sum() / (a | b).sum()), 3), links=round(d[0], 1), rechts=round(d[1], 1), boven=round(d[2], 1), onder=round(d[3], 1), oppervlak=round(float(b.sum() / a.sum()), 2))


def shape_only(a, b):
    """Overlap after moving the model mask by whole pixels; the plain overlap is always reported too."""
    c = [np.round(np.mean(np.nonzero(m), 1)).astype(int) for m in (a, b)]
    best = max((float((a & q).sum() / (a | q).sum()), dy, dx) for dy in range(-6, 7, 2) for dx in range(-6, 7, 2) for q in [np.roll(b, c[0] - c[1] + [dy, dx], (0, 1))])
    return round(best[0], 3)


def main(path, out=None, glb=None):
    S.reset()
    d = np.load(path)
    if glb:
        obs = load_glb(glb)
        allv = np.concatenate([np.array([o.matrix_world @ p.co for p in o.data.vertices]) for o in obs])
        part = lambda n: allv[cKDTree(d[n + "/v"]).query(allv, distance_upper_bound=0.004)[0] < 0.004]
    else:
        obs = S.load_high(path)
        flat(obs)
        part = lambda n: d[n + "/v"]
    eye = next(o for o in obs if o.name == "Ogen")
    res, v = {}, SRC["voor"]
    dist = lambda p, q: round(float(np.hypot(*(np.array(p) - q))), 1)
    a = shot("gezicht")
    nt = eye.data.materials[0].node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    nt.links.remove(em.inputs[0].links[0])
    em.inputs[0].default_value = (0, 0, 1, 1)
    b = shot("gezicht")
    ey = near(b, "0000ff", 0.1)
    half = ey.shape[1] * (259 - 150) // 220
    L, R = ey.copy(), ey.copy()
    L[:, half:], R[:, :half] = False, False
    res["oog_links"], res["oog_rechts"] = shape(poly(v["oog_links"], "gezicht"), L), shape(poly(v["oog_rechts"], "gezicht"), R)
    mouth = near(b, "f2665c", 0.12) | near(b, "ff00ff", 0.1) | near(b, "4a0f0c", 0.12)
    keep = np.zeros_like(mouth)
    keep[118 * Z : 165 * Z, 55 * Z : 165 * Z] = True  # neck shadow and pupils share these colours
    res["mond"] = shape(poly(v["mond"], "gezicht"), mouth & keep)
    pts = {}
    lum = a[..., :3].sum(2)
    for n, m in (("links", L), ("rechts", R)):
        pts["iris_" + n] = mean(m & (a[..., 2] < 0.45) & (a[..., 3] > 0.5), "gezicht")
    nose = near(b, "6b3408", 0.12)
    nose[: int(85 * Z)], nose[int(125 * Z) :] = False, False
    pts["neusgat_links"], pts["neusgat_rechts"] = (mean(nose & s, "gezicht") for s in (np.arange(nose.shape[1]) < half, np.arange(nose.shape[1]) >= half))
    p = S.project("voor", part("Schildrand"))
    for n, k in (("links", p[:, 0] < 259), ("rechts", p[:, 0] > 259)):
        q = p[k]
        pts["rand_laagst_" + n] = q[q[:, 1].argmax()].tolist()
        pts["rand_buiten_" + n] = q[np.abs(q[:, 0] - 259).argmax()].tolist()
    res["afstand"] = {k: dist(x, v[k]) for k, x in pts.items()}
    res["punten"] = {k: [round(c, 1) for c in x] for k, x in pts.items()}
    c = shot("zijkop")
    res["oog_zij"] = shape(poly(SRC["zijkop"]["oog"], "zijkop"), near(c, "0000ff", 0.1))
    res["oog_zij"]["iou_zonder_verschuiving"] = shape_only(poly(SRC["zijkop"]["oog"], "zijkop"), near(c, "0000ff", 0.1))
    z = S.project("boven", part("Zon"))
    res["afstand"]["zon_boven"] = dist((z.min(0) + z.max(0)) / 2, SRC["boven"]["zon"])
    res["punten"]["zon_boven"] = [round(float(c), 1) for c in (z.min(0) + z.max(0)) / 2]
    q = S.project("boven", part("Schildrand"))
    res["zon_op_schildlengte"] = dict(model=round(float(((z[:, 1].min() + z[:, 1].max()) / 2 - q[:, 1].min()) / np.ptp(q[:, 1])), 3), blad=SRC["boven"]["zon_op_schildlengte"])
    if not glb:
        # how much of the sun each view shows, in square source pixels
        for o in obs:
            if o.name != "Zon":
                n = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "EMISSION")
                for l in list(n.inputs[0].links):
                    o.data.materials[0].node_tree.links.remove(l)
                n.inputs[0].default_value = (0, 0, 0, 1)
        res["zon_zichtbaar"] = {w: int(near(shot(w), "00ff00", 0.2).sum() / Z**2) for w in ("zij", "achter", "45", "boven")}
    txt = json.dumps(res, indent=1)
    if out:
        open(out, "w").write(txt)
    print("\n".join(f"{k:14} {json.dumps(x)}" for k, x in res.items()))


    return res


if __name__ == "__main__":
    args = sys.argv[1:]
    glb = args.pop(args.index("--glb") + 1) if "--glb" in args else None
    args = [a for a in args if a != "--glb"]
    low = [float(x) for x in args[args.index("--min") + 1 :]] if "--min" in args else []  # eyes, mouth
    r = main(*args[: args.index("--min") if "--min" in args else 2][:2], glb=glb)
    got = [min(r["oog_links"]["iou"], r["oog_rechts"]["iou"]), r["mond"]["iou"]]
    if any(g < m for g, m in zip(got, low)):
        sys.exit(f"te ver van het blad: oog en mond {got}, minimaal {low}")

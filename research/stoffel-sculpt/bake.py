"""bake.py HIGH.npz OUTDIR LEVEL   low-poly + UV + PBR bake (colour, normal, occlusion/roughness) -> GLB

The low mesh is made per part: lathed and swept parts are rebuilt on a coarse
regular grid, the skin and belly plate are reduced from the smooth sculpt
after everything that can never be seen has been removed.
Every map is baked in Cycles from the dense sculpt.
"""
import ctypes
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import meshoptimizer
import numpy as np
import xatlas
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import scene as S
import sculpt as K

LEVELS = {
    #            skin  belly  shell grid  rim(blocks, section) medal  toe  eye  map sizes skin/shell/eye
    "detail": dict(skin=46000, belly=3600, shell=(30, 128), rim=(8, 18), medal=(44, 30), toe=24, eye=48, tex=(4096, 2048, 1024), q=88),
    "medium": dict(skin=17000, belly=1500, shell=(18, 80), rim=(5, 12), medal=(28, 20), toe=16, eye=32, tex=(2048, 2048, 512), q=86),
    "licht": dict(skin=7600, belly=700, shell=(13, 56), rim=(3, 9), medal=(18, 12), toe=12, eye=22, tex=(1024, 1024, 512), q=84),
}
GROUPS = {"Huid": ("Huid", "Buikpantser", "Tenen", "Tong"), "Schild": ("Schild", "Schildrand", "Onderzijde", "Zon", *[f"Planeet{i}" for i in range(1, 9)]), "Ogen": ("Ogen",)}


def tri(v, f):
    v = np.asarray(v, np.float32).copy()
    v[:, 1] *= -1
    return v, f[:, ::-1].astype(np.int32)


def weld(v, f):
    """Collapse lathe poles and drop the empty triangles there."""
    _, i, inv = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True)
    f = inv.ravel()[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return v[i], f


def compact(v, f):
    k, i = np.unique(f, return_inverse=True)
    return v[k], i.reshape(-1, 3).astype(np.int32), k


def vertex_normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    a = np.stack([np.bincount(f.ravel(), np.repeat(fn[:, i], 3), len(v)) for i in range(3)], 1)
    return (a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-20)).astype(np.float32)


def simplify(v, f, care, target):
    """Quadric edge collapse that also keeps shading normals, strongest where `care` is high."""
    at = vertex_normals(v, f) * (1 + 5 * care[:, None])
    out = np.zeros(f.size, np.uint32)
    z = ctypes.c_size_t  # the binding declares no argument types for this call
    n = meshoptimizer.simplify_with_attributes(
        out, f.ravel().astype(np.uint32), v.astype(np.float32), at.astype(np.float32), np.full(3, 0.06, np.float32),
        z(f.size), z(len(v)), z(12), z(12), z(3), target_index_count=z(target * 3), target_error=ctypes.c_float(1.0), options=1)  # 1 = leave open borders where they are
    v, f, k = compact(v, out[:n].reshape(-1, 3))
    return v, f, care[k]


def visible(v, f, others):
    """Drop faces nobody can ever see: no ray from any corner leaves the model."""
    n = vertex_normals(v, f)
    trees = [BVHTree.FromPolygons(a.tolist(), b.tolist()) for a, b in [(v, f), *others]]
    g = np.arange(96) + 0.5
    z, t = 1 - 2 * g / 96, g * np.pi * (1 + 5**0.5)
    dirs = np.stack([np.sqrt(1 - z * z) * np.cos(t), np.sqrt(1 - z * z) * np.sin(t), z], 1)
    see = np.zeros(len(v), bool)
    for i in range(len(v)):
        o = Vector((v[i] + n[i] * 0.004).tolist())
        for j in np.flatnonzero(dirs @ n[i] > 0.02):
            d = Vector(dirs[j].tolist())
            if all(t.ray_cast(o, d)[0] is None for t in trees):
                see[i] = True
                break
    # keep a hidden border of about 0.15 so that no cut edge can ever come into view
    near = cKDTree(v[see]).query(v, distance_upper_bound=0.15)[0]
    return f[see[f].any(1) | np.isfinite(near)[f].all(1)]


def low_parts(L, src):
    out = {}
    H, W = L["shell"]
    r, t = np.meshgrid(np.r_[0.0, np.linspace(0.30, 1.02, H)], np.arange(W) / W * K.TAU, indexing="ij")
    p = K.dome(r, t) + 0.008 * K.dome_normal(np.maximum(r, 1e-3), t)
    out["Schild"] = weld(*tri(p.reshape(-1, 3), K.grid_faces(*r.shape)))
    # the rim keeps vertices on both sides of every seam so the blocks stay crisp
    out["Schildrand"] = tri(*low_rim(*L["rim"]))
    u = K.underside(0.16 if L["toe"] < 12 else 0.3)
    out["Onderzijde"] = tri(u["v"], u["f"])
    a, b = L["medal"]
    for i in range(9):
        q = K.medallion(0.0, 0.0, K.SUN_R, True, 1, (int(a * 1.5), int(b * 1.2))) if i == 0 else K.medallion(K.RINGS[1], (i - 1) / 8 * K.TAU, K.PLANET_R * 1.42, False, 1, (a, b))
        out["Zon" if i == 0 else f"Planeet{i}"] = weld(*tri(q["v"], q["f"]))
    for n, fn, k in (("Tenen", K.toes, L["toe"] / 160), ("Tong", K.tongue, L["toe"] / 260)):
        q = fn(k)
        out[n] = weld(*tri(q["v"], q["f"]))
    q = K.eyes(L["eye"] / 480, (L["eye"], int(L["eye"] * 0.8)))
    out["Ogen"] = weld(*tri(q["v"], q["f"]))
    d = np.load(src)
    mid = {n: simplify(d[n + "/b"], d[n + "/f"], d[n + "/w"], t * 3) for n, t in (("Huid", L["skin"]), ("Buikpantser", L["belly"]))}
    for n, t, o in (("Huid", L["skin"], "Buikpantser"), ("Buikpantser", L["belly"], "Huid")):
        v, f, w = mid[n]
        f = visible(v, f, [mid[o][:2]] + [out[k] for k in ("Schild", "Schildrand", "Onderzijde", "Ogen", "Tong", "Tenen")])
        v, f, k = compact(v, f)
        out[n] = simplify(v, f, w[k], t)[:2]
    return out


def low_rim(per, sec):
    q = K.rim(1, low=(per, sec))
    return q["v"], q["f"]


def unwrap(parts, size):
    """One xatlas chart set for all parts of a material; corners share the sculpt's normals."""
    V, Fc, n = [], [], 0
    for v, f in parts:
        V.append(v), Fc.append(f + n)
        n += len(v)
    V, Fc = np.concatenate(V).astype(np.float32), np.concatenate(Fc).astype(np.uint32)
    a = xatlas.Atlas()
    a.add_mesh(V, Fc)
    c, p = xatlas.ChartOptions(), xatlas.PackOptions()
    c.max_cost, c.normal_deviation_weight, c.max_iterations = 5.0, 1.2, 3
    p.resolution, p.padding, p.bilinear, p.rotate_charts = size, max(4, size // 256), True, True
    a.generate(c, p)
    vm, idx, uv = a[0]
    return V[vm], idx.astype(np.int32), uv, a.chart_count, float(a.utilization)


def make(name, v, f, uv):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    me.uv_layers.new(name="UV").data.foreach_set("uv", uv[f.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def smooth_normals(o, v):
    """Chart borders split vertices; average their normals so no seam can show."""
    me = o.data
    _, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    inv = inv.ravel()
    f = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", f)
    t = f.reshape(-1, 3)
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    acc = np.stack([np.bincount(inv[f], np.repeat(fn[:, i], 3), inv.max() + 1) for i in range(3)], 1)
    acc /= np.linalg.norm(acc, axis=1, keepdims=True) + 1e-12
    me.normals_split_custom_set_from_vertices(acc[inv].tolist())


def image(name, size):
    im = bpy.data.images.new(name, size, size, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    return im


def bake(low, high, kind, size, samples, ext, ray, im=None):
    """Bake into `im`, or into a fresh image with padded charts."""
    s = bpy.context.scene
    m = low.data.materials[0]
    nt = m.node_tree
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = im or image(f"{low.name}-{kind}", size)
    nt.nodes.active = node
    bpy.ops.object.select_all(action="DESELECT")
    for h in high:
        h.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    s.cycles.samples = samples
    b = s.render.bake
    b.use_selected_to_active = bool(high)
    b.cage_extrusion, b.max_ray_distance, b.margin = ext, ray, 0 if im else max(6, size // 256)
    b.margin_type = "EXTEND"
    t = time.time()
    bpy.ops.object.bake(type=kind, use_clear=not im)
    print("  bak", low.name, kind, round(time.time() - t, 1), "s", flush=True)
    a = pixels(node.image)
    nt.nodes.remove(node)
    return a


def pixels(im):
    n = im.size[0]
    a = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(n, n, 4)[..., :3]


def spread(a, good):
    """Give chart borders and the few texels without a valid hit the value of the nearest valid one."""
    return a[tuple(distance_transform_edt(~good, return_distances=False, return_indices=True))]


def soften(a, f, uv, sigma=1.2):
    """Blur occlusion inside each UV chart only, so a dark neighbour cannot bleed over a chart border."""
    n = a.shape[0]
    chart = connected_components(coo_matrix((np.ones(f.size), (f.ravel(), np.roll(f, 1, 1).ravel())), (len(uv),) * 2), False)[1]
    im = Image.new("I", (n, n))
    d = ImageDraw.Draw(im)
    for t, c in zip(uv[f] * n, chart[f[:, 0]]):
        d.polygon([tuple(x) for x in t.tolist()], fill=int(c) + 1)
    lab = np.asarray(im)  # bottom row first, like Blender's pixels
    acc, tot = np.zeros(a.shape), np.zeros(a.shape)
    for y in range(-3, 4):
        for x in range(-3, 4):
            same = np.roll(lab, (y, x), (0, 1)) == lab
            w = np.exp(-(x * x + y * y) / (2 * sigma**2)) * same
            acc += w * np.roll(a, (y, x), (0, 1))
            tot += w
    return spread(acc / tot, lab > 0)


def emissive(high, attr):
    """Temporarily show a vertex attribute as pure emission so it bakes without light."""
    undo = []
    for m in {o.data.materials[0] for o in high}:
        m.cycles.emission_sampling = "NONE"  # millions of emitters would build a light tree
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        old = out.inputs[0].links[0].from_socket
        e, src = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeAttribute")
        src.attribute_name = attr
        nt.links.new(src.outputs["Color"], e.inputs[0])
        nt.links.new(e.outputs[0], out.inputs[0])
        undo.append((nt, old, out, (e, src)))
    return undo


def restore(undo):
    for nt, old, out, extra in undo:
        nt.links.new(old, out.inputs[0])
        for n in extra:
            nt.nodes.remove(n)


def to_image(name, a, srgb, path, q):
    size = a.shape[0]
    im = bpy.data.images.new(name, size, size)
    im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    if srgb:
        a = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - 0.055)
    im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones(a.shape[:2])]).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    im.pack()
    return im


def pbr(o, col, nor, orm, spec):
    m = bpy.data.materials.new(o.name)
    m.use_backface_culling = True  # every part is wound outwards, so the browser may cull
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]

    def tex(im):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        return n

    nt.links.new(tex(col).outputs[0], p.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex(nor).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], p.inputs["Normal"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(orm).outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs["Green"], p.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], p.inputs["Metallic"])
    g = bpy.data.node_groups.get("glTF Material Output")
    if g is None:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    gn = nt.nodes.new("ShaderNodeGroup")
    gn.node_tree = g
    nt.links.new(sep.outputs["Red"], gn.inputs["Occlusion"])
    p.inputs["Specular IOR Level"].default_value = spec
    o.data.materials.clear()
    o.data.materials.append(m)


def main(src, out, level):
    t0 = time.time()
    L = LEVELS[level]
    s = S.reset()
    high = {o.name: o for o in S.load_high(src)}
    for o in high.values():
        o.name += " (sculpt)"
    S.settings(1)
    s.render.threads_mode = "AUTO"
    parts = low_parts(L, src)
    os.makedirs(out, exist_ok=True)
    report = dict(niveau=level, delen={k: len(f) for k, (_, f) in parts.items()})
    s.render.use_persistent_data = True
    s.cycles.use_adaptive_sampling = False
    lows, maps, flat, owner = [], {}, {}, {}
    for (g, names), size in zip(GROUPS.items(), L["tex"]):
        v, f, uv, charts, util = unwrap([parts[n] for n in names], size)
        o = make(g, v, f, uv)
        flat[g], owner[g] = (v, f, uv), np.repeat(np.arange(len(names)), [len(parts[n][1]) for n in names])
        smooth_normals(o, v)
        tmp = bpy.data.materials.new("bak")
        tmp.use_nodes = True
        o.data.materials.append(tmp)
        lows.append(o)
        report[g] = dict(driehoeken=len(f), eilanden=int(charts), vulling=round(util, 3), textuur=size)
        print(level, g, "uv", round(time.time() - t0), "s", flush=True)
    # Surface detail. Every part only sees its own dense sculpt: where skin and belly plate
    # or nails touch, a ray would otherwise pick up the neighbour's colour and normal.
    for o, size in zip(lows, L["tex"]):
        g = o.name
        v, f, uv = flat[g]
        ims = [image(f"{g}-{k}", n) for k, n in (("n", size), ("k", size), ("r", size // 2))]
        sets = [[n] for n in GROUPS[g] if not n.startswith(("Planeet", "Zon"))] + [[n for n in GROUPS[g] if n.startswith(("Planeet", "Zon"))]]
        for names in filter(None, sets):
            own = np.isin(owner[g], [GROUPS[g].index(n) for n in names])
            part = make("deel", v, f[own], uv)
            smooth_normals(part, v)
            part.data.materials.append(o.data.materials[0])
            hi = [high[n] for n in names]
            for x in list(high.values()) + lows:
                x.hide_render = x not in hi
            ext, ray = (0.030, 0.075) if g != "Ogen" else (0.02, 0.05)
            bake(part, hi, "NORMAL", size, 1, ext, ray, ims[0])
            for a, im in (("Kleur", ims[1]), ("Ruwheid", ims[2])):
                u = emissive(hi, a)
                bake(part, hi, "EMIT", im.size[0], 1, ext, ray, im)
                restore(u)
            bpy.data.objects.remove(part)
        nor, col, rgh = (pixels(im) for im in ims)
        d = nor * 2 - 1
        good = (np.abs(np.linalg.norm(d, axis=2) - 1) < 0.1) & (d[..., 2] > 0.15)
        maps[g] = spread(nor, good), spread(col, col.sum(2) > 1e-4), spread(rgh, rgh[..., 0] > 0.01)[..., 0]
        print(level, g, "detail", round(time.time() - t0), "s", flush=True)
    for o in high.values():
        bpy.data.objects.remove(o)
    for o in lows:
        o.hide_render = False
    # occlusion between all parts, on the assembled game mesh
    s.world = s.world or bpy.data.worlds.new("w")
    s.world.light_settings.distance = 0.8
    done = []
    for o, size in zip(lows, L["tex"]):
        g, (nor, col, rgh) = o.name, maps[o.name]
        ao = soften(bake(o, [], "AO", size // 2, 32, 0, 0)[..., 0], *flat[g][1:])
        orm = np.dstack([np.clip(ao, 0, 1), rgh, np.zeros_like(rgh)])
        done.append((o, [to_image(f"{g}-{k}", a, c, f"{out}/{level}-{g}-{k}.png", L["q"]) for k, a, c in (("kleur", col, True), ("normaal", nor, False), ("orm", orm, False))]))
    print(level, "ao", round(time.time() - t0), "s", flush=True)
    lows = done
    for o, ims in lows:
        pbr(o, *ims, {"Huid": 0.22, "Schild": 0.22, "Ogen": 0.08}[o.name])
    root = bpy.data.objects.new("Stoffel", None)
    s.collection.objects.link(root)
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    for o, _ in lows:
        o.parent = root
        o.select_set(True)
    path = f"{out}/stoffel-{level}.glb"
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_image_format="WEBP", export_image_quality=L["q"], export_yup=True, export_tangents=False, export_apply=False)
    report.update(driehoeken=sum(len(f) for _, f in parts.values()), bytes=os.path.getsize(path), seconden=round(time.time() - t0))
    json.dump(report, open(f"{out}/{level}.json", "w"), indent=1)
    print(json.dumps(report))


if __name__ == "__main__":
    main(*sys.argv[1:4])

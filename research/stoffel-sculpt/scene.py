"""Shared Blender scene: meshes, materials, camera-locked studio and matched cameras."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = json.load(open(os.path.join(HERE, "views.json")))
BACKDROP = (0.93, 0.775, 0.685)  # sRGB, sampled next to the figures on the sheet


def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def material(name, skin=False, eye=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    c = nt.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Kleur"
    r = nt.nodes.new("ShaderNodeAttribute")
    r.attribute_name = "Ruwheid"
    nt.links.new(c.outputs[0], p.inputs["Base Color"])
    nt.links.new(r.outputs["Fac"], p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = 0.22
    if skin:
        p.inputs["Subsurface Weight"].default_value = 0.10
        p.inputs["Subsurface Scale"].default_value = 0.06
        p.inputs["Subsurface Radius"].default_value = (1.0, 0.8, 0.2)
    if eye:
        p.inputs["Specular IOR Level"].default_value = 0.08  # the drawn catch light is part of the iris paint
    return m


def add_mesh(name, v, f, c, r, mat):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, f.shape[1], dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    a = me.color_attributes.new("Kleur", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.c_[lin(c), np.ones(len(c))].astype(np.float32).ravel())
    b = me.attributes.new("Ruwheid", "FLOAT", "POINT")
    b.data.foreach_set("value", r.astype(np.float32))
    me.materials.append(mat)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def load_high(path):
    d = np.load(path)
    names = sorted({k.split("/")[0] for k in d.files})
    mats = {"Huid": material("Huid", skin=True), "Ogen": material("Ogen", eye=True), "Tong": material("Tong", skin=True)}
    plain = material("Schaal")
    return [add_mesh(n, *(d[f"{n}/{k}"] for k in "vfcr"), mats.get(n, plain)) for n in names]


def camera(name, scale=1.0):
    """Perspective camera registered to the source crop: crop pixels = render pixels / scale."""
    s = bpy.context.scene
    w = VIEWS[name]
    x0, y0, x1, y1 = w["crop"]
    W, H = x1 - x0, y1 - y0
    s.render.resolution_x, s.render.resolution_y = round(W * scale), round(H * scale)
    s.render.resolution_percentage = 100
    az, el = math.radians(w["az"]), math.radians(w["el"])
    d = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
    t = Vector(w["target"])
    cam = s.camera
    if cam is None:
        cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
        s.collection.objects.link(cam)
        s.camera = cam
    cam.location = t + d * w["dist"]
    up = Vector(w.get("up", (0, 0, 1)))
    z = d.normalized()
    x = up.cross(z).normalized()
    cam.rotation_euler = Matrix((x, z.cross(x), z)).transposed().to_euler()
    big = max(W, H)
    cam.data.sensor_fit = "AUTO"
    cam.data.sensor_width = 36
    cam.data.lens = w["ppu"] * w["dist"] * 36 / big
    px, py = w["at"]  # source pixel where the target must land
    cam.data.shift_x = ((x0 + x1) / 2 - px) / big
    cam.data.shift_y = (py - (y0 + y1) / 2) / big
    cam.data.clip_end = 200
    return cam


def project(name, p):
    """World points to source-sheet pixels with the same camera."""
    w = VIEWS[name]
    az, el = math.radians(w["az"]), math.radians(w["el"])
    d = np.array([math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)])
    up = np.array(w.get("up", (0, 0, 1)), float)
    x = np.cross(up, d)
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    q = np.asarray(p, float) - np.array(w["target"], float)
    k = w["ppu"] * w["dist"] / (w["dist"] - q @ d)
    return np.stack([w["at"][0] + k * (q @ x), w["at"][1] - k * (q @ y)], -1)


# position in camera space (right, up, towards camera), strength, size, colour
RIG = [
    ("Sleutel", (-3.0, 5.0, 5.8), 310, 4.0, (1.0, 0.965, 0.90)),
    ("Invul", (3.5, 0.4, 7.0), 150, 5.0, (1.0, 0.95, 0.90)),
    ("Rand L", (-5.0, 4.0, -4.6), 190, 2.6, (1.0, 0.95, 0.88)),
    ("Rand R", (5.0, 4.0, -4.6), 190, 2.6, (1.0, 0.95, 0.88)),
    ("Top", (0.0, 7.0, 0.5), 150, 4.0, (1.0, 0.97, 0.92)),
]


def studio(ground=True):
    s = bpy.context.scene
    cam = s.camera
    for o in [o for o in s.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    az = math.atan2(cam.matrix_world.to_3x3().col[2].x, -cam.matrix_world.to_3x3().col[2].y)
    flat = Matrix.Rotation(az, 3, "Z")
    c = Vector((0, 0, 1.4))
    for name, (r, u, t), e, size, col in RIG:
        L = bpy.data.lights.new(name, "AREA")
        L.energy, L.size, L.color, L.shape = e, size, col, "DISK"
        o = bpy.data.objects.new(name, L)
        if s["boven"]:
            m = cam.matrix_world.to_3x3()
            pos = c + m @ Vector((r, u, t))
        else:
            pos = c + flat @ Vector((r, -t, u))
        o.location = pos
        o.rotation_euler = (c - pos).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)
    if s.world is None:
        s.world = bpy.data.worlds.new("Studio")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*lin(BACKDROP), 1)
    if "Light Path" not in s.world.node_tree.nodes:
        # the drawing has saturated darks: ambient light fills, but is not mirrored
        nt = s.world.node_tree
        lp, mth = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
        mth.inputs["To Min"].default_value, mth.inputs["To Max"].default_value = 0.42, 0.06
        nt.links.new(lp.outputs["Is Glossy Ray"], mth.inputs["Value"])
        nt.links.new(mth.outputs[0], bg.inputs[1])
    g = bpy.data.objects.get("Vloer")
    if g is None:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.002))
        g = bpy.context.object
        g.name = "Vloer"
        g.is_shadow_catcher = True
    g.hide_render = not ground


def settings(samples=32):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.max_bounces = 4
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"


def render(name, path, scale=1.0, samples=32, mask=True):
    s = bpy.context.scene
    settings(samples)
    camera(name, scale)
    s["boven"] = abs(VIEWS[name]["el"]) > 60
    bpy.context.view_layer.update()
    studio(ground=not s["boven"])
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if mask:
        bpy.data.objects["Vloer"].hide_render = True
        s.cycles.samples, s.cycles.max_bounces, s.cycles.use_denoising = 4, 0, False
        s.render.filepath = path.replace(".png", "-masker.png")
        bpy.ops.render.render(write_still=True)

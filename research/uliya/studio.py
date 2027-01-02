"""Common camera + studio. Run from this directory with Blender."""

import bpy, json, math, sys
from mathutils import Vector
from pathlib import Path

C = bpy.context
s = C.scene
targets = json.load(open("targets.json"))
work = Path("work").resolve()
work.mkdir(exist_ok=True)
old = "--baseline" in sys.argv
if old:
    # Preserve the PR13 pose, normalize the object height and ground.
    parts = [o for o in s.objects if o.type == "MESH" and o.name != "Vloer"]
    verts = [(o.matrix_world @ v.co).z for o in parts for v in o.data.vertices]
    k = (max(verts) - min(verts)) / 405
    floor = min(verts)
    print("baseline", k, floor)
else:
    k, floor = 0.00043, 0
for o in list(s.objects):
    if not old or o.type in ("LIGHT", "CAMERA") or o.name == "Vloer":
        bpy.data.objects.remove(o, do_unlink=True)
s.render.engine = "CYCLES"
s.cycles.samples = 24
s.cycles.use_denoising = False
s.cycles.max_bounces = 3
s.render.resolution_x = s.render.resolution_y = 600
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGBA"
s.render.film_transparent = True
s.view_settings.view_transform = "Standard"
s.view_settings.look = "None"
s.world = bpy.data.worlds.new("Studio")
s.world.color = (0.43, 0.34, 0.30)


def point(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


for pos, power, rgb in [
    ((-320, -450, 640), 13, (1, 0.90, 0.81)),
    ((430, -260, 390), 7, (1, 0.91, 0.89)),
    ((-120, 310, 500), 20, (1, 0.8, 0.60)),
]:
    bpy.ops.object.light_add(type="AREA", location=Vector(pos) * k)
    a = C.object
    a.data.energy = power * (k * 456) ** 2
    a.data.size = k * 350
    a.data.color = rgb
    point(a, (0, 0, 220 * k))


def shoot(tag, head=None, body=None):
    for frame, (name, v) in enumerate(targets["views"].items(), 1):
        if head:
            # Relax tilt in elevation plates. Counter-turn towards the viewer for portrait.
            portrait = name == "portrait"
            tilted = portrait or name == "front"
            # Source portrait shows the opposite wing. Rotate at the neck;
            # keep the 45 degree camera, and the same perspective-free scale.
            body.rotation_euler.z = math.radians(79 if portrait else 0)
            body.location = (
                Vector(
                    (-14, -24, 0)
                    if portrait
                    else (0, -16, 0)
                    if name == "side"
                    else (0, 0, 0)
                )
                * k
            )
            for prop in ["location", "rotation_euler"]:
                body.keyframe_insert(data_path=prop, frame=frame)
            head.location = (
                Vector(
                    (
                        32 if portrait else 16 if tilted else 0,
                        -37 if name == "side" else -20,
                        275 if name == "side" else 260,
                    )
                )
                * k
            )
            head.rotation_euler = tuple(
                map(
                    math.radians,
                    (
                        -5
                        if portrait
                        else -18
                        if name == "side"
                        else 16
                        if name == "top"
                        else 0,
                        22 if portrait else 16 if tilted else 0,
                        32 if portrait else -5 if tilted else 0,
                    ),
                )
            )
            for prop in ["location", "rotation_euler"]:
                head.keyframe_insert(data_path=prop, frame=frame)
            s.frame_set(frame)
        yaw = math.radians(v["yaw"])
        top = name == "top"
        aim = Vector((0, 24, 202) if top else targets["aim"]) * k + Vector(
            (0, 0, floor)
        )
        bpy.ops.object.camera_add(
            location=aim
            + (
                Vector((0, 0, 900))
                if top
                else Vector((math.sin(yaw), -math.cos(yaw), 0)) * 900
            )
            * k
        )
        cam = C.object
        cam.name = name
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = targets["ortho"] * k
        cam.data.clip_start = k
        cam.data.clip_end = 2000 * k
        point(cam, aim)
        if top:
            cam.rotation_euler = (0, 0, math.pi)
        if head:
            marker = s.timeline_markers.new(name, frame=frame)
            marker.camera = cam
        s.camera = cam
        s.render.filepath = str(work / f"{tag}-{name}.png")
        bpy.ops.render.render(write_still=True)
    s.frame_end = 5
    s.frame_set(1)
    s.camera = bpy.data.objects["front"]


if old:
    shoot("old")

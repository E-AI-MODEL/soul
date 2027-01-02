"""Bake once per unique UV domain, then bind the portable PBR material."""

mat = bpy.data.materials.new("Aquarel")
mat.use_nodes = True
nodes = mat.node_tree.nodes
link = mat.node_tree.links.new
bs = nodes.get("Principled BSDF")


def texture(name, raw=True):
    n = nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(work / (name + ".png")))
    if raw:
        n.image.colorspace_settings.name = "Non-Color"
    return n.outputs[0]


ink = texture("ink", False)
link(ink, bs.inputs["Base Color"])
link(texture("rough"), bs.inputs["Roughness"])
bump = nodes.new("ShaderNodeBump")
link(texture("height"), bump.inputs["Height"])
bump.inputs["Distance"].default_value = 0.00072
link(bump.outputs[0], bs.inputs["Normal"])
head = H.make("Kop")
body = B.make("Lijf")
if block:
    s.cycles.samples = 4
    shoot(tag, head, body)
    sys.exit(0)


def bake():
    # Keep actual facial disc and breast surface derivatives. For reused UVs
    # (e.g. opposed wings) bake one flat, physical-scale sample per tile.
    sample = Mesh()
    for part in [B, H]:
        end = next(i for i, uv0 in enumerate(part.uv) if uv0[1] < 1 - 1344 / 2048)
        offset = len(sample.verts)
        sample.verts.extend(part.verts[:end])
        sample.uv.extend(part.uv[:end])
        sample.faces.extend(
            [[i + offset for i in f] for f in part.faces if max(f) < end]
        )
    for n, (x, y, w, h) in tiles.items():
        if y < 1344:
            continue
        u, v = uv(1, 1)
        sample.grid(n, ((x + u * w) * 0.16, (y + v * h) * 0.16, 0 * u + 360))
    obj = sample.make("UV samples")
    bpy.ops.object.select_all(action="DESELECT")
    C.view_layer.objects.active = obj
    obj.select_set(True)
    s.cycles.samples = 2
    s.render.bake.margin_type = "EXTEND"
    emit = nodes.new("ShaderNodeEmission")
    out = nodes.get("Material Output")
    link(ink, emit.inputs[0])
    for name, kind, size in [
        ("color", "EMIT", 2048),
        ("surface", "ROUGHNESS", 1024),
        ("normal", "NORMAL", 2048),
    ]:
        link(emit.outputs[0] if kind == "EMIT" else bs.outputs[0], out.inputs[0])
        target = nodes.new("ShaderNodeTexImage")
        image = bpy.data.images.new(name, size, size, alpha=False)
        if kind != "EMIT":
            image.colorspace_settings.name = "Non-Color"
        target.image = image
        nodes.active = target
        bpy.ops.object.bake(type=kind, margin=size // 256, use_clear=True)
        image.filepath_raw = str(work / (name + ".png"))
        image.file_format = "PNG"
        image.save()
        nodes.remove(target)
    bpy.data.objects.remove(obj, do_unlink=True)


if "--bake" in sys.argv:
    bake()
for n in list(nodes):
    if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
        nodes.remove(n)
link(bs.outputs[0], nodes.get("Material Output").inputs[0])
link(texture("color", False), bs.inputs["Base Color"])
link(texture("surface"), bs.inputs["Roughness"])
normal = nodes.new("ShaderNodeNormalMap")
normal.inputs["Strength"].default_value = 0.64
link(texture("normal"), normal.inputs["Color"])
link(normal.outputs[0], bs.inputs["Normal"])
for n, pos in zip(
    [n for n in nodes if n.type == "TEX_IMAGE"], [(-820, 410), (-820, 80), (-820, -250)]
):
    n.location = pos
normal.location = (-420, -220)
s.cycles.samples = 5 if low else 24
shoot(tag, head, body)
head.location = Vector((16, -20, 260)) * k
head.rotation_euler = tuple(map(math.radians, (0, 16, -5)))
bpy.ops.object.select_all(action="DESELECT")
C.view_layer.objects.active = head
for o in [head, body]:
    o.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=str(work / (tag + ".glb")),
    use_selection=True,
    export_animations=False,
    export_tangents=True,
    export_format="GLB",
    export_image_format="AUTO",
    export_yup=True,
)
if not low:
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    s.render.filepath = "//work/plate-"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(work / "master.blend"), compress=True
    )

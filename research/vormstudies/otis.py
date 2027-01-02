"""Look study on the existing Otis sculpt, with no change to his mesh or rig."""

import os, subprocess, runpy
from pathlib import Path

src = Path(os.environ["OTIS_SCRIPT"])
os.environ["SOUL_OTIS_CHECK_ONLY"] = "1"
ctx = runpy.run_path(str(src))
scene = ctx["scene"]
ctx["noi"].inputs["Scale"].default_value = 38
ctx["bump"].inputs["Strength"].default_value = 0.09
for e, hue in zip(ctx["ramp"].color_ramp.elements, ["#776e68", "#a39d92"]):
    e.color = (*ctx["srgb"](hue), 1)
for o in scene.objects:
    if o.type == "LIGHT":
        o.data.energy *= 0.64
ctx["nosemat"].node_tree.nodes.get("Principled BSDF").inputs[0].default_value = (
    0.092,
    0.034,
    0.019,
    1,
)
scene.cycles.samples = 10
scene.cycles.use_denoising = False
scene.render.film_transparent = False
scene.render.resolution_x = scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
ctx["camera"]((1.21, -6, 1.92), (0, -0.32, 1.405))
ctx["cam"].data.ortho_scale = 1.89
out = Path(__file__).parent
scene.render.filepath = str(out / "Otis.png")
ctx["bpy"].ops.render.render(write_still=True)
if os.getenv("OIDN_PATH"):
    subprocess.run(
        ["python", str(out / "denoise.py"), scene.render.filepath], check=True
    )
runpy.run_path(str(out / "clay.py"), init_globals={"study": out / "Otis.blend"})

"""Review plates from raw renders in proof/."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

p = Path("proof")
paper = "#fff3e3"
ink = "#482411"


def title(im, x, y, text, size):
    ImageDraw.Draw(im).text(
        (x, y), text, fill=ink, font=ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    )


def load(name):
    return Image.open(p / (name + ".png")).convert("RGBA")


def cell(im, source, x, y, size):
    source = source.resize((size, size), Image.Resampling.LANCZOS)
    im.paste(source, (x, y), source if source.mode == "RGBA" else None)


def write(im, name):
    im.save(p / (name + ".jpg"), quality=94, subsampling=0)


cols = ["Voor", "45°", "Zij", "Achter"]
labels = {
    "portrait": "Portret  /  WebGL",
    "light": "Licht  /  WebGL",
    "cycles": "Portret  /  Blender Cycles",
    "previous": "PR #13  /  Blender Cycles",
    "trellis": "TRELLIS 2K  /  WebGL",
}
for models, file, w in [
    (["portrait", "light", "cycles"], "views", 425),
    (["previous", "trellis", "portrait"], "compare", 400),
]:
    page = Image.new("RGB", (4 * w, 55 + len(models) * (w + 38)), paper)
    for i, label in enumerate(cols):
        title(page, i * w + w // 2 - 32, 13, label, 25)
    for row, name in enumerate(models):
        y = 55 + row * (w + 38)
        ImageDraw.Draw(page).line((20, y, 4 * w - 20, y), fill="#d9ae81", width=2)
        title(page, 26, y + 10, labels[name], 22)
        for j, angle in enumerate([0, 45, 90, 180]):
            cell(page, load(f"{name}-{angle}"), w * j, y + 38, w)
    write(page, file)
page = Image.new("RGB", (1500, 555), paper)
src = Image.open("../../references/otis-reference.jpg")
crop = Image.new("RGB", (279, 279), paper)
crop.paste(src.crop((88, 0, 367, 261)), (0, 18))
for i, (label, image) in enumerate(
    [
        ("Bronblad", crop),
        ("Portret", load("portrait-face")),
        ("Licht", load("light-face")),
    ]
):
    title(page, 22 + i * 500, 12, label, 24)
    cell(page, image, i * 500, 55, 500)
write(page, "face")
page = Image.new("RGB", (1500, 550), paper)
for i, (label, image) in enumerate(
    [
        ("Voor", Image.open(p / "front.jpg")),
        ("Achter", Image.open(p / "rear.jpg")),
        ("Kop recht", load("upright-180")),
    ]
):
    title(page, 22 + i * 500, 12, label, 24)
    cell(page, image, i * 500, 50, 500)
write(page, "outlines")

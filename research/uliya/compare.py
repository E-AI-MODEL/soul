"""Reproject the sheet coordinates into the fixed 600px camera frames."""

import json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageStat


def load(name):
    return json.loads(Path(name + ".json").read_text())


T, contours, marks = map(load, ["targets", "outlines", "observed"])
path = Path(T["source"])
assert hashlib.sha256(path.read_bytes()).hexdigest() == T["sha256"]
source = Image.open(path)
assert [
    ImageStat.Stat(source.crop((x - 3, y - 3, x + 4, y + 4))).median
    for x, y in T["median7xy"]
] == T["sRGB"]
dest = Path("review")
dest.mkdir(exist_ok=True)
bg = "#f9cda9"
paper = "#fff4e5"
ink = "#48291e"


def panel(cols, rows, width, headers):
    board = Image.new("RGB", (width * cols + 16, rows * width + 70), paper)
    pen = ImageDraw.Draw(board)
    for i, title in enumerate(headers):
        pen.text(
            (8 + width * i + width // 2, 30),
            title,
            font=ImageFont.truetype("DejaVuSans-Bold.ttf", 19),
            fill=ink,
            anchor="mm",
        )
    return board


def put(board, image, i, j, size):
    board.paste(
        image.resize((size - 8, size - 8), Image.Resampling.LANCZOS),
        (12 + i * size, 60 + j * size),
    )


def flat(im):
    board = Image.new("RGB", im.size, bg)
    board.paste(im, mask=im.getchannel("A"))
    return board


def stats(rgb, mask):
    p = np.asarray(rgb)[mask].astype("f")
    return dict(
        meanRGB=p.mean(axis=0).astype(float).round(2).tolist(),
        lumaStd=round(float((p @ [0.2126, 0.7152, 0.0722]).std()), 2),
    )


boards = panel(4, 5, 378, ["Bronblad", "PR #13", "Nieuwe studie", "Broncontour"])
face = panel(3, 2, 520, ["Bronblad", "PR #13", "Nieuwe studie"])
metrics = {}
for j, (name, view) in enumerate(T["views"].items()):

    def project(p):
        return 300 + (np.array(p) - view["center"]) * 600 / view["span"]

    outline = [tuple(x) for x in project(contours[name])]
    mask = Image.new("L", (600, 600))
    ImageDraw.Draw(mask).polygon(outline, fill=255)
    target = np.array(mask) > 127
    # The outline is for measurement only. Show the complete rectangular crop.
    box = np.tile(view["center"], 2) + np.array([-1, -1, 1, 1]) * view["span"] / 2
    src = source.transform(
        mask.size, Image.Transform.EXTENT, box, resample=Image.Resampling.BICUBIC
    )
    window = Image.new("L", mask.size)
    ImageDraw.Draw(window).rectangle(
        tuple(project(np.array(view["crop"]).reshape(2, 2)).flatten()), fill=255
    )
    ref = Image.composite(src, Image.new("RGB", mask.size, bg), window)
    frames = [ref]
    metrics[name] = {"source": stats(src, target)}
    for stage in ["old", "near"]:
        im = Image.open(f"work/{stage}-{name}.png").convert("RGBA")
        assert im.size == mask.size
        sel = np.asarray(im)[:, :, 3] > 127
        frame = flat(im)
        frames.append(frame)
        m = stats(frame, sel)
        m["IoU"] = round(float((sel & target).sum() / (sel | target).sum()), 4)
        m["maxRGBDelta"] = round(
            float(
                np.max(
                    np.abs(np.array(m["meanRGB"]) - metrics[name]["source"]["meanRGB"])
                )
            ),
            2,
        )
        pts = project(list(view["points"].values()))
        distances = np.linalg.norm(pts - np.array(marks[stage][name]), axis=1) / 600
        m["errors"] = dict(zip(view["points"], distances.round(4).tolist()))
        m["meanError"] = round(float(distances.mean()), 4)
        m["maxError"] = round(float(distances.max()), 4)
        metrics[name][stage] = m
    if name in ("front", "portrait"):
        for key, pair in [
            ("source", pts[:2]),
            ("old", marks["old"][name][:2]),
            ("near", marks["near"][name][:2]),
        ]:
            metrics[name][key]["irisDistance600"] = round(
                float(np.linalg.norm(np.subtract(*pair))), 2
            )
    over = frame.copy()
    pen = ImageDraw.Draw(over)
    pen.line(outline + outline[:1], fill="#026c75", width=3)
    for (x, y), (a, b) in zip(pts, marks["near"][name]):
        pen.line((x, y, a, b), fill="white", width=2)
        pen.ellipse((x - 6, y - 6, x + 6, y + 6), outline="#036372", width=3)
        pen.ellipse((a - 3, b - 3, a + 3, b + 3), fill="white")
    frames.append(over)
    for i, fr in enumerate(frames):
        put(boards, fr, i, j, 378)
        if i < 3 and name in ("front", "portrait"):
            put(face, fr.crop((112, 0, 532, 420)), i, int(name == "portrait"), 520)
boards.save(dest / "plates.jpg", quality=94)
face.save(dest / "face.jpg", quality=95)
web = panel(2, 2, 480, ["WebGL · voor", "WebGL · gedraaid"])
for i, n in enumerate(["small", "near"]):
    for j, f in enumerate(["start", "orbit"]):
        put(web, Image.open(f"work/chromium-{n}-{f}.png"), j, i, 480)
web.save(dest / "browser.jpg", quality=95)
steps = panel(3, 2, 360, ["Grove vorm", "Klein", "Detail"])
for j, v in enumerate(["front", "side"]):
    for i, n in enumerate(["block", "small", "near"]):
        put(steps, flat(Image.open(f"work/{n}-{v}.png")), i, j, 360)
steps.save(dest / "steps.jpg", quality=92)
Path("comparison.json").write_text(json.dumps(metrics, indent=2) + "\n")
for name, v in metrics.items():
    print(
        name,
        [
            [v[k][q] for q in ["IoU", "meanError", "maxError", "maxRGBDelta"]]
            for k in ["old", "near"]
        ],
    )

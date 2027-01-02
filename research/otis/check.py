"""Check the exported data and fixed-camera renders. No per-model fitting."""

import io
import json
import struct
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw
from scipy.ndimage import binary_opening

root = Path("proof")
base = json.loads(Path("baseline.json").read_text())
src = Image.open(base["source"]).resize((750, 500))
browser = json.loads((root / "browser.json").read_text())
report = {"criteria": base["review"]}


def sample(im, point):
    x, y = point
    return (
        np.median(np.asarray(im)[y - 2 : y + 3, x - 2 : x + 3, :3], axis=(0, 1))
        .astype(int)
        .tolist()
    )


report["guideRGB"] = {k: sample(src, p) for k, p in base["swatches"].items()}
spots = dict(
    forehead=(107, 36),
    muzzle=(99, 82),
    belly=(120, 176),
    nose=(108, 73),
    haunch=(151, 179),
    stone=(124, 134),
)
report["artRGB"] = {k: sample(src, p) for k, p in spots.items()}


def info(file):
    data = file.read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + n])
    textures = []
    for im in doc.get("images", []):
        v = doc["bufferViews"][im["bufferView"]]
        i = 28 + n + v.get("byteOffset", 0)
        wh = Image.open(io.BytesIO(data[i : i + v["byteLength"]])).size
        textures.append(dict(size=wh, bytes=v["byteLength"]))
    return dict(
        glbBytes=len(data),
        textures=textures,
        estimatedRGBA8WithMipBytes=round(
            sum(4 * w * h * 4 / 3 for w, h in (i["size"] for i in textures))
        ),
        geometryBufferBytes=sum(v["byteLength"] for v in doc["bufferViews"])
        - sum(t["bytes"] for t in textures),
    )


def topology(name):
    scene = trimesh.load(name + ".glb")
    for mesh in scene.geometry.values():
        mesh.merge_vertices(merge_tex=True, merge_norm=True)
        assert mesh.is_volume
    assert len(scene.triangles) == browser[name]["triangles"]
    assert browser[name]["calls"] == 6 and browser[name]["textures"] == 2
    skin = scene.geometry["coat"]
    assert skin.euler_number == 2 and skin.body_count == 1
    x, y, z = skin.triangles_center.T * 1000
    area = skin.area_faces * 1e6
    density = {
        k: round(float(np.median(area[test])), 3)
        for k, test in dict(
            back=(z < -25) & (y > 34) & (y < 92),
            face=(z > 28) & (y > 115),
            toes=(y < 14) & (z > 30),
        ).items()
    }
    # Pupil, leather, stone and envelope extrema from exported geometry.
    eyes = [
        m for m in scene.geometry["gloss"].split() if 11 < m.extents[0] * 1000 < 13.5
    ]
    assert len(eyes) == 2
    pts = [
        m.bounds.mean(axis=0)[:2] * 1000
        for m in sorted(eyes, key=lambda m: m.centroid[0])
    ]
    pts.extend(
        [scene.geometry[k].bounds.mean(axis=0)[:2] * 1000 for k in ("leather", "stone")]
    )
    pts.append(skin.vertices[skin.vertices[:, 0].argmin(), :2] * 1000)
    for sign in [-1, 1]:
        v = skin.vertices * 1000
        toe = v[(v[:, 0] * sign > 15) & (v[:, 1] < 16) & (v[:, 2] > 31)]
        pts.append((toe.max(0)[:2] + toe.min(0)[:2]) / 2)
    front = base["front"]
    truth = np.array(
        front["eyes"] + [front["nose"], front["stone"], front["tail"]] + front["feet"]
    )
    observed = np.array(pts) * [1, -1] + [121, 209]
    err = np.linalg.norm(observed - truth, axis=1)
    return dict(
        medianAreaMM2=density,
        landmarks=observed.round(2).tolist(),
        errorsPx=err.round(2).tolist(),
        within4px=bool(err.max() <= base["review"]["maxLandmarkErrorPx"]),
    )


def silhouette(name, view):
    rear = view == "rear"
    im = Image.open(root / f"{name}-{180 if rear else 0}.png").convert("RGBA")
    mask = binary_opening(np.array(im)[:, :, 3] > 128, iterations=2)
    outline = Image.new("L", im.size)
    points = np.array(base[view]["outline"])
    xy = ((points - [92, 378]) / 0.72 + [112, 228] if rear else points + [23, 19]) * 3
    ImageDraw.Draw(outline).polygon([tuple(q) for q in xy], fill=255)
    ref = np.asarray(outline) > 0
    score = round(float((ref & mask).sum() / (ref | mask).sum()), 4)
    if name == "portrait":
        bg = Image.new("RGB", im.size, "#f6d8b9")
        bg.paste(im, mask=im.getchannel("A"))
        draw = ImageDraw.Draw(bg)
        draw.line([tuple(q) for q in xy] + [tuple(xy[0])], fill="#00eee6", width=3)
        if not rear:
            for x, y in (np.array(report[name]["landmarks"]) + [23, 19]) * 3:
                draw.ellipse((x - 5, y - 5, x + 5, y + 5), outline="white", width=2)
        bg.save(root / f"{view}.jpg", quality=91)
    return score


for name in (
    "portrait",
    "light",
    "cycles",
    "previous",
    "trellis",
    "before-portrait",
    "before-light",
):
    if not (root / f"{name}-0.png").exists():
        continue
    m = report[name] = {}
    if name in browser:
        m.update(info(Path(name + ".glb")))
    if name in ("light", "portrait"):
        m.update(topology(name))
    m["iou"] = {view: silhouette(name, view) for view in ("front", "rear")}
    m["outlinePass"] = min(m["iou"].values()) >= base["review"]["minIoU"]
    im = Image.open(root / f"{name}-0.png")
    m["rgb"] = {
        k: sample(im, ((x + 23) * 3, (y + 19) * 3)) for k, (x, y) in spots.items()
    }
    m["meanAbsSRGB"] = round(
        float(
            np.abs(
                np.array(list(m["rgb"].values())) - list(report["artRGB"].values())
            ).mean()
        ),
        2,
    )
    m["colourPass"] = m["meanAbsSRGB"] <= base["review"]["maxMeanAbsSRGB"]
    print(name, m["iou"], m["meanAbsSRGB"], m.get("errorsPx"), m.get("medianAreaMM2"))
if (root / "upright-180.png").exists():
    report["straightHeadRearIoU"] = silhouette("upright", "rear")
    print("straight", report["straightHeadRearIoU"])
if (root / "before-upright-180.png").exists():
    report["beforeStraightHeadRearIoU"] = silhouette("before-upright", "rear")
for tier in ("portrait", "light"):
    item = report[tier]
    assert item["within4px"] and item["iou"]["front"] >= 0.93
    if "before-" + tier in report:
        assert item["iou"]["rear"] > report["before-" + tier]["iou"]["rear"]
(root / "metrics.json").write_text(json.dumps(report, indent=2))

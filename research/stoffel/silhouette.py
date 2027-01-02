"""Measure orthographic geometry against the saturated foreground in the original JPG."""

import os, sys

if "bpy" in sys.modules:
    import bpy as b, numpy as np

    data = []
    for o in b.context.scene.objects:
        if o.type != "MESH" or o.name == "Plane":
            continue
        pts = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        data.append(pts[[tuple(t.vertices) for t in o.data.loop_triangles]])
    np.save(sys.argv[-1], np.concatenate(data))
else:
    import numpy as np, subprocess, tempfile
    from scipy import ndimage as nd
    from PIL import Image, ImageDraw

    with tempfile.TemporaryDirectory() as d:
        subprocess.run(
            ["bash", "baseline.sh"],
            env=dict(os.environ, OUT=d + "/pr3.bin"),
            check=True,
        )
        subprocess.run(
            [
                "blender",
                "-b",
                "Stoffel.blend",
                "--python-exit-code",
                "1",
                "-P",
                __file__,
                "--",
                d + "/master.npy",
            ],
            check=True,
        )
        pr = np.fromfile(d + "/pr3.bin", dtype="<f4").reshape(-1, 3, 3)[:, :, [0, 2, 1]]
        pr[:, :, 1] *= -1
        master = np.load(d + "/master.npy")
    im = np.asarray(Image.open("../../references/stoffel-reference.jpg")).astype(int)

    def mask(rect):
        x, y, r, b = rect
        patch = im[y:b, x:r]
        labels, n = nd.label((np.ptp(patch, axis=2) > 79) | (patch.max(2) < 100))
        return nd.binary_fill_holes(
            labels == (1 + np.bincount(labels.ravel())[1:].argmax())
        )

    def trim(m):
        y, x = np.nonzero(m)
        return m[y.min() : y.max() + 1, x.min() : x.max() + 1]

    def project(tri, axes, shape):
        t = tri[:, :, axes].copy()
        t[:, :, 1] *= -1
        t -= t.min((0, 1))
        span = t.max((0, 1))
        t *= min((np.array(shape[::-1]) - 1) / span)
        t += (np.array(shape[::-1]) - 1 - t.max((0, 1))) / 2
        frame = Image.new("1", shape[::-1])
        draw = ImageDraw.Draw(frame)
        for pts in np.rint(t).astype(int).reshape(-1, 6).tolist():
            draw.polygon(pts, 1)
        return np.asarray(frame)

    for label, rect, axes in [
        ("voor", (101, 91, 414, 446), [0, 2]),
        ("zij", (537, 92, 1110, 446), [1, 2]),
        ("achter", (90, 490, 354, 804), [0, 2]),
        ("boven", (455, 456, 724, 796), [0, 1]),
    ]:
        ref = trim(mask(rect))
        print(label, ref.shape, end=" ")
        for mesh in [pr, master]:
            pred = project(mesh, axes, ref.shape)
            if label == "zij":
                pred = pred[:, ::-1]
            if label == "boven":
                pred = pred[::-1]
            print(round((pred & ref).sum() / (pred | ref).sum(), 4), end=" ")
        print()

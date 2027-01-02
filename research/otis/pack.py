"""Small indexed GLB writer. Linear vertex tints multiply a repeating hair tile."""

import io
import json
import struct

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates


def tile(size, stone=False):
    r = np.random.default_rng(27)
    a = r.standard_normal((size, size))
    y, x = np.indices(a.shape)
    flow = x + 2 * np.sin(y * 2 * np.pi / size * 3 + np.sin(x * 2 * np.pi / size))
    b = gaussian_filter(a, (size / 70, 0.4), mode="wrap")
    b = map_coordinates(b, [y, flow], mode="grid-wrap")
    data = np.clip(223 + 18 * b / b.std() + 5 * a, 135, 255).astype("uint8")
    if stone:
        data = np.clip(217 + 23 * a + 26 * gaussian_filter(a, 1), 80, 255).astype(
            "uint8"
        )
    out = io.BytesIO()
    Image.fromarray(data).convert("RGB").save(out, "JPEG", quality=91)
    return out.getvalue()


def save(parts, path, size):
    buf = bytearray()
    views = []
    acc = []
    mats = []
    meshes = []
    nodes = []

    def view(data):
        buf.extend(bytes(-len(buf) % 4))
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(data)))
        buf.extend(data)
        return len(views) - 1

    def attr(a):
        a = np.asarray(a)
        kind = 5126
        if a.ndim == 1:
            kind = 5123 if a.max() < 65535 else 5125
            a = a.astype("<u2" if kind == 5123 else "<u4").reshape(-1, 1)
        else:
            a = a.astype("<f4")
        assert np.isfinite(a).all()
        acc.append(
            dict(
                bufferView=view(a.tobytes()),
                componentType=kind,
                count=len(a),
                type=["", "SCALAR", "VEC2", "VEC3", "VEC4"][a.shape[1]],
                min=a.min(0).tolist(),
                max=a.max(0).tolist(),
            )
        )
        return len(acc) - 1

    images = [view(tile(size)), view(tile(size // 4, True))]
    for name, (v, n, f, c, rough, uv) in parts.items():
        attrs = dict(
            POSITION=attr(v * 0.001),
            NORMAL=attr(n),
            COLOR_0=attr(np.clip(c / 255, 0, 1) ** 2.2),
        )
        pbr = dict(roughnessFactor=rough, metallicFactor=0)
        if uv is not None:
            attrs.update(TEXCOORD_0=attr(uv))
            pbr.update(baseColorTexture=dict(index=int(name == "stone")))
        mats.append(dict(name=name, pbrMetallicRoughness=pbr))
        nodes.append(dict(name=name, mesh=len(meshes)))
        meshes.append(
            dict(
                name=name,
                primitives=[
                    dict(
                        attributes=attrs,
                        indices=attr(f.ravel()),
                        material=len(mats) - 1,
                    )
                ],
            )
        )
    buf.extend(bytes(-len(buf) % 4))
    doc = dict(
        asset=dict(version="2.0"),
        scene=0,
        scenes=[dict(nodes=list(range(len(nodes))))],
        nodes=nodes,
        meshes=meshes,
        materials=mats,
        accessors=acc,
        bufferViews=views,
        buffers=[dict(byteLength=len(buf))],
        images=[dict(bufferView=i, mimeType="image/jpeg") for i in images],
        textures=[dict(source=i) for i in range(len(images))],
    )
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    path.write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(j) + len(buf), len(j), b"JSON")
        + j
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )

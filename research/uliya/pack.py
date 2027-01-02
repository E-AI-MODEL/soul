"""Re-encode the baked images without changing the exported geometry."""

from pathlib import Path
from PIL import Image
import io, json, struct
import numpy as np


def pole_tangents(doc, data):
    """Collapsed tips can have zero MikkTSpace tangent. Pick a perpendicular
    to the shading normal there, preserving exported handedness and positions."""

    def array(i, components):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and "byteStride" not in view
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(
            data, "<f4", count=a["count"] * components, offset=start
        ).reshape(-1, components)

    count = 0
    for m in doc["meshes"]:
        for p in m["primitives"]:
            attrs = p["attributes"]
            tangent = array(attrs["TANGENT"], 4)
            bad = np.linalg.norm(tangent[:, :3], axis=1) < 1e-6
            count += int(bad.sum())
            normal = array(attrs["NORMAL"], 3)[bad]
            axis = np.eye(3)[np.argmin(np.abs(normal), axis=1)]
            t = np.cross(normal, axis)
            tangent[bad, :3] = t / np.linalg.norm(t, axis=1)[:, None]
    return count


def chunk(data, kind, fill=b"\0"):
    data += fill * (-len(data) % 4)
    return struct.pack("<I4s", len(data), kind) + data


def pack(lod):
    src = Path("work", lod + ".glb").read_bytes()
    end = 20 + struct.unpack_from("<I", src, 12)[0]
    doc = json.loads(src[20:end])
    data = bytearray(src[end + 8 :])
    poles = pole_tangents(doc, data)
    out = bytearray()
    textures = {}
    images = {i["bufferView"]: i for i in doc["images"]}
    for i, view in enumerate(doc["bufferViews"]):
        start = view.get("byteOffset", 0)
        block = data[start : start + view["byteLength"]]
        if i in images:
            im = Image.open(io.BytesIO(block)).convert("RGB")
            name = images[i]["name"]
            limit = 2048 if lod == "near" else 1024
            if name == "surface":
                limit //= 2
            im.thumbnail((limit, limit), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            im.save(
                buf,
                "JPEG",
                quality=92 if name == "color" else 88,
                subsampling=0,
                optimize=True,
            )
            block = buf.getvalue()
            images[i]["mimeType"] = "image/jpeg"
            textures[name] = dict(width=im.width, height=im.height, bytes=len(block))
        out.extend(b"\0" * (-len(out) % 4))
        view.update(byteOffset=len(out), byteLength=len(block))
        out.extend(block)
    doc["buffers"][0]["byteLength"] = len(out)
    result = chunk(
        json.dumps(doc, separators=(",", ":")).encode(), "JSON".encode(), b" "
    ) + chunk(bytes(out), b"BIN\0")
    path = Path("uliya-" + lod + ".glb")
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, len(result) + 12) + result)
    primitives = [p for m in doc["meshes"] for p in m["primitives"]]
    return dict(
        bytes=path.stat().st_size,
        vertices=sum(
            doc["accessors"][p["attributes"]["POSITION"]]["count"] for p in primitives
        ),
        triangles=sum(doc["accessors"][p["indices"]]["count"] // 3 for p in primitives),
        textures=textures,
        poleTangents=poles,
        rgba8MipBytes=sum(
            sum(4 * (2**j) ** 2 for j in range(t["width"].bit_length()))
            for t in textures.values()
        ),
    )


if __name__ == "__main__":
    metrics = {lod: pack(lod) for lod in ["near", "small"]}
    print(metrics)
    Path("geometry.json").write_text(json.dumps(metrics, indent=2) + "\n")

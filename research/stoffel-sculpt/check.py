"""check.py FILE.glb ...   structural check of the exported models (numpy + scipy only)."""
import json
import os
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

# separate bodies per material: what the character sheet counts
# shell, rim, underside, sun, 8 planets | 2 eyes | 4 x 3 nails. The skin itself may fall apart into a few
# patches, because strips hidden under the shell (between trunk, legs and tail) are left out.
WANT = {"Schild": 12, "Ogen": 2, "Nagels": 12}
LIMIT = {"licht": (25_000, 1.6e6), "medium": (60_000, 5e6), "detail": (150_000, 18e6)}
DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read(path):
    b = open(path, "rb").read()
    assert b[:4] == b"glTF" and struct.unpack("<I", b[8:12])[0] == len(b), "geen geldige GLB"
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20 : 20 + n]), b[28 + n :]


def accessor(g, blob, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    k = NC[a["type"]]
    return np.frombuffer(blob, DT[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def check(path):
    g, blob = read(path)
    level = os.path.basename(path)[8:-4]
    assert not any("uri" in x for x in g["buffers"] + g["images"]), "externe verwijzing"
    assert set(g.get("extensionsRequired", [])) <= {"EXT_texture_webp"}, g["extensionsRequired"]
    assert len(g["materials"]) == 3
    lo, hi, tris, bodies = np.full(3, 9.0), np.full(3, -9.0), 0, {}
    for m in g["materials"]:
        p = m["pbrMetallicRoughness"]
        assert "baseColorTexture" in p and "metallicRoughnessTexture" in p and "normalTexture" in m and "occlusionTexture" in m, m["name"]
        assert not m.get("doubleSided"), "dubbelzijdig materiaal"
    for m in g["meshes"]:
        for p in m["primitives"]:
            name = g["materials"][p["material"]]["name"].split(".")[0]
            v, n, uv = (accessor(g, blob, p["attributes"][k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
            f = accessor(g, blob, p["indices"]).reshape(-1, 3).astype(int)
            assert np.isfinite(v).all() and np.allclose(np.linalg.norm(n, axis=1), 1, atol=0.02)
            assert uv.min() >= -1e-4 and uv.max() <= 1.0001, "UV buiten het vlak"
            fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            area = np.linalg.norm(fn, axis=1)
            good = ((fn * n[f].mean(1)).sum(1) > 0)[area > 1e-7].mean()
            assert good > 0.985, f"{name}: wikkeling klopt voor {good:.3f}"
            _, w = np.unique(np.round(v, 5), axis=0, return_inverse=True)
            q = w.ravel()[f]
            lab = connected_components(coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(w.max() + 1,) * 2), False)[1]
            size = np.bincount(lab[q[:, 0]], area / 2)
            bodies[name] = int((size > 0.005).sum())
            if name == "Huid":
                top = np.full(len(size), -9.0)
                np.maximum.at(top, lab[q[:, 0]], v[f].max(1)[:, 1])
                bodies["Nagels"] = int(((top < 0.35) & (size > 0.005)).sum())
            tris += len(f)
            lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
    assert all(bodies.get(k) == n for k, n in WANT.items()) and bodies["Huid"] <= 20, bodies
    t, b = LIMIT[level]
    assert tris < t and os.path.getsize(path) < b, (tris, os.path.getsize(path))
    return dict(driehoeken=tris, bytes=os.path.getsize(path), tekenopdrachten=sum(len(m["primitives"]) for m in g["meshes"]), losse_delen=bodies, maten_b_h_d=np.round(hi - lo, 3).tolist())


if __name__ == "__main__":
    r = {os.path.basename(p): check(p) for p in sys.argv[1:]}
    s = np.array([x["maten_b_h_d"] for x in r.values()])
    assert (np.ptp(s, axis=0) / s.mean(0) < 0.015).all(), f"niveaus verschillen in maat: {s}"
    print(json.dumps(r, indent=1))

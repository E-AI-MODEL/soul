#!/usr/bin/env python3
"""Pas de drie verbeteringen uit de visuele kwaliteitsproef (PR #17 vs
references/) direct toe op een bestaande Stoffel-GLB en meet voor/na.

Dezelfde getallen staan als parameters in sculpt.py; dit script is de
uitvoerbare route zolang Blender/bpy lokaal niet beschikbaar is om de
sculpt opnieuw te bakken. Gebruik: verbeter_glb.py VOOR.glb NA.glb METINGEN.json

1. Schildkoepel -15% hoog en ronder, oranje rand 40% dunner, zon +40%
   als verhoogde schijf, planeetring 15% naar binnen, planeten +10%.
2. Iris +30% diameter, blik naar binnen/omhoog, liner warmbruin.
3. Schildbasis lichter/warmer, groefcontrast -40%, kop/poten groener,
   wangblos sterker, mond minder zwart, randoranje minder verzadigd.
"""
import io
import json
import struct
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

TAU = 2 * np.pi


def load(path):
    d = open(path, "rb").read()
    ln = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20 + ln])
    off = 20 + ln
    bln = struct.unpack("<I", d[off:off + 4])[0]
    return g, bytearray(d[off + 8:off + 8 + bln])


def acc(g, buf, i):
    a = g["accessors"][i]
    bv = g["bufferViews"][a["bufferView"]]
    dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a["componentType"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(bytes(buf), dtype=dt, count=a["count"] * n,
                         offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n).copy()


def image(g, buf, i):
    bv = g["bufferViews"][g["images"][i]["bufferView"]]
    return Image.open(io.BytesIO(bytes(buf[bv.get("byteOffset", 0):
                                            bv.get("byteOffset", 0) + bv["byteLength"]]))).convert("RGB")


def sample(img, uv):
    a = np.asarray(img).astype(float) / 255
    h, w, _ = a.shape
    x = np.clip((uv[:, 0] % 1) * (w - 1), 0, w - 1).astype(int)
    y = np.clip((uv[:, 1] % 1) * (h - 1), 0, h - 1).astype(int)
    return a[y, x]


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rim_z(f):
    return 0.945 + np.where(f > 0, 0.98 * (np.maximum(f, 0) / 1.87) ** 2.7, 0.020 * f ** 2)


def shell_r_t(x, f):
    return np.hypot(x / 1.31, (f + 0.03) / 1.675), np.arctan2(x / 1.31, (f + 0.03) / 1.675)


def measure(g, buf, label):
    p = g["meshes"][2]["primitives"][0]
    pos = acc(g, buf, p["attributes"]["POSITION"])
    uv = acc(g, buf, p["attributes"]["TEXCOORD_0"])
    col = sample(image(g, buf, 8), uv)
    x, y, f = pos[:, 0], pos[:, 1], pos[:, 2]
    r, t = shell_r_t(x, f)
    orange = (col[:, 0] > 0.55) & (col[:, 1] > 0.25) & (col[:, 2] < 0.25)
    brown = (col[:, 0] > 0.15) & (col[:, 0] < 0.75) & (col[:, 1] < 0.45) & (col[:, 2] < 0.3) & ~orange
    crown = float(y[brown & (r < 0.35)].max())
    side = orange & (r > 0.97) & (np.abs(np.abs(t) - np.pi / 2) < 0.25)
    rim_h = float(y[side].max() - y[side].min())
    sun = orange & (np.abs(f + 0.03) < 0.10) & (y > crown - 0.05) & (r < 0.60)
    planets = []
    for i in range(8):
        tc = i / 8 * TAU
        d = np.abs((t - tc + np.pi) % TAU - np.pi)
        m = orange & (d < 0.3) & (r > 0.45) & (r < 0.95) & (y > 1.6)
        cx, cf = np.median(x[m]), np.median(f[m])
        near = m & (np.hypot(x - cx, f - cf) < 0.26)
        planets.append((float(np.median(r[m])), float(x[near].max() - x[near].min())))
    tex = np.asarray(image(g, buf, 8)).astype(float) / 255
    R, G, B = tex[:, :, 0], tex[:, :, 1], tex[:, :, 2]
    tbrown = (R > 0.15) & (R < 0.75) & (G < 0.45) & (B < 0.3) & ~((R > 0.55) & (G > 0.25))
    torange = (R > 0.55) & (G > 0.25) & (G < 0.75) & (B < 0.25)
    huid = np.asarray(image(g, buf, 2)).astype(float) / 255
    HR, HG, HB = huid[:, :, 0], huid[:, :, 1], huid[:, :, 2]
    green = (HG > HR) & (HG > 0.3) & (HB < 0.4)
    ogen = np.asarray(image(g, buf, 5)).astype(float) / 255
    OR, OG, OB = ogen[:, :, 0], ogen[:, :, 1], ogen[:, :, 2]
    iris = (OR > 0.25) & (OR < 0.98) & (OG > 0.1) & (OG < 0.78) & (OB < 0.35) & (OR > OG + 0.12)
    pupil = (OR < 0.12) & (OG < 0.12) & (OB < 0.12)
    return {
        "label": label,
        "kruinhoogte": round(crown, 3),
        "koepel_boven_zijrand": round(crown - 1.145, 3),
        "randhoogte_zij": round(rim_h, 3),
        "zon_span_x": round(float(x[sun].max() - x[sun].min()), 3),
        "planeetring_r_mediaan": round(float(np.median([p[0] for p in planets])), 3),
        "planeet_span_x_mediaan": round(float(np.median([p[1] for p in planets])), 3),
        "schildbruin_mediaan": [round(float(v), 3) for v in np.median(tex[tbrown], 0)],
        "randoranje_mediaan": [round(float(v), 3) for v in np.median(tex[torange], 0)],
        "huidgroen_mediaan": [round(float(v), 3) for v in np.median(huid[green], 0)],
        "iris_plus_pupil_px": int(iris.sum() + pupil.sum()),
    }


def deform_shell(pos, col):
    x, y, f = pos[:, 0].copy(), pos[:, 1].copy(), pos[:, 2].copy()
    r, t = shell_r_t(x, f)
    orange = (col[:, 0] > 0.55) & (col[:, 1] > 0.25) & (col[:, 2] < 0.25)
    # 1a. Koepel 15% lager boven de rand, ronder profiel, rand ongemoeid.
    dy = -0.28 * np.clip(1 - r ** 2, 0, 1) ** 0.7 * smoothstep(1.02, 0.92, r)
    y = y + dy
    # 1b. Oranje rand 40% dunner: onderkant omhoog naar de bovenkant.
    top = rim_z(-0.03 + 1.90 * np.cos(t)) + 0.20
    w = smoothstep(0.94, 1.0, r)
    below = y < top
    y = np.where(below, y + w * ((top - (top - y) * 0.52) - y), y)
    # 1c. Zon +40% diameter, als verhoogde schijf (rand zakt mee met de koepel).
    sun = orange & (r < 0.45) & (pos[:, 1] > 2.15)
    x = np.where(sun, x * 1.40, x)
    f = np.where(sun, -0.03 + (f + 0.03) * 1.40, f)
    y = np.where(sun, y + 0.16 - 0.06 * smoothstep(0.20, 0.45, r), y)
    # 1d. Planeten: ring 15% naar binnen (r 0.735 -> 0.625), schijf +10%,
    #     helling mee kantelen zodat ze op de koepelnormaal blijven liggen.
    for i in range(8):
        tc = i / 8 * TAU
        cx, cf = 1.31 * 0.735 * np.sin(tc), -0.03 + 1.675 * 0.735 * np.cos(tc)
        nx, nf = 1.31 * 0.625 * np.sin(tc), -0.03 + 1.675 * 0.625 * np.cos(tc)
        d = np.hypot(x - cx, f - cf)
        # Zachte overgang: medaillon volledig mee, baanring eromheen geleidelijk
        # minder, zodat er geen pieken aan de maskerrand ontstaan.
        wgt = np.where(orange & (pos[:, 1] > 1.6), smoothstep(0.34, 0.20, d), 0)
        radial = ((x - cx) * np.sin(tc) + (f - cf) * np.cos(tc))
        x = x + wgt * ((nx + (x - cx) * 1.10) - x)
        f = f + wgt * ((nf + (f - cf) * 1.10) - f)
        y = y + wgt * (0.27 - 0.06 * radial)  # omhoog de helling op naar r=0.625
    return np.stack([x, y, f], 1).astype(np.float32)


def rotate_eyes(pos):
    """Blik iets naar binnen en omhoog: oogbol 5 graden inwaarts, 4 graden op."""
    out = pos.copy()
    for side in (1, -1):
        m = pos[:, 0] * side > 0
        c = np.array([0.355 * side, 2.737, 2.762])
        q = pos[m] - c
        yaw = np.radians(-2.5 * side)
        pitch = np.radians(-4)
        ry = np.array([[np.cos(yaw), 0, np.sin(yaw)], [0, 1, 0], [-np.sin(yaw), 0, np.cos(yaw)]])
        rx = np.array([[1, 0, 0], [0, np.cos(pitch), -np.sin(pitch)], [0, np.sin(pitch), np.cos(pitch)]])
        out[m] = q @ (rx @ ry).T + c
    return out.astype(np.float32)


def normals(pos, idx):
    v = pos.astype(float)
    fn = np.cross(v[idx[:, 1]] - v[idx[:, 0]], v[idx[:, 2]] - v[idx[:, 0]])
    accn = np.zeros_like(v)
    for k in range(3):
        np.add.at(accn, idx[:, k], fn)
    accn /= np.linalg.norm(accn, axis=1, keepdims=True) + 1e-12
    return accn.astype(np.float32)


def recolor_schild(img):
    a = np.asarray(img).astype(float) / 255
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    orange = (R > 0.55) & (G > 0.25) & (G < 0.75) & (B < 0.25)
    brown = (R > 0.15) & (R < 0.75) & (G < 0.45) & (B < 0.3) & ~orange
    # Basis 30% lichter/warmer; groeven 40% naar de basis toe (contrast omlaag).
    lit = np.clip(a * np.array([1.32, 1.30, 1.25]), 0, 1)
    a = np.where(brown[:, :, None], lit, a)
    groove = brown & (a.max(2) < 0.30)
    target = np.median(a[brown], 0)
    a = np.where(groove[:, :, None], a * 0.6 + target * 0.4, a)
    # Randoranje minder verzadigd.
    lum = a.mean(2, keepdims=True)
    a = np.where(orange[:, :, None], a * 0.85 + lum * 0.15, a)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def recolor_huid(img):
    a = np.asarray(img).astype(float) / 255
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    buik = (R > 0.8) & (G < 0.75) & (R - G > 0.18) & (B < 0.35)  # goudgeel blijft
    skin = (G > 0.35) & (B < 0.4) & ~buik
    a = np.where(skin[:, :, None], np.clip(a * np.array([0.90, 1.02, 1.0]), 0, 1), a)
    blos = (R > 0.75) & (G > 0.3) & (G < 0.65) & (B < 0.35)
    lum = a.mean(2, keepdims=True)
    a = np.where(blos[:, :, None], np.clip(a + (a - lum) * 0.20, 0, 1), a)
    dark = a.max(2) < 0.18  # liner/wenkbrauw/mond: warmbruin, minder zwart
    a = np.where(dark[:, :, None], a * 0.3 + np.array([0.23, 0.11, 0.05]) * 0.7, a)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def grow_mask(mask, candidates, factor):
    """Groei mask binnen candidates tot factor maal het oppervlak (diameter
    schaalt met sqrt(factor)); geeft nieuw masker en bronindices."""
    dist, inds = ndimage.distance_transform_edt(~mask, return_indices=True)
    cand = candidates & ~mask
    want = int(round(mask.sum() * (factor - 1)))
    order = np.argsort(dist[cand])[:want]
    grown = mask.copy()
    ys, xs = np.nonzero(cand)
    grown[ys[order], xs[order]] = True
    return grown, inds


def recolor_ogen(img):
    a = np.asarray(img).astype(float) / 255
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    iris = (R > 0.25) & (R < 0.95) & (G > 0.1) & (G < 0.65) & (B < 0.3) & (R > G + 0.15)
    pupil = (R < 0.12) & (G < 0.12) & (B < 0.12)
    sclera = (R > 0.8) & (G > 0.7) & (B > 0.6)
    # Pupil eerst +30% diameter (oppervlak x1.69), daarna iris+pupil x1.69.
    pupil2, _ = grow_mask(pupil, iris, 1.30)
    both2, _ = grow_mask(iris | pupil, sclera, 1.85)
    new_iris = both2 & ~pupil2
    _, inds = ndimage.distance_transform_edt(~iris, return_indices=True)
    src = a[inds[0], inds[1]]  # kleur van dichtstbijzijnde iris-pixel
    amber = np.clip(src * 0.35 + np.array([0.72, 0.36, 0.06]) * 0.65, 0, 1)
    a = np.where(new_iris[:, :, None], amber, a)
    catch = (R > 0.92) & (G > 0.9) & (B > 0.85) & (iris | pupil)  # getekend vanglicht blijft
    a = np.where(catch[:, :, None], np.array([1.0, 0.99, 0.97]), a)
    a = np.where(pupil2[:, :, None], np.array([0.03, 0.01, 0.01]), a)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def main():
    src, dst, metingen = sys.argv[1], sys.argv[2], sys.argv[3]
    g, buf = load(src)
    voor = measure(g, buf, "voor (PR #17 medium)")

    # Geometrie: schild vervormen, ogen draaien, normalen opnieuw.
    new_pos, new_nor = {}, {}
    for mi in (1, 2):
        p = g["meshes"][mi]["primitives"][0]
        pos = acc(g, buf, p["attributes"]["POSITION"])
        idx = acc(g, buf, p["indices"]).ravel().reshape(-1, 3)
        if mi == 2:
            uv = acc(g, buf, p["attributes"]["TEXCOORD_0"])
            pos = deform_shell(pos, sample(image(g, buf, 8), uv))
        else:
            pos = rotate_eyes(pos)
        new_pos[mi], new_nor[mi] = pos, normals(pos, idx)

    # Texturen herkleuren (kleurkaarten: huid 2, ogen 5, schild 8).
    new_img = {2: recolor_huid(image(g, buf, 2)),
               5: recolor_ogen(image(g, buf, 5)),
               8: recolor_schild(image(g, buf, 8))}

    # GLB opnieuw opbouwen: alle bufferViews vers, zelfde accessors/JSON.
    chunks, views = [], []
    offset = 0

    def add(data):
        nonlocal offset
        pad = (-len(data)) % 4
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data)})
        chunks.append(data + b"\x00" * pad)
        offset += len(data) + pad
        return len(views) - 1

    # Eerst de nieuwe afbeeldingen en posities klaarzetten per oude view.
    replacement = {}
    for i, img in new_img.items():
        bio = io.BytesIO()
        img.save(bio, "WEBP", quality=92)
        replacement[g["images"][i]["bufferView"]] = bio.getvalue()
    for mi in (1, 2):
        p = g["meshes"][mi]["primitives"][0]
        replacement[g["accessors"][p["attributes"]["POSITION"]]["bufferView"]] = \
            new_pos[mi].astype(np.float32).tobytes()
        replacement[g["accessors"][p["attributes"]["NORMAL"]]["bufferView"]] = \
            new_nor[mi].astype(np.float32).tobytes()
    for i, bv in enumerate(g["bufferViews"]):
        if i in replacement:
            data = replacement[i]
        else:
            data = bytes(buf[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
        add(data)
        # Doel/view-velden van het origineel behouden.
        for k in ("target", "name"):
            if k in bv:
                views[-1][k] = bv[k]
    g["bufferViews"] = views
    binary = b"".join(chunks)
    g["buffers"] = [{"byteLength": len(binary)}]
    js = json.dumps(g).encode()
    js += b" " * ((-len(js)) % 4)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binary))
    out += struct.pack("<II", len(js), 0x4E4F534A) + js
    out += struct.pack("<II", len(binary), 0x004E4942) + binary
    open(dst, "wb").write(out)

    g2, buf2 = load(dst)
    na = measure(g2, buf2, "na (drie verbeteringen)")
    json.dump({"voor": voor, "na": na}, open(metingen, "w"), indent=2, ensure_ascii=False)
    print(json.dumps({"voor": voor, "na": na}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""The loose things a reader can use: the torch on its rope, the open book, the crate with the map, framed pictures.
Each stands at its own origin; src/things.ts puts it in the world. The butterfly follows the golden one in
references/four-friends-landscape.jpg. Nothing here copies pixels from a reference except the book's page, which shows
the published campfire picture."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import camp
from common import *
from mesh import *
from plants import curve

S = camp.SETS
OUT = ROOT / "source/public/assets/wereld"
ALL = {}


def take(name):
    """what has been built so far becomes one thing"""
    for k, m in S.items():
        ALL[f"{k}|{name}"] = m
    S.clear()


def lathe(m, prof, seg=18, col=(1, 0, 0, 1)):
    """a turned shape along z: [(z, r), ...]"""
    a = np.arange(seg + 1) / seg * 2 * np.pi
    for (z0, r0), (z1, r1) in zip(prof[:-1], prof[1:]):
        d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); sl = (r0 - r1) / max(1e-6, math.hypot(z1 - z0, r1 - r0)); cz = (z1 - z0) / max(1e-6, math.hypot(z1 - z0, r1 - r0))
        N = unit(d * abs(cz) + np.array([0, 0, sl])) if abs(cz) > 1e-3 else np.tile([0, 0, 1. if r1 < r0 else -1.], (seg + 1, 1))
        P = np.concatenate([d * r0 + (0, 0, z0), d * r1 + (0, 0, z1)]); k = seg + 1
        m.add(P, np.concatenate([N, N]), np.column_stack([np.tile(a / 6.28, 2), np.repeat([z0, z1], k)]), col, [x for i in range(seg) for x in ((i, i + 1, i + k), (i + 1, i + 1 + k, i + k))])


def torch():
    M = camp.M_
    lathe(M("wood"), [(-.190, .0), (-.190, .030), (-.165, .036), (.020, .036), (.030, .034)], 18, (1, 0, .6, 1))
    for z in (-.165, -.02, .030):
        lathe(M("metal"), [(z - .008, .036), (z - .008, .042), (z + .008, .042), (z + .008, .036)])
    lathe(M("metal"), [(.030, .036), (.060, .040), (.120, .074), (.165, .080), (.172, .080), (.172, .068), (.150, .066)])
    lathe(M("lens"), [(.158, .067), (.160, .0)], 24)
    lathe(M("spiegel"), [(.060, .016), (.100, .050), (.156, .066)], 18)
    tube(M("metal"), [(0, .036, .0), (0, .055, .0)], .012, 6, cap=True)
    t = np.linspace(0, 2 * np.pi, 13)
    tube(M("metal"), np.stack([0 * t, .075 + .020 * np.cos(t), .020 * np.sin(t)], 1), .005, 6)
    camp.rope([(0, .09, 0), (0, .6, .004), (0, 1.10, 0)], .012)
    t = np.linspace(0, 3 * 2 * np.pi, 34); camp.rope(np.stack([np.cos(t) * .016, .10 + t * .0035, np.sin(t) * .016], 1), .006)
    take("lamp")


def gate():
    """two posts and a beam over the landing stage; the torch hangs from it"""
    M = camp.M_
    for s in (-1, 1):
        camp.post(s * 1.16, 0, -.55, 3.34, .105, coilat=3.02); camp.coil(s * 1.16, 0, .98, .105, 4)
        beam(M("wood"), (s * 1.16, 2.42, 0), (s * .66, 3.02, 0), .075, .085, col=(.9, 0, .4, 1), seed=8 + s)
    tube(M("wood"), curve((-1.62, 3.13, 0), (1.62, 3.16, .02), (0, .05, 0), 9), .085, 10, vscale=.5, cap=True, lump=.12)
    t = np.linspace(0, 4 * 2 * np.pi, 44); camp.rope(np.stack([-.045 + t * .0036, 3.18 + np.cos(t) * .104, np.sin(t) * .104], 1), .013)
    take("poort")


def book():
    M = camp.M_; W, H = .46, .64
    for s in (-1, 1):   # boards of warm leather, pages swelling up towards the spine
        box(M("kaft"), (s * (W / 2 + .012), .010, 0), (W + .035, .020, H + .045), rot_y(0) @ np.array([[math.cos(.03 * s), -math.sin(.03 * s), 0], [math.sin(.03 * s), math.cos(.03 * s), 0], [0, 0, 1]]), .006)
        n = 14; q = np.linspace(0, 1, n + 1)
        y = .026 + .052 * np.sin(np.pi * np.clip(q * 1.06 + .10, 0, 1)) ** .8 * (1 - .55 * q) + .012 * (1 - q); y[0] = .034; x = s * q * W
        top = np.array([(a, b, z) for a, b in zip(x, y) for z in (-H / 2, H / 2)]); F = [f for i in range(n) for f in ((i * 2, i * 2 + 1, i * 2 + 2), (i * 2 + 1, i * 2 + 3, i * 2 + 2))]
        F = np.array(F) if s > 0 else np.array(F)[:, [0, 2, 1]]; N = normals(top, F); N *= np.sign(N[:, 1:2])
        u = .5 + s * .5 * np.repeat(q, 2); ao = np.repeat(np.clip(.35 + 3.2 * q, 0, 1), 2)
        M("pagina").add(top, N, np.stack([u, np.tile([1., 0.], n + 1)], 1), np.stack([ao, 0 * ao, 0 * ao, 0 * ao + 1], 1), F)
        for z, d in ((-H / 2, -1), (H / 2, 1)):   # the edge of the paper
            P = np.array([(a, v, z) for a, b in zip(x, y) for v in (.016, b)])
            M("snee").add(P, (0, 0, d), np.stack([np.repeat(q, 2) * 2, np.tile([0, 1.], n + 1)], 1), (.8, 0, .5, 1), F)
        P = np.array([(s * W, v, z) for z in (-H / 2, H / 2) for v in (.016, y[-1])]); M("snee").add(P, (s, 0, 0), [(0, 0), (0, 1), (2, 0), (2, 1)], (.8, 0, .5, 1), [(0, 1, 2), (1, 3, 2)])
    tube(M("lint"), curve((.02, .066, -H / 2), (.07, .004, H / 2 + .16), (0, .035, 0), 9), .010, 5)
    take("boek")


def crate():
    M = camp.M_; W, D, Hh = 1.02, .74, .50
    for y in (.09, .25, .41):
        for sd in (-1, 1):
            box(M("wood"), (0, y, sd * (D / 2 - .03)), (W, .14, .045), np.eye(3), .012, (.9, 0, y * 2 % 1, 1), .8, int(y * 50) + sd)
            box(M("wood"), (sd * (W / 2 - .03), y, 0), (.045, .14, D - .08), np.eye(3), .012, (.9, 0, y * 3 % 1, 1), .8, int(y * 70) + sd)
    for i in range(5):
        box(M("wood"), (0, Hh, (i - 2) * D / 5), (W + .04, .045, D / 5 * .94), np.eye(3), .012, (1, 0, (i * .37) % 1, 1), .8, 30 + i)
    for x, z in ((-.47, -.33), (.47, -.33), (-.47, .33), (.47, .33)):
        camp.post(x, z, 0, Hh - .01, .035)
    # four pebbles hold the map down
    for i, (x, z) in enumerate(((-.46, -.30), (.47, -.29), (-.46, .31), (.455, .30))):
        stone(M("steen"), (x, Hh + .045, z), (.040, .026, .034), 900 + i, 2, .1, 4)
    take("kist")


def frame(name, w, h):
    """a picture lashed between two posts, a lantern beside it"""
    M = camp.M_; y0 = .55; o = .055
    for s in (-1, 1):
        camp.post(s * (w / 2 + .13), 0, -.35, y0 + h + .34, .062, coilat=y0 + h + .03); camp.coil(s * (w / 2 + .13), 0, y0 - .06, .062, 2.4, .022)
        tube(M("wood"), curve((s * (w / 2 + o), y0 - .10, .015), (s * (w / 2 + o), y0 + h + .10, .015), (0, 0, 0), 5), .040, 8, vscale=.5, cap=True, lump=.1)
    for y in (y0 - o, y0 + h + o):
        tube(M("wood"), curve((-w / 2 - .24, y, .03), (w / 2 + .24, y, .03), (0, .008, 0), 5), .042, 8, vscale=.5, cap=True, lump=.1)
    for i in range(4):
        box(M("wood"), (0, y0 + h * (i + .5) / 4, -.03), (w + .06, h / 4 * .97, .03), np.eye(3), .008, (.7, 0, i * .3, .8), .7, 50 + i)
    M("prent").add([(-w / 2, y0, .012), (w / 2, y0, .012), (w / 2, y0 + h, .012), (-w / 2, y0 + h, .012)], (0, 0, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, 0, 1), [(0, 1, 2), (0, 2, 3)])
    tube(M("wood"), [(w / 2 + .13, y0 + h + .28, 0), (w / 2 + .44, y0 + h + .36, .02)], .028, 7, cap=True)
    camp.lantern(w / 2 + .40, y0 + h + .33, .02, .62)
    take(name)


def wing():
    """one wing pair in white on black: outline, veins and a thin glowing web"""
    K = 4; n = 256 * K; im = Image.new("L", (n, n)); d = ImageDraw.Draw(im); f = Image.new("L", (n, n)); e = ImageDraw.Draw(f)
    def spl(p):
        p = np.array(p + p[:3], float); return [tuple(q * n) for q in catmull(p, 14)[14:-14]]
    upper = [(.02, .50), (.18, .30), (.42, .13), (.70, .035), (.93, .03), (.975, .10), (.90, .27), (.84, .42), (.66, .52), (.36, .55)]
    lower = [(.02, .53), (.26, .56), (.55, .58), (.74, .66), (.76, .80), (.64, .92), (.45, .95), (.28, .84), (.12, .66)]
    for w in (upper, lower):
        e.polygon(spl(w), fill=92); d.line(spl(w) + spl(w)[:2], fill=255, width=int(.026 * n), joint="curve")
    def vein(a, b, c, w=.011, v=190):
        t = np.linspace(0, 1, 20)[:, None]; p = (np.array(a) * (1 - t) ** 2 + 2 * np.array(b) * t * (1 - t) + np.array(c) * t ** 2) * n; d.line([tuple(q) for q in p], fill=v, width=int(w * n), joint="curve")
    for c in ((.86, .12), (.80, .25), (.72, .38), (.58, .45)):
        vein((.06, .50), (.40, c[1] * .55 + .18), c)
    for c in ((.66, .70), (.60, .84), (.42, .86)):
        vein((.06, .55), (.34, c[1] * .5 + .32), c)
    for x, y, r in ((.82, .115, .030), (.755, .165, .024), (.70, .23, .020), (.63, .735, .024), (.53, .82, .022)):
        d.ellipse([(x - r * 1.5) * n, (y - r) * n, (x + r * 1.5) * n, (y + r) * n], fill=235)
    line = np.asarray(im.filter(ImageFilter.GaussianBlur(K * .7)), float); fill = np.asarray(f, float); glow = np.asarray(im.filter(ImageFilter.GaussianBlur(K * 7)), float)
    a = np.maximum(line, np.clip(fill + glow * .5 * (fill > 0), 0, 255)); Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS).save(OUT / "vlinder.webp", quality=86, method=6)


def pages():
    """the open spread: the first picture of the picture book, and the words that stand beside it there"""
    W, H = 1024, 712; im = Image.new("RGB", (W, H), (246, 231, 203)); a = np.asarray(im).astype(float); X, Y = np.meshgrid(np.arange(W) / W, np.arange(H) / H)
    a *= (1 + .035 * fbm(X * 6, Y * 6, 1., 4, seed=7))[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    art = Image.open(ROOT / "source/public/assets/campfire.webp").convert("RGB"); w = 452; h = round(w * art.height / art.width)
    im.paste(art.resize((w, h), Image.LANCZOS), (30, (H - h) // 2))
    font = lambda s, b=True: ImageFont.truetype(str(HERE.parent / "node_modules/@expo-google-fonts/alegreya-sans/800ExtraBold/AlegreyaSans_800ExtraBold.ttf"), s)
    ink = (74, 50, 32); d.text((570, 214), "Rond het vuur", font=font(62), fill=ink)
    for i, t in enumerate(("Verschillende dieren zitten", "dicht bij elkaar, onder de", "sterren. Welke dieren", "herken je?")):
        d.text((572, 314 + i * 44), t, font=font(32), fill=(106, 78, 54))
    im.save(OUT / "bladzij.webp", quality=84, method=6)


if __name__ == "__main__":
    S.clear(); torch(); gate(); book(); crate(); frame("breed", 1.24, 1.24 * 9 / 16); frame("hoog", 1.08, 1.08 * 2 / 3); wing(); pages()
    save_meshes("things", ALL)

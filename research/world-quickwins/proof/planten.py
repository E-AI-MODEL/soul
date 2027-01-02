"""Trees and shrubs in the shape of references/world-map.jpg: round tufts in loose umbrellas on a forked trunk, and firs of short curved boughs.
They take the place of broad, wide, round, blossom, shrub, bloom and conifer in the plant files; every other plant is written again unchanged.
  python planten.py <checkout with world3d/ and source/>      needs numpy, pillow, scipy and node; prints triangles old -> new

One tuft is one square that the vertex shader turns to the camera (position = its middle, colour.a = half its size * 2).
One bough is one strip that the shader turns around its own axis (position = a point on the axis, normal = the axis, colour.a = its width * 2)."""
import math, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

root = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / 'world3d/assets'))
import plants as old
from mesh import Mesh, tube, unit
from plants import curve

CELL = {'pluk': (0, 0), 'bloesem': (1, 0), 'tak': (0, 1), 'kern': (1, 1)}
def uv(cell, u, v, e=.006): c, r = CELL[cell]; return np.stack([(c + e + (1 - 2 * e) * np.asarray(u, float)) / 2, (r + e + (1 - 2 * e) * np.asarray(v, float)) / 2], -1)

def tuft(m, c, r, nrm, ao, tint, cell='pluk', wind=.5):
    m.add(np.repeat(np.asarray(c, float)[None], 4, 0), nrm, uv(cell, [0, 1, 1, 0], [1, 1, 0, 0]), np.tile([np.clip(ao, 0, 1), wind, np.clip(tint, 0, 1), min(1, r * 2)], (4, 1)), [(0, 1, 2), (0, 2, 3)])

def strip(m, pts, w, ao, tint, cell='tak', wind=.35):
    pts = np.asarray(pts, float); n = len(pts); ax = unit(np.gradient(pts, axis=0)); w = np.broadcast_to(w, n); ao = np.broadcast_to(ao, n); P, N, T, C, I = [], [], [], [], []
    for k in range(n):
        for v in (0, 1): P.append(pts[k]); N.append(ax[k]); T.append(uv(cell, k / (n - 1), v)); C.append((ao[k], wind * k / (n - 1), tint, min(1, w[k] * 2)))
    for k in range(n - 1): I += [(2 * k, 2 * k + 1, 2 * k + 2), (2 * k + 1, 2 * k + 3, 2 * k + 2)]
    m.add(P, N, T, C, I)

def bark(w, pts, r, seg, flare=0.): # warm wood that shows; darker where the crown covers it
    r = np.asarray(r, float) * (1 + flare * np.exp(-np.linspace(0, 1, len(r)) * 7)); tube(w, pts, r, seg, colf=lambda P: np.column_stack([np.clip(1.15 - .75 * P[:, 1], .45, 1), 0 * P[:, 0], 0 * P[:, 0], np.clip(1.25 - .9 * P[:, 1], .4, 1)]), vscale=3, urep=2 if seg > 5 else 1, lump=.2 if seg > 5 else 0)

def loof(level, seed=1, wide=False, cell='pluk'):
    """level 0 near, 1 middle, 2 far. Umbrellas of tufts: one on top, a ring, a wide lower ring that hangs over the forked limbs"""
    g = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh(); W = 1.24 if wide else 1.; h = .30 if not wide else .25
    rings = [(0, .0, .875, .150), (4, .205 * W, .775, .150), (6 if not wide else 7, .345 * W, .600, .145)] if level < 2 else [(0, .0, .86, .165), (3, .20 * W, .77, .165), (5, .335 * W, .60, .165)]
    if wide: rings = [(a, b, c - .10 * (1 - k * .35), d * 1.08) for k, (a, b, c, d) in enumerate(rings)]
    sch = []
    for n, R, y, r in rings:
        for i in range(max(1, n)): a = (i + .5 * (n == 4)) / max(1, n) * 2 * math.pi + seed + g.uniform(-.25, .25); k = g.uniform(.88, 1.12) if n else 0; sch.append((np.array([math.cos(a) * R * k, y + g.uniform(-.035, .035), math.sin(a) * R * k]), r * g.uniform(.9, 1.1)))
    per, size = ((46, .046), (13 if not wide else 12, .072), (6, .105))[level]; mid = np.array([0, .50, 0])
    for c, r in sch:
        tn = g.uniform(.15, .85); out = unit(c - mid)
        tuft(leaf, c - [0, r * .22, 0], r * (.72 if level < 2 else .82), unit(out + [0, .2, 0]), .30 + .22 * (c[1] - .5), tn * .5, 'kern')   # the shade inside an umbrella
        for i in range(per):   # the upper side of a flat dome, denser along its rim
            q = (i + .5) / per; e = math.sqrt(q); a = i * 2.39996 + seed; d = np.array([math.cos(a) * e, 0, math.sin(a) * e]) * r * 1.02; up = math.sqrt(max(0, 1 - q * .96)) * r * .62 - (.16 * r if q > .8 else 0)
            p = c + d + [0, up - r * .12, 0] + g.normal(0, r * .035, 3); n = unit(unit(p - c + [0, r * .25, 0]) * .55 + out * .45 + [0, .35, 0])
            tuft(leaf, p, size * g.uniform(.84, 1.18) * (1.08 if wide else 1), n, .50 + .46 * (1 - q) + .22 * (c[1] - .6) + g.uniform(-.05, .05), tn + g.uniform(-.14, .14), cell)
    lean = g.uniform(-.02, .02, 2); t0 = np.array([lean[0], h, lean[1]])
    lim = [s for s in sch[1:]]
    if level == 2: bark(wood, curve((0, -.04, 0), (0, .62, 0), (.02, 0, .01), 3), (.046, .034, .014), 4, .5); return leaf, wood
    bark(wood, curve((0, -.04, 0), t0, (.014, 0, .008), 6 if level == 0 else 3), np.linspace(.050, .036, 6 if level == 0 else 3) * (1.1 if wide else 1), 10 if level == 0 else 5, .85)
    for k, (c, r) in enumerate(lim if level == 0 else lim[4:]):   # every umbrella hangs on its own limb: first out, then up
        e = c - [0, r * .15, 0]; pts = [t0 - [0, .03, 0], t0 + (e - t0) * [.50, .36, .50], e] if level else curve(t0 - [0, .04, 0], e, (e[0] * .16, -.045, e[2] * .16), 6)
        bark(wood, pts, (.024, .017, .007) if level else np.linspace(.026, .009, 6), 3 if level else 7)
        if level == 0:
            for s in (-1, 1):
                b = pts[3]; side = np.array([-e[2], 0, e[0]]) / max(1e-6, math.hypot(e[0], e[2])) * s; bark(wood, curve(b, e + side * r * .62 + [0, .02, 0], (0, -.018, 0), 4), np.linspace(.012, .005, 4), 4)
    if level == 0:
        for i in range(6): a = i * 1.05 + seed; L = g.uniform(.085, .125); bark(wood, curve((math.cos(a) * .03, .055, math.sin(a) * .03), (math.cos(a) * L, -.018, math.sin(a) * L), (0, -.012, 0), 4), np.linspace(.024, .006, 4), 5)
    return leaf, wood

def struik(level, seed=2, cell='pluk'):
    """a low mound of round tufts in a few domes, the stems just visible under it"""
    g = np.random.default_rng(seed); leaf = Mesh(); per, size = ((58, .125), (9, .225), (8, .28))[level]
    dom = [(np.array([0, .46, 0]), .44)] + [(np.array([math.cos(a) * .50, .28 + g.uniform(-.03, .05), math.sin(a) * .50]), g.uniform(.31, .38)) for a in (seed, seed + 2.1, seed + 4.2)]
    if level == 2: dom = dom[:3]
    for c, r in dom:
        tn = g.uniform(.2, .8); tuft(leaf, c - [0, r * .10, 0], r * .62, unit(c + [0, .2, 0]), .30, tn * .5, 'kern', .2)
        for i in range(per):
            y = 1 - (i + .5) / per * 1.22; s = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996 + seed; d = np.array([math.cos(a) * s, y, math.sin(a) * s]); p = c + d * r * (.90 if level else .96) + g.normal(0, r * .04, 3)
            tuft(leaf, p, size * r / .40 * g.uniform(.85, 1.15), unit(d + [0, .35, 0] + c * .3), .48 + .42 * max(0, y) + .2 * (c[1] - .3) + g.uniform(-.05, .05), tn + g.uniform(-.15, .15), cell)
    return leaf

def spar(level, seed=2):
    """tiers of short boughs that hang a little and turn up at the tip, a narrow body between them, a trunk that shows at the foot"""
    g = np.random.default_rng(seed); leaf, wood = Mesh(), Mesh(); tiers, per = ((12, 9), (9, 6), (6, 5))[level]
    bark(wood, [(0, -.04, 0), (.003, .3, 0), (0, .93, 0)], (.030, .020, .005), (7, 5, 5)[level], .5)
    strip(leaf, [(0, .10, 0), (0, .92, 0)], (.20, .03) if level < 2 else (.24, .05), (.22, .40), .25, 'kern', 0)
    for i in range(tiers):
        q = i / (tiers - 1); y = .17 + .735 * q ** .95; R = (.262 * (1 - q) ** .86 + .040) * (1 + .07 * math.sin(i * 2.3 + seed)); n = max(4, round(per * (1 - .42 * q)))
        for j in range(n):
            a = (j + .5 * (i % 2)) / n * 2 * math.pi + g.uniform(-.12, .12); r = R * g.uniform(.90, 1.12); d = np.array([math.cos(a), 0, math.sin(a)]); w = (.105 - .048 * q) * (1, 1.14, 1.45)[level] * g.uniform(.92, 1.1); y0 = y + .012 + g.uniform(-.008, .008)
            pts = [d * r * .10 + [0, y0 + .02, 0], d * r * .62 + [0, y0 - r * .16, 0], d * r + [0, y0 - r * .10, 0]] if level == 0 else [d * r * .10 + [0, y0 + .015, 0], d * r + [0, y0 - r * .16, 0]]
            b = .42 + .30 * q + g.uniform(-.05, .05); strip(leaf, pts, w, (b * .55, b + .12, b + .30) if level == 0 else (b * .6, b + .28), np.clip(.45 + g.uniform(-.25, .25), 0, 1))
    tuft_top = [(0, .87, 0), (0, 1.0, 0)]; strip(leaf, tuft_top, (.060, .050), (.8, 1.), .6, 'tak', .1)
    return leaf, wood

def koning(far=False):
    """the Koningsboom keeps its own trunk, limbs and outline (plants.king); its masses of leaves become domes of round tufts"""
    def crown(leaf, wood, clumps, cell, cards, size, seed, center, branch_from=None, br=.012, tint=(.2, .8), **_):
        g = np.random.default_rng(seed); center = np.asarray(center, float); top, bot = max(c[1] + r for c, r in clumps), min(c[1] - r for c, r in clumps); per = 9 if far else 25
        for c, r in clumps:
            c = np.asarray(c, float); out = unit(c - center + [0, .25 * r, 0]); tn = g.uniform(*tint)
            if branch_from is not None: b0 = np.asarray(branch_from(c), float); tube(wood, curve(b0, c, (0, -.10 * np.linalg.norm(c - b0), 0), 4), np.linspace(br * 1.6, br * .5, 4), 5, (.45, 0, 0, .5), 3, 1)
            tuft(leaf, c, r * .74, unit(out + [0, .2, 0]), .30, tn * .5, 'kern', .2)
            for i in range(per):
                y = 1 - (i + .5) / per * 1.35; s = math.sqrt(max(0, 1 - y * y)); a = i * 2.39996 + seed; d = np.array([math.cos(a) * s, y, math.sin(a) * s]); p = c + d * r * .86 * [1, .9, 1] + g.normal(0, r * .03, 3)
                tuft(leaf, p, r * (.47 if far else .31) * g.uniform(.85, 1.18), unit(unit(p - c) * .52 + out * .7 + [0, .3, 0]), .30 + .40 * (p[1] - bot) / (top - bot) + .26 * y, tn + g.uniform(-.15, .15), wind=.3)
    keep, old.crown = old.crown, crown
    try: return old.king(far=far)
    finally: old.crown = keep

def atlas(out, n=256, k=4):
    """four cells: a ball of small round leaves, the same in blossom, a fir bough with a round tip, and plain shade. Grey-green: each plant brings its own colour"""
    N = n * k; sheet = Image.new('RGBA', (2 * n, 2 * n))
    def put(cell, im):
        a = np.asarray(im, float); al = a[..., 3:] / 255; rgb = a[..., :3].copy(); m = al[..., 0] > .5
        for _ in range(1): rgb[~m] = rgb[m].mean(0)   # no dark fringe in the smaller mip levels
        im = Image.merge('RGBA', [*Image.fromarray(rgb.astype('uint8')).split(), im.split()[3]]).resize((n, n), Image.LANCZOS); sheet.paste(im, (CELL[cell][0] * n, CELL[cell][1] * n))
    def ball(seed, pink):
        g = np.random.default_rng(seed); im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); d.ellipse([N * .10, N * .10, N * .90, N * .90], fill=(92, 98, 74, 255) if not pink else (150, 84, 112, 255)); d.ellipse([N * .17, N * .12, N * .83, N * .74], fill=(160, 166, 128, 255) if not pink else (196, 130, 152, 255))   # no dark slit between two leaves
        for i in range(250):   # small oval leaves, shingled from the rim to the top, each with one lighter half
            q = i / 250; a = g.uniform(0, 6.283); e = math.sqrt(g.random()) * .385 * (1 - .25 * q) if i > 60 else g.uniform(.34, .40); x, y = (.5 + math.cos(a) * e) * N, (.5 + math.sin(a) * e - .05 * q) * N; t = a + g.normal(0, .5); L, B = N * g.uniform(.060, .078), N * g.uniform(.030, .038); l = .58 + .22 * q + .20 * (.5 - y / N) + g.uniform(-.05, .05)
            col = (lambda l: (int(232 * l), int(240 * l), int(186 * l), 255)) if not pink else (lambda l: (int(min(255, 262 * l)), int(182 * l), int(213 * l), 255)); k = np.linspace(0, 6.283, 15); u, v = np.cos(k) * L, np.sin(k) * B; X, Y = x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t); up = v * math.cos(t) + u * math.sin(t) * .3 < 0
            d.polygon(list(zip(X, Y)), fill=col(l - .05)); d.polygon([(x + (X[n] - x) * .9, y + (Y[n] - y) * .9) for n in range(15) if up[n]] + [(x, y)], fill=col(l + .05)) if up.sum() > 2 else None
        return im
    put('pluk', ball(3, False)); put('bloesem', ball(5, True))
    g = np.random.default_rng(7); im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); mid = lambda t: .50 + .10 * math.sin(t * math.pi) - .15 * max(0, t - .55) ** 1.3 * 2.2; half = lambda t: (.20 + .17 * min(1, t * 1.8)) * math.sqrt(max(.03, 1 - max(0, (t - .66) / .34) ** 2))
    for i in range(900):   # short needles along a bent twig, shingled towards a round tip
        t = (i / 900) ** .9; s = g.uniform(-1, 1); h = half(t); x = .01 + t * .86; y = mid(t) + s * h * .80; L = .060 + .02 * g.random(); a = .15 + s * .75 - .35 * max(0, t - .6); l = .44 + .26 * g.random() + .20 * (-s * .5 + .5) * .9 + .12 * t
        c = (int(228 * min(1, l)), int(240 * min(1, l)), int(196 * min(1, l)), 255); d.line([(x * N, y * N), ((x + L * math.cos(a)) * N, (y + L * math.sin(a)) * N)], fill=c, width=int(N * .020)); e = ((x + L * math.cos(a)) * N, (y + L * math.sin(a)) * N); q = N * .010; d.ellipse([e[0] - q, e[1] - q, e[0] + q, e[1] + q], fill=c)
    put('tak', im)
    im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); g = np.random.default_rng(9); d.ellipse([N * .07, N * .07, N * .93, N * .93], fill=(104, 112, 84, 255))
    for i in range(70): a = i / 70 * 6.283; r = N * .05; x, y = N * (.5 + .42 * math.cos(a)), N * (.5 + .42 * math.sin(a)); d.ellipse([x - r, y - r, x + r, y + r], fill=(104, 112, 84, 255))
    for i in range(160): a, e, r = g.uniform(0, 6.283), math.sqrt(g.random()) * .40, N * .045; x, y, l = N * (.5 + math.cos(a) * e), N * (.5 + math.sin(a) * e), g.uniform(.34, .50); d.ellipse([x - r, y - r, x + r, y + r], fill=(int(232 * l), int(240 * l), int(190 * l), 255))
    put('kern', im); sheet.save(out, 'WEBP', quality=86, method=6, alpha_quality=92); print('pluk.webp', pathlib.Path(out).stat().st_size, 'bytes')

if __name__ == '__main__':
    import json
    WORK = root / 'world3d/.work'; A = root / 'world3d/assets'; subprocess.run(['node', 'trees.mjs'], cwd=A, check=True, stdout=subprocess.DEVNULL); was, save = {}, old.save_meshes
    new = {'broad': loof(1, 1), 'wide': loof(1, 4, True), 'round': loof(1, 11), 'blossom': loof(1, 7, cell='bloesem'), 'broadL': loof(2, 1), 'wideL': loof(2, 4, True), 'roundL': loof(2, 11), 'blossomL': loof(2, 7, cell='bloesem'), 'broadN': loof(0, 1), 'wideN': loof(0, 4, True),
           'shrub': (struik(1), None), 'shrubL': (struik(2), None), 'shrubN': (struik(0), None), 'king': koning(), 'kingL': koning(True), 'conifer': spar(1), 'coniferL': spar(2), 'coniferN': spar(0)}
    def save_(name, out):
        for k, pair in new.items():
            for part, m in zip(('leaf', 'wood'), pair):
                key = f'{k}.{part}'
                if m is not None and key in out: was[key] = (out[key].tris(), m.tris()); out[key] = m
        save(name, out)
    old.save_meshes = save_; sys.stdout, o = open('/dev/null', 'w'), sys.stdout; old.main(); sys.stdout = o
    for k in new: a = [sum(was[f'{k}.{p}'][i] for p in ('leaf', 'wood') if f'{k}.{p}' in was) for i in (0, 1)]; print(f'{k:10} {a[0]:5} -> {a[1]:5}', '' if a[1] <= a[0] else 'BOVEN BUDGET')
    subprocess.run(['node', 'pack.mjs', 'plants', 'plants_near'], cwd=A, check=True); atlas(root / 'source/public/assets/wereld/pluk.webp')

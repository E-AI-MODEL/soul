"""Colour of each material in three tones (dark, middle, light) in the map, the map without the tint of its old paper, the panorama, and the world before and after.
python meting/kleur.py <before.png|jpg> <after.png|jpg> <out.jpg>     world view, 1280x800      (numpy, pillow)"""
import sys, json, glob, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parents[1]; kaart, pano = (Image.open(H.parents[1] / f'references/world-{n}.jpg').convert('RGB') for n in ('map', 'panorama')); voor, na = (Image.open(f).convert('RGB') for f in sys.argv[1:3])
lin = lambda a: np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92); srgb = lambda a: np.where(a > .0031308, 1.055 * np.clip(a, 1e-9, None) ** (1 / 2.4) - .055, a * 12.92)
def lab(rgb):
    a = lin(np.asarray(rgb, float) / 255) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]; f = np.where(a > .008856, np.cbrt(a), 7.787 * a + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
# the lightest bare paper of the map, kept at its own lightness: only its tint is taken out, half of it, since half of the warmth is the painter's own light
P = lin(np.asarray(kaart.crop((1000, 860, 1120, 900)), float).reshape(-1, 3) / 255); P = P[P.sum(1) > np.quantile(P.sum(1), .7)].mean(0); P = (P / (P @ [.2126, .7152, .0722])) ** .5
schoon = lambda px: np.clip(srgb(np.clip(lin(px / 255) / P, 0, 1)), 0, 1) * 255
#            map                     panorama                world view
V = {'loofbos': ([(590, 640, 1090, 790), (40, 60, 170, 170)], [(600, 680, 1100, 830), (60, 60, 250, 120)], [(640, 530, 1060, 630), (240, 480, 420, 540)]),
     'sparren': ([(690, 590, 800, 660), (455, 350, 560, 420)], [(700, 560, 800, 660), (350, 330, 500, 400)], [(545, 420, 660, 480)]),
     'rots': ([(1310, 110, 1410, 170), (1190, 150, 1240, 230)], [(1180, 120, 1280, 200), (1290, 50, 1380, 110)], [(1000, 290, 1180, 330)]),
     'Runevaar': ([(740, 150, 830, 210)], [(780, 100, 1000, 160)], [(620, 290, 740, 320)]),
     'vlakte': ([(1000, 420, 1100, 460)], [(900, 480, 1000, 520)], [(560, 300, 600, 340), (760, 290, 860, 320)]),
     'verre bergen': ([], [(600, 10, 760, 70), (1080, 40, 1180, 90)], [(640, 0, 900, 80), (200, 30, 440, 95)]),
     'bloesem': ([(700, 640, 770, 665), (985, 765, 1030, 790)], [(725, 755, 800, 782), (950, 780, 1030, 815)], [(612, 548, 680, 585)])}
px = lambda im, bs: np.concatenate([np.asarray(im.crop(b), float).reshape(-1, 3) for b in bs]) if bs else None
def tonen(a, roze=False):
    if a is None: return None
    if roze: a = a[(a[:, 0] > a[:, 1] * 1.25) & (a.max(1) > 70) & (a[:, 2] > a[:, 1] * .8)]
    if len(a) < 9: return None
    l = lab(a)[:, 0]; return [a[(l >= np.quantile(l, x)) & (l <= np.quantile(l, y))].mean(0) for x, y in ((.05, .25), (.40, .60), (.78, .96))]
F = ImageFont.truetype(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)[0], 15); K = ['kaart', 'kaart, minder papier', 'panorama', 'voor', 'na']; o = Image.new('RGB', (150 + 5 * 250, 34 + len(V) * 88), (247, 243, 234)); g = ImageDraw.Draw(o); R = {}
for k, t in enumerate(K): g.text((150 + k * 250, 8), t, font=F, fill=(40, 30, 20))
for r, (n, (a, b, c)) in enumerate(V.items()):
    pk = px(kaart, a); q = [pk, None if pk is None else schoon(pk), px(pano, b), px(voor, c), px(na, c)]; T = [tonen(x, n == 'bloesem') for x in q]; g.text((8, 60 + r * 88), n, font=F, fill=(40, 30, 20)); R[n] = {}
    for k, (t, v) in enumerate(zip(K, T)):
        if v is None: continue
        L = [lab(x) for x in v]; h = [round(float(np.degrees(np.arctan2(x[2], x[1]))) % 360) for x in L]; R[n][t] = {'rgb': [x.round().astype(int).tolist() for x in v], 'licht': [round(float(x[0]), 1) for x in L], 'kleurkracht': [round(float(np.hypot(x[1], x[2])), 1) for x in L], 'tint': h}
        for i, x in enumerate(v): g.rectangle([150 + k * 250 + i * 78, 34 + r * 88, 150 + k * 250 + i * 78 + 75, 34 + r * 88 + 54], fill=tuple(int(y) for y in x)); g.text((150 + k * 250 + i * 78, 34 + r * 88 + 58), f'{L[i][0]:.0f} · {h[i]}°', font=F, fill=(90, 70, 50))
o.save(sys.argv[3], quality=90); json.dump(R, open(H / 'meting/kleur.json', 'w'), indent=1, ensure_ascii=False)

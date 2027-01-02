"""Before/after sheets, colour against the source and difference per place, from the pictures meet.mjs made.
python meting/vergelijk.py <temporary folder> [second temporary folder, built with zacht]      (numpy, pillow)"""
import sys, json, glob, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parents[1]; U = pathlib.Path(sys.argv[1]) / 'uit'; PC, TEL = '1280x800', '390x844'
F = ImageFont.truetype(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)[0], 20)
im = lambda w, s, p: Image.open(U / f'{w}-{s}-{p}.png').convert('RGB'); bron, kaart = (Image.open(H.parents[1] / f'references/world-{n}.jpg').convert('RGB') for n in ('panorama', 'map'))
def blad(naam, rijen, koppen, w, h):
    o = Image.new('RGB', (len(koppen) * (w + 8) + 8, 40 + len(rijen) * (h + 34)), (247, 243, 234)); g = ImageDraw.Draw(o)
    for k, t in enumerate(koppen): g.text((10 + k * (w + 8), 8), t, font=F, fill=(40, 30, 20))
    for r, (t, c) in enumerate(rijen):
        for k, i in enumerate(c): o.paste(i.resize((w, h), Image.LANCZOS), (8 + k * (w + 8), 40 + r * (h + 34)))
        g.text((10, 42 + r * (h + 34) + h), t, font=F, fill=(90, 70, 50))
    o.save(H / 'beeld' / naam, quality=86)
P = [('Hele wereld', 'plek-wereld'), ('Berg en Dal', 'plek-berg-en-dal'), ('Runevaar', 'plek-runevaar'), ('Koningsboom', 'plek-koningsboom')]
blad('04-voor-na-computer.jpg', [(t, [im(w, PC, p) for w in ('voor', 'na')]) for t, p in P], ['voor', 'na'], 800, 500)
T = [q for q in P]; o = []; k = []
blad('05-voor-na-telefoon.jpg', [(a[0] + '  ·  ' + b[0], [im(w, TEL, p[1]) for p in (a, b) for w in ('voor', 'na')]) for a, b in ((T[0], T[1]), (T[2], T[3]))], ['voor', 'na', 'voor', 'na'], 390, 844)
K = [('Verre bergen', (600, 0, 900, 200), 'plek-wereld', (600, 0, 900, 200)), ('Rots, Berg en Dal', (1100, 60, 1400, 260), 'plek-berg-en-dal', (300, 100, 900, 500)), ('Vlakte', (780, 380, 1080, 580), 'plek-wereld', (660, 290, 960, 490))]
blad('06-bron-voor-na.jpg', [(t, [bron.crop(b)] + [im(w, PC, p).crop(c) for w in ('voor', 'na')]) for t, b, p, c in K], ['bron: panorama', 'voor', 'na'], 600, 400)
if len(sys.argv) > 2: # the same place without and with the soft crowns
    Z = pathlib.Path(sys.argv[2]) / 'uit'; zacht = lambda p: Image.open(Z / f'na-{PC}-{p}.png').convert('RGB')
    R = [('Loofbos aan de kust', (590, 640, 830, 790), (600, 680, 840, 830), 'plek-wereld', (620, 530, 940, 730)), ('Struiken', (700, 350, 860, 450), (680, 310, 840, 410), 'plek-koningsboom', (780, 480, 1280, 792)), ('Sparren', (690, 560, 850, 660), (700, 550, 860, 650), 'plek-spar', (780, 120, 1280, 432))]
    blad('07-zacht.jpg', [(t, [kaart.crop(k), bron.crop(b), im('na', PC, p).crop(c), zacht(p).crop(c)]) for t, k, b, p, c in R], ['bron: kaart', 'bron: panorama', 'zonder zacht', 'met zacht'], 480, 300)
def lab(a):
    a = np.asarray(a, float) / 255; a = np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]
    f = np.where(a > .008856, np.cbrt(a), 7.787 * a + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1).reshape(-1, 3)
# boxes chosen before the tuning: one region in the panorama, one in the same kind of ground in the world view
V = {'rots': ((1180, 120, 1280, 200), (1000, 290, 1180, 330)), 'runevaar': ((780, 100, 1000, 160), (620, 290, 740, 320)), 'verre bergen': ((600, 10, 760, 70), (640, 0, 900, 80)), 'verre vlakte': ((600, 80, 1000, 90), (500, 180, 900, 215)), 'vlakte': ((900, 480, 1000, 520), (560, 300, 600, 340))}
R = {'kleur': {}, 'verschil': {}}
for n, (b, c) in V.items():
    s = lab(bron.crop(b)); R['kleur'][n] = {'bron_contrast': round(float(s[:, 0].std()), 1)}
    for w in ('voor', 'na'): x = lab(im(w, PC, 'plek-wereld').crop(c)); R['kleur'][n][w] = {'deltaE_gemiddelde': round(float(np.linalg.norm(x.mean(0) - s.mean(0))), 1), 'contrast': round(float(x[:, 0].std()), 1)}
# the map as second source; these boxes were added after the tuning, on Hans's remark that the trees of map and panorama differ
VK = {'loofbos': ((590, 640, 1090, 790), (600, 680, 1100, 830), (500, 560, 1100, 700)), 'rots': ((1310, 110, 1410, 170), V['rots'][0], V['rots'][1]), 'runevaar': ((740, 150, 830, 210), V['runevaar'][0], V['runevaar'][1]), 'vlakte': ((1000, 420, 1100, 460), V['vlakte'][0], V['vlakte'][1])}; R['kleur_kaart_en_panorama'] = {}
lch = lambda x: {'licht': round(float(x[:, 0].mean()), 1), 'verzadiging': round(float(np.hypot(*x[:, 1:].mean(0))), 1), 'tint_graden': round(float(np.degrees(np.arctan2(x[:, 2].mean(), x[:, 1].mean()))), 0)}
for n, (k, b, c) in VK.items(): L = {'kaart': lab(kaart.crop(k)), 'panorama': lab(bron.crop(b)), **{w: lab(im(w, PC, 'plek-wereld').crop(c)) for w in ('voor', 'na')}}; R['kleur_kaart_en_panorama'][n] = {w: {**lch(x), **({'deltaE_kaart': round(float(np.linalg.norm(x.mean(0) - L['kaart'].mean(0))), 1)} if w != 'kaart' else {})} for w, x in L.items()}
for s in (PC, TEL):
    for f in sorted(U.glob(f'na-{s}-*.png')): p = f.stem.split(s + '-')[1]; d = np.abs(np.asarray(im('na', s, p), int) - np.asarray(im('voor', s, p), int)).max(-1); R['verschil'].setdefault(p, {})[s] = {'gemiddeld': round(float(d.mean()), 2), 'procent_boven_8': round(float((d > 8).mean() * 100), 1)}
(H / 'meting/vergelijking.json').write_text(json.dumps(R, indent=1, ensure_ascii=False)); [print(a, b) for q in R.values() for a, b in q.items()]

"""Before/after sheets, colour against the source and difference per place, from the pictures meet.mjs made.
python meting/vergelijk.py <temporary folder> [temporary folder with PR 19, where morph.mjs ran]      (numpy, pillow)"""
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
leeg = Image.new('RGB', (30, 20), (232, 224, 208))   # the map has no far mountains
K = [('Verre bergen', None, (600, 0, 900, 200), 'plek-wereld', (600, 0, 900, 200)), ('Rots, Berg en Dal', (1180, 85, 1420, 245), (1100, 60, 1400, 260), 'plek-berg-en-dal', (300, 100, 900, 500)), ('Vlakte', (880, 330, 1120, 490), (780, 380, 1080, 580), 'plek-wereld', (660, 290, 960, 490)),
     ('Loofbos aan de kust', (590, 640, 830, 800), (600, 680, 840, 840), 'plek-wereld', (620, 530, 860, 690)), ('Sparren', (690, 560, 840, 660), (700, 550, 850, 650), 'plek-spar', (860, 30, 1280, 310)), ('Koningsboom', (815, 385, 950, 475), (840, 345, 1035, 475), 'plek-koningsboom', (455, 220, 995, 580)), ('Struiken', (700, 350, 860, 457), (680, 310, 840, 417), 'plek-koningsboom', (740, 480, 1220, 800))]
blad('06-kaart-panorama-voor-na.jpg', [(t, [kaart.crop(k) if k else leeg, bron.crop(b)] + [im(w, PC, p).crop(c) for w in ('voor', 'na')]) for t, k, b, p, c in K], ['bron: kaart', 'bron: panorama', 'voor', 'na'], 480, 320)
blad('07-overige-plekken.jpg', [(t, [im(w, PC, p) for w in ('voor', 'na')]) for t, p in (('Nevelwouden van Eloria', 'plek-eloria'), ('Spar van Uliya', 'plek-spar'), ('Kamp Otterstroom', 'plek-kamp'), ('Vergeten Moeras', 'plek-moeras'), ('Kust', 'cam=0,100,128,0,38.434,49.199,35'.replace('=', '-').replace(',', '-')))  if (U / f'na-{PC}-{p}.png').exists()], ['voor', 'na'], 800, 500)
if len(sys.argv) > 2: # the unfolding map of PR 19, without and with the proof: the folder in which morph.mjs ran
    M = pathlib.Path(sys.argv[2]) / 'uit'; mo = lambda n: Image.open(M / n).convert('RGB'); stap = ['0', '0.3', '0.45', '0.6', '1']; R19 = {}
    blad('08-kaartmorph-pr19.jpg', [(t, [mo(f'morph-liggend-{w}-{k}.png') for k in stap]) for t, w in (('PR 19 zoals hij is', 'voor'), ('PR 19 met de proef', 'na'))] + [('Laatste beeld van de film in PR 19 · wereld zonder proef · wereld met proef', [mo('film-liggend.png'), mo('morph-liggend-voor-1.png'), mo('morph-liggend-na-1.png')])], ['kaart = ' + k.replace('.', ',') for k in stap], 400, 267)
    for k in ('liggend', 'staand'):
        v = lambda a, b: round(float(np.abs(np.asarray(a, float) - np.asarray(b.resize(a.size), float)).mean()), 2); R19[k] = {'voor_na_gemiddeld_verschil': {x: v(mo(f'morph-{k}-voor-{x}.png'), mo(f'morph-{k}-na-{x}.png')) for x in ('0', '0.15', '0.3', '0.45', '0.6', '0.75', '0.9', '1')}, **{f'laatste_filmbeeld_tegen_wereld_{w}': v(mo(f'film-{k}.png'), mo(f'morph-{k}-{w}-1.png')) for w in ('voor', 'na')}}
    (H / 'meting/kaartmorph-pr19.json').write_text(json.dumps(R19, indent=1)); print(R19)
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

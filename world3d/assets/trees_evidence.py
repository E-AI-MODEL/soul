"""The sheet docs/bomen/bron-voor-na.jpg: supplied illustration, previous tree, this tree. python trees_evidence.py <folder with o0-3.jpg (before) and n0-3.jpg (after)>"""
import sys

from PIL import Image, ImageDraw, ImageFont

from common import ROOT

R, S = ROOT / "references", sys.argv[1]; four = Image.open(R / "four-landscapes.jpg"); w, h = four.size
src = [Image.open(R / "world-map.jpg").crop((806, 386, 950, 482)), Image.open(R / "world-panorama.jpg").crop((540, 235, 705, 345)), four.crop((w // 2, h // 2, w, h)), None]
font = ImageFont.truetype(str(ROOT / "world3d/node_modules/@expo-google-fonts/alegreya-sans/800ExtraBold/AlegreyaSans_800ExtraBold.ttf"), 26)
W, H = 600, 400; im = Image.new("RGB", (3 * W + 12, 3 * (H + 6) + 34), (20, 24, 22)); d = ImageDraw.Draw(im)
for c, t in enumerate(("aangeleverd", "voor", "na")):
    d.text((c * (W + 6) + 12, 2), t, font=font, fill=(255, 216, 119))
for r in range(3):
    for c, p in enumerate((src[r], Image.open(f"{S}/o{r}.jpg"), Image.open(f"{S}/n{r}.jpg"))):
        k = max(W / p.width, H / p.height); q = p.convert("RGB").resize((round(p.width * k), round(p.height * k)), Image.LANCZOS); x, y = (q.width - W) // 2, (q.height - H) // 2
        im.paste(q.crop((x, y, x + W, y + H)), (c * (W + 6), 34 + r * (H + 6)))
im.save(ROOT / "docs/bomen/bron-voor-na.jpg", quality=86)

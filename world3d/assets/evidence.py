"""Puts real renders beside the supplied illustrations. usage: evidence.py stills_dir out_dir  (see evidence.sh)"""
import sys
from pathlib import Path

from PIL import Image

from common import ROOT

S, O = Path(sys.argv[1]), Path(sys.argv[2])
R = ROOT / "references"


def sheet(name, items, cols, w, h, gap=6):
    rows = -(-len(items) // cols); W = Image.new("RGB", (cols * (w + gap) - gap, rows * (h + gap) - gap), (20, 16, 12))
    for i, im in enumerate(items):
        im = im.convert("RGB"); k = max(w / im.width, h / im.height); im = im.resize((round(im.width * k), round(im.height * k)), 3)
        x, y = (im.width - w) // 2, (im.height - h) // 2; W.paste(im.crop((x, y, x + w, y + h)), (i % cols * (w + gap), i // cols * (h + gap)))
    W.save(O / name, quality=86)


def made(name, files, *size):
    if all((S / f).exists() for f in files):
        sheet(name, [Image.open(S / f) for f in files], *size)


made("ingang-breed.jpg", [f"breed{i}.jpg" for i in range(9)], 3, 660, 440)
made("ingang-telefoon.jpg", [f"staand{i}.jpg" for i in range(6)], 6, 390, 844)
made("kaart.jpg", [f"kaart{i}.jpg" for i in range(4)], 4, 540, 360)
made("plekken.jpg", [f"meer{i}.jpg" for i in range(6)], 3, 660, 440)
made("schermen-telefoon.jpg", [f"phone-{n}.jpg" for n in ("kamp", "wereld", "otis", "boek", "tualu")], 5, 468, 1012)
made("schermen-computer.jpg", [f"desktop-{n}.jpg" for n in ("kamp", "wereld", "spar", "boek")], 2, 960, 600)
if (S / "plek5.jpg").exists():   # supplied illustration above, 3D below
    four = Image.open(R / "four-landscapes.jpg"); w, h = four.size; pan = Image.open(R / "world-panorama.jpg")
    src = [four.crop((0, 0, w // 2, h // 2)), four.crop((w // 2, 0, w, h // 2)), pan.crop((490, 300, 760, 480)), four.crop((w // 2, h // 2, w, h)), pan.crop((130, 110, 490, 350)), pan.crop((190, 195, 430, 355))]
    sheet("plekken-naast-bron.jpg", src + [Image.open(S / f"plek{i}.jpg") for i in range(6)], 6, 480, 320)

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


op = lambda n: Image.open(S / n)
sheet("reis.jpg", [op(f"reis{i}.jpg") for i in range(9)], 3, 660, 440)
sheet("gedraaid.jpg", [op(f"draai{i}.jpg") for i in range(6)], 3, 660, 440)
four = Image.open(R / "four-landscapes.jpg"); w, h = four.size
sheet("kamp-naast-bron.jpg", [four.crop((w // 2, 0, w, h // 2)), op("reis8.jpg"), Image.open(R / "kamp-otterstroom.jpg"), op("draai0.jpg")], 2, 990, 660)
sheet("telefoon.jpg", [op(f"staand{i}.jpg") for i in range(5)], 5, 390, 844)

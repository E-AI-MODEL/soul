"""Packs the open cliff texture (ambientCG Rock023, CC0) into one small picture: red and green the slope, blue how high and light the stone is.
python cliff.py <folder with rock023_alb_ht.png and rock023_nrm_rgh.png> <out.webp> [size]"""
import sys
import numpy as np
from PIL import Image
from pathlib import Path

src, out, n = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 512
a = Image.open(src / "rock023_alb_ht.png").convert("RGBA").resize((n, n), Image.LANCZOS)
b = Image.open(src / "rock023_nrm_rgh.png").convert("RGBA").resize((n, n), Image.LANCZOS)
p = np.asarray(a, np.float32) / 255; q = np.asarray(b, np.float32) / 255
lum = p[..., :3] @ np.float32([.3, .59, .11]); h = p[..., 3]
norm = lambda x: np.clip((x - np.percentile(x, 1)) / (np.percentile(x, 99) - np.percentile(x, 1)), 0, 1)
v = .62 * norm(lum) + .38 * norm(h)
Image.fromarray((np.dstack([q[..., 0], q[..., 1], v]) * 255).round().astype(np.uint8)).save(out, quality=80, method=6)
print(out, Path(out).stat().st_size, "bytes")

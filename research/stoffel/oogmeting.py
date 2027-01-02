"""Estimate pupil centroids on the unwarped paired crops in compare.sh."""

from PIL import Image
import numpy as np
from scipy import ndimage

image = np.asarray(Image.open("ogen-naast-bron.png").convert("RGB"))
assert image.shape == (360, 820, 3)
for label, offset in [("Bron", 0), ("Master", 410)]:
    locations = []
    for center in (110, 300):
        start = center + offset - 28
        patch = image[125:185, start : start + 56]
        components, count = ndimage.label(np.all(patch < [58, 49, 50], axis=2))
        largest = 1 + np.argmax(np.bincount(components.ravel())[1:])
        mask = ndimage.binary_fill_holes(components == largest)
        y, x = np.where(mask)
        locations.append(x.mean() + start - offset)
        print(
            label,
            "centrum",
            round(locations[-1], 1),
            round(y.mean() + 125, 1),
            "donkere kern",
            np.ptp(x) + 1,
            np.ptp(y) + 1,
        )
    print(label, "afstand", round(locations[1] - locations[0], 1))

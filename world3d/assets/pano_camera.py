"""Recovers the camera of references/world-panorama.jpg from landmarks that both illustrations show.
Left: world position (from layout.py, i.e. the map). Right: where the panorama paints the same thing, in its own pixels."""
import numpy as np
from scipy.optimize import least_squares

import layout as L
from common import px2w


def w(px, py, h=0.0):
    x, z = px2w(px, py, h)
    return (float(x), h, float(z))


PAIRS = {
    "boog van Grus": (w(385, 318, 1.6), (393, 291)), "moeras": (w(676, 312, 1.3), (684, 292)), "Koningsboom": (w(880, 466, 1.5), (945, 455)),
    "spar van Uliya": (w(604, 502, 1.6), (616, 518)), "kamp": (w(505, 648, .45), (508, 662)), "krater Telios": (w(1322, 545, L.VOLCANO["h"]), (1313, 545)),
    "onderste meer": (w(1300, 297, 8.0), (1306, 272)), "bovenste meer": (w(1412, 187, 15.0), (1437, 149)), "voet waterval": (w(1277, 374, 2.9), (1296, 358)),
    "riviermonding": (w(222, 656), (212, 686)), "Tualu": (w(152, 842), (144, 842)), "Gletsjer top": (w(371, 166, 19.5), (353, 112)),
    "Gletsjer west": (w(196, 220, 13.5), (207, 180)), "Runevaar": (w(948, 146, 15), (906, 92)), "bocht rivier 1": (w(1238, 438, 2.4), (1262, 408)),
    "bocht rivier 2": (w(1165, 492, 2.0), (1188, 474)), "bocht rivier 3": (w(835, 532, 1.1), (845, 545)), "bocht rivier 4": (w(688, 566, .7), (680, 560)),
}


def project(c, P):
    x, y, z, pitch, yaw, f = c
    d = np.asarray(P, float) - (x, y, z)
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    r = d[:, 0] * cy + d[:, 2] * sy                 # yaw > 0 looks to the east
    fwd = d[:, 0] * sy - d[:, 2] * cy
    depth, up = fwd * cp - d[:, 1] * sp, fwd * sp + d[:, 1] * cp
    return np.stack([768 + f * r / depth, 512 - f * up / depth], 1)


if __name__ == "__main__":
    P = np.array([a for a, _ in PAIRS.values()])
    Q = np.array([b for _, b in PAIRS.values()], float)
    f0 = 512 / np.tan(np.radians(17.5))
    s = least_squares(lambda c: (project(c, P) - Q).ravel(), (0, 100, 128, np.radians(38), 0, f0), x_scale=(10, 10, 10, .1, .1, 200), loss="soft_l1", f_scale=12)
    c = s.x
    print("pos %.1f %.1f %.1f pitch %.2f yaw %.2f vfov %.2f" % (*c[:3], *np.degrees(c[3:5]), 2 * np.degrees(np.arctan(512 / c[5]))))
    e = np.linalg.norm(project(c, P) - Q, axis=1)
    for k, v, q in zip(PAIRS, e, project(c, P) - Q):
        print(f"{k:18s} {v:6.1f} px  {q.round(0)}")
    print("median %.1f px  max %.1f px of 1536" % (np.median(e), e.max()))

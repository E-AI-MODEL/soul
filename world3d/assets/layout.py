"""What the map shows and where, in map pixels. Read off references/world-map.jpg by eye on a pixel grid;
the south-east coast, which the map leaves as blank parchment, follows references/world-panorama.jpg."""
import numpy as np

from common import catmull, px2w

COAST_PX = [(-260, 120), (-120, 190), (-40, 262), (15, 302), (65, 322), (95, 330), (115, 350), (146, 356), (165, 367), (158, 376), (120, 382), (107, 390), (130, 397), (172, 402), (212, 412), (195, 428), (155, 440), (120, 452),
            (115, 460), (140, 467), (180, 475), (200, 487), (190, 497), (150, 507), (122, 517), (132, 527), (170, 537), (197, 552), (185, 567), (155, 577), (148, 590), (165, 602), (200, 615), (222, 632), (230, 647), (234, 657), (230, 670), (245, 682), (280, 695),
            (320, 705), (360, 725), (400, 745), (450, 762), (505, 775), (565, 795), (625, 812), (675, 830), (720, 850), (790, 884), (880, 912), (1000, 936), (1120, 952), (1235, 926), (1330, 880), (1440, 852), (1560, 838), (1720, 800), (1900, 700)]


def line(px, h=0.0, n=10):
    x, z = px2w(*np.array(px, float).T, h)
    return catmull(np.stack([x, z], 1), n)


coast = line(COAST_PX)

# lake level of the camp pool, and the camp's own origin: the pool centre
POOL_H = 0.45
CAMP = np.array(px2w(474, 656, POOL_H))

LAKE_HI = {"px": (1412, 187), "h": 15.0, "r": (5.2, 3.6)}
LAKE_LO = {"px": (1300, 297), "h": 8.0, "r": (9.6, 5.8)}
for _l in (LAKE_HI, LAKE_LO):
    _l["c"] = np.array(px2w(*_l["px"], _l["h"]))

# the river: (px, py, surface height)
STREAM_HI = [(1421, 200, 15.0), (1411, 218, 14.6), (1390, 234, 14.1), (1365, 247, 13.6), (1352, 252, 13.2)]
RIVER = [(1277, 374, 2.9), (1258, 381, 2.85), (1216, 394, 2.7), (1202, 408, 2.6), (1228, 424, 2.5), (1238, 438, 2.4), (1216, 452, 2.3), (1180, 462, 2.2),
         (1188, 480, 2.1), (1165, 492, 2.0), (1110, 488, 1.9), (1062, 492, 1.8), (1040, 514, 1.65), (1000, 524, 1.5), (945, 520, 1.4),
         (900, 531, 1.3), (862, 521, 1.2), (835, 532, 1.1), (800, 548, 1.0), (752, 540, .9), (712, 547, .8), (688, 566, .7), (694, 590, .62), (668, 608, .56),
         (620, 620, .5), (586, 640, .47), (560, 656, .45), (500, 664, .45), (430, 661, .42), (365, 650, .32), (305, 639, .2), (255, 644, .08), (236, 656, .01), (214, 667, .0), (190, 680, -.03), (168, 692, -.08)]


def river3(pts, n=8):
    p = np.array(pts, float)
    x, z = px2w(p[:, 0], p[:, 1], p[:, 2])
    return catmull(np.stack([x, p[:, 2], z], 1), n)


# Mountains exactly as drawn: (px, summit py, foot py, half width in px, height of the ground they stand on).
# terrain.py solves height and depth from these through the map's own camera.
GLACIER = [(295, 173, 266, 92, 1.5), (362, 164, 254, 84, 1.5), (197, 217, 290, 84, 1.8), (313, 206, 272, 58, 1.5), (190, 252, 302, 62, 1.8), (245, 200, 262, 46, 1.5), (420, 196, 254, 62, 1.4),
           (478, 220, 256, 56, 1.3), (110, 276, 306, 42, 1.6), (150, 246, 292, 50, 1.6), (344, 236, 278, 44, 1.4), (262, 242, 288, 40, 1.4), (520, 236, 256, 40, 1.2)]
BERG = [(1369, 86, 176, 76, 12), (1313, 108, 178, 48, 11), (1428, 118, 174, 44, 12), (1478, 140, 196, 48, 12), (1400, 104, 172, 40, 12), (1317, 139, 202, 56, 9), (1350, 142, 176, 34, 12), (1262, 150, 196, 40, 6),
        (1195, 165, 232, 50, 3), (1235, 172, 222, 34, 5), (1216, 200, 254, 42, 4.5), (1165, 230, 292, 44, 2.5), (1137, 231, 292, 34, 2.0), (1172, 262, 306, 32, 4), (1105, 249, 290, 36, 1.5), (1072, 268, 296, 32, 1.3),
        (1192, 278, 312, 24, 6), (1183, 300, 340, 38, 3), (1485, 172, 222, 32, 13), (1458, 200, 268, 46, 11), (1447, 245, 318, 58, 8), (1482, 275, 338, 46, 7), (1435, 285, 342, 44, 6), (1422, 316, 380, 54, 4),
        (1337, 344, 388, 42, 3), (1378, 336, 374, 36, 4), (1508, 240, 310, 48, 9), (1535, 196, 290, 56, 11), (1560, 300, 390, 60, 5), (1605, 130, 270, 80, 11), (1660, 220, 350, 90, 8), (1172, 125, 166, 52, 1.2), (1135, 146, 176, 44, 1.2), (1262, 116, 156, 46, 3)]
TERRACES = [(8.2, [(1168, 292), (1196, 262), (1300, 246), (1420, 262), (1470, 310), (1440, 344), (1372, 338), (1318, 326), (1290, 322), (1250, 322), (1200, 318)], 2.2), (4.4, [(1120, 250), (1240, 180), (1400, 120), (1640, 90), (1640, 380), (1400, 380), (1340, 350)], 7.0), (15.1, [(1330, 176), (1380, 130), (1480, 130), (1640, 120), (1640, 240), (1500, 226), (1432, 224), (1376, 218)], 3.4)]
# Runevaar: (px, top py, foot py, half width of the foot, half width of the top)
MESAS = [(905, 133, 206, 150, 42), (836, 136, 210, 140, 24), (1018, 155, 226, 118, 23), (955, 143, 206, 90, 16), (742, 176, 206, 76, 10), (880, 150, 212, 120, 40)]
VOLCANO = {"px": (1318, 545), "foot": 662, "hw": 238, "h": 9.4}
VOLCANO["c"] = np.array(px2w(*VOLCANO["px"], VOLCANO["h"]))   # terrain.py solves h; keep the two in step
ISLAND = {"c": np.array(px2w(146, 840, 0)), "r": 6.0}
SWAMP = np.array(px2w(676, 312, 1.3))
ARCH = np.array(px2w(385, 318, 1.6))
KING = np.array(px2w(880, 466, 1.5))
# where the night illustration of the Vlaktes van Borealis is seen from: south-east of the Koningsboom, looking just west of north over the plain
# that carries the name on the map, so the tree stands at the left edge as painted; and the low mound at its foot
_h = np.radians(-7.0); _b = _h - np.radians(33.0)
PLAIN = {"head": float(_h), "eye": KING - 9.6 * np.array([np.sin(_b), -np.cos(_b)]), "tall": (-.5, -.2)}
_F, _R = np.array([np.sin(_h), -np.cos(_h)]), np.array([np.cos(_h), np.sin(_h)])
MOUND = {"c": PLAIN["eye"] + _F * 6.75 + _R * -4.85, "r": (1.12, .70), "h": .56}
# where the sunset over Tualu is seen from: the beach of the mainland across from the island, under the palm that the map draws there
SHORE = {"head": float(np.radians(196.0)), "eye": np.array([-39.23, 23.01])}
SPRUCE = np.array(px2w(604, 502, 1.6))
WHALE = np.array(px2w(390, 872, 0))

# the last stretch of the camera journey, from the pool's middle (see src/camera.ts): nothing may grow here
APPROACH = [(-43, 14), (-28, 6.2), (-20.5, -.5), (-14, -.9), (-9.6, 1.0), (-6.9, 3.4), (-5.1, 4.8)]


def on_shore(x, z):
    """the sand in front of the reader on the beach: nothing of the wood's undergrowth may stand there"""
    h = SHORE["head"]; a, b = x - SHORE["eye"][0], z - SHORE["eye"][1]; d = a * np.sin(h) - b * np.cos(h); return (d > -2.8) & (d < 9) & (np.abs(a * np.cos(h) + b * np.sin(h)) < 1.5 + .87 * np.maximum(d, 0))

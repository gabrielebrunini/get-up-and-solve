"""The four figures on the cover and title page, traced from art/cover_template.png.

The picture's black lines become one vector path, so they stay sharp at any size. For the color cover each enclosed
area is also traced and filled; SEEDS names a pixel inside each area that takes a color.
"""
import os
from functools import lru_cache
import cv2
import numpy as np

SOURCE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "cover_template.png")
UP = 4                              # traced at four times the picture's size for smooth curves
FLOOR = 898.0                       # middle of the ground line, in picture pixels
LEFT, RIGHT, TOP = 6.0, 1696.0, 42.0
FLOOR_WIDTH = 4.0
INK = "#1d1b1a"

SEEDS = {
    "skin1": [(236, 462), (283, 547), (288, 573), (291, 852), (311, 842)],
    "skin2": [(747, 360), (719, 498), (901, 541), (675, 849), (713, 837)],
    "skin2_far": [(763, 487)],
    "skin3": [(1039, 276), (1090, 67), (968, 55), (1083, 70), (1089, 268), (1066, 696)],
    "skin3_far": [(1098, 177), (1077, 825)],
    "skin4": [(1496, 283), (1388, 431), (1297, 849), (1329, 832), (1581, 853), (1663, 851)],
    "skin4_far": [(1532, 467), (1629, 538)],
    "hair1": [(244, 404)],
    "hair2": [(720, 308)],
    "hair3": [(1066, 212), (1063, 274)],
    "hair4": [(1468, 231)],
    "sweater": [(126, 611)],
    "jeans": [(176, 679)],
    "jeans_far": [(316, 791)],
    "phone": [(329, 528)],
    "teal": [(659, 535)],
    "navy": [(650, 627)],
    "navy_far": [(694, 604)],
    "mustard": [(1082, 391)],
    "shorts": [(1076, 559)],
    "tee": [(1457, 500)],
    "tee_far": [(1520, 413)],
    "trousers": [(1475, 595)],
    "chair": [(72, 755), (207, 721), (93, 739), (212, 736), (80, 821), (486, 731), (501, 721), (507, 739), (624, 737), (493, 821)],
    "white": [(1069, 848), (1089, 840)],  # figure 3 socks only; 1, 2 and 4 are barefoot above the shoe
    "shoe": [(310, 873), (324, 852), (694, 871), (723, 856), (1129, 871), (1064, 872), (1339, 858), (1605, 861)],
    "sole": [(370, 880), (661, 886), (759, 882), (1036, 888), (1136, 882), (1300, 854), (1586, 889), (275, 889)],
}


@lru_cache(maxsize=1)
def _picture():
    gray = cv2.imread(SOURCE, cv2.IMREAD_GRAYSCALE)
    big = cv2.resize(gray, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    line = (cv2.GaussianBlur(big, (0, 0), 1.6) < 160).astype(np.uint8)
    return line, cv2.connectedComponents(1 - line, connectivity=4)[1]


def _path(mask, origin=(0, 0)):
    """Outline of a mask as SVG path data in picture pixels; fill it with the even-odd rule."""
    contours, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in contours:
        pts = cv2.approxPolyDP(c, 1.2, True)[:, 0, :]
        if len(pts) > 2:
            out.append("M" + "L".join(f"{(x + origin[0] + .5) / UP:.1f} {(y + origin[1] + .5) / UP:.1f}" for x, y in pts) + "Z")
    return "".join(out)


@lru_cache(maxsize=1)
def lines():
    return _path(_picture()[0])


@lru_cache(maxsize=None)
def area(x, y):
    """The enclosed area around one pixel, grown a little so its edge hides under the black line."""
    line, labels = _picture()
    n = labels[y * UP, x * UP]
    assert n and not line[y * UP, x * UP], f"no open area at {x}, {y}"
    ys, xs = np.nonzero(labels == n)
    pad = 3 * UP
    x0, y0 = max(xs.min() - pad, 0), max(ys.min() - pad, 0)
    mask = (labels[y0:ys.max() + pad, x0:xs.max() + pad] == n).astype(np.uint8)
    return _path(cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * UP + 1, 2 * UP + 1))), (x0, y0))


def drawing(left, floor, width, colors=None, ink=INK):
    """SVG group of the four figures, `width` wide from `left`, standing on `floor`. Without colors, lines only."""
    k = width / (RIGHT - LEFT)
    fills = "".join(f'<path d="{area(x, y)}" fill="{colors[name]}" fill-rule="evenodd"/>' for name, seeds in SEEDS.items() for x, y in seeds) if colors else ""
    return (f'<g transform="translate({left - LEFT * k:.3f} {floor - FLOOR * k:.3f}) scale({k:.5f})">'
            f'{fills}<path d="{lines()}" fill="{ink}" fill-rule="evenodd"/></g>')


def floor_weight(width):
    """Thickness of the ground line when the drawing is `width` wide, for carrying it on past the figures."""
    return FLOOR_WIDTH * width / (RIGHT - LEFT)

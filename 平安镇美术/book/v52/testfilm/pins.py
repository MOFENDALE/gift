"""Registration notes in the four 800-square layout spaces. Anatomical near side first."""

import numpy as np
from scipy.interpolate import RBFInterpolator

# Horn tip, socket, upper ears, mirror, eye centres, brow lift, nose,
# whisker roots and ends, jaw corners, tongue, beard and coin.
pin = {
    "01": [
        (524, 58),
        (471, 145),
        (256, 87),
        (650, 64),
        (525, 217),
        (405, 300),
        (628, 282),
        (362, 173),
        (646, 153),
        (545, 333),
        (453, 375),
        (657, 364),
        (293, 398),
        (725, 380),
        (439, 455),
        (613, 436),
        (532, 455),
        (546, 612),
        (272, 329),
    ],
    "front": [
        (439, 73),
        (409, 160),
        (223, 95),
        (590, 84),
        (418, 225),
        (310, 302),
        (528, 301),
        (305, 174),
        (534, 173),
        (416, 349),
        (332, 367),
        (504, 367),
        (204, 395),
        (629, 395),
        (333, 450),
        (499, 450),
        (416, 455),
        (417, 607),
        (217, 326),
    ],
    "05": [
        (347, 195),
        (402, 219),
        (493, 126),
        (296, 237),
        (390, 298),
        (471, 317),
        (364, 359),
        (482, 212),
        (336, 291),
        (405, 378),
        (489, 372),
        (365, 408),
        (584, 338),
        (352, 423),
        (511, 404),
        (434, 446),
        (469, 425),
        (515, 501),
        (571, 268),
    ],
    "06": [
        (569, 199),
        (526, 246),
        (431, 159),
        (615, 245),
        (539, 286),
        (464, 317),
        (569, 348),
        (455, 221),
        (596, 282),
        (525, 348),
        (466, 357),
        (553, 385),
        (378, 343),
        (583, 405),
        (438, 393),
        (515, 426),
        (473, 418),
        (474, 472),
        (383, 279),
    ],
}


def plane(n, heads):
    (x, y), s, angle, *_ = heads[n]
    rot = np.deg2rad(angle)
    c, t = np.cos(rot), np.sin(rot)
    return (np.array(pin[n]) - [x, y]) @ [[c, -t], [t, c]] * s


def register(n, w, f, heads, key):
    side = 1 if w >= 0 else -1
    flat = plane("front", heads)
    if side < 0:
        flat[:, 0] *= -1
        flat[0, 0] *= -1
    # Work in the projected plane. These are anatomical stations, not frame blends.
    lead = plane("01", heads) * [side, 1]
    h = np.clip(abs(w), 0, 1)
    target = flat + h * (lead - flat)
    target[:, 1] += np.sin(h * np.pi) * np.array(
        [1, -3, -5, 6, 1, 1, 1, -1, -1, 4, 4, 3, 4, 4, 4, 4, 4, 4, 3]
    )
    for k, wgt in [
        ("05", key(f, (0, 0), (56, 0), (71, 1), (86, 1), (94, 0))[0]),
        ("06", key(f, (0, 0), (95, 0), (101, 1), (105, 1), (116, 0))[0]),
    ]:
        if wgt > 0 and ((k == "05") == (side < 0)):
            target += (plane(k, heads) - lead) * wgt * 0.65
    flip = n == "01" and side < 0
    if n == "front" and side < 0:
        # Far/near exchange as the muzzle crosses centre.
        target = target[
            [0, 1, 3, 2, 4, 6, 5, 8, 7, 9, 11, 10, 13, 12, 15, 14, 16, 17, 18]
        ]
        target[-1] = plane("front", heads)[-1]
    if flip:
        target[:, 0] *= -1
    natural = plane(n, heads)
    if np.max(np.abs(target - natural)) < 0.05:
        return None
    (x, y), s, angle, *_ = heads[n]
    c, t = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
    ctrl = target @ [[c, t], [-t, c]] / s + [x, y]
    anchor = np.array([[x, y] for x in (25, 780) for y in (10, 665)])
    pts = np.vstack((ctrl, anchor))
    kernel = RBFInterpolator(pts, np.vstack([pin[n], anchor]) - pts, smoothing=1200)
    yy, xx = np.mgrid[:805:7, :805:7]
    return np.float32(
        kernel(np.column_stack((xx.ravel(), yy.ravel()))).reshape(xx.shape + (2,))
    )

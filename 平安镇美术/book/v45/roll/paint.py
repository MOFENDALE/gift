"""Inverse ink mapping in the local units of the belly-up drawing."""

import os
import sys
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import cv2 as cv
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "v44"))
from face import face
from plates import HEAD
from score import at, beat

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)


def rotate(points, deg):
    a = np.deg2rad(deg)
    c, s = np.cos(a), np.sin(a)
    return np.asarray(points) @ [[c, s], [-s, c]]


def inverse(src, dst, query):
    # Thin plate displacement on a sparse grid, with an affine tail. One solve
    # per part: the far elbow never drags the face or the front paw with it.
    dst = np.asarray(dst) / 128.0

    def radial(x):
        anchors = dst.astype(x.dtype, copy=False)
        r = (x[..., 0, None] - anchors[:, 0]) ** 2 + (
            x[..., 1, None] - anchors[:, 1]
        ) ** 2
        return r * np.log(r + 1.0e-10)

    a = np.column_stack((dst, np.ones(len(dst))))
    k = radial(dst) + np.eye(len(dst)) * 0.0002
    w = np.linalg.solve(
        np.block([[k, a], [a.T, np.zeros((3, 3))]]), np.vstack((src, np.zeros((3, 2))))
    )
    q = query / 128
    return (radial(q) @ w[:-3].astype("f") + q @ w[-3:-1] + w[-1]).astype("f")


class Sheet:
    def __init__(self, width):
        self.s = width / 1920 * 1.54
        self.origin = np.array((width / 2, width * 0.454)) - self.s * np.array(
            (441, 700)
        )
        self.rgb = np.full((width * 9 // 16, width, 3), (255, 249, 239), np.uint8)

    def shade(self, x, y, rx, ry, amount):
        s = self.s
        cx, cy = self.origin + s * np.array((x, y))
        h, w = self.rgb.shape[:2]
        x0, y0 = max(0, int(cx - s * rx)), max(0, int(cy - s * ry))
        x1, y1 = min(w, int(cx + s * rx) + 2), min(h, int(cy + s * ry) + 2)
        v, u = np.ogrid[y0:y1, x0:x1]
        mask = (
            np.maximum(1 - ((u - cx) / (s * rx)) ** 2 - ((v - cy) / (s * ry)) ** 2, 0)
            ** 3
            * amount
        )
        r = self.rgb[y0:y1, x0:x1]
        r[:] = np.rint(r * (1 - mask[..., None] * [0.51, 0.8, 0.92]))

    def paint(self, rgb, alpha, source, target, offset=(0, 0), pad=35, depth=0.0):
        dst = self.origin + np.asarray(target) * self.s
        src = np.asarray(source) - offset
        h, w = self.rgb.shape[:2]
        l, t = np.maximum(0, np.floor(dst.min(0) - pad * self.s)).astype(int)
        r, b = np.minimum((w, h), np.ceil(dst.max(0) + pad * self.s)).astype(int)
        # Centre samples as in v44. The guard samples avoid clamping along
        # the cut boundary when a silhouette touches its bounding box.
        nx, ny = max(10, (r - l) // 5), max(10, (b - t) // 5)
        uv = np.empty((ny, nx, 2), np.float32)
        uv[:, :, 0] = l - 0.5 + (0.5 + np.arange(nx)) * (r - l) / nx
        uv[:, :, 1] = (t - 0.5 + (0.5 + np.arange(ny)) * (b - t) / ny)[:, None]
        uv = cv.resize(
            inverse(src, dst, uv), (r - l, b - t), interpolation=cv.INTER_LINEAR
        )
        im = cv.remap(rgb, uv, None, cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
        m = cv.remap(alpha, uv, None, cv.INTER_LINEAR).astype("f") / 255
        zone = self.rgb[t:b, l:r]
        if depth:
            shade = cv.GaussianBlur(m, (0, 0), max(0.9, 4.5 * self.s)) * depth
            shade *= zone[:, :, 2] < 222
            zone[:] = cv.blendLinear(
                np.full_like(zone, [55, 7, 7]), zone, shade, 1 - shade
            )
        cv.blendLinear(im, zone, m, 1 - m, dst=zone)

    def layer(self, art, source, target, **kw):
        im, alpha, offset = art
        self.paint(im, alpha, source, target, offset, **kw)


def read(name):
    im = Image.open(HERE / "parts" / (name + ".png"))
    offset = tuple(map(int, im.info["origin"].split()))
    a = np.asarray(im)
    return a[:, :, :3].copy(), a[:, :, 3].copy(), offset


def head(sheet, f):
    cx, tilt, smile = at(
        f,
        (0, 659, 60, 0.21),
        (16, 658, 60, 0.24),
        (32, 659, 49, 0.27),
        (39, 661, 46, 0.29),
        (48, 668, 56, 0.42),
        (57, 676, 77, 0.63),
        (65, 675, 91, 0.78),
        (73, 673, 94, 0.87),
        (88, 672, 84, 0.79),
        (105, 672, 85, 0.78),
        (124, 669, 80, 0.65),
        (150, 671, 83, 0.75),
        (164, 671, 83, 0.72),
    )
    wink = (
        beat(f, 40, 46, 54, 64)
        + beat(f, 88, 96, 105, 116)
        + 0.22 * beat(f, 129, 145, 150, 172)
    )
    gaze = at(
        f,
        (0, -4, 2),
        (14, -4, 2),
        (21, -8, -5),
        (32, -8, -5),
        (65, -5, -2),
        (119, -5, -2),
        (124, -9, 4),
        (164, -8, 4),
    )
    art = np.asarray(face(smile, wink, *gaze))
    src = np.array(
        [
            (354, 265),
            (411, 136),
            (465, 388),
            (770, 154),
            (834, 94),
            (1035, 92),
            (1118, 246),
            (419, 519),
            (643, 479),
            (825, 363),
            (1008, 452),
            (871, 524),
            (506, 667),
            (1145, 632),
            (829, 779),
            (1078, 778),
            (696, 846),
            (879, 991),
        ],
        float,
    )
    xy = src - [765, 515]
    # Lead with the brow; the chin and beard catch up after the crown.
    turn = beat(f, 18, 47, 59, 80)
    wobble = (
        beat(f, 10, 15, 16, 21)
        - 0.33 * beat(f, 19, 23, 23, 30)
        + beat(f, 118, 121, 122, 128)
    )
    xy[[0, 1], 0] -= [20 * wobble, 54 * wobble]
    xy[1, 1] += 30 * wobble
    xy[5] += np.array([-24, 28]) * (beat(f, 16, 19, 20, 26) + beat(f, 63, 72, 78, 93))
    xy[7:12, 0] -= np.array([9, 19, 22, 17, 35]) * turn
    xy[3:5, 0] -= 29 * turn
    xy[17, 0] += 32 * beat(f, 47, 60, 62, 72) - 19 * beat(f, 72, 77, 79, 89)
    xy[17, 1] -= 90 * (1 - smile)
    xy[14, 1] -= 50 * (1 - smile)
    xy = rotate(xy, tilt) * 0.515
    y = at(
        f,
        (0, 499),
        (16, 498),
        (32, 483),
        (41, 469),
        (56, 481),
        (65, 493),
        (74, 496),
        (90, 491),
        (125, 489),
        (164, 491),
    )
    # Lower ear folds against the floor whilst the cheek rolls over it.
    xy[5, 1] -= max(0, xy[5, 1] + y - 670)
    sheet.paint(art, HEAD, src, xy + [cx, y], pad=70, depth=0.36)

"""One material coordinate for each line of the front and three-quarter drawings."""

from copy import copy
from functools import lru_cache

import cv2 as cv
import head56
import numpy as np
from head55 import clamp, eyes
from ink61 import MARKS
from scipy.interpolate import RBFInterpolator
from turn61 import mix, smooth

# Projection samples are lookup grids in drawing space, independent of frame rate.
# Interpolating the displacement (rather than two complete poses) keeps both
# endpoints exact. The same field drives both sides of each stroke.
STEPS = 16
GRID = 4


def bite(p):
    """Unscaled world coordinates. Reflect the socket before applying world roll."""
    x, _, w, roll = p.face[:4]
    if w >= 0:
        return head56.bite(p)
    q = copy(p)
    q.face = np.array(p.face, dtype=float)
    q.face[2:4] = -w, -roll
    a, b = head56.bite(q)
    return 2 * x - a, b


def _left_marks():
    # The front drawing stays upright. Retarget the opposite eye sockets,
    # ear coins and horn rings to the left-facing three-quarter material.
    marks = MARKS.copy()
    marks[:, 2] = 950 - marks[:, 2]
    marks[:, 0] = 834 - marks[:, 0]
    # fmt: off
    marks[:24, :2] = [  # outer arcs of the three rings
        (400,80),(421,68),(444,68),(441,87),(402,97),(420,105),
        (444,91),(443,111),(438,123),(400,98),(387,114),(418,118),
        (448,110),(382,110),(433,136),(387,137),(458,130),(460,148),
        (440,166),(414,172),(371,160),(363,137),(463,147),(355,148),
    ]
    marks[39:78, :2] = [  # near ear, coin, receding ear and cheek
        (590,80),(625,146),(633,139),(614,171),(595,114),(629,203),
        (606,235),(578,161),(560,111),(535,114),(499,159),(604,209),
        (635,310),(630,289),(631,336),(616,352),(607,358),(618,281),
        (601,273),(602,309),(596,351),
        (226,92),(219,128),(199,164),(190,157),(198,209),(228,237),
        (269,124),(290,119),(324,157),(237,173),(236,196),(227,218),
        (228,253),(231,269),(231,316),(232,339),(234,355),(221,361),
    ]
    marks[78:111, :2] = [  # near brow, lashes, iris and highlights
        (553,168),(583,179),(606,221),(604,242),(581,245),(565,261),
        (548,240),(519,250),(509,265),(499,273),(491,297),(488,214),
        (469,274),(587,299),(577,297),(572,329),(553,343),(526,345),
        (501,326),(492,307),(567,301),(557,276),(531,259),(494,313),
        (532,340),(553,283),(546,289),(524,284.3),(516,316),(547,310),
        (602,316),(548,361),(502,343),
    ]
    marks[111:150, :2] = [  # far eye
        (292,171),(371,275),(360,222),(240,249),(283,245),(305,248),
        (334,269),(316,256),(290,244),(293,252),(254,257),(259,268),
        (255,278),(252,299),(261,299),(258,325),(283,345),(308,346),
        (330,334),(349,308),(346,285),(274,305),(282,279),(312,261),
        (330,266),(290,283),(319,275),(325,288),(300,287),(293,314),
        (332,288),(317,288),(325,280),(325,296),(330,316),(311,342),
        (281,362),(252,355),(232,316),
    ]
    marks[150:161, :2] = [
        (490,300),(464,276),(441,300),(464,324),(468,297),(456,305),
        (397,301),(375,277),(350,301),(374,325),(376,300),
    ]
    marks[171:180, :2] = [
        (482,348),(509,362),(476,335),(505,375),(469,367),
        (348,350),(324,361),(359,336),(337,377),
    ]
    marks[198:213, :2] = [
        (618,426),(596,446),(580,450),(550,454),(512,446),(490,433),
        (452,420),(418,404),(386,418),(349,434),(320,446),(295,452),
        (277,449),(250,445),(228,436),
    ]
    marks[213:233, :2] = [
        (486,432),(478,450),(464,464),(441,470),(414,472),(390,469),
        (370,461),(359,450),(352,433),(442,480),(414,484),(385,481),
        (493,461),(471,482),(443,490),(413,492),(383,487),(358,478),
        (344,464),(332,438),
    ]
    return np.vstack((marks, np.float64([
        (418,230,425,220),(418,201,426,191),(420,183,423,172),
        (599,175,661,164),(576,184,632,178),(599,218,653,216),
        (558,170,619,164),(601,244,652,236),(606,301,641,304),
        (620,317,667,322),(615,343,674,353),(633,324,700,326),
        (618,287,680,285),(610,357,652,370),(593,355,643,355),
        (254,185,277,154),(264,183,295,151),(271,174,307,139),
        (220,220,250,214),(214,240,246,226),(239,284,267,267),
        (275,260,299,240),(297,253,315,230),(254,317,274,307),
        (271,339,301,323),(243,345,261,329),(243,369,267,354),
        (297,382,315,366),(301,373,324,359),
        (533,284,540,285),(518,276,536,276),(524,275,527,275),(524,293,527,294),
        (612,317,659,317),(611,332,659,332),(609,278,659,262),
        (282,288,299,263),(316,291,322,272),(312,306,322,293),
    ])))
    # fmt: on


@lru_cache(1)
def _frontal():
    return eyes.expression("front", 0, 0, 0)


@lru_cache(2 * (STEPS + 1))
def relief(step, left=False):
    marks = _left_marks() if left else MARKS
    front = marks[:, :2] + (58, 0)
    change = marks[:, 2:] - front
    path = front + (step / STEPS) * change
    # Give each iris highlight, lip seam and enamel boss a hard target.
    x, y = marks.T[:2]
    iris = (
        np.isin(x, [300, 325, 524, 546, 293, 330, 516, 517, 532])
        & (y > 270)
        & (y < 325)
    )
    stiffness = np.where(
        iris, 0.1, np.where((y > 420) & (y < 504) & (x >= 344) & (x <= 494), 12, 42)
    )
    if left:
        stiffness *= np.where(y < 172, 0.92, 0.33)
    field = RBFInterpolator(path, change, smoothing=stiffness)
    v, u = np.mgrid[0:740:GRID, 0:844:GRID]
    flow = np.float32(field(np.c_[u.flatten(), v.flatten()]).reshape(*v.shape, 2))
    return flow


def uv(u, v, w, jaw, ear):
    """Project once, using a common moving hinge under the two upper whiskers."""
    left = w < 0
    h = abs(w)
    top = 400 + 2 * h
    j = np.clip((u - (475 + w * 75)) / (117 - h * 3), -1, 1)
    top += (42 - 7 * h) * abs(j) ** (1.50 + 0.05 * h) - 12 * w * j
    lower = 485 - 9 * w * j
    lift = np.clip((v - top) / np.maximum(11, lower - top - 45 * (1 - jaw)), 0, 1)
    y = v + (1 - jaw) * 53 * lift * (1 - 0.24 * j * j)
    y -= np.sin(h * np.pi) * np.clip((v - 250) / 46, 0, 1) * 3
    sway = np.clip((228 - v) / 133, 0, 1) * np.clip((abs(u - 475) - 87) / 77, 0, 1)
    x = u + ear * sway * (475 - u) / 205
    y += ear * sway
    k = h * STEPS
    i = min(int(k), STEPS - 1)
    d = cv.addWeighted(relief(i, left), 1 - (k - i), relief(i + 1, left), k - i, 0)
    return x, y, d


def rim(first, last, weight):
    # Subpixel alpha on the outline. The normals need a continuous distance
    # field at the tufts. Only the sample coordinates move, never blur the ink.
    def distance(a):
        matte = np.uint8(a[:, :, 3] > 127)
        return (
            cv.distanceTransform(matte, cv.DIST_L2, 5)
            - cv.distanceTransform(1 - matte, cv.DIST_L2, 5)
            + np.float32(a[:, :, 3]) / 255
            - 0.5
            - (matte.astype("f") * 2 - 1)
        )

    def normals(z):
        return cv.Sobel(z, cv.CV_32F, 1, 0, scale=0.125), cv.Sobel(
            z, cv.CV_32F, 0, 1, scale=0.125
        )

    a, b = distance(first), distance(last)
    goal = a + weight * (b - a)
    du, dv = normals(cv.GaussianBlur(goal, (0, 0), 2.3))
    shift = cv.GaussianBlur(b - a, (0, 0), 1.32) * (1 - smooth(abs(goal), 4, 21))
    shift /= np.maximum(0.56, cv.magnitude(du, dv))
    yy, xx = np.indices(a.shape, dtype="f")

    def sample(image, s):
        return cv.remap(
            image, xx + du * shift * s, yy + dv * shift * s, cv.INTER_LINEAR
        )

    out = mix(sample(first, weight), sample(last, weight - 1), weight)
    # One outside line shared by the two fur contours. Do not double the
    # under-chin tufts or turn the receding ear ornament translucent.
    e = np.abs(goal) < 3.5
    h = goal[e]
    a = np.clip(h + 0.5, 0, 1)[:, None]
    w = weight[e, None]
    k = 4 * w * (1 - w)
    solid = out[e].astype("f")
    edge = np.float32([94, 24, 22, 255]) * a
    edge += smooth(h, 0.9, 3.4)[:, None] * (solid - edge)
    out[e] = np.uint8(solid + k * (edge - solid) + 0.5)
    return out


def project(img, p):
    x, y, w, angle, gx, gy, jaw = map(float, p.face)
    grip = getattr(p, "grip", 0)
    jaw += (0.17 - jaw) * grip
    ratio = img.shape[1] / 1280
    x0, y0 = np.maximum((0, 0), np.int32([(x - 390) * ratio, (y - 360) * ratio]))
    x1, y1 = np.minimum(
        img.shape[1::-1], np.int32([(x + 390) * ratio, (y + 375) * ratio])
    )
    width, height = x1 - x0, y1 - y0
    if min(height, width) <= 0:
        return None
    a, b = np.meshgrid(
        (np.arange(1, width + 3, 3, dtype="f") + float(x0)) / ratio - x,
        (np.arange(1, height + 3, 3, dtype="f") + float(y0)) / ratio - y,
    )
    c, s = np.float32(
        [np.cos(np.radians(angle)) / 0.86, np.sin(np.radians(angle)) / 0.86]
    )
    u, v = 475 + a * c + b * s, 325 + b * c - a * s
    U, V, field = uv(u, v, w, jaw, float(p.ear))
    left = w < 0
    w = abs(w)

    def full(arr):
        return cv.resize(np.float32(arr), (3 * u.shape[1], 3 * u.shape[0]))[
            :height, :width
        ]

    # pupils follow live gaze. Move the correspondence with them.
    def lens(x, y):
        return cv.remap(
            field,
            np.float32(x / GRID),
            np.float32(y / GRID),
            cv.INTER_CUBIC,
            borderMode=cv.BORDER_REPLICATE,
        )

    # one gaze offset for each globe. Only the smaller eye recedes on the turn.
    d = lens(U, V)
    x = U - w * d[:, :, 0] - 58
    right = smooth(x, 390, 473)
    centre = 310 + 219 * right
    far = 1 - right if left else right
    area = (1 - smooth(abs(V + 18 * w * far - 298), 25, 55)) * (
        1 - smooth(abs(x - centre), 28, 47)
    )
    shifted = lens(U - gx * (17 - 2 * w * far), V - gy * (10 - w * far))
    shifted[:, :, 0] -= 2 * gx * far
    shifted[:, :, 1] -= gy * far
    d += area[..., None] * (shifted - d)

    def layer(n, f, off):
        src = eyes.expression(n, -gx if left and n == "01" else gx, gy, float(p.lid))
        xx = U + f * d[:, :, 0] - off
        yy = V + f * d[:, :, 1]
        if n == "front":
            xx += (
                smooth(w, 0.04, 0.53)
                * smooth(834 - xx if left else xx, 594, 637)
                * (1 - smooth(abs(yy - 313), 32, 58))
                * (-61 if left else 47)
            )
        elif left:
            xx = 950 - xx
        m = full(np.stack([xx, yy], axis=2) * 2)
        return cv.remap(src, m, None, cv.INTER_LINEAR)

    token = eyes._mode.set(p.mood)
    try:
        if w <= 0.27:
            ink = layer("front", -w, 58)
        elif w >= 0.67:
            ink = layer("01", 1 - w, 0)
        else:
            front = layer("front", -w, 58)
            side = layer("01", 1 - w, 0)
            depth = smooth(834 - x if left else x, 320, 575)
            phase = 0.38 + 0.14 * depth
            phase += (0.56 - phase) * smooth(V, 361, 435)
            sockets = (1 - smooth(abs(x - centre), 40, 65)) * (
                1 - smooth(abs(V - 285), 50, 70)
            )
            band = 0.11 - 0.069 * sockets
            if left:
                band = 0.020 + 0.006 * sockets
                phase += 0.084 * smooth(x, 495, 622) * (1 - smooth(V, 159, 250))
                phase -= (
                    0.045
                    * smooth(x, 563, 625)
                    * smooth(V, 220, 267)
                    * (1 - smooth(V, 338, 390))
                )
                phase += 0.021 * (smooth(x, 467, 575) - 0.5) * sockets
                phase -= 0.058 * smooth(290 - x, 25, 82) * (1 - smooth(V, 330, 380))
                # 左转时耳尖先于眉根，颊沿稍后。瞳光、睫线和牙弧仍按原窄窗交笔。
                free = (1 - sockets) * (1 - smooth(V, 330, 380))
                phase += free * 0.037 * (smooth(V, 212, 365) - 0.5)
                band += free * (0.088 - band)
                band = np.minimum(band, np.minimum(phase - 0.27, 0.67 - phase))
            weight = full(smooth(w, phase - band, phase + band))
            ink = rim(front, side, weight)
    finally:
        eyes._mode.reset(token)
    if left:
        # The horn is the same red cap in both views. Keep its highlight on the
        # same side while projecting the rings around the fixed base.
        h = V + 10 * w
        lean = np.clip(145 - h, 0, 98) * 0.52 + np.clip(97 - h, 0, 41) * 0.61
        k = U - 475 + w * lean
        sx = 417 + k / (1 + 0.16 * w)
        sy = h + 0.49 * w * (k - 7) * (1 - smooth(h, 92, 151))
        strength = full(
            (1 - smooth(h, 173, 184)) * (1 - smooth(-k, 56, 70) - smooth(k, 70, 85))
        )
        m = full(np.stack([sx, sy], axis=2) * 2)
        cap = cv.remap(_frontal(), m, None, cv.INTER_LINEAR)
        ink = mix(ink, cap, strength)
    return y0, x0, ink


def draw(img, p, plate=None):
    if plate is None:
        plate = project(img, p)
    if plate is None:
        return
    y0, x0, ink = plate
    dst = img[y0 : y0 + ink.shape[0], x0 : x0 + ink.shape[1]]
    dst[:] = np.minimum(
        255, ink[:, :, :3] + dst * np.float32(255 - ink[:, :, 3:]) / 255
    )
    if getattr(p, "grip", 0):
        if p.face[2] < 0:
            # head55.clamp reads signed yaw for the lip slope but its bite()
            # clamps negative yaw to zero. Offset only the clamp's local origin.
            q = copy(p)
            q.face = np.array(p.face, dtype=float)
            q.face[:2] += np.subtract(bite(p), head56.bite(p))
            p = q
        clamp(img, p, p.grip)
    return plate

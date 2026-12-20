"""Fitted ink keys. Coordinates are pixels on front3, reverse2 and master C.

The same nose bridge, split of the whiskers and hinges define all three
drawings. Opening moves the lower plate under the whiskers, not the mask.
"""

import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v47/daily"))
import shots  # isort: skip
import cv2 as cv
import numpy as np
import portrait as old
from face import face
from render import a, ease, turn
from scipy.interpolate import RBFInterpolator

# fmt: off
# Front / nose left / nose right. Mirror, brow sockets, eyes, nose & bells.
BROW=[
(414,227,256,235,835,356),(414,150,289,153,803,229),
(269,219,153,206,582,323),(557,219,417,242,1048,316),
(248,301,142,290,544,477),(295,303,166,303,631,472),(342,306,193,313,712,478),
(486,304,305,320,956,464),(531,301,349,318,1014,453),(577,302,405,318,1077,447),
(259,341,150,329,570,543),(303,350,172,338,641,556),
(522,351,337,371,1004,528),(562,346,387,356,1064,516),
(367,312,199,303,775,473),(461,311,276,314,932,461),
(355,355,184,350,744,564),(474,355,273,374,980,538),
(390,340,193,339,819,532),(436,340,239,347,922,530),
(414,323,220,322,867,493),(414,375,204,377,877,579),
(225,258,128,230,483,394),(603,255,471,241,1118,392),
(230,323,124,313,492,520),(602,321,452,347,1104,497),
(251,187,156,177,531,286),(570,182,451,201,1063,256),
(360,114,278,97,680,163),(450,91,368,128,817,126),
(385,67,284,67,760,86),(429,107,345,91,849,111),
(217,64,126,65,455,80),(620,64,495,67,1161,81)]
# The roots and outer tufts are distinct shapes on each side.
WHISKERS=[
(414,375,204,377,877,579),(383,371,186,369,824,573),
(448,370,231,373,930,568),(325,390,157,380,700,612),
(260,396,132,378,604,639),(222,360,128,340,500,587),
(202,388,96,378,466,637),(220,430,104,419,512,716),
(269,456,145,445,590,746),(310,449,171,441,678,737),
(349,434,187,426,746,709),(382,420,198,426,819,677),
(415,406,210,419,884,645),(460,426,254,439,964,671),
(496,441,309,460,1012,690),(554,454,391,487,1081,698),
(605,431,440,477,1134,674),(634,386,477,426,1164,587),
(608,360,444,390,1115,536),(564,395,397,414,1064,599),
(498,386,305,402,989,579)]
# Hinge pins through the upper corners of the lacquer, then three rings
# (tongue, teeth and jaw). The outer chin is registered separately.
JAW=[
(299,451,169,440,652,748),(323,447,182,436,698,728),
(348,436,201,429,741,711),(415,406,210,419,884,645),
(490,436,316,464,963,670),(512,446,331,471,994,679),
(533,451,373,486,1020,690),
(359,453,211,474,769,739),(384,470,233,484,810,758),
(414,477,256,486,856,760),(446,474,279,483,913,751),
(472,463,302,475,950,729),
(336,463,188,463,720,754),(360,485,206,493,760,781),
(382,493,229,502,804,793),(414,497,254,506,849,795),
(449,495,281,503,907,789),(478,485,308,493,955,770),(501,464,328,478,987,734),
(321,486,179,479,691,793),(361,511,202,511,759,824),
(414,522,256,530,839,835),(467,512,318,524,936,818),(511,485,360,499,1001,779),
(277,500,158,505,642,811),(295,546,178,535,666,847),
(339,565,193,566,710,884),(363,579,223,583,778,921),
(415,614,276,634,878,996),(457,583,323,596,925,930),
(484,566,355,569,976,889),(529,537,388,547,1041,837),(553,486,389,496,1084,766)]
LEFT=[(171,418),(284,405),(389,486),(395,514),(398,533),(391,548),(389,526),(382,555),(361,581),(360,551),(353,567),(336,586),(324,595),(321,579),(303,603),(287,616),(277,638),(252,610),(230,589),(226,582),(226,589),(197,565),(197,574),(177,549),(172,519),(162,532),(157,516),(158,482),(166,467),(167,434)]
RIGHT=[(651,737),(776,639),(976,629),(1055,696),*a.chin]
# fmt: on


def coordinates(keys, side):
    tracks = np.float64(keys).reshape(-1, 3, 2)
    base = tracks[:, 0]
    native = tracks[:, side]
    if side == 1:
        dest = (native - [307, 321]) * [1.02, 0.97] + [0, 320]
    else:
        dest = (native - [739, 488]) * [0.65, 0.61] + [0, 320]
    dest[:, 0] += 414
    return base, native, dest


@lru_cache(None)
def grid(part, side, step):
    # The five-pixel grid is fitted once per key, not once per movie frame.
    keys = JAW if part == "jaw" else BROW + WHISKERS[1:]
    base, native, dest = coordinates(keys, side)
    if part == "jaw":
        # The tuft follows the mandible, but sits back under the near cheek.
        dest[:, 1] -= 20 * ease((base[:, 1] - 514) / 98)
        dest[:, 0] += (12 if side == 2 else -14) * ease((base[:, 1] - 485) / 100)
    else:
        # Keep the original horn as the crown tips. Its base is in the brow.
        high = ease((178 - base[:, 1]) / 50)
        dest[:, 0] = (
            dest[:, 0] * (1 - high) + (base[:, 0] + (65 if side == 2 else -8)) * high
        )
        dest[:, 1] = dest[:, 1] * (1 - high) + base[:, 1] * high
    # Three measured fields meet at the nose seam.
    projected = base + (dest - base) * step / 6
    field = RBFInterpolator(
        projected, np.c_[base, native], smoothing=700 if part == "upper" else 135
    )
    y, x = np.mgrid[-20:682:5, 75:765:5].astype("f")
    return field(np.c_[x.ravel(), y.ravel()]).reshape(*x.shape, 4).astype("f")


def sample(field, x, y):
    return cv.remap(
        field,
        np.float32((x - 75) * 0.2),
        np.float32((y + 20) * 0.2),
        cv.INTER_CUBIC,
        borderMode=cv.BORDER_REPLICATE,
    )


@lru_cache(None)
def plates(side):
    src = old.reverse if side == 1 else a.C
    alpha = a.mask(LEFT if side == 1 else RIGHT, src.shape[:2])
    return src, cv.min(alpha, a.silhouette(src))


@lru_cache(None)
def residual(part, side):
    # Register the ink edges on a single mid-angle exposure. This is never
    # estimated between moving frames: a blink cannot affect the next pose.
    y, x = np.mgrid[-20:682, 75:765].astype("f")
    fx, fy, nx, ny = cv.split(sample(grid(part, side, 3), x, y))

    def grey(src, matte, u, v):
        a = cv.remap(matte, u, v, cv.INTER_LINEAR).astype("f") / 255
        ink = cv.remap(cv.cvtColor(src, cv.COLOR_RGB2GRAY), u, v, cv.INTER_LINEAR)
        return np.uint8(ink * a + 98 * (1 - a))

    look = shots.chase.pose(45 if side == 1 else 36)
    f = grey(old.eyes(look), old.beard[1] if part == "jaw" else old.upper[1], fx, fy)
    n = (
        grey(*plates(side), nx, ny)
        if part == "jaw"
        else grey(oblique(look), mask(side), nx, ny)
    )
    flow = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)

    def offset(first, second):
        v = cv.GaussianBlur(flow.calc(first, second, None), (0, 0), 2.1)
        return np.clip(v, -22, 22) * ease((y - 182) / 52)[..., None]

    return cv.merge((*cv.split(offset(f, n)), *cv.split(offset(n, f))))


def register(x, y, angle, part):
    side = 1 if angle < 0 else 2
    s = min(6.0, abs(angle) * 6)
    k = min(5, int(s))
    field = cv.addWeighted(
        grid(part, side, k), 1 - (s - k), grid(part, side, k + 1), s - k, 0
    )
    t = ease((abs(angle) - 0.254) / 0.324)
    if t == 0 or t == 1:
        return cv.split(sample(field, x, y))
    d = cv.remap(
        residual(part, side), np.float32(x - 75), np.float32(y + 20), cv.INTER_LINEAR
    )
    # Each eye, tooth and brush stroke is sampled only once.
    src = sample(field, x - d[:, :, 0] * t, y - d[:, :, 1] * t)
    dst = sample(field, x - d[:, :, 2] * (1 - t), y - d[:, :, 3] * (1 - t))
    return src[:, :, 0], src[:, :, 1], dst[:, :, 2], dst[:, :, 3]


# The far eye of reverse2 disappears behind the two nose rings, not below them.
def oblique(p):
    if p.yaw > 0:
        return np.asarray(face(1, p.blink, p.gx, p.gy))
    src = old.reverse.copy()
    for cx, cy, rx, ry in [(171, 291, 26, 53), (362, 316, 57, 54)]:
        y, x = np.mgrid[-70:70, -70:70].astype("f")
        i = slice(cy - 70, cy + 70), slice(cx - 70, cx + 70)
        r = x / rx
        edge = ease((1.10 - np.hypot(r, y / ry)) * 9)
        if cx < 200:
            edge *= ease((np.hypot(x + cx - 197, y + cy - 303) - 21) / 3)
            edge *= ease((334 - y - cy + np.minimum(0, -x) * 0.65) / 4)
        v = ease((1.12 - np.hypot((x + 7) / rx, y / ry)) * 4)
        lid = p.blink
        raw = cv.remap(
            src, x + cx - p.gx * 0.47 * v, y + cy - p.gy * 0.5 * v, cv.INTER_CUBIC
        )
        if lid:
            line = ry * (
                (-0.96 + 0.30 * r * r) * (1 - lid) + (0.41 - 0.19 * r * r) * lid
            )
            stop = ry * (1.3 - 1.16 * ease((lid - 0.58) / 0.36))
            fill = np.maximum(ease((line - y + 8) / 3), ease((y - stop) / 3)) * ease(
                lid * 8
            )
            ink = cv.remap(
                old.shut_eye,
                397 + 45 * r,
                np.clip(316 + y - line - 10 * r * r, 236, 338),
                cv.INTER_LINEAR,
            )
            fill = fill.astype("f")
            raw = cv.blendLinear(ink, raw, fill, 1 - fill)
        src[i] = cv.blendLinear(raw, src[i], edge, 1 - edge)
    return src


@lru_cache(None)
def mask(side):
    points = (
        [
            (127, 232),
            (128, 205),
            (135, 206),
            (139, 195),
            (154, 185),
            (154, 180),
            (159, 175),
            (170, 174),
            (165, 165),
            (209, 174),
            (302, 143),
            (409, 183),
            (430, 196),
            (451, 205),
            (437, 212),
            (463, 222),
            (476, 222),
            (470, 235),
            (474, 247),
            (467, 269),
            (465, 291),
            (459, 305),
            (446, 324),
            (450, 348),
            (451, 350),
            (438, 368),
            (450, 374),
            (466, 389),
            (472, 409),
            (467, 420),
            (477, 425),
            (471, 442),
            (463, 456),
            (449, 467),
            (428, 477),
            (440, 477),
            (423, 485),
            (410, 489),
            (389, 490),
            (368, 486),
            (345, 478),
            (328, 467),
            (324, 465),
            (326, 471),
            (310, 463),
            (295, 454),
            (289, 449),
            (275, 449),
            (256, 442),
            (231, 433),
            (210, 421),
            (197, 426),
            (185, 431),
            (186, 425),
            (169, 441),
            (150, 446),
            (132, 444),
            (120, 437),
            (109, 429),
            (99, 417),
            (104, 416),
            (93, 401),
            (86, 375),
            (95, 380),
            (97, 359),
            (110, 344),
            (127, 339),
            (128, 304),
            (140, 277),
        ]
        if side == 1
        else [
            (470, 311),
            (479, 312),
            (506, 299),
            (526, 296),
            (508, 286),
            (533, 277),
            (590, 256),
            (731, 197),
            (940, 223),
            (1059, 219),
            (1045, 245),
            (1076, 250),
            (1074, 267),
            (1094, 275),
            (1105, 302),
            (1125, 286),
            (1134, 362),
            (1096, 427),
            (1128, 445),
            (1133, 492),
            (1109, 527),
            (1158, 557),
            (1154, 583),
            (1171, 572),
            (1166, 616),
            (1144, 645),
            (1153, 651),
            (1131, 682),
            (1092, 700),
            (1061, 701),
            (1008, 687),
            (967, 671),
            (961, 662),
            (954, 669),
            (924, 657),
            (883, 642),
            (866, 652),
            (822, 674),
            (778, 694),
            (745, 713),
            (691, 736),
            (644, 750),
            (592, 750),
            (605, 743),
            (574, 744),
            (552, 741),
            (522, 728),
            (505, 716),
            (512, 717),
            (472, 677),
            (460, 628),
            (472, 633),
            (480, 604),
            (507, 583),
            (485, 548),
            (490, 498),
            (472, 430),
            (460, 345),
        ]
    )
    out = a.mask(points, (old.reverse if side == 1 else a.C).shape[:2])
    y, x = np.indices(out.shape)
    if side == 1:
        arc = 178 - 17 * ease((230 - x) / 28) - 6 * ease((x - 355) / 55)
        out = cv.min(out, a.silhouette(old.reverse))
    else:
        arc = 265 - 40 * ease((x - 910) / 50)
        out = cv.min(out, a.EXTERIOR)
    return np.uint8(out * ease((y - arc) / 9))


def draw(stage):
    p = stage.p

    # Reuse the ear cups, the occiput and the ear timing of the old shot.
    class Ears:
        def __init__(self):
            self.p = p

        def paint(self, rgb, m, box, uv):
            if m is not old.beard[1] and m is not old.upper[1]:
                stage.paint(rgb, m, box, uv)

    old.draw(Ears())
    q = p.yaw
    size = 1.695

    def local(x, y):
        u, v = turn((x - p.X) / size, (y - p.Y) / size, p.roll)
        return u + 414, v + 320

    def upper(x, y):
        u, v = local(x, y)
        return register(u, v, q, "upper")[:2]

    # The hinge stays by the cheek. Teeth retain their height as the lower
    # plate tucks in; the head roll is applied once to both sets of landmarks.
    def jaw(x, y, native=False):
        u, v = local(x, y)
        lift = (1 - p.smile**1.03) * 95
        u = u + q * lift * 0.11
        v = v + lift * (1 - 0.17 * ease((v - 450) / 112))
        uv = register(u, v, q, "jaw")
        return uv[2:] if native else uv[:2]

    box = (p.X - 510, p.Y - 620, p.X + 510, p.Y + 620)
    side = 1 if q < 0 else 2
    mix = ease((abs(q) - 0.254) / 0.324)

    def direct(x, y):
        u, v = local(x, y)
        nx, ny = register(u, v, q, "upper")[2:]
        if side == 1:
            # The round stud comes forward out of the far orbit. Maintain the
            # ellipse of the stud as it occludes the inner corner of the eye.
            t = abs(q)
            ix = (u - (354 - 50 * t)) * 0.94
            iy = v - (312 - 9 * t)
            w = ease((1.59 - np.hypot(ix / 21, iy / 22)) * 2) * ease((ix + 30) / 9)
            eyew = ease((1.28 - np.hypot((ix + 25) / 33, (iy + 9) / 43)) * 3) * ease(
                (1 - t) / 0.25
            )
            nx = nx * (1 - eyew) + eyew * (176 + (ix + 23) * 0.74)
            ny = ny * (1 - eyew) + eyew * (304 + iy)
            nx = nx * (1 - w) + (ix + 198) * w
            ny = ny * (1 - w) + (iy + 304) * w
        return nx, ny

    def layer(native):
        if native:
            stage.paint(*plates(side), box, lambda x, y: jaw(x, y, True))
            stage.paint(old.front, cv.min(old.upper[1], top), box, upper)
            stage.paint(oblique(p), mask(side), box, direct)
        else:
            stage.paint(old.front, chin, box, jaw)
            stage.paint(old.eyes(p), old.upper[1], box, upper)

    if 0 < mix < 1:
        bg = stage.rgb.copy()
        layer(False)
        front = stage.rgb
        stage.rgb = bg
        layer(True)
        # Exchange the corneal highlights together. The near pupil and the
        # silhouette change drawing earlier than the far rim under the nose.
        y, x = np.ogrid[: stage.h, : stage.w]
        u, v = local((x - stage.ox) / stage.s, (y - stage.oy) / stage.s)
        z = (u - 414) - q * 56
        corner = ease((v - 90) / 40) * ease((383 - v) / 24)
        far = ease((z * np.sign(q) + 15) / 76)
        t = (abs(q) - 0.254) / 0.324
        shape = np.maximum(ease((abs(z) - 76) / 27), ease((v - 478) / 39))
        rapid = np.maximum(corner, shape)
        far = np.maximum(far, ease((76 - abs(z)) / 36) * ease((285 - v) / 46))
        t = t + rapid * ((t - 0.5) * 18 + 0.5 - 0.43 * far)
        m = ease(t).astype("f")
        cv.blendLinear(front, stage.rgb, 1 - m, m, dst=stage.rgb)
    else:
        layer(mix > 0)


# Trace the fringe to keep the red shoulder on front3 out of this shot.
# fmt: off
chin = a.mask([(285,402),(551,399),(557,459),(552,483),(548,504),
    (540,524),(532,540),(525,516),(522,536),(511,557),(496,565),(484,570),
    (484,554),(478,565),(461,577),(447,586),(450,579),(432,594),
    (419,609),(416,615),(404,596),(377,576),(363,565),(366,579),(350,570),
    (338,556),(330,536),(338,566),(321,558),(305,538),(298,516),
    (292,535),(284,521),(279,509),(278,516),(274,494)],old.upper[1].shape)
# fmt: on
top = a.mask(
    [
        (340, 30),
        (480, 30),
        (486, 154),
        (517, 174),
        (520, 205),
        (325, 212),
        (315, 175),
        (341, 150),
    ],
    old.upper[1].shape,
)


class Scene(shots.Scene):
    def head(self):
        draw(self)


if __name__ == "__main__":
    from unittest.mock import patch

    cv.setNumThreads(1)
    with patch.object(shots.chase, "Scene", Scene):
        shots.chase.encode(
            Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "06.mp4", 1920
        )

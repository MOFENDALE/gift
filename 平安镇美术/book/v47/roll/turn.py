"""The rolling flank, in the local drawing space of V45 shot 05."""

import os
import subprocess
import sys
from functools import lru_cache
from math import sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import cv2 as cv
import numpy as np
import robe
from brush import Wash, blend
from fur import ease
from PIL import Image
from score import beat, smooth
from studio import PAPER, SIZE, ink_edge, mask, warm_base
from studio import roll as r


@lru_cache(None)
def pelt(tucked=False):
    # Set the rib cage behind the cheek. Short tufts turn under at the waist;
    # on the floor side the fur spreads out over a longer, flatter contour.
    shape = "150 528/149 429 198 392 239 375/227 377/264 351 301 361 326 354/320 351/349 349 379 361 403 356/391 352/435 353 498 335 546 364/612 393 607 541 563 582/573 578/545 635 491 652 450 655/459 658/420 666 392 659 370 663/375 666/346 664 325 655 300 656/306 659/275 658 241 651 226 636/229 644/184 618 150 583 150 528"
    a = mask(shape, (720, 640))[300:700, 120:620]
    y, x = np.mgrid[300:700, 120:620].astype("f")
    u = (x - 203) * 0.9
    v = (y - 405) * 0.43
    im = warm_base(u, v)
    # Broken lights follow the lie of the coat, away from the armpit.
    w = Wash(im, u, v)
    d = w.dab
    d(
        "ff9057",
        0.43,
        "-24 30/0 6 35 -6 72 -6/63 -4 50 2 48 6/72 -3 95 -4 113 2/78 2 53 13 38 18/52 16/27 23 11 36 -24 30",
        1,
    )
    d(
        "ff8952",
        0.29,
        "62 51/84 57 122 39 158 44/146 42/186 39 202 51 230 46/205 53 193 57 157 54/174 58/124 54 96 65 62 51",
        1.2,
    )
    d(
        "ff9762",
        0.35,
        "68 30/96 21 100 11 126 12/117 14 114 17 108 21/119 16 131 17 144 18/112 20 102 34 68 30",
        0.54,
    )
    d(
        "bf301f",
        0.49,
        "113 78/143 76 174 84 219 65/213 70 204 75 198 77/214 75 229 70 249 59/227 80 178 95 113 78",
        0.83,
    )
    d(
        "8c201c",
        0.46,
        "181 -22/205 -8 194 19 213 35/206 32/226 51 237 53 243 68/252 56 249 32 246 27/279 48/329 -21",
        1.8,
    )
    d(
        "881b17",
        0.53,
        "-34 19/1 13 12 64 48 68/29 68 17 58 13 56/24 75 62 68 93 79/86 72/115 80 130 94 163 94/154 90/197 96 216 88 252 78/319 57/319 138/-39 138",
        1.4,
    )
    if tucked:
        # Recede in the hollow behind the ribs, breaking the highlight into
        # short tufts. Keep the crease and all brush ends under the far hem.
        wash = warm_base(u, v)
        q = Wash(wash, u, v)
        q.dab(
            "ff9457",
            0.29,
            "-19 16/2 16 24 -7 79 -5/51 1 45 8 38 13/53 8 68 6 82 7/61 11 44 28 17 27/27 23/7 31 -6 25 -19 16",
            2.0,
        )
        q.dab(
            "ff8248",
            0.24,
            "-3 37/11 38 26 31 29 28/28 31 25 33 24 34/41 29 51 32 62 27/40 39 13 43 -3 37",
            1.1,
        )
        q.dab(
            "8b201d",
            0.32,
            "-27 50/-7 38 2 44 10 45/5 43 3 40 1 37/13 45 17 43 27 44/14 46 2 46 -4 48/1 48/0 50 -14 49 -27 59",
            1.4,
        )
        blend(im, wash, ease((90 - u) / 48) * ease((80 - v) / 36))
    sh = (
        1
        - 0.23 * ease((72 - u + 0.19 * v) / 131)
        - 0.23 * ease((u - 181) / 95)
        - 0.31 * ease((v - 57) / 55)
        - 0.16 * ease((13 - v) / 23)
    )
    return ink_edge(im * sh[..., None], a), a


def tuck(f):
    # Keep the cloth's anchors in place. Ease only the waist below it,
    # then flatten the bottom of the hip against the floor.
    t = smooth((f - 56) / 28)
    if not t:
        return pelt()
    im, a = pelt()
    if t < 1:
        im = cv.addWeighted(im, 1 - t, pelt(True)[0], t, 0)
    else:
        im = pelt(True)[0]
    y, x = np.mgrid[300:700, 120:620].astype("f")
    hollow = ease((y - 451) / 55) * ease((568 - y) / 62)
    press = ease((y - 513) / 50) * ease((666 - y) / 58)
    u = x - t * (15 * hollow + 7 * press) * ease((282 - x) / 96)
    v = y + t * ease((y - 555) / 48) * ease((342 - x) / 64) * ease((x - 163) / 88) * 14

    def warp(layer):
        return cv.remap(layer, u - 120, v - 300, cv.INTER_LINEAR)

    return warp(im), warp(a)


def ribs(s, f, k):
    hip = smooth((f - 44) / 34)
    coil = beat(f, 25, 42, 43, 58)
    lift = beat(f, 43, 60, 62, 78)
    press = beat(f, 65, 77, 79, 98)
    breath = sin(f * 0.107) * 3
    src = np.array(
        [
            [156, 473],
            [222, 380],
            [345, 354],
            [494, 350],
            [567, 413],
            [594, 522],
            [529, 604],
            [378, 663],
            [248, 643],
            [171, 574],
            [386, 477],
        ],
        "f",
    )
    dst = src.copy()
    dst[:, 0] += (-35 * (1 - hip) + 8 * beat(f, 65, 74, 76, 88)) * (
        1.25 - src[:, 0] / 700
    )
    dst[:, 1] += np.clip((676 - src[:, 1]) / 300, 0, 1) * (15 * (1 - k) - breath)
    dst[:5, 0] -= np.array([5, 14, 21, 17, 6]) * coil
    dst[1:5, 1] += np.array([0.67, 1, 0.93, 0.48]) * (
        11 * coil - 18 * lift + 11 * press
    )
    dst[10] += [-12 * (1 - k) + 5 * lift, 1.3 * breath - 20 * lift + 6 * press]
    s.paint(*tuck(f), src, dst, (120, 300), pad=56)
    return src, dst


@lru_cache(1)
def backplane():
    # Anchor the hem on the drawing before the back moves. Keep the contour ink.
    y, x = np.mgrid[310:590:0.5, 120:585:0.5].astype("f")
    inset = cv.distanceTransform(np.uint8(pelt()[1] > 127), cv.DIST_L2, 5)
    keep = ease((cv.remap(inset, x - 120, y - 300, cv.INTER_LINEAR) - 2) / 2)
    return x, y, keep


def dress(s, f, src, dst):
    # The shoulder turns first; the bias-cut silk lags and then slips back.
    x, y, keep = backplane()
    lift = smooth((f - 39) / 34)
    slip = smooth((f - 47) / 33)
    swing = beat(f, 53, 74, 78, 98)
    t = (x - 330) / 180
    fold = lift * (0.5 + 0.37 * t) + slip * (0.5 - 0.37 * t)
    center = 360 - 78 * fold
    line = 465 + 25 * t * t - 12 * t - 72 * fold
    u = 375 + (x - center) / (0.8 - 0.055 * fold)
    v = 958 + (y - line) / (0.67 - 0.12 * fold)
    # Fan out the gold border under the shoulder where C's beard would start.
    tx = np.where(u < 317, 317 + (u - 317) * 0.62, u)
    tx = np.minimum(tx, 430 + 0.54 * (tx - 430)).clip(153, 564)
    ty = np.maximum(v + 15 - 0.00035 * (u - 422) ** 2, 798 + 0.34 * (tx - 366))
    ty += 49 * ease((v - 841) / 87) * (1 - fold)
    ty -= 11 * ease((v - 955) / 57) * fold
    ty += 26 * ease((x - 453) / 48)

    def layer(art, X, Y, opacity):
        rgb, alpha = art
        im = cv.remap(rgb, X, Y, cv.INTER_CUBIC)
        m = cv.remap(alpha, X, Y, cv.INTER_LINEAR)
        s.paint(
            im, np.uint8(m * opacity), (src - [120, 310]) * 2, dst, pad=54, depth=0.25
        )

    layer((robe.a.C, robe.film.CLOTH), tx, ty, keep * ease((506 - x) / 30))
    slack = (y - line) / 78
    layer(
        robe.panel(),
        u - slack * (9 - 16 * swing),
        958 + (y - line) / (0.81 + 0.03 * slip + 0.06 * swing),
        keep,
    )


def hind(s, f):
    # Bury the rear thigh's round cut in the hip once it has rolled over.
    k = smooth((f - 59) / 22)
    if not k:
        r.thigh(s, f)
        return
    left, top = np.int32(s.origin + np.array([172, 425]) * s.s)
    right, bottom = np.int32(s.origin + np.array([500, 695]) * s.s)
    area = s.rgb[top:bottom, left:right]
    base = area.copy()
    r.thigh(s, f)
    y, x = np.ogrid[top:bottom, left:right]
    x = (x.astype("f") - s.origin[0]) / s.s
    y = (y.astype("f") - s.origin[1]) / s.s
    a = (
        k
        * ease((x + 0.31 * (y - 570) - 337) / 67)
        * ease((684 - y) / 54)
        * ease((y - 478) / 41)
    ).astype("f")
    area[:] = cv.blendLinear(area, base, 1 - a, a)


def frame(f, width=1920, on=True, still=False):
    s = r.Sheet(width)
    if still:
        s.rgb = np.full((2160, 2880, 3), PAPER, "u1")
        s.s = 2.88
        s.origin = np.array([1440, 1080]) - np.array([461, 448]) * s.s
    k = smooth((f - 41) / 27)
    s.shade(436, 677, 614, 91, 0.27)
    s.shade(330, 671, 320, 60, 0.42)
    s.shade(254, 697 - 22 * k, 147, 33, 0.44)
    s.shade(126, 680 + 24 * k, 128, 29, 0.30)
    s.shade(675, 696, 242, 48, 0.38)
    s.shade(645, 703, 162, 28, 0.49 - 0.26 * beat(f, 17, 40, 46, 61))
    s.shade(151, 686, 210, 43, 0.14)
    s.shade(454, 703, 192, 30, 0.47 * (1 - k))
    r.tail(s, f)
    r.kick(s, f)
    src, dst = ribs(s, f, k)
    if on:
        dress(s, f, src, dst)
    hind(s, f)
    r.high(s, f)
    src, dst = r.low(f)
    shoulder = r.at(
        f,
        (0, 517, 590),
        (40, 508, 582),
        (54, 515, 555),
        (65, 509, 516),
        (80, 524, 464),
        (164, 518, 456),
    )
    elbow = (
        0.37 * dst[4]
        + 0.63 * dst[6]
        + np.array([13, -39]) * beat(f, 58, 67, 75, 81)
        + np.array([8, 26]) * beat(f, 55, 62, 66, 72)
    )
    r.link(s, elbow, shoulder, (41, 63), 0.96)
    if f < 64:
        r.head(s, f)
    s.layer(r.part("curl"), src, dst, pad=35, depth=0.22)
    if f >= 64:
        r.head(s, f)
    if still:
        return cv.resize(s.rgb, SIZE, interpolation=cv.INTER_AREA)
    return s.rgb


def stills(folder):
    for f, key in [(0, "flank"), (164, "up")]:
        for mode in ("on", "off"):
            im = frame(f, on=mode == "on", still=True)
            Image.fromarray(im).save(folder / f"{key}-{mode}.png")


def movie(target):
    cmd = [
        os.environ.get("FFMPEG", "ffmpeg"),
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "1",
        "-f",
        "rawvideo",
        "-s",
        "1920x1080",
        "-pix_fmt",
        "rgb24",
        "-r",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-g",
        "15",
        "-sc_threshold",
        "0",
        "-bf",
        "0",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(target),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f in range(r.N):
            proc.stdin.write(frame(f).tobytes())
            if f % 30 == 0:
                print(f, flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("05 encode failed")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    (folder / "art").mkdir(exist_ok=True, parents=True)
    stills(folder / "art")
    movie(folder / "05.mp4")

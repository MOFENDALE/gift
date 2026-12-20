"""Turn the three embroidered silks around the V47 rib and hip landmarks."""

import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT.parent / "v47" / "roll")]
from math import sin

from brush import Wash
from limbs import Sheet
from stitch import panel
from studio import ink_edge, mask
from turn import PAPER, SIZE, beat, ease, r, robe, smooth, tuck

STILLS = {0: "flank", 70: "mid", 164: "up"}


@lru_cache(1)
def pelt():
    # Round over the spine, flatten only where the underside bears weight.
    contour = "154 502/159 447 185 405 239 380/231 379/263 359 301 359 330 356/321 351/357 353 378 341 421 345/414 341/482 341 552 364 573 412/614 489 586 554 546 603/555 599/533 628 512 633 490 642/498 643/472 652 451 648 427 657/434 657/401 667 369 670 344 666/350 671/314 666 259 648 230 626/234 634/189 612 148 572 154 502"
    return mask(contour, (720, 640))[300:700, 120:620]


@lru_cache(1)
def amber():
    y, x = np.mgrid[300:700, 120:620].astype("f")
    color = np.zeros((*x.shape, 3), "f")
    w = Wash(color, x - 178, (y - 393) * 0.41)
    for stroke in (
        "38 30/62 27 66 21 84 20/75 23 68 28 67 31/86 25 88 29 107 24/94 33 60 36 38 30",
        "96 58/122 61 142 53 172 54/164 56 161 57 155 59/189 56 211 63 247 55/228 64 180 62 160 66/164 63/124 67 107 63 96 58",
        "98 71/145 81 160 69 193 75/164 73 150 86 98 71",
        "209 93/243 91 258 83 279 83/270 85 263 86 257 88/281 86 289 81 300 79/285 88 251 94 209 93",
        "33 57/40 56 55 58 72 53/63 58 68 57 56 60/74 59/68 61 49 63 33 57",
        "139 99/150 102 177 102 192 101/168 106 146 103 139 99",
    ):
        w.dab("ff975c", 0.19, stroke, 0.72)
    return color


def ribs(s, f, k):
    hip = smooth((f - 44) / 34)
    coil = beat(f, 25, 42, 43, 58)
    lift = beat(f, 43, 60, 62, 78)
    press = beat(f, 65, 77, 79, 98)
    breath = sin(f * 0.107) * 3
    src = np.float32(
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
        ]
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
    dst[8, 1] -= hip * 16
    dst[9, 0] += hip * 7
    base, _ = tuck(f)
    m = pelt()
    # Keep the old warm mids but stay inside its ink when rounding out the flank.
    base = cv.resize(base[22:365, 36:472], m.shape[::-1], interpolation=cv.INTER_CUBIC)
    im = ink_edge(base.astype("f") + 0.78 * amber(), m)
    s.paint(im, m, src, dst, (120, 300), pad=56)
    return src, dst


@lru_cache(1)
def table():
    y, x = np.mgrid[325:650:0.5, 145:550:0.5].astype("f")
    margin = cv.distanceTransform(np.uint8(pelt() > 127), cv.DIST_L2, 5)
    keep = ease((cv.remap(margin, x - 120, y - 300, cv.INTER_LINEAR) - 3) / 2)
    return x, y, keep


def dress(s, f, src, dst, kind):
    x, y, keep = table()
    shoulder = smooth((f - 39) / 34)
    hip = smooth((f - 47) / 33)
    swing = beat(f, 53, 74, 78, 98)
    t = (x - 330) / 180
    fold = shoulder * (0.5 + 0.37 * t) + hip * (0.5 - 0.37 * t)
    # The same white binding follows the coat both with and without the apron straps.
    line = 465 + 25 * t * t - 12 * t - 72 * fold
    u = 375 + (x - 360 + 78 * fold) / (0.8 - 0.055 * fold)
    v = 958 + (y - line) / (0.67 - 0.12 * fold)
    tx = np.where(u < 317, 317 + (u - 317) * 0.62, u)
    tx = np.minimum(tx, 430 + 0.54 * (tx - 430)).clip(153, 564)
    ty = np.maximum(v + 15 - 0.00035 * (u - 422) ** 2, 798 + 0.34 * (tx - 366))
    ty += (
        49 * ease((v - 841) / 87) * (1 - fold)
        - 11 * ease((v - 955) / 57) * fold
        + 26 * ease((x - 453) / 48)
    )
    plane = (src - [145, 325]) * 2

    silk = cv.remap(robe.a.C, tx, ty, cv.INTER_CUBIC)
    edge = cv.remap(robe.film.CLOTH, tx, ty, cv.INTER_LINEAR)
    # The source just above the far piping contains a sliver of muzzle.
    # Keep the backing beneath it when it crosses the spine.
    clipped = (x > 339) & (y < line - 27) & (silk[..., 2] > 171)
    silk[clipped] = (171, 48, 29)

    def binding():
        s.paint(
            silk,
            np.uint8(edge * keep * ease((506 - x) / 30)),
            plane,
            dst,
            pad=54,
            depth=0.23,
        )

    if kind == "B":
        binding()
    # Loom coordinates, tail to head. Ease the projecting bias around the raised hip.
    drop = y - line + 13
    mid = 365 - 10 * fold
    u = (x - mid + drop * (0.045 - 0.052 * swing)) / (0.452 - 0.065 * fold)
    v = drop / (0.369 + 0.006 * fold + 0.01 * swing)
    if kind == "B":
        # With the belly down the lower point curves under the body.
        u *= 1 - 0.042 * fold
        v *= 1 - 0.058 * fold
        v -= 100 * (1 - fold) * ease((v - 20) / 380)
        v -= 22 * ease((110 - v) / 110)
        u *= 1 + 0.28 * ease((190 - v) / 185) * fold
        u += fold * ease((190 - v) / 180) * 101
    else:
        v += (94 * (1 - fold) - 20) * ease((257 - v) / 260)
    U = 320 + u * (1 + 0.085 * (u / 320) ** 2)
    V = v * (1 + 0.069 * (v / 530) ** 2) + 0.00017 * u * u
    cloth, mask = panel(kind)
    a = cv.remap(mask, U, V, cv.INTER_LINEAR)
    im = cv.remap(cloth, U, V, cv.INTER_CUBIC)
    if kind == "B":
        # Gold stitches bed both strap ends into the same moving fur binding.
        d = np.hypot(abs(U - 320) - 293, V - 21)
        for radius, color in [
            (17, (102, 34, 16)),
            (13, (248, 169, 66)),
            (9, (164, 56, 17)),
            (6, (255, 216, 133)),
        ]:
            im[d < radius] = color
        a[d < 17] = 255
    light = (
        0.935
        - 0.19 * (u / 344) ** 2
        - (0.17 + 0.22 * (1 - fold)) * ease((v - 334) / 194)
        + 0.025 * np.cos((u - 33) / 72)
    )
    im = np.uint8(np.clip(im * light[..., None], 0, 255))
    s.paint(im, np.uint8(a * keep), plane, dst, pad=54, depth=0.36)
    if kind != "B":
        binding()


def frame(f, kind, width=1920, still=False):
    s = Sheet(width, f)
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
    if kind != "off":
        dress(s, f, src, dst, kind)
    s.joint = "hip"
    r.thigh(s, f)
    s.joint = "shoulder"
    r.high(s, f)
    src, dst = r.low(f)
    fold = smooth((f - 57) / 24)
    dst += [55 * fold, -43 * fold]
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
    r.link(s, elbow, shoulder, (39, 57 - 25 * fold), 0.96)
    if f < 64:
        r.head(s, f)
    s.layer(r.part("curl"), src, dst, pad=35, depth=0.22)
    if f >= 64:
        r.head(s, f)
    if still:
        return cv.resize(s.rgb, SIZE, interpolation=cv.INTER_AREA)
    return s.rgb


def render(folder, kind):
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
        str(folder / f"roll-{kind}.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f in range(r.N):
            proc.stdin.write(frame(f, kind).tobytes())
            if f % 30 == 0:
                print(kind, f, flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(f"roll {kind} encode failed")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    art = out / "art"
    art.mkdir(exist_ok=True, parents=True)
    kinds = sys.argv[2:] or ["off", "B", "A", "C"]
    for k in kinds:
        for f, key in STILLS.items():
            Image.fromarray(frame(f, k, still=True)).save(art / f"{key}-{k}.png")
        print("stills", k, flush=True)
    for k in kinds:
        if k != "off":
            render(out, k)

"""Golden Brocade · the skin, apron and ground do not share a deformation field."""

from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from render import Stage as Paper
from render import a, ease, lobe, turn
from score import smooth
from tone import warm

HERE = Path(__file__).resolve().parent


@lru_cache(None)
def source(name):
    return warm(np.asarray(Image.open(HERE / "source" / f"{name}.png").convert("RGB")))


# Curves below trace separations on the three original flank studies, not body drawings.
# Bottom tangents are retained through compression, including the little hook at the hip.
@lru_cache(None)
def body(kind="soft"):
    if kind == "soft":
        img = source("ribs2")
        sx, sy, ox, oy = 0.88, 0.559, 111, 589
        lower = [
            (73, 457),
            (62, 526),
            (83, 559),
            (109, 567),
            (144, 619),
            (176, 638),
            (237, 657),
            (251, 632),
            (256, 659),
            (276, 684),
            (303, 697),
            (281, 693),
            (315, 717),
            (342, 725),
            (319, 722),
            (363, 752),
            (386, 765),
            (379, 747),
            (407, 765),
            (453, 780),
            (429, 763),
            (500, 784),
            (542, 788),
            (521, 780),
            (566, 786),
            (618, 784),
            (606, 776),
            (672, 770),
            (656, 764),
            (703, 756),
            (726, 742),
            (690, 726),
            (704, 727),
            (682, 704),
            (735, 685),
            (799, 667),
            (872, 591),
            (914, 562),
            (920, 300),
        ]
        xx, yy = 310, 162
    elif kind == "rest":
        img = source("fur3")
        sx, sy, ox, oy = 1.01, 0.618, -36, 556
        lower = [
            (129, 522),
            (137, 569),
            (194, 684),
            (296, 730),
            (376, 729),
            (439, 706),
            (464, 723),
            (469, 709),
            (487, 742),
            (508, 751),
            (540, 762),
            (582, 778),
            (632, 787),
            (661, 791),
            (711, 798),
            (781, 795),
            (862, 763),
            (864, 370),
        ]
        xx, yy = 351, 191
    elif kind == "down":
        img = source("ribs1")
        sx, sy, ox, oy = 1.01, 0.602, -82, 636
        lower = [
            (100, 420),
            (121, 588),
            (250, 675),
            (298, 675),
            (380, 659),
            (406, 673),
            (438, 682),
            (486, 684),
            (521, 681),
            (570, 667),
            (552, 680),
            (594, 665),
            (656, 628),
            (716, 584),
            (761, 537),
            (809, 514),
            (885, 428),
            (898, 79),
        ]
        xx, yy = 316, 97
    else:
        raise ValueError(kind)
    # Pick the back edge up from its ink, not the empty paper or the printed ground shadow.
    x0 = lower[0][0]
    x1 = lower[-1][0]
    border = []
    for x in range(x0, x1 + 1):
        if x < xx or x > 647:
            y = int(
                np.interp(
                    x,
                    [x0, xx - 100, xx, 647, x1],
                    [lower[0][1], yy + 47, yy, yy + 45, lower[-1][1]],
                )
            )
        else:
            y = 0
        v = img[y : y + 450, x, 1] < 118
        border.append((x, y + int(np.argmax(v))))
    m = a.mask(border + lower[::-1], img.shape[:2])
    m = cv.morphologyEx(m, cv.MORPH_CLOSE, np.ones((7, 7), "uint8"))
    trans = np.float32([[sx, 0, ox], [0, sy, oy]])
    rgb = cv.warpAffine(
        img, trans, (1280, 1280), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE
    )
    alpha = cv.warpAffine(m, trans, (1280, 1280))
    # Hidden flank allowance, inside both the crown of the cape and the near elbow.
    alpha = cv.min(
        alpha,
        a.mask(
            [
                (157, 871),
                (192, 826),
                (226, 797),
                (273, 760),
                (341, 738),
                (451, 721),
                (590, 708),
                (681, 733),
                (733, 756),
                (769, 791),
                (795, 837),
                (805, 888),
                (785, 918),
                (749, 956),
                (706, 976),
                (678, 1001),
                (641, 1020),
                (608, 1033),
                (541, 1058),
                (261, 1063),
                (166, 982),
            ]
        ),
    )
    if kind == "soft":
        # Do not borrow the edge of the model's far paw in the cleft behind the forearm.
        # Sample only the unoccluded chest, letting its locks taper under the near shoulder.
        y, x = np.mgrid[719:1046, 584:808].astype("float32")
        u = x - 0.61 * np.maximum(0, x - 596)
        v = y - 0.13 * np.maximum(x - 659, 0)
        rgb[719:1046, 584:808] = cv.remap(rgb, u, v, cv.INTER_CUBIC)
        light = cv.subtract(rgb[:, :, 1], rgb[:, :, 2])
        gold = cv.LUT(light, np.uint8(np.minimum(1, np.arange(256) / 12) * 7))
        rgb[:, :, 0] = cv.add(rgb[:, :, 0], gold)
        rgb[:, :, 1] = cv.subtract(rgb[:, :, 1], gold)
        # Tone down the very sharp individual fibres. Keep the large locks and shadow fold.
        rgb = cv.addWeighted(rgb, 0.48, cv.GaussianBlur(rgb, (7, 7), 1.38), 0.52, 0)
    rim = cv.subtract(alpha, cv.erode(alpha, np.ones((8, 8), "uint8")))
    rgb[rim > 90] = np.minimum(rgb[rim > 90], [105, 44, 32])
    return rgb, alpha


# Keep the bottom of the stamped ear medallion: V44 left an acute notch at (448,610).
EAR = cv.max(
    a.HEAD,
    a.plate(
        [
            (399, 520),
            (473, 494),
            (485, 570),
            (469, 597),
            (458, 607),
            (443, 611),
            (431, 607),
            (415, 590),
        ]
    ),
)


class Stage(Paper):
    def __init__(self, p, width):
        super().__init__(p, width)
        self.rest = getattr(p, "rest", smooth((p.hy - 34) / 106))
        self.kind = getattr(p, "kind", "soft")

    def paint(self, rgb, m, box, warp):
        super().paint(rgb, EAR if m is a.HEAD else m, box, warp)

    def trunk(self, skin=None):
        p = self.p
        t = self.rest
        stomach = getattr(p, "flank", self.lag.breath)
        if t:
            self.shade(454 + p.hx, 1175, 365, 33, 0.62 * t)
            self.shade(477 + p.hx, 1183, 246, 15, 0.61 * t)

        def uv(x, y):
            ribs = ease((x - p.hx - 215) / 528)
            dx = p.hx + (p.cx - p.hx) * ribs
            dy = p.hy + (p.cy - p.hy) * ribs
            # The bottom is grounded; the shoulder can push up without pulling the hip along.
            h = ease((y - 929) / 262) * t
            v = y - dy * (1 - h) - h * 157
            flank = ease((v - 781) / 241)
            air = stomach * (1 - ribs) + p.breath * ribs
            v += air * (6 * ribs + 2) * (1 - h) * (1 - 0.6 * flank)
            squash = lobe(x, y, 411 + p.hx, 1120, 365, 182) * t
            u = x - dx - (x - 470 - dx) * (0.12 * squash + 0.016 * air * flank)
            u += squash * (240 - p.feet["hind"][0]) * 0.24
            v += squash * (988 - v) * 0.12 + 13 * ease((u - 513) / 180) * flank
            # Standing draws the lower curl back into the flank; lying fans it onto the floor.
            v += ease((v - 910) / 107) * (1 - t) * np.minimum(44, ((u - 513) / 34) ** 2)
            return u, v

        self.paint(*(skin or body(self.kind)), (-70, 353, 1150, 1252), uv)

    def coat(self):
        p = self.p
        t = self.rest

        def uv(x, y):
            span = ease((x - 236 - p.hx) / 423)
            dy = p.hy + (p.cy - p.hy) * span
            u = x - p.hx * (1 - span) - p.cx * span
            v = y - dy
            hem = ease((v - 739) / 237)
            # Anchor on the withers, free the lined hem from both the jaw and the abdomen.
            slack = (p.hy - self.lag.hy) * (1 - span) + (p.cy - self.lag.cy) * span
            v += (
                p.breath * 4
                + 13 * hem
                + t * (41 + 13 * span + 4 * p.breath)
                + hem * 0.39 * slack
            )
            v += hem * t * (17 * ease((u - 267) / 122) - 10 * ease((u - 386) / 98))
            u -= t * hem * (14 + 14 * span) + hem * 0.23 * (self.lag.hx - p.hx)
            xh, yh = turn(x - 775 - p.nx, y - 550 - p.ny + 4 * p.breath, p.roll)
            neck = (
                ease((u - 194) / 235)
                * ease((937 - v) / 266)
                * (1 - t * smooth((p.ny - 108) / 127))
            )
            return u + (xh + 775 - u) * neck, v + (yh + 550 - v) * neck

        box = (-42, 315, 929, 1248)
        # Real cut edge of C casts the short brown shadow on the moving coat of fur.
        l, _, r, b = box
        x0 = max(0, int(self.ox + l * self.s))
        x1 = min(self.w, int(self.ox + r * self.s))
        y0 = max(0, int(self.oy + 654 * self.s))
        y1 = min(self.h, int(self.oy + b * self.s))
        if x1 > x0 and y1 > y0:
            y, x = np.mgrid[y0:y1:3, x0:x1:3].astype("float32")
            u, v = uv((x - self.ox) / self.s - 4, (y - self.oy) / self.s - 12)
            shadow = cv.remap(
                a.CAPE, u.astype("float32"), v.astype("float32"), cv.INTER_LINEAR
            )
            shadow = cv.GaussianBlur(shadow, (9, 9), 1.8)
            block = self.rgb[y0:y1, x0:x1]
            k = cv.resize(shadow, (x1 - x0, y1 - y0)) * (1 / 255.0)
            k *= (block[:, :, 1] < 246) | (block[:, :, 2] < 226)
            block[:] = block * (1 - k[..., None] * [0.21, 0.32, 0.35])
        self.paint(a.C, a.CAPE, box, uv)

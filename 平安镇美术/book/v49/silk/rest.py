"""卧姿两版。沿用 V4.8 趴卧机位、动作和镜头内的采样。"""

import sys
from functools import cache
from pathlib import Path

import cv2 as cv
import numpy as np
from dress.draw import Dressed, cape
from fitting import Uncovered
from robe import a, ease, film, fur
from silk49 import panel


@cache
def silk():
    return tuple(cv.GaussianBlur(im, (0, 0), 1.65) for im in panel())


class Drape(Dressed):
    def paint(self, pic, mask, box, warp):
        if mask is not a.CAPE:
            return super().paint(pic, mask, box, warp)

        # C's scalloped seam follows the shoulders. The lower fold has its
        # own tangent against the floor and relaxes behind the lifted chest.
        l, t, r, b = np.rint(
            np.array([139, 730, 704, 1206]) * self.s + [self.ox, self.oy] * 2
        ).astype(int)
        area = self.rgb[t:b, l:r]
        y, x = np.mgrid[t:b, l:r].astype("f")
        x = (x - self.ox) / self.s
        y = (y - self.oy) / self.s
        u, v = np.float32(warp(x, y))

        def shade(m, strength):
            shadow = cv.GaussianBlur(
                cv.warpAffine(m, np.float32([[1, 0, 2], [0, 1, 5]]), m.shape[::-1]),
                (0, 0),
                2.8,
            )
            area[:] = area * (1 - (shadow * strength)[..., None] * [0.26, 0.41, 0.44])

        base = cv.remap(film.CLOTH, u, v, cv.INTER_LINEAR)
        shade(base.astype("f") / 255, (area[:, :, 2] < 213) * ease((y - 731) / 94))
        fur.Stage.paint(self, cape(), film.CLOTH, box, warp)

        dx = u - 426
        seam = np.interp(
            u,
            [
                240,
                265,
                295,
                315,
                320,
                332,
                350,
                369,
                386,
                409,
                434,
                450,
                468,
                496,
                518,
                545,
                567,
                598,
                621,
            ],
            [
                913,
                907,
                890,
                877,
                887,
                903,
                913,
                918,
                916,
                906,
                885,
                882,
                879,
                883,
                884,
                863,
                845,
                817,
                779,
            ],
        )
        top = v - 865 + 0.16 * dx + 0.00065 * dx**2
        t = ease((top - 35) / 181)
        p = self.p
        lower = y - (1169 - 0.00132 * (x - 441) ** 2 - 0.066 * (x - 441))
        fall = top + (lower + 234 - top) * t * 0.75
        fold = t * (p.flank - 0.48 * p.breath)
        j = fall * 2.16 + 14 * t * t + 5 * fold
        i = (
            320
            + (dx - 8 - 6 * t) * (1.82 + 0.13 * t + 0.000006 * dx**2)
            + 28 * t * t
            + 4 * fold
        )
        cloth, alpha = [
            cv.remap(im, i.astype("f"), j.astype("f"), cv.INTER_LINEAR) for im in silk()
        ]
        light = 0.96 - 0.24 * t * t - 0.13 * (dx / 222) ** 2 + 0.044 * fold
        light *= 0.55 + 0.45 * ease((v - seam) / 25)
        shade(alpha.astype("f") / 255, ease((v - seam) / 7))
        k = alpha.astype("f") / 255 * ease((v - seam) / 2.8)
        area[:] = area * (1 - k[..., None]) + cloth * (k * light)[..., None]


class Free(Uncovered):
    def tuft(self, color, stroke):
        from brush import path

        curve = path(stroke) * self.s + (self.ox, self.oy)
        cv.fillPoly(
            self.rgb,
            [np.int32(np.round(curve * 8))],
            tuple(bytes.fromhex(color)),
            cv.LINE_AA,
            shift=3,
        )

    def trunk(self):
        l, t = np.rint([self.ox + 877 * self.s, self.oy + 827 * self.s]).astype(int)
        ground = self.rgb[t:, l:].copy()
        super().trunk()
        # In the fitting the far heel ended at the crop. Complete its arch
        # before lifting the paw, while it is still in contact coordinates.
        seam = np.s_[
            int(245 * self.s) : int(298 * self.s), int(68 * self.s) : int(109 * self.s)
        ]
        self.rgb[t:, l:][seam] = ground[seam]
        self.tuft(
            "571518",
            "875 1004/918 1030 949 1048 958 1060/943 1056/950 1073 971 1075 972 1084/960 1081/976 1095 988 1098 985 1117/975 1142 1008 1158 1066 1147/1038 1112",
        )
        self.tuft(
            "a03229",
            "872 984/924 1028 947 1033 973 1066/955 1062/959 1071 975 1071 981 1090/970 1086/991 1095 994 1108 991 1119/981 1142 1022 1147 1068 1143/1052 1136/1038 1121/990 1051/971 1038",
        )
        self.tuft(
            "851e20",
            "996 1116/1003 1109 1010 1108 1022 1111/997 1117 997 1140 1031 1143/1012 1143 981 1137 996 1116",
        )
        # Lift the withers just behind the neck while the paws stay put.
        l0, t0 = np.rint([self.ox + 190 * self.s, self.oy + 764 * self.s]).astype(int)
        zone = self.rgb[t0 : t + int(160 * self.s), l0:l]
        y, x = np.indices(zone.shape[:2], dtype="f")
        k = (
            ease(x / (180 * self.s))
            * ease((zone.shape[0] - 1 - y) / (118 * self.s))
            * ease((zone.shape[1] - x - 1) / (209 * self.s))
        )
        zone[:] = cv.remap(
            zone,
            x,
            y + np.float32(k * 2 * self.p.flank * self.s),
            cv.INTER_CUBIC,
            borderMode=cv.BORDER_REPLICATE,
        )
        # The original fitting is a still at F052. The far forepaw starts
        # to leave ground on F112. Keep the new ground shadow stationary.
        x0, _, z, _ = self.p.feet["far"]
        if not z:
            return
        area = self.rgb[t:, l:]
        y, x = np.indices(area.shape[:2], dtype="f")
        k = np.float32(ease((x / self.s - 9) / 103) * ease((y / self.s - 48) / 173))
        src = cv.remap(
            area,
            x + (1074 - x0) * k * self.s,
            y + z * k * self.s,
            cv.INTER_CUBIC,
            borderMode=cv.BORDER_REPLICATE,
        )
        alpha = ease((160.0 - src[:, :, 1]) / 47).astype("f")
        lifted = cv.blendLinear(src, ground, alpha, 1 - alpha)
        fade = ease(k * 7).astype("f")
        cv.blendLinear(lifted, area, fade, 1 - fade, dst=area)

    def head(self):
        # Rounded shoulder tuft under the beard at the end of the shot.
        for color, stroke in [
            (
                "591919",
                "404 840/447 852 482 854 513 843/504 842/528 846 554 828 567 819/655 827 715 826 770 880/723 963/691 944 657 931 622 927/627 933/596 925 557 904 540 884/529 883/532 891 476 890 404 840",
            ),
            (
                "c73521",
                "431 850/475 859 507 853 526 847/536 847 554 833 567 825/633 845 735 866 754 894/707 946/659 925 623 919 604 907/610 917/589 909 566 894 544 878/530 873/533 879 466 877 431 850",
            ),
            (
                "a21d1c",
                "511 876/528 866 551 855 590 856/642 883 678 892 735 908/684 937/642 921 622 908 599 895/602 903/575 886 537 867 511 876",
            ),
            ("e34a2a", "474 878/504 868 519 864 542 864/518 853 498 889 474 878"),
        ]:
            self.tuft(color, stroke)
        super().head()


def frame(name, f):
    stage = Drape("silk", f, 2560) if name == "rest" else Free("home", f, 2560)
    return cv.resize(stage.compose(), (1920, 1080), interpolation=cv.INTER_AREA)


if __name__ == "__main__":
    for name in sys.argv[2:] or ["rest", "free"]:
        assert name in ("rest", "free")
        film.encode(
            Path(sys.argv[1]) / (name + ".mp4"),
            1920,
            (frame(name, f) for f in range(120)),
        )

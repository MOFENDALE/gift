"""Remove the costume at the two hero poses. Use the uncovered V45 studies
for the exposed withers, paws and hip, registered to the actual contact print."""

from PIL import Image
from robe import HERE, Cub, a, cv, ease, np, studio

ART = HERE / "art"


class Uncovered(Cub):
    def coat(self):
        pass

    def leg(self, key):
        pass

    def paint(self, pic, m, box, uv):
        if m is a.flare[1]:
            m = cv.min(
                m,
                studio.mask(
                    "0 260/490 300/321 693/270 733/229 742/227 767/219 835/210 917/0 910"
                ),
            )
        super().paint(pic, m, box, uv)

    def head(self):
        # Complete the exposed contours before the cheek and beard overlap them.
        def stroke(c, d):
            q = studio.path(d) + np.array([-40, 560])
            q = q * self.s + (self.ox, self.oy)
            cv.fillPoly(
                self.rgb,
                [np.int32(np.rint(q * 8))],
                tuple(bytes.fromhex(c)),
                cv.LINE_AA,
                shift=3,
            )

        if self.rest:
            stroke(
                "771912",
                "294 315/306 354 252 406 264 437/261 422 260 411 264 401/254 413/265 364 296 351 286 300",
            )
            stroke("ba3324", "282 302/309 329 267 372 263 393/262 373 265 358 265 339")
        else:
            stroke(
                "771912",
                "344 142/381 207 279 215 289 258/286 251 287 233 297 220/286 224/320 190 340 191 344 142",
            )
            stroke("b7362b", "333 141/377 176 308 209 290 239/291 218 314 210 319 183")
            stroke(
                "691615",
                "395 372/405 451 386 477 346 507/351 495 352 496 328 509/365 494 397 467 395 372",
            )
            stroke("6b1413", "476 460/479 492 460 498 455 512/471 470 468 469 476 460")
            stroke("94271e", "511 471/494 486 477 492 458 506/469 486 474 475 478 465")
            stroke(
                "641916",
                "464 456/501 461/479 467/477 485 461 494 452 516/460 489 472 477 474 463",
            )
            stroke("8a221e", "479 464/507 469/476 481")
            stroke("631414", "963 523/973 556 985 581 1004 584/1010 584/978 545")
            stroke("992921", "965 516/967 541 993 581 1009 578/1021 561")
            stroke("641916", "848 335/873 356 895 395 923 437/876 410 851 363 848 335")
            stroke("91211c", "852 331/858 376 884 402 920 431/927 364")
        super().head()

    def trunk(self):
        from paint import Sheet

        s = Sheet(32)
        s.s = self.s
        s.origin = np.array([self.ox, self.oy])
        s.rgb = self.rgb
        im = studio.grade(studio.source("sbare"))

        def patch(im, edge, source, target, feather=None):
            m = cv.min(a.silhouette(im), studio.mask(edge, im.shape[:2]))
            m = cv.min(m, np.uint8(255 * ease((153.0 - im[:, :, 1]) / 38)))
            if feather is not None:
                m = np.uint8(m * feather)
            s.paint(im, m, source, target, pad=80)

        far = "658 671/691 669/746 842/648 823/639 808/627 793/631 781/605 712/647 688"
        foot = [(599, 656), (664, 668), (662, 751), (719, 801), (679, 828), (618, 809)]
        patch(
            im,
            far,
            foot,
            [
                (793, 881),
                (927, 868),
                (973, 1000),
                (1097, 1093),
                (1005, 1150),
                (912, 1124),
            ]
            if not self.rest
            else [
                (816, 923),
                (973, 944),
                (1031, 1024),
                (1154, 1097),
                (1070, 1150),
                (962, 1132),
            ],
        )
        if not self.rest:
            patch(
                im,
                "282 724/364 680/407 864/277 843/263 798/285 771",
                [(227, 699), (378, 703), (293, 810), (387, 823)],
                [(381, 908), (568, 930), (443, 1109), (593, 1116)],
            )
        super().trunk()
        # The warm exposed back has no shadow from the former cape.
        x0, y0 = int(self.ox + 245 * self.s), int(self.oy + 702 * self.s)
        area = self.rgb[
            y0 : int(self.oy + 1175 * self.s), x0 : int(self.ox + 693 * self.s)
        ]
        v, u = np.indices(area.shape[:2], dtype="f") / self.s
        air = np.exp(
            -(((v - (311 if self.rest else 155)) / 112) ** 2) - ((u - 208) / 209) ** 2
        )
        k = (
            air
            * ease((area[:, :, 0].astype("f") - 100) / 40)
            * ease((120.0 - area[:, :, 1]) / 48)
        )
        area[:] = area + (np.array([247, 74, 44]) - area) * (0.67 * k[:, :, None])
        y, x = np.mgrid[:960, :960].astype("f")
        if not self.rest:
            patch(
                im,
                "117 543/270 459/380 444/392 487/426 521/522 558/604 613/604 712/632 782/630 797/676 843/679 895/452 904/468 730/441 650/312 666/305 721/284 765/263 788/239 805/269 896/85 909/88 603/167 584/183 562",
                [
                    (153, 614),
                    (226, 519),
                    (358, 468),
                    (471, 557),
                    (596, 605),
                    (306, 684),
                    (444, 665),
                    (175, 890),
                    (237, 878),
                    (227, 818),
                    (510, 814),
                    (573, 878),
                    (658, 868),
                ],
                [
                    (159, 837),
                    (240, 725),
                    (427, 661),
                    (607, 733),
                    (808, 797),
                    (343, 929),
                    (585, 900),
                    (222, 1170),
                    (305, 1164),
                    (309, 1076),
                    (636, 1122),
                    (755, 1201),
                    (868, 1177),
                ],
                1 - ease((y - 537) / 132) * ease((x - 294) / 25) * ease((455 - x) / 12),
            )
        else:
            low = studio.grade(studio.source("flank"))
            ry, rx = np.mgrid[:896, :896].astype("f")
            patch(
                low,
                "159 552/149 470/173 418/310 370/435 381/481 416/478 559/371 564/317 567/301 602/282 618/224 636/210 636/222 650/228 670/227 700/81 714/121 605/129 574/136 563/158 560",
                [
                    (160, 551),
                    (203, 440),
                    (357, 386),
                    (433, 410),
                    (427, 518),
                    (324, 551),
                    (270, 625),
                    (150, 684),
                    (221, 680),
                    (118, 602),
                ],
                [
                    (114, 1002),
                    (210, 899),
                    (381, 835),
                    (513, 884),
                    (535, 980),
                    (321, 1070),
                    (252, 1168),
                    (47, 1168),
                    (130, 1161),
                    (-15, 1065),
                ],
                1 - ease((ry - 460) / 106) * ease((rx - 304) / 14),
            )
            patch(
                im,
                "427 572/579 581/604 712/632 782/630 797/676 843/679 906/458 910/454 702/442 666",
                [
                    (440, 620),
                    (590, 603),
                    (478, 728),
                    (591, 726),
                    (516, 820),
                    (619, 809),
                    (586, 881),
                    (652, 862),
                ],
                [
                    (565, 943),
                    (788, 916),
                    (601, 1065),
                    (770, 1059),
                    (657, 1152),
                    (807, 1109),
                    (757, 1204),
                    (867, 1184),
                ],
            )


def still(standing, on):
    s = (Cub if on else Uncovered)("home", 205 if standing else 52, 2880)
    s.h = 2160
    s.rgb = np.full((2160, 2880, 3), studio.PAPER, "uint8")
    s.s = 1.63 if standing else 2.07
    s.ox = 1440 - s.s * (635 if standing else 572)
    s.oy = (2020 if standing else 1980) - 1200 * s.s
    return Image.fromarray(
        cv.resize(s.compose(), studio.SIZE, interpolation=cv.INTER_AREA)
    )


if __name__ == "__main__":
    ART.mkdir(exist_ok=True)
    for pose in ("rest", "stand"):
        for state in ("off", "on"):
            still(pose == "stand", state == "on").save(ART / f"{pose}-{state}.png")

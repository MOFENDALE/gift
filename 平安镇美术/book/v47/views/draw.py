"""Four matching views. Geometry is expressed in the units of the source drawings."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
BOOK = HERE.parent
sys.path.insert(0, str(HERE))
import cv2 as cv
import numpy as np
import robe
import studio
from paint import Sheet
from PIL import Image
from tone import warm

a = robe.a


def art(version, name):
    return np.asarray(
        Image.open(BOOK / version / "art" / (name + ".png")).convert("RGB")
    )


def cut(im, edge):
    return cv.min(a.silhouette(im), studio.mask(edge, im.shape[:2]))


def side():
    s = Sheet(2160)
    s.rgb = studio.side("A")
    s.origin = np.array([54, 54])
    s.s = 1.87 * 1.125
    bare = s.rgb.copy()
    # The near cuffs follow the resting ankle axes rather than the cape.
    h = studio.mask(
        "109 985/398 971/331 1130/308 1130/304 1127/305 1136/278 1134 273 1129 267 1124/251 1136 227 1135 215 1121/203 1128 184 1122 179 1117/161 1114 157 1107 152 1103/109 1103"
    )
    s.paint(
        a.C,
        cv.min(h, a.HIND),
        [(174, 1000), (346, 1017), (312, 1122), (156, 1104), (222, 1089)],
        [(137, 526), (285, 552), (214, 642), (103, 606), (173, 607)],
        depth=0.33,
    )
    w = studio.mask(
        "571 868/767 865/795 992/819 1020/878 1041/868 1091/848 1090/817 1086 810 1080 805 1077/802 1095 771 1096 754 1091/746 1103 726 1116 716 1119/700 1147 665 1141 658 1143/641 1132/616 1134/606 1096/621 1081/571 1016"
    )
    s.paint(
        a.C,
        cv.min(w, a.NEAR),
        [
            (577, 955),
            (679, 931),
            (772, 945),
            (598, 1016),
            (650, 1137),
            (713, 1103),
            (849, 1090),
        ],
        [
            (413, 590),
            (462, 546),
            (524, 535),
            (469, 679),
            (634, 691),
            (638, 638),
            (640, 539),
        ],
        depth=0.29,
        pad=95,
    )
    # Keep the profile whiskers free. Drape the existing three rolls across
    # the round haunch, lifting the leading corner over the tucked forearm.
    pic, m = robe.cloth()
    m = cv.subtract(m, a.HEAD)
    s.paint(
        pic,
        m,
        [
            (125, 966),
            (186, 843),
            (237, 767),
            (306, 700),
            (384, 691),
            (453, 649),
            (571, 700),
            (177, 1021),
            (310, 1016),
            (375, 958),
            (443, 1000),
            (434, 1050),
            (532, 966),
            (571, 929),
            (636, 823),
        ],
        [
            (121, 563),
            (175, 469),
            (218, 425),
            (288, 381),
            (370, 367),
            (426, 357),
            (525, 396),
            (176, 590),
            (277, 598),
            (322, 561),
            (367, 587),
            (362, 622),
            (438, 558),
            (459, 530),
            (514, 474),
        ],
        depth=0.4,
    )
    # Restore V46's face and beard using its exact registration.
    sk = studio.grade(studio.source("sbare"))
    head = cut(
        sk,
        "317 25/921 45/910 749/720 701/693 680/681 654/663 651/646 641/626 628/610 611/577 584/541 568/513 553/496 555/455 533/429 518/406 497/388 472/334 402",
    )
    pts = np.array([(317, 30), (915, 35), (321, 750), (919, 750)])
    s.paint(sk, head, pts, pts * 0.95 + (43, 23))
    # Restore the untouched face, ground and fur outside the clothing window.
    s.rgb[:695] = bare[:695]
    s.rgb[1540:] = bare[1540:]
    s.rgb[:, 1440:] = bare[:, 1440:]
    s.rgb[:917, 964:] = bare[:917, 964:]
    return bare, s.rgb


# Same lens for the three standing pairs. V45 used the silhouettes of
# V42's three sheets; registering at their original square preserves toe axes.
def standing(name):
    old, base, feet, edge = {
        "front": (
            "front3",
            746,
            [(256, 735, 110), (550, 735, 110), (350, 683, 73), (457, 685, 60)],
            "220 431/233 443 248 449 279 454/302 453/411 488/532 454/571 455 598 449 609 433/660 471/669 756/146 763/176 563/199 555/199 525/204 522/211 469/200 467 197 461 197 458/201 448 210 445 220 431",
        ),
        "rear": (
            "rear2",
            728,
            [(241, 699, 92), (431, 718, 106), (534, 704, 82), (350, 669, 66)],
            "294 366/294 329 389 332 502 371/583 398 578 431/642 495/635 744/22 744/22 307/217 307/240 405/294 378",
        ),
        "back": (
            "back7",
            746,
            [(271, 734, 115), (536, 734, 112)],
            "216 435/255 430/279 363 534 359 563 431/595 449/694 556/682 763/135 763/125 557",
        ),
    }[name]
    im = art("v45", name).copy()
    fabric = warm(art("v42", old))
    n = fabric.shape[0]
    s = Sheet(2160)
    s.rgb = np.full((1620, 2160, 3), studio.PAPER, "uint8")
    s.s = 1390 / (base - {"front": 65, "rear": 52, "back": 36}[name])
    s.origin = np.array((1080 - n * s.s / 2, 1500 - base * s.s))
    s.shade(400, base - 12, 370, 67, 0.23)
    for x, y, r in feet:
        s.shade(x, y, r, 27, 0.44)
    xy = np.array([(0, 0), (0, n), (n, n), (n, 0)])
    silhouette = a.silhouette(im)
    if name == "front":
        # Colour the secondary tuft below the dark chin line, retaining its brushwork.
        m = studio.mask(
            "346 609/362 626 365 627 378 632/374 621/384 632 390 640 409 646/408 631/416 648 434 654 442 658/454 667 460 674 466 688/474 670 489 657 497 653/516 643 533 627 542 611/542 637/563 626 586 607 590 584/604 612/524 708/449 731/337 685",
            im.shape[:2],
        )
        k = robe.ease((im[:, :, 1].astype("f") - 36) / 85) * (m / 255)
        red = im.astype("f")
        grain = red[:, :, 1:2]
        red += (np.array([93, 10, 12]) + grain * [0.445, 0.122, 0.065] - red) * k[
            ..., None
        ]
        im = np.uint8(red)
    bare_sheet = s.rgb.copy()
    s.paint(im, silhouette, xy * (im.shape[0] / n), xy, pad=0)
    bare = s.rgb
    s.rgb = bare_sheet
    # Clear only the fur silhouette underneath the clothing before painting
    # the wider coat and its narrower cuffs. Preserve the tail attachment.
    clear = {
        "front": "209 466/280 474/406 542/560 465/607 461/710 563/715 783/98 775/117 633/206 602/211 570",
        "rear": "18 330/203 314/290 363/381 389/556 432/677 577/657 746/10 743",
        "back": "195 460/256 435/279 366 534 362 561 437/721 481/684 768/127 772",
    }[name]
    oldcut = cv.subtract(
        silhouette, cv.resize(studio.mask(clear, (n, n)), im.shape[:2])
    )
    s.paint(im, oldcut, xy * (im.shape[0] / n), xy, pad=0)
    cloth = cut(fabric, edge)
    if name == "back":
        # Ease the hem round the rightward tip of the bare tail.
        pts = xy.tolist() + [
            (302, 650),
            (330, 640),
            (355, 628),
            (370, 676),
            (348, 592),
            (356, 550),
            (364, 517),
            (396, 506),
            (428, 547),
            (446, 600),
            (520, 565),
            (485, 659),
            (303, 520),
            (382, 455),
            (290, 713),
            (525, 707),
        ]
        dest = xy.tolist() + [
            (302, 650),
            (352, 640),
            (368, 625),
            (398, 668),
            (349, 592),
            (362, 550),
            (377, 518),
            (396, 507),
            (430, 547),
            (446, 600),
            (520, 565),
            (485, 659),
            (303, 520),
            (382, 455),
            (290, 713),
            (525, 707),
        ]
        for tx, ty in [
            (260, 420),
            (560, 420),
            (405, 380),
            (228, 615),
            (246, 681),
            (310, 680),
            (292, 747),
            (360, 734),
            (520, 687),
            (524, 745),
        ]:
            pts.append((tx, ty))
            dest.append((tx, ty))
        s.paint(fabric, cloth, pts, dest, pad=0)
        m = studio.mask(
            "362 522/375 507 394 500 407 507/408 530 416 520 436 549/436 541/451 561 462 562 460 588/465 579/468 625 438 657 402 670/385 669 367 658 359 647/364 647/355 635/367 637/346 590/357 596/352 565 362 537 369 522",
            (n, n),
        )
        s.paint(im, cv.resize(m, im.shape[:2]), xy * (im.shape[0] / n), xy, pad=0)
    elif name == "front":
        # Spread the far rear toes to the bare drawing's stance.
        patch = np.s_[610:714, 313:429]
        y, x = np.mgrid[610:714, 313:429].astype("f")
        reach = (
            robe.ease((y - 627) / 38)
            * robe.ease((x - 321) / 86)
            * robe.ease((429 - x) / 17)
        )
        for layer in (fabric, cloth):
            layer[patch] = cv.remap(layer, x - 20 * reach, y, cv.INTER_CUBIC)
        s.paint(fabric, cloth, xy, xy, pad=0)
        # Complete the far anklet with the opposite cuff, behind the near shin.
        sleeve = cut(
            fabric,
            "445 635/455 632/491 635/501 662/495 676/490 693/470 690/454 681/447 663",
        )
        s.paint(
            fabric,
            sleeve,
            [(445, 635), (497, 635), (496, 693), (467, 687)],
            [(379, 637), (324, 636), (325, 676), (365, 674)],
        )
        chin = studio.mask(
            "266 434/289 457/272 481 271 497 275 507/279 501/291 528/295 518/307 546 320 553 338 564/333 546/344 566 354 570 363 577/364 560/377 586 407 591 415 614/423 592 445 578 457 563/453 575/473 563 480 548 484 537/484 566/511 552 521 534 526 515/532 540/548 525 558 494 542 455/556 436/405 402",
            (n, n),
        )
        s.paint(im, cv.resize(chin, im.shape[:2]), xy * (im.shape[0] / n), xy, pad=0)
    else:
        s.paint(fabric, cloth, xy, xy, pad=0)
        # The clasp wraps away from the light toward the rib on the right.
        s.paint(
            *robe.panel(),
            [
                (310, 930),
                (375, 958),
                (438, 930),
                (544, 903),
                (538, 972),
                (443, 1000),
                (431, 1051),
                (357, 1028),
            ],
            [
                (390, 573),
                (432, 578),
                (466, 551),
                (544, 510),
                (542, 558),
                (487, 598),
                (479, 631),
                (423, 629),
            ],
            depth=0.32,
        )
    # Carry the original toe highlights through both states.
    # Keep all joins inside the ink contour.
    y, x = np.ogrid[:1620, :2160]
    x = (x - s.origin[0]) / s.s
    y = (y - s.origin[1]) / s.s
    if name == "front":
        k = robe.ease((y - 698) / 16)
    elif name == "back":
        k = robe.ease((y - 705) / 11)
    else:
        k = robe.ease((y - np.select([x < 310, x < 480], [668, 690], 676)) / 12)
    same = (
        (bare[:, :, 1] < 105)
        & (s.rgb[:, :, 1] < 105)
        & (bare[:, :, 0] > 105)
        & (s.rgb[:, :, 0] > 105)
    )
    k = k * cv.GaussianBlur(
        cv.erode(np.uint8(same), np.ones((7, 7), "uint8")).astype("f"), (9, 9), 2
    )
    if name == "rear":
        k = np.maximum(
            k,
            robe.ease((213 - x) / 29)
            * robe.ease((516 - y) / 14)
            * robe.ease((y - 336) / 18),
        )
    s.rgb[:] = np.rint(s.rgb + (bare.astype("f") - s.rgb) * k[..., None] * 0.64)
    # Seat the existing toe outlines on the same paper row. The source
    # studies differ by up to three output pixels at the planted feet.
    if name != "back":
        yy, xx = np.mgrid[1350:1540, 0:2160].astype("f")
        if name == "front":
            shift = 3 - 2 * robe.ease((xx - 880) / 240)
            start = 1406 - 46 * robe.ease((xx - 902) / 48) * robe.ease(
                (1100 - xx) / 120
            )
        else:
            shift = (
                2
                - 2 * robe.ease((xx - 875) / 49)
                + robe.ease((xx - 1030) / 50)
                + 2 * robe.ease((xx - 1265) / 40)
            )
            start = (
                1369
                + 68 * robe.ease((xx - 995) / 91)
                - 57 * robe.ease((xx - 1265) / 40)
            )
        shift *= robe.ease((yy - start) / 48) * robe.ease((1536 - yy) / 27)
        s.rgb[1350:1540] = cv.remap(s.rgb, xx, yy + shift, cv.INTER_CUBIC)
    return bare, s.rgb


def export(view):
    off, on = side() if view == "side" else standing(view)
    assert np.array_equal(off[:608], on[:608])

    def bottom(frame):
        return np.where(frame[:, :, 1] < 112)[0].max()

    assert bottom(off) == bottom(on)
    assert np.count_nonzero(cv.absdiff(off, on) > 32) > 200000
    for variant, pic in zip(["off", "on"], [off, on]):
        target = HERE / "art" / f"{view}-{variant}.png"
        im = Image.fromarray(pic)
        assert im.size == studio.SIZE and im.mode == "RGB"
        assert all(
            im.getpixel((x, y)) == studio.PAPER for x in (0, 2159) for y in (0, 1619)
        )
        im.save(target)
        with Image.open(target) as check:
            assert np.array_equal(np.asarray(check), pic)
        print(target.name, flush=True)


if __name__ == "__main__":
    for view in sys.argv[1:] or ["front", "side", "rear", "back"]:
        export(view)

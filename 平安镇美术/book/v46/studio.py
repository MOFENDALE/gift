"""Read-only V41–45 originals, render four alternatives under identical occluders."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "v45"
sys.path[:0] = list(map(str, (PREV, PREV / "roll", HERE.parent / "v44")))
import cv2 as cv
import film
import numpy as np
import render
import roll
from brush import Wash, blend, paint, path, rgb
from design import grade
from fur import ease, source
from PIL import Image

SIZE = (2160, 1620)
PAPER = (255, 249, 239)
ART = HERE / "art"
NAMES = {"A": "朱红软绒", "B": "金绣同源", "C": "天生瑞纹", "D": "暖杏幼兽"}
POSES = ("rest", "stand", "side", "up")


def mask(stroke, shape=(1280, 1280)):
    m = np.zeros(shape, "uint8")
    cv.fillPoly(m, [np.rint(path(stroke) * 8).astype("i")], 255, cv.LINE_AA, shift=3)
    return m


def ink_edge(img, m):
    width = cv.GaussianBlur(
        cv.distanceTransform((m > 118).astype("uint8"), cv.DIST_L2, 5), (5, 5), 0.85
    )
    blend(img, "8e251d", ease((18 - width) / 16) * 0.26)
    blend(img, "641913", ease((4.3 - width) / 1.8))
    return np.uint8(img.clip(0, 255))


def warm_base(u, v):
    im = np.full((*u.shape, 3), rgb("b32b24"), "f")

    def fog(x, y, sx, sy):
        return np.exp(-(((u - x) / sx) ** 2) - ((v - y) / sy) ** 2)

    blend(im, "eb4933", fog(162, 15, 170, 90))
    blend(im, "fb643b", 0.48 * fog(146, 40, 112, 44))
    return im


# Pressure marks end in unequal broad tufts. The central weight stays on the floor.
EDGES = {
    "A": "236 903/280 942 318 987 387 1006/373 1006/410 1026 455 1025/448 1029/496 1033 545 1033 574 1029/568 1032/620 1030 686 1007 718 979",
    "B": "236 904/286 977 371 1005 418 1014/413 1017/463 1031 512 1032 566 1029/555 1033/645 1029 688 998 718 979",
    "C": "236 896/290 969 320 975 384 1004/367 1001/410 1022 443 1023/437 1026/462 1030 537 1035 578 1027/570 1032/650 1027 702 989 718 979",
    "D": "236 909/270 946 327 995 366 1004/353 1004/378 1015 400 1016/391 1018/460 1033 528 1035 569 1029/565 1032/632 1027 677 1007 718 979",
}


def undercoat(scheme, standing):
    y, x = np.mgrid[685:1060, 220:820].astype("f")
    m = mask(
        EDGES[scheme]
        + "/792 941 802 900/806 841 748 750 708 741/565 682 348 686 236 777"
    )
    m = m[685:1060, 220:820]
    if standing:
        u = (x - 388) * 1.36
        v = (y - 934) * 1.06 + 0.077 * (x - 500)
    else:
        u = (x - 347) * 0.93
        v = y - 935 + 0.0007 * (x - 497) ** 2 + 0.044 * (x - 497)
    im = warm_base(u, v)
    w = Wash(im, u, v)
    # Folds at the planted hind thigh and the near elbow, not engraved hair.
    w.dab(
        "831b1b",
        0.46,
        "-37 30/4 41 17 61 64 69/33 68 19 61 13 58/19 64 24 69 29 71/-18 65 -23 59 -37 57",
        1,
    )
    w.dab(
        "90221b",
        0.58,
        "211 97/246 79 262 56 270 38/270 48 267 58 266 60/281 44 286 27 287 19/324 21/317 108",
        2,
    )
    w.dab(
        "98221c",
        0.61,
        "16 82/52 94 96 94 113 92/109 89 105 86 102 83/129 94 192 96 231 83/220 87 214 92 211 94/296 70/294 128/14 128",
        1.1,
    )
    occlusion = (
        1
        - 0.21 * ease((v - 59) / 43)
        - 0.17 * ease((52 - u) / 70)
        - 0.20 * ease((u - 217) / 85)
        - 0.19 * ease((31 - v) / 48)
    )
    paint(im, occlusion, u, v, scheme)
    patch = np.zeros((1280, 1280, 3), "uint8")
    patch[685:1060, 220:820] = ink_edge(im, m)
    alpha = np.zeros((1280, 1280), "uint8")
    alpha[685:1060, 220:820] = m
    return patch, alpha


class Edit(film.Cub):
    def trunk(self):
        # Keep F052's hip fold and all later passes (contact, forepaws, cloth, shadow, head).
        self.skin = undercoat(self.scheme, not self.bent)
        super().trunk()

    def paint(self, pic, matte, box, uv):
        if pic is film.pad()[0]:
            pic, matte = self.skin
        super().paint(pic, matte, box, uv)


def dressed(scheme, standing):
    f = 205 if standing else 52
    if scheme == "44":
        s = render.Stage(render.pose(f), 2880)
    elif scheme == "45":
        s = film.Cub("home", f, 2880)
    else:
        s = Edit("home", f, 2880)
        s.scheme = scheme
    s.h = 2160
    s.rgb = np.full((2160, 2880, 3), PAPER, "uint8")
    s.s = 1.63 if standing else 2.07
    s.ox = 1440 - s.s * (635 if standing else 572)
    s.oy = (2020 if standing else 1980) - 1200 * s.s
    return s.compose()


def supine(kind):
    # At V45's F164 the shoulder and near hip have settled. Leave the centre
    # free; the insignia belongs to the curved flanks, not to a flat bib.
    f = 164
    s = roll.Sheet(2880)
    s.rgb = np.full((2160, 2880, 3), PAPER, "uint8")
    s.s = 2.88
    s.origin = np.array([1440, 1080]) - np.array([461, 448]) * s.s
    s.shade(436, 677, 614, 91, 0.27)
    s.shade(330, 671, 320, 60, 0.42)
    s.shade(254, 675, 147, 33, 0.44)
    s.shade(126, 704, 128, 29, 0.30)
    s.shade(675, 696, 242, 48, 0.38)
    s.shade(645, 703, 162, 28, 0.49)
    s.shade(151, 686, 210, 43, 0.14)
    roll.tail(s, f)
    roll.kick(s, f)
    y, x = np.mgrid[297:712, 141:621].astype("f")
    m = mask(
        "157 522/151 455 192 396 223 381/215 381/235 367 252 362 262 361/251 359/284 346 320 345 334 342/327 338/375 331 437 329 459 334/454 330/514 336 547 354 587 408/581 401/625 460 602 551 568 584/576 581/547 631 451 673 352 668/363 664/328 670 301 663 281 652/284 657/198 634 149 585 157 522",
        (720, 660),
    )[297:712, 141:621]
    a = (x - 385) / 223
    b = (y - 496 + 19 * a) / 173
    r = a**2 + b**2
    u = (x - 220) * 0.94 + 0.14 * (y - 475)
    v = (y - 410) * 0.61 + 18 * a**2 - 12 * a
    im = warm_base(u, v * 0.56)
    blend(im, "ff7e45", 0.21 * ease((0.74 - r) / 0.8))
    broad = Wash(im, (x - 155) * 0.7, (y - 370) * 0.4)
    broad.dab(
        "8f1b19",
        0.53,
        "-8 26/9 0 43 -6 65 -9/35 0 16 20 16 34/27 23/16 47 20 54 29 65/31 57/36 74 64 72 83 76/85 82/129 80 140 87 161 94/139 83/190 99 197 86 219 83/223 73/247 64 249 6 210 -28/319 -10/320 133/-19 132",
        1.42,
    )
    broad.dab(
        "ac2417",
        0.44,
        "139 -16/185 -7 173 27 186 42/181 40/196 63 222 66 214 79/231 63 233 55 229 42/243 60/284 32/274 -24",
        1,
    )
    broad.dab(
        "ff935a",
        0.45,
        "5 34/21 11 38 0 66 -2/59 0 56 3 54 4/76 -3 93 -2 112 5/69 2 47 14 36 20/51 16/16 26 20 33 5 34",
        0.7,
    )
    broad.dab(
        "ff7944",
        0.36,
        "68 60/81 66 120 56 139 59/131 54/171 54 171 65 193 62/179 67 178 73 162 76/167 72/144 85 120 77 93 69/103 70/91 65 72 67 68 60",
        0.7,
    )
    w = Wash(im, u, v)
    w.dab(
        "ff9863",
        0.36,
        "-25 49/0 -42 53 -30 85 -35/59 -26 43 -15 42 -9/67 -24 122 -19 147 -15/82 -11 70 23 35 33/57 21/27 52 -10 77 -25 49",
        3,
    )
    w.dab(
        "bc3021",
        0.46,
        "94 115/144 114 207 103 249 87/237 98 204 109 193 111/209 110 219 108 222 106/184 138 124 126 94 115",
        1,
    )
    w.dab(
        "d13921",
        0.56,
        "118 111/133 107 136 96 125 90/147 97 166 106 195 95/165 118 152 102 118 111",
        1.4,
    )
    shadow = (
        1
        - 0.29 * ease((r - 0.37) / 0.62)
        - 0.10 * ease((a - 0.27) / 0.56)
        - 0.16 * ease((b - 0.31) / 0.7)
    )
    if kind in "BC":
        # Lay the scroll on the exposed left rib. Recede round the away side.
        u = (x - 206) * 1.28 + 0.36 * (y - 462)
        v = (y - 389) * 0.88 + 30 * a * a - 18 * a
    if kind == "D":
        u = (x - 194) * 0.89 + 0.16 * (y - 450)
        v = (y - 369) * 0.43 + 19 * a * a - 5 * a
    paint(im, shadow, u, v, kind)
    pts = [
        [191, 447],
        [255, 392],
        [417, 349],
        [558, 409],
        [584, 511],
        [514, 605],
        [314, 644],
        [205, 589],
    ]
    s.paint(ink_edge(im, m), m, pts, np.array(pts), (141, 297), pad=72)
    # Tuck the closed upper edge of the haunch into the flank.
    area = s.rgb[836:1730, 433:1440]
    deep = area.copy()
    roll.thigh(s, f)
    yy, xx = np.mgrid[836:1730, 433:1440].astype("f")
    xx = (xx - s.origin[0]) / s.s
    yy = (yy - s.origin[1]) / s.s
    join = ease((xx + 0.31 * (yy - 570) - 347) / 66) * ease((684 - yy) / 54)
    join *= ease((yy - 487) / 37)
    area[:] = area * (1 - join[..., None]) + deep * join[..., None]
    roll.high(s, f)
    src, dst = roll.low(f)
    roll.link(s, 0.37 * dst[4] + 0.63 * dst[6], (518, 456), (41, 63), 0.96)
    shoulder = s.rgb[465:1215, 849:1590]
    base = shoulder.copy()
    s.layer(roll.part("curl"), src, dst, pad=35, depth=0.22)
    fringe = (shoulder[:, :, 1] > base[:, :, 1] + 20.0) & (base[:, :, 1] < 118)
    shoulder[fringe] = base[fringe]
    roll.head(s, f)
    return s.rgb


def side(kind):
    # Grounded profile: bare haunch and two front paws from flank, the true
    # profile face from sbare. Do not bring over the costume from right4.
    s = np.full((1620, 2160, 3), PAPER, "uint8")
    y, x = np.mgrid[0:1620, 0:2160].astype("f") / 1.125
    x = (x - 48) / 1.87
    y = (y - 48) / 1.87

    def shadow(cx, cy, w, h, d):
        blend(
            s0,
            "8b4230",
            d * np.maximum(0, 1 - ((x - cx) / w) ** 2 - ((y - cy) / h) ** 2) ** 3,
        )

    s0 = s.astype("f")
    shadow(437, 667, 646, 95, 0.28)
    shadow(407, 672, 260, 28, 0.62)
    shadow(685, 696, 168, 24, 0.61)
    shadow(143, 683, 143, 23, 0.60)
    shadow(800, 670, 138, 26, 0.42)

    def layer(pic, m, X, Y):
        im = cv.remap(pic, X, Y, cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
        a = cv.remap(m, X, Y, cv.INTER_LINEAR) / 255.0
        blend(s0, im, a)

    flank = grade(source("flank"))
    fy, fx = np.mgrid[0:896, 0:896].astype("f")
    m = render.a.silhouette(flank)
    m = cv.min(
        m,
        mask(
            "0 238/218 245/380 319/548 442/570 575/665 608/746 641/794 609 857 579 879 630/885 754/0 770",
            m.shape,
        ),
    )
    toe = (
        ease((fx - 611) / 56)
        * ease((fy - 558) / 58)
        * ease((flank[:, :, 1].astype("f") - 55) / 80)
    )
    flank = np.uint8(flank * (1 - toe[..., None] * [0.16, 0.66, 0.59]))
    layer(flank, m, x, y)
    h = mask(
        "223 541/266 418 452 395 518 483/543 563 514 618 485 638/471 653 450 676 384 671/389 674/360 674 342 669 324 657/333 667/292 653 221 587 223 541",
        m.shape,
    )
    u = (fx - 282) * 1.61
    v = (fy - 550) * 1.05 + 0.0019 * (fx - 405) ** 2
    im = warm_base(u, v)
    w = Wash(im, u, v)
    w.dab("9c2720", 0.58, "9 8/47 20 31 62 106 76/28 77 9 62 9 8", 2)
    w.dab(
        "a72c1a",
        0.35,
        "65 73/91 90 117 79 131 85/159 99 230 96 296 68/281 80/316 66/307 135/-28 137/-30 117/50 111 63 94 65 73",
        0.6,
    )
    shade = (
        1
        - 0.245 * ease((v - 54) / 63)
        - 0.18 * ease((78 - u) / 62) * ease((fy - 494) / 81)
        - 0.24 * ease((u - 168) / 116) * ease((fy - 498) / 96)
    )
    paint(im, shade, u, v, kind)
    blend(im, flank, ease((558 - fy) / 65))
    layer(ink_edge(im, h), cv.min(h, np.uint8(ease((fy - 470) / 46) * 255)), x, y)
    leg = mask(
        "0 220/261 445/315 493 330 570 296 610/264 644 211 642/217 668/217 744/0 733",
        m.shape,
    )
    # A continuous chest plane beneath the beard and both wrists.
    neck = mask("464 442/629 474/780 647/592 650/489 649/467 588", m.shape)
    shoulder = warm_base(fx - 435, fy - 527)
    shoulder *= 0.68
    layer(ink_edge(shoulder, neck), neck, x, y)
    arm = mask(
        "417 420/427 548/435 563/432 597/437 591/439 624/443 618/450 650/450 646/474 697/513 777/884 750/886 354",
        m.shape,
    )
    # Exclude the old blonde fur at the crook of the thigh and along the foreleg.
    old = (fx > 262) & (fx < 468) & (fy > 552) & (fy < 660)
    keep = np.where(old, np.clip((150 - flank[:, :, 1].astype("f")) / 44, 0, 1), 1)
    limb = cv.min(m, cv.max(leg, arm)) * keep
    limb *= 1 - ease((fx - 408) / 18) * ease((471 - fx) / 24) * ease((566 - fy) / 55)
    layer(flank, np.uint8(limb), x, y)
    # Block out the obsolete muzzle and open sliver above the wrist.
    wedge = mask(
        "466 480/580 504/636 614/587 599 557 593 527 596/512 591 499 578 494 562/491 570/472 545 466 511 466 480",
        m.shape,
    )
    tuck = warm_base(fx - 475, fy - 511)
    tuck *= (0.81 - 0.24 * ease((fx - 492) / 115))[..., None]
    tufts = Wash(tuck, fx - 465, fy - 501)
    tufts.dab(
        "80211b",
        0.74,
        "2 -24/107 3/168 108/106 80 83 80 66 61/74 74/49 66 38 38 22 29/26 38/10 15 2 -6",
        1.1,
    )
    layer(ink_edge(tuck, wedge), wedge, x, y)
    bare = grade(source("sbare"))
    head = mask(
        "317 25/921 45/910 749/720 701/693 680/681 654/663 651/646 641/626 628/610 611/577 584/541 568/513 553/496 555/455 533/429 518/406 497/388 472/334 402",
        bare.shape[:2],
    )
    layer(
        bare, cv.min(render.a.silhouette(bare), head), (x - 43) / 0.95, (y - 23) / 0.95
    )
    return np.uint8(s0.clip(0, 255))


def make(k, p):
    if p == "side":
        img = side(k)
    elif p == "up":
        img = supine(k)
    else:
        img = dressed(k, p == "stand")
    return Image.fromarray(cv.resize(img, SIZE, interpolation=cv.INTER_AREA))


if __name__ == "__main__":
    for p in POSES:
        for k in ("44", "45", *NAMES) if p == "rest" else NAMES:
            if sys.argv[1:] and k not in sys.argv[1:] and p not in sys.argv[1:]:
                continue
            make(k, p).save(ART / f"{p}-{k}.png")
            print(p, k, flush=True)

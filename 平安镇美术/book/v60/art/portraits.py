"""以 V5.1 斜前、V5.2 正侧背为不同原画，不镜像印样。"""

from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

from .brush import palette, tint
from .pen import Pen
from .regalia import blade, brocade, coin, eyebrow, flash, pinion, sun, whisker, wing
from .silk import bloom, leaf, peach_coin, peach_pin

BOOK = Path(__file__).resolve().parents[2]


def ground(lion, view):
    source = BOOK / ("v51/art" if view == "01" else "v52/art") / (view + ".png")
    a = np.array(Image.open(source).convert("RGB"))
    if lion == "red":
        return Image.fromarray(a)
    out = np.empty_like(a)
    for row in range(0, 2048, 128):
        out[row : row + 128] = tint(a[row : row + 128], lion, "body")
    # Preserve the clean paper and the four small pools of warm bounce under the toes.
    mask = (a[:, :, 0] < 211).astype("uint8")
    if lion == "pink":
        mask = cv.dilate(mask, np.ones((13, 13), np.uint8))
    else:
        mask[a[:, :, 1] < 150] = 1
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    outside = cv.floodFill(mask, None, (1, 1), 2)[1] == 2
    if lion == "black" and view == "01":
        outside[490:848, 1462:1745] = False
        outside[420:730, 1513:1708] = False
        outside[519:884, 806:1150] = False
    out[outside] = a[outside]
    del mask
    return textiles(out, a, lion, view, outside)


def drop(p, colour="DF3764"):
    p.line("M0 -6 Q-5 53 -1 95", "802D30", 8)
    p.line("M-1 -6 Q-6 53 -2 95", "FFD063", 4)
    for y, r in ((20, 8), (53, 12), (79, 7)):
        p.bead(-2, y, r)
    p.path(
        "M-3 83 C17 109 29 137 3 152 Q-29 144 -3 83Z",
        (-9, 114, 35, 46, "FFF9ED", colour, "832D3C"),
        4,
        "83332E",
    )
    p.path("M-5 98 Q-7 129 7 137 Q-16 141 -5 98Z", "FFD0BD", alpha=0.92)
    p.line("M-14 102 Q-2 116 11 100", "FFC15B", 5)
    p.bead(3, 151, 5)


def eye(p, c1, c2, ink="3F1023", gold="FFC675", petals=False):
    # The lower iris reflects the terrace. The small warm catchlight faces inwards.
    p.oval(0, 0, 100, 114, (-8, 96, 119, 165, gold, c1, c2), 7, ink)
    for k in range(11):
        q = p.at(0, 0, 1, -67 + k * 13)
        q.path("M0 76 L3 96 L8 77Z", gold, alpha=0.28)
    p.oval(8, -2, 77, 89, (2, 72, 81, 106, c2, ink), 4, ink)
    p.path(
        "M-81 67 Q-103 -48 -54 -80 Q0 -142 83 -65 Q53 -72 19 -70 Q-58 -59 -81 67",
        ink,
        alpha=0.29,
    )
    p.oval(37, -33, 25, 26, "FFFDFA")
    p.oval(-51, -47, 13, 16, "FFFAEA")
    p.oval(11, -59, 4, 4, "FFE6CF")
    p.path("M-68 45 Q-36 97 43 90 Q-26 116 -68 45", gold, alpha=0.85)
    if petals:
        p.path("M-41 54 C-59 48 -56 32 -50 32 Q-37 34 -41 54", "FFE5AF")
    else:
        p.oval(-49, 57, 7, 11, "FFDA8B")
        p.oval(65, 47, 8, 7, "FFF5C4")


def petal_brow(p):
    p.path(
        "M134 108 Q92 69 19 71 Q-74 69 -124 5 Q-79 19 -68 11 C-91 -12 -108 -60 -93 -73 Q-66 -66 -47 -48 Q-48 -83 -30 -87 Q57 -74 134 108Z",
        (-60, -28, 176, 141, "FFFCE9", "FFD6BF", "EE6E84"),
        4.3,
        "A9334D",
    )
    p.path(
        "M122 92 Q95 33 68 21 Q54 9 45 -13 Q82 14 122 92 M111 89 Q77 58 41 35 Q-1 7 -17 -49 Q20 -10 48 -8 Q74 21 111 89 M-66 -42 Q-28 14 49 35 Q9 30 -26 16 Q-56 -3 -66 -42",
        "FFFAED",
    )
    p.path(
        "M-85 18 Q-23 55 64 43 Q16 36 -31 10 Q16 62 92 60 Q-28 81 -85 18 M-89 -59 Q-56 -10 8 11 Q-11 -38 -23 -72 Q-38 -22 -18 -3 Q-65 -21 -89 -59",
        "F58087",
        alpha=0.68,
    )
    p.path(
        "M-82 -28 Q-42 10 52 32 Q-17 29 -82 -28 M-55 51 Q-13 69 70 52 Q15 69 -55 51",
        "FFF5D7",
    )


def pink_pose(p):
    # Lower the outer corners of the eyes and build a two-level lash with petal tips.
    eye(p.at(1036, 758, 1.08, -8, 1.047), "DC5979", "8B254E", petals=True)
    eye(p.at(1618, 723, 0.726, 5, 0.967), "DC5979", "8B254E", petals=True)
    p.path(
        "M849 699 Q898 596 991 606 Q1124 605 1148 734 Q1104 631 1002 642 Q902 640 859 698",
        "57192B",
    )
    p.path(
        "M984 613 C899 623 824 631 795 590 Q807 641 875 645 Q833 654 802 635 Q843 697 948 630Z",
        "652034",
    )
    p.line("M837 610 Q887 629 958 611", "FFD590", 4)
    p.path(
        "M1545 680 Q1598 551 1684 591 Q1740 600 1762 564 Q1751 605 1729 614 Q1750 612 1757 603 Q1754 632 1713 634 Q1638 540 1545 680Z",
        "56192C",
    )
    petal_brow(p.at(884, 503, 1.12, -9))
    petal_brow(p.at(1703, 452, -0.76, 6, 0.92))
    # Soft red pinches on the cheeks, little petal-shaped flecks in reflected light.
    for x, y, s, a in [(972, 968, 1, -11), (1679, 902, -0.78, 12)]:
        q = p.at(x, y, s, a, abs(s) * 0.76)
        q.path(
            "M-79 -3 Q-34 43 59 12 Q20 40 -9 47 Q-59 41 -79 -3", "DB4867", alpha=0.88
        )
        q.path(
            "M-12 32 Q-33 0 -59 6 Q-58 28 -12 32 M-10 27 Q-23 -6 -5 -15 Q8 3 -10 27 M-4 33 Q18 5 52 0 Q36 31 -4 33",
            "FFEDD1",
        )
    # Pearl, tucked beneath a rim of gilt. No sponsor lettering on the mirror.
    p.oval(
        1348, 559, 68, 66, (-21, -29, 76, 98, "FFFFF6", "FFE2D1", "F29490"), 4, "A34B37"
    )
    p.path(
        "M1291 571 Q1352 627 1404 564 Q1396 616 1333 622 Q1304 609 1291 571",
        "F06D78",
        alpha=0.65,
    )
    p.oval(1329, 533, 23, 16, "FFFEED")
    p.oval(1367, 531, 7, 9, "FFF9D9")
    # A filigree crescent hugging the horn.
    p.path(
        "M1249 173 Q1268 143 1333 145 Q1276 155 1264 186 Q1253 190 1249 173",
        "FFF5CB",
        alpha=0.7,
    )
    bloom(p.at(1322, 160, 0.73, 13), False)
    # Two dangling seeds are hung from opposite holes in the coin.
    drop(p.at(662, 899, 1.08, 31))
    drop(p.at(692, 919, 1.08, 16))
    peach_coin(p.at(684, 836, 0.7, -5, 1.22))
    peach_pin(p.at(737, 407, 1.86, -7, 1.8))
    # Replace the middle register of the cape, below the upper wave.
    p.path(
        "M364 1244 Q377 1336 527 1267 Q590 1371 712 1269 Q717 1314 750 1348 Q682 1351 620 1405 Q550 1423 522 1363 Q503 1351 451 1375 Q337 1445 323 1354Z",
        (424, 1356, 318, 145, "FF9D9E", "E15371", "92224A"),
    )
    p.path(
        "M367 1251 Q390 1347 525 1276 Q584 1362 704 1283 Q626 1372 534 1311 L520 1296 Q378 1351 367 1251",
        "9D2655",
        alpha=0.76,
    )
    embroider(p)
    peach_tail(p)


def paint(lion, view="01"):
    base = ground(lion, view)
    if lion == "pink" and view == "01":
        pink_pose(Pen(base))
    elif lion != "red" and view == "01":
        portrait(Pen(base), lion)
    elif lion != "red":
        from .angles import other

        other(Pen(base).at(0, 0, 2), lion, view)
    return base


def stitch(p, d, shade="A04435"):
    p.at(0, 2.8).path(d, shade, alpha=0.68)
    p.path(d, "FFDA79")


def embroider(p):
    # 背披中层是连着两处收腰的波边。花心在低处，枝在腰眼穿过。
    p.line(
        "M326 1388 Q373 1439 469 1386 Q491 1373 514 1371 Q522 1368 528 1379 C565 1461 658 1392 698 1369",
        "912038",
        4,
    )
    stitch(
        p,
        "M336 1353 C376 1384 406 1350 463 1335 C545 1309 546 1365 603 1362 Q660 1361 690 1310 C660 1377 598 1378 566 1360 Q508 1317 445 1354 Q358 1393 336 1353",
    )
    stitch(
        p,
        "M354 1369 Q375 1364 385 1342 Q393 1356 384 1365 M462 1339 Q478 1312 503 1314 Q491 1335 462 1339 M522 1329 Q547 1316 564 1337 Q544 1342 522 1329 M635 1344 Q632 1328 652 1315 Q657 1337 635 1344 M660 1334 Q685 1334 700 1319 Q690 1345 660 1334",
    )
    for x, y, s, a in ((421, 1345, 0.54, 16), (599, 1361, 0.51, -7)):
        stitched_bloom(p, x, y, s, a)
    stitch(
        p,
        "M968 1542 Q1045 1525 1053 1445 Q1055 1416 1077 1404 Q1060 1426 1060 1445 Q1055 1531 968 1542 M1047 1477 Q1018 1470 1024 1438 Q1046 1448 1047 1477 M999 1528 Q1012 1503 1000 1483 Q980 1508 999 1528",
    )
    stitched_bloom(p, 1064, 1452, 0.48, 17)
    p.path(
        "M443 1348 Q477 1328 525 1334 Q491 1333 443 1348 M540 1340 Q567 1355 573 1355 L562 1354",
        "FFF3BD",
    )


def stitched_bloom(p, x, y, s, a):
    p.oval(x + 1, y + 5, 74 * s, 68 * s, "74233A", alpha=0.52)
    # 金线折返，暗面保留绛底，别让一朵完整的花跨过滚边。
    q = p.at(x, y, s, a, s * 0.84)
    for i in range(5):
        r = q.at(0, 0, 1, 72 * i)
        r.path(
            "M-3 -4 C-56 -33 -32 -85 -3 -59 Q28 -91 31 -46 Q36 -18 -3 -4Z",
            (-27, -52, 85, 56, "FFECC7", "FFAC9B", "DD5E63"),
            3.5,
            "FFD476",
        )
        r.path(
            "M-9 -14 Q-22 -19 -17 -45 Q-14 -28 -6 -22 M2 -17 Q4 -36 20 -49 Q7 -26 2 -17",
            "FFE0B4",
        )
    q.bead(0, 0, 15, "FAC94F", "AF5737")


def peach_tail(p):
    p.path(
        "M177 1021 C178 932 242 869 298 857 Q264 918 396 1008 Q388 983 391 973 C447 1016 491 1086 442 1127 Q356 1230 226 1179 L235 1193 Q175 1180 154 1121 C130 1060 166 1035 159 1000Z",
        (239, 935, 211, 239, "FFFAED", "FFD4C1", "ED6684"),
    )
    p.path(
        "M182 1040 Q176 917 297 856 Q219 926 260 984 L246 957 Q278 1016 359 1051 Q249 1038 231 988 Q206 1018 237 1088 Q203 1071 182 1040",
        "FFF7EA",
    )
    p.path(
        "M274 909 Q298 958 359 995 Q399 1028 392 1065 Q384 1038 365 1030 L378 1049 Q282 995 274 909",
        (311, 958, 71, 108, "FFF4E5", "FFA89D", "FA8CA0"),
    )
    p.path(
        "M154 1034 Q184 1102 256 1112 L232 1092 Q316 1133 397 1060 Q369 1143 271 1148 Q201 1143 154 1034",
        "FFC5B7",
    )
    p.path("M395 982 Q467 1034 433 1099 Q432 1064 406 1051 Q410 1021 395 982", "FFF8EB")
    p.path(
        "M156 1146 Q245 1229 403 1137 Q338 1207 196 1191 Q168 1172 156 1146", "F78298"
    )
    p.path(
        "M165 1085 Q196 1155 300 1177 Q187 1164 165 1085 M334 1063 Q391 1097 407 1048 Q384 1082 334 1063",
        "FFF1D7",
        alpha=0.88,
    )
    stitch(
        p,
        "M230 1214 Q294 1206 336 1142 Q352 1105 383 1088 Q361 1108 346 1145 Q306 1214 230 1214",
    )
    leaf(p.at(327, 1187, 1.12, -68))
    leaf(p.at(327, 1187, 1, 7), True)
    p.bead(325, 1189, 15)
    p.path(
        "M190 1144 Q118 1094 156 987 L177 1022 L158 1003 Q130 1098 190 1144 M177 1026 Q170 909 303 848 Q181 911 177 1026 M304 851 Q264 911 366 978 Q275 926 304 851",
        "752335",
    )


# Mouth interiors and the bridge of the nose are explicitly keyed to three different drawings.
_INTERIORS = {
    "01": (
        "M1107 1178 Q1254 1108 1411 1031 Q1480 1053 1579 1085 L1591 1119 Q1608 1277 1321 1273 Q1177 1274 1107 1178Z",
        "M1317 800 Q1336 783 1360 792 Q1423 752 1457 829 Q1451 896 1402 923 Q1361 911 1355 852 Q1347 820 1317 800",
    ),
    "front": (
        "M421 550 Q489 537 535 512 Q570 526 645 550 Q644 636 524 631 Q432 631 421 550Z",
        "M505 407 Q519 400 532 402 Q567 396 559 430 Q555 457 534 467 Q511 451 505 407",
    ),
    "03": (
        "M700 567 Q803 532 884 471 L898 483 Q850 544 859 585 Q830 635 700 567",
        "M847 390 Q896 370 914 411 Q920 429 899 445 Q884 425 879 417 Q875 401 847 390",
    ),
}


def textiles(out, raw, lion, view, outside):
    paper = Image.fromarray(out)
    if lion == "pink":
        return paper
    # 青灰、冰蓝用真实绒毛的高光/背光作底，避开朱金与纯白的眼球。
    if lion in ("black", "white", "jade"):
        r, g, b = cv.split(raw)
        scale = np.arange(256)
        high = cv.subtract(b, cv.LUT(g, np.uint8(0.42 * scale)))
        mask = cv.min(
            cv.LUT(high, np.uint8(np.clip((scale - 12) * 7, 0, 255))),
            cv.LUT(r, np.uint8(np.clip((scale - 135) * 8, 0, 255))),
        )
        mask = cv.min(
            mask,
            cv.LUT(cv.subtract(g, b), np.uint8(np.clip((66 - scale) * 10, 0, 255))),
        )
        del high, r, g, b
        mask[outside] = 0
        if lion == "black":
            dist = cv.bitwise_not(cv.transform(raw, np.float32([[0.17, 0.56, 0.27]])))
            stops = [0, 10, 19, 41, 80, 145]
            chip = [
                [158, 160, 179],
                [119, 124, 148],
                [95, 95, 119],
                [77, 80, 104],
                [58, 59, 85],
                [34, 30, 49],
            ]
            layer = np.uint8(
                np.stack([np.interp(scale, stops, c) for c in zip(*chip)], axis=1)
            )[dist]
            # Keep the sclera luminous and the mouth warm. The cheek and beard stay in shade.
            opens = {
                "01": [(1015, 763, 136, 132), (1639, 726, 75, 118)],
                "front": [(788, 769, 106, 110), (1375, 768, 127, 113)],
                "03": [(1434, 724, 128, 122)],
                "back": [],
            }
            for x, y, w, h in opens[view]:
                cv.ellipse(mask, (x, y), (w, h), 0, 0, 360, 0, -1)
        else:
            layer = cv.add(raw, (-12, -2, 32, 0) if lion == "white" else (-3, 3, 2, 0))
            if lion == "jade":
                mask = cv.convertScaleAbs(mask, alpha=0.67)
        paper.paste(Image.fromarray(layer), (0, 0), Image.fromarray(mask))
    if view in _INTERIORS:
        m = Image.new("RGB", paper.size)
        q = Pen(m).at(0, 0, 1 if view == "01" else 2)
        for shape in _INTERIORS[view]:
            q.path(shape, "FFFFFF")
        paper.paste(Image.fromarray(raw), (0, 0), m.getchannel(0))
    return paper


def iris(p, lion):
    c, shade, ink, light = {
        "black": ("DC521C", "AE281B", "1F1121", "FFD36C"),
        "gold": ("E79926", "773616", "40131C", "FFF2A8"),
        "white": ("38ACE8", "185190", "181E41", "B1F9FE"),
        "jade": ("22BA9A", "0E6458", "102637", "D0F882"),
        "pink": ("DC5979", "8B254E", "3F1023", "FFC675"),
    }[lion]
    eye(p, c, shade, ink, light, lion == "pink")
    if lion == "white":
        p.path(
            "M-61 21 Q-63 44 -77 49 Q-64 52 -59 70 Q-57 54 -46 50 Q-60 41 -61 21",
            "FFFEF0",
        )
    if lion == "jade":
        p.path("M-61 27 Q-42 30 -44 49 Q-61 49 -61 27", "CCFFCD")


def crest(p, lion):
    if lion == "gold":
        for a, s in [(-35, 0.7), (6, 0.96), (40, 0.6)]:
            q = p.at(0, 23, s, a)
            q.path(
                "M-3 2 C-66 -19 -29 -69 5 -91 Q10 -63 25 -44 Q41 -21 -3 2Z",
                (-20, -59, 52, 78, "FFFAD2", "FFD254", "CC5A1B"),
                4,
                "99421A",
            )
            q.path(
                "M-13 -20 Q-19 -59 1 -71 Q-3 -35 12 -30 Q1 -30 -3 -41 Q0 -28 -13 -20",
                "FFFBD8",
            )
    elif lion == "black":
        p.line("M-43 17 Q-8 28 32 -19", "FBD271", 9)
        p.line("M-32 31 Q1 44 34 -7", "DEA144", 5)
    elif lion == "white":
        p.oval(
            0, 0, 61, 57, (-18, -39, 78, 91, "FFFFF6", "C9EEFF", "6573B7"), 4, "494474"
        )
        p.oval(-21, -21, 18, 14, "FFFFFF")
        for a in (30, 90, 150, 210, 270, 330):
            q = p.at(0, 0, 1, a)
            q.path("M0 -12 L-4 -38 L0 -51 L4 -38Z", "6584BF", alpha=0.66)
        p.bead(0, 0, 12, "E7FAFF", "29466F")
    elif lion == "jade":
        blade(p.at(-22, 22, 0.99, -24))
        blade(p.at(-8, 26, 0.8, 54))
        p.bead(-12, 18, 16)
    else:
        bloom(p.at(0, 0, 0.82), False)


def body_jewel(p, lion):
    if lion == "black":
        flash(p.at(0, 1, 0.83, 7))
        p.bead(-34, 4, 6)
    if lion == "gold":
        sun(p.at(0, 0, 0.65))
    if lion == "white":
        pinion(p.at(-30, 30, 0.84, 35))
        pinion(p.at(-20, 30, 0.74, 74))
    if lion == "jade":
        p.line("M-40 43 Q-18 0 26 -30", "F2B54A", 4)
        for a, x, y in [(-15, -16, 14), (107, -12, 9), (42, 0, 0)]:
            blade(p.at(x, y, 0.67, a))
    if lion == "pink":
        stitched_bloom(p, 0, 0, 0.71, 15)


def flounce(p, lion):
    # Cover only the centres of the two old scrolls. Their old edging guides the thread.
    c = palette(lion)
    p.path(
        "M363 1241 Q381 1339 526 1265 Q581 1368 714 1265 L743 1354 Q706 1354 628 1407 Q552 1421 523 1366 Q501 1349 430 1388 Q352 1432 315 1362Z",
        (363, 1340, 379, 160, c["light"], c["main"], c["deep"]),
    )
    p.path(
        "M368 1242 Q393 1348 523 1266 Q564 1355 715 1271 L698 1289 Q589 1361 522 1289 Q401 1352 368 1242",
        c["ink"],
        alpha=0.55,
    )
    if lion == "gold":
        for x, y, a in [(426, 1345, -7), (600, 1362, 4)]:
            sun(p.at(x, y, 0.424, a))
        p.line("M465 1339 Q510 1305 557 1357", "CE6A20", 6)
        p.path("M456 1341 Q512 1304 569 1360 Q516 1316 456 1341", "FFF4A7")
    else:
        if lion == "white":
            p.path(
                "M345 1372 C420 1343 424 1307 500 1320 Q556 1337 580 1353 Q631 1385 700 1326 L664 1368 Q595 1425 537 1356 Q465 1328 407 1383Z",
                (426, 1322, 245, 86, "DEE6EC", "68ACD7", "5D89C4"),
            )
        for x, y, a in [(420, 1348, -10), (618, 1357, -9)]:
            brocade(p.at(x, y, 0.793, a, 0.65), lion)
    body_jewel(p.at(1058, 1459, 0.83, -15), lion)
    p.line(
        "M326 1388 Q373 1439 469 1386 Q491 1373 514 1371 Q522 1368 528 1379 C565 1461 658 1392 698 1369",
        c["ink"],
        4,
    )


def tip_glow(p, lion):
    # The old central lock of fur branches in different directions on the four designs.
    if lion == "black":
        p.path(
            "M186 1039 Q181 910 296 857 Q237 951 256 977 Q225 958 210 990 Q206 1013 221 1051 Q188 1029 197 976",
            (197, 933, 113, 115, "B6B2BD", "5A5368", "39384C"),
        )
        p.path(
            "M237 1102 Q343 1124 405 1057 Q382 1136 272 1138 Q321 1124 237 1102",
            "151429",
        )
        p.path(
            "M189 1075 Q226 1115 277 1091 L227 1046 Q280 1050 310 1065 L296 1028 Q355 1049 409 1102 L312 1065 L341 1108 Q223 1142 189 1075",
            (-7, 0, 382, 1126, "FFEF99", "FFF1B8", "ECB742"),
            4,
            "A05C2C",
        )
        p.bead(380, 1125, 14, "F7B126", "76331B")
    if lion == "gold":
        p.path(
            "M179 1038 C179 927 245 889 292 858 Q276 894 303 938 Q361 995 346 1049 Q311 1034 295 1002 Q317 1058 372 1075 Q328 1092 285 1073 Q201 1066 201 1008 L192 1032",
            (226, 939, 147, 206, "FFFEEF", "FFE997", "F6A42C"),
        )
        p.path(
            "M256 896 Q196 989 298 1018 Q258 983 289 925 Q244 954 256 896 M179 1048 Q223 1122 353 1123 Q242 1152 179 1048",
            "FFFCDF",
        )
        sun(p.at(341, 1176, 0.62))
    if lion == "white":
        for x, y, s, a in [
            (302, 1160, 2.3, -37),
            (313, 1153, 2.8, -7),
            (312, 1162, 2.4, 21),
        ]:
            pinion(p.at(x, y, s, a))
        p.bead(308, 1174, 26, "4CB4E1", "245079")
        p.bead(276, 1176, 8)
    if lion == "jade":
        p.path(
            "M176 1013 Q195 887 296 857 C258 928 380 1009 352 1083 Q302 1028 252 1037 Q203 1031 196 983Z",
            (214, 875, 107, 222, "DDFCC7", "61E7B6", "14AB8E"),
        )
        p.path(
            "M235 1017 Q281 1061 339 1073 Q256 988 272 912 Q211 989 235 1017", "E8FFD7"
        )
        for a, s in [(-54, 1.65), (-9, 1.95), (39, 1.75)]:
            blade(p.at(311, 1171, s, a))
        p.bead(311, 1177, 20)


def lapel(p, lion):
    if lion == "white":
        drop(p.at(648, 896, 1.19, 29), "2F8ADB")
        drop(p.at(698, 924, 0.93, 9), "419FE6")
    if lion == "jade":
        drop(p.at(672, 902, 0.91, 20), "0C946B")
    coin(p.at(682, 835, 0.66, -3, 1.06), lion)
    coin(p.at(1349, 558, 0.856), lion, True)
    crest(p.at(1318, 162, 1.08, 11), lion)
    wing(p.at(742, 415, 1.27 if lion == "black" else 1.43, -19), lion)


def moustache(p, lion):
    if lion == "black":
        whisker(p.at(1070, 1055, 3.5, -5, 2.94), lion)
        whisker(p.at(1637, 1009, -2.42, -3, 2.74), lion)
        # Lower the beard in three blunt tufts, broken by the side of the jaw.
        p.path(
            "M1114 1288 Q1315 1417 1547 1306 Q1524 1437 1418 1517 L1421 1489 Q1376 1519 1361 1544 L1321 1475 L1318 1495 Q1197 1428 1114 1288",
            (1320, 1340, 182, 193, "696579", "434257", "30283B"),
        )
        p.path(
            "M1205 1350 Q1314 1459 1398 1429 L1377 1470 Q1426 1442 1485 1365 Q1462 1454 1395 1477 Q1385 1491 1366 1498 Q1364 1474 1329 1457 L1334 1478 Q1251 1424 1205 1350Z",
            "262135",
        )
        p.path(
            "M1272 1372 Q1389 1414 1494 1357 Q1458 1414 1403 1421 L1420 1407 Q1349 1422 1272 1372",
            "8E899B",
            alpha=0.78,
        )
    elif lion == "white":
        p.path(
            "M1117 1019 Q939 1087 792 951 Q752 927 718 886 Q675 945 707 1046 L693 1036 Q755 1184 962 1159 L936 1174 C999 1174 1095 1130 1126 1081 L1108 1109 Q1194 1066 1230 989 C1178 1050 1116 1063 1081 1069 Q1104 1056 1117 1019",
            (826, 949, 278, 226, "FFFFFF", "EAF9FF", "C1D6EE"),
            2.7,
            "93AACA",
        )
        p.path(
            "M742 925 Q787 1122 1176 988 Q864 1131 742 925 M708 971 Q752 1089 929 1115 Q834 1153 708 971 M847 1153 C951 1190 1060 1146 1166 1039 Q1025 1144 847 1153",
            "FFFDF7",
        )
        p.path(
            "M1637 969 Q1748 1010 1856 852 Q1881 922 1859 978 L1875 964 Q1828 1071 1731 1078 L1744 1066 Q1648 1087 1574 1035 L1598 1044 Q1566 1028 1544 1007 Q1607 1034 1686 1019 L1659 1015 Q1694 1006 1711 983 Q1666 990 1637 969",
            (1688, 939, 199, 140, "FFFFFF", "E9FBFF", "CDDCF3"),
            2.7,
            "93AACA",
        )
        p.path(
            "M1669 1007 Q1819 999 1846 902 Q1834 1007 1707 1022 M1686 1030 Q1765 1048 1821 1007 Q1773 1054 1686 1030",
            "FFFFFF",
        )
    elif lion == "gold":
        p.path(
            "M824 1059 Q892 1183 1094 1092 Q955 1168 879 1136 Q757 1090 825 1018 C888 975 977 1059 893 1092 Q876 1094 866 1084 Q917 1041 869 1037 Q831 1027 824 1059",
            (889, 1058, 110, 144, "FFFBCC", "F2B43E", "CC7123"),
            3,
            "AD5424",
        )
        p.path(
            "M1671 1032 C1667 986 1742 965 1768 981 Q1790 1004 1768 1032 Q1729 1058 1705 1031 Q1760 1033 1749 1009 Q1694 994 1671 1032",
            (1695, 1002, 86, 49, "FFE99D", "F6A82C", "BB5D25"),
        )
    else:
        p.path(
            "M743 955 Q647 1004 720 1112 Q796 1203 945 1163 Q869 1158 818 1116 Q774 1085 743 955",
            (732, 986, 133, 172, "FFFFF5", "C7F2CF", "75BFA7"),
            6,
            "214444",
        )
        p.path(
            "M740 963 Q764 1106 927 1157 Q812 1153 760 1075 L777 1110 Q719 1052 740 963",
            "FEFDE9",
        )
        p.path(
            "M1668 1106 Q1858 1096 1876 919 Q1889 1030 1801 1081 Q1847 1073 1864 1047 Q1803 1125 1668 1106",
            (1819, 1036, 163, 93, "FFF9D7", "A4E8B8", "44AC9D"),
            5,
            "17404E",
        )


def portrait(p, lion):
    tip_glow(p, lion)
    flounce(p, lion)
    iris(p.at(1035, 757, 1.08, -6, 1.05), lion)
    iris(p.at(1618, 724, 0.726, 5, 0.97), lion)
    if lion == "black":
        # Firm outer lift; the inner tuft settles into the crease beside the pearl.
        blue_wrist(p)
        eyebrow(p.at(947, 554, 2.68, -2, 2.57), lion)
        eyebrow(p.at(1651, 510, -1.82, 1, 2.25), lion)
        p.path(
            "M764 588 Q927 582 1115 678 Q1095 632 1006 601 L1078 612 Q930 544 764 588",
            "1C1523",
        )
        p.path(
            "M1547 654 Q1668 549 1754 571 Q1693 541 1591 571 L1613 555 Q1546 572 1547 654",
            "241324",
        )
    elif lion == "gold":
        eyebrow(p.at(944, 553, 2.55, 3, 2.12), lion)
        eyebrow(p.at(1645, 485, -1.66, -11, 1.91), lion)
        p.path("M785 614 Q843 651 927 603 Q868 659 837 653 Q808 651 785 614", "743619")
        p.path("M1671 561 Q1735 561 1764 514 Q1756 588 1687 580", "753714")
    elif lion == "white":
        eyebrow(p.at(941, 554, 2.79, -4, 2.33), lion)
        eyebrow(p.at(1651, 497, -1.89, 12, 2), lion)
        p.path(
            "M783 596 Q853 661 940 612 Q877 671 806 633 L824 637 Q786 616 783 596",
            "313466",
        )
        p.path("M1735 557 Q1796 539 1788 479 Q1806 542 1744 588", "31346A")
    else:
        eyebrow(p.at(946, 560, 2.73, -6, 2.22), lion)
        eyebrow(p.at(1656, 499, -2.02, 5, 2.11), lion)
        p.path(
            "M761 590 C846 653 895 616 956 604 Q878 638 843 666 Q822 642 761 590",
            "123345",
        )
        p.path("M1690 557 Q1744 567 1798 518 Q1755 584 1713 592", "173849")
    moustache(p, lion)
    lapel(p, lion)


def blue_wrist(p):
    # 近脚受窗光。指根压暗，趾峰和腕尖向外轮廓挑一笔。
    p.path(
        "M1009 1797 Q1069 1816 1158 1734 Q1140 1776 1084 1797 L1122 1790 Q1078 1820 1009 1797 M1179 1738 Q1257 1695 1279 1703 L1239 1709 L1264 1711 Q1220 1717 1179 1738 M250 1735 Q276 1779 346 1785 L333 1778 Q381 1797 408 1781 Q324 1826 250 1735",
        "BAC4E0",
        alpha=0.83,
    )
    p.path(
        "M1052 1882 Q1060 1820 1114 1825 Q1070 1833 1052 1882 M1170 1878 C1172 1818 1230 1801 1243 1860 Q1201 1816 1170 1878 M1270 1829 Q1286 1774 1348 1815 Q1307 1805 1270 1829 M263 1853 Q270 1816 306 1821 Q283 1827 263 1853 M318 1870 Q333 1818 362 1842 Q343 1839 318 1870 M376 1871 Q400 1814 434 1850 Q405 1838 376 1871 M774 1813 Q777 1766 835 1777 Q798 1778 774 1813 M1429 1750 Q1485 1738 1513 1791 Q1476 1756 1429 1750",
        "939CCB",
        alpha=0.76,
    )
    p.path(
        "M1067 1910 Q1125 1926 1141 1903 Q1116 1933 1067 1910 M1160 1914 Q1218 1928 1251 1884 Q1224 1940 1160 1914 M368 1903 Q404 1920 438 1891 Q406 1928 368 1903 M318 1905 Q345 1910 362 1897 Q347 1918 318 1905 M1262 1907 Q1359 1893 1361 1823 Q1372 1888 1262 1907",
        "6372A1",
    )
    p.line(
        "M1140 1826 Q1162 1865 1151 1919 M1240 1829 Q1270 1863 1256 1914 M317 1833 Q292 1862 310 1901 M370 1831 Q356 1881 370 1907",
        "160F24",
        6,
    )

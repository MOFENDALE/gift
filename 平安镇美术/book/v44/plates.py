"""Ink separations in C's 1280 canvas. Cut paths are mattes, never replacement art."""

from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
MASTER = HERE.parent / "v41/art/C.png"
C = np.asarray(Image.open(MASTER).convert("RGB"))
cv.setNumThreads(1)


def silhouette(rgb):
    outside = (rgb[:, :, 1] > 127).astype("uint8")
    outside = cv.morphologyEx(outside, cv.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cv.floodFill(outside, None, (0, 0), 2)
    return np.uint8(outside != 2) * 255


EXTERIOR = silhouette(C)


def mask(points, shape=(1280, 1280)):
    return cv.fillPoly(
        np.zeros(shape, "uint8"), [np.array(points, np.int32)], 255, cv.LINE_AA
    )


def plate(points, holes=()):
    m = cv.min(mask(points), EXTERIOR)
    for hole in holes:
        m = cv.subtract(m, hole)
    return m


# At the chin/ruff seam the ochre line belongs to the beard, not the coat.
chin = [
    (1090, 802),
    (1064, 774),
    (1062, 796),
    (1055, 817),
    (1026, 846),
    (1021, 823),
    (1014, 851),
    (998, 871),
    (978, 890),
    (982, 879),
    (969, 899),
    (968, 862),
    (960, 891),
    (943, 919),
    (923, 937),
    (905, 949),
    (919, 924),
    (898, 952),
    (882, 977),
    (880, 999),
    (873, 996),
    (850, 968),
    (816, 940),
    (796, 921),
    (776, 898),
    (780, 911),
    (796, 931),
    (774, 910),
    (774, 880),
    (780, 899),
    (791, 914),
    (790, 932),
    (766, 923),
    (737, 906),
    (718, 890),
    (704, 875),
    (705, 887),
    (685, 874),
    (671, 857),
    (657, 833),
    (662, 855),
    (649, 844),
    (642, 826),
    (642, 794),
    (652, 745),
]
HEAD = plate(
    [
        (208, 0),
        (1224, 0),
        (1224, 757),
        (1111, 749),
        *chin,
        (626, 749),
        (595, 749),
        (610, 743),
        (579, 745),
        (550, 740),
        (530, 731),
        (512, 715),
        (539, 719),
        (501, 710),
        (481, 689),
        (468, 666),
        (465, 639),
        (456, 631),
        (461, 628),
        (475, 637),
        (455, 587),
        (451, 611),
        (417, 615),
        (369, 604),
        (341, 343),
    ]
)
TAIL = plate(
    [
        (40, 480),
        (305, 483),
        (296, 697),
        (284, 701),
        (270, 715),
        (243, 737),
        (205, 784),
        (141, 817),
        (58, 799),
    ]
)
CAPE = plate(
    [
        (95, 861),
        (148, 834),
        (191, 808),
        (215, 768),
        (252, 734),
        (293, 706),
        (374, 676),
        (394, 685),
        (427, 657),
        (449, 645),
        (428, 590),
        (689, 516),
        (699, 739),
        (631, 836),
        (620, 866),
        (624, 849),
        (617, 887),
        (603, 912),
        (579, 934),
        (586, 909),
        (569, 948),
        (555, 959),
        (527, 976),
        (545, 958),
        (511, 982),
        (484, 995),
        (448, 1001),
        (463, 984),
        (439, 1001),
        (409, 1020),
        (376, 1030),
        (338, 1029),
        (307, 1019),
        (292, 1005),
        (311, 995),
        (286, 1009),
        (258, 1020),
        (228, 1026),
        (191, 1025),
        (167, 1016),
        (141, 1010),
        (90, 995),
    ]
)
NEAR = plate(
    [
        (523, 730),
        (695, 706),
        (904, 841),
        (864, 978),
        (828, 997),
        (798, 1019),
        (843, 1045),
        (929, 1154),
        (904, 1238),
        (648, 1232),
        (645, 1150),
        (600, 1104),
        (606, 1031),
        (545, 953),
    ],
    [HEAD, CAPE],
)
HIND = plate(
    [
        (80, 902),
        (361, 847),
        (412, 977),
        (392, 1021),
        (335, 1116),
        (331, 1140),
        (357, 1230),
        (110, 1221),
    ],
    [CAPE],
)
BACK = plate(
    [
        (415, 948),
        (535, 917),
        (578, 984),
        (590, 1024),
        (583, 1054),
        (601, 1084),
        (630, 1121),
        (619, 1178),
        (412, 1188),
        (404, 1078),
    ],
    [CAPE],
)


def underpaint(m, top, source, hide):
    # Continue the red seam below hidden fur from the nearest intact row.
    img = C.copy()
    for x0, x1, ystart, yend in source:
        for x in range(x0, x1):
            y = int(ystart + (yend - ystart) * (x - x0) / (x1 - x0))
            img[top:y, x] = img[y, x]
            m[top:y, x] = 255
    sm = cv.GaussianBlur(img, (51, 51), 11)
    for x0, x1, ystart, yend in source:
        for x in range(x0, x1):
            y = int(ystart + (yend - ystart) * (x - x0) / (x1 - x0))
            img[top : y - 10, x] = sm[
                top : y - 10, np.clip(x, source[0][0] + 26, source[-1][1] - 26)
            ]
    if hide is not None:
        m = cv.bitwise_and(m, hide)
    return img, m


hind = underpaint(
    HIND.copy(),
    846,
    [(181, 240, 1047, 1031), (240, 316, 1031, 1045), (316, 368, 1045, 1040)],
    mask(
        [
            (174, 967),
            (213, 923),
            (267, 900),
            (322, 925),
            (363, 974),
            (350, 1031),
            (333, 1110),
            (326, 1241),
            (81, 1250),
            (137, 1048),
            (165, 1022),
        ]
    ),
)
back = underpaint(
    BACK.copy(), 872, [(423, 531, 1035, 1022), (531, 581, 1022, 998)], None
)


def shoulder_ink():
    # Pick up intact red cloth just below the beard. Carry the upper gold
    # band around the outside of the elbow, not up into the cut edge.
    y, x = np.mgrid[735:995, 572:807].astype("float32")
    u = np.minimum(x, 730 + (x - 730) * 0.32)
    u = np.maximum(586, u)
    seam = np.interp(
        u,
        [586, 602, 620, 630, 646, 664, 679, 694, 706, 724, 740, 755],
        [945, 932, 911, 890, 880, 887, 900, 906, 912, 914, 922, 933],
    )
    v = y + np.maximum(x - 732, 0) * 0.094
    clean = cv.remap(C, u, np.maximum(v, seam).astype("float32"), cv.INTER_CUBIC)
    cloth = cv.GaussianBlur(clean, (35, 35), 8)
    t = np.clip((v - seam + 34) / 34, 0, 1)[..., None]
    cloth = clean * t + cloth * (1 - t)
    depth = np.clip((seam - v) / 144, 0, 1) + 0.72 * np.clip((x - 746) / 51, 0, 1)
    cloth *= 1 - depth[..., None] * [0.14, 0.16, 0.18]
    keep = np.clip((y - 975) / 18, 0, 1)[..., None]
    rgb = C.copy()
    target = rgb[735:995, 572:807]
    target[:] = np.rint(target * keep + cloth * (1 - keep))
    return rgb


# Extend behind the coat before clipping against the outer silhouette.
NEAR[735:985, 580:595] = 255
near = (
    shoulder_ink(),
    cv.bitwise_and(
        NEAR,
        mask(
            [
                (572, 693),
                (775, 693),
                (779, 936),
                (798, 974),
                (802, 1013),
                (891, 1067),
                (911, 1248),
                (634, 1242),
                (641, 1083),
                (582, 1010),
            ]
        ),
    ),
)


# Missing edges behind the beard, red sleeve and hip. Extend pigment only into
# these occluded areas. Keep the toe line and the gold border intact.
def bleed(pair, x0, x1, y0, y1, rows, shade=True):
    rgb, m = pair
    region = m[y0:y1, x0:x1]
    yy, xx = np.mgrid[y0:y1, x0:x1]
    end = np.interp(yy, *zip(*rows))
    cover = xx <= end
    ink = rgb[y0:y1, x0:x1]
    take = np.minimum(xx, x0 + 2)
    idx = xx >= x0 + 3
    ink[idx] = rgb[yy[idx], take[idx]]
    if shade:
        a = np.clip((end - xx) / 4, 0, 1)[..., None]
        ink[:] = ink * a + (1 - a) * [94, 24, 15]
    region[:] = cover * 255


flare = C.copy(), TAIL.copy()
bleed(
    flare,
    237,
    312,
    695,
    779,
    [(695, 294), (719, 292), (744, 281), (759, 265), (778, 237)],
)
flare[1][779:, 231:] = 0
# Reveal the outside of the supporting elbow as the chest lifts.
for y in range(735, 999):
    x = int(np.interp(y, [735, 860, 914, 975, 998], [786, 789, 781, 797, 797]))
    near[1][y, x:] = 0
    near[1][y, 595:x] = 255
    if y < 906:
        near[1][y, :580] = 0
for y in range(937, 1040):
    back[1][y, : max(424, 449 - (y - 937) // 3)] = 0
for rgb, m in (near, hind, back):
    cv.morphologyEx(m, cv.MORPH_OPEN, np.ones((3, 3), "uint8"), dst=m)
    ext = cv.erode(m, np.ones((7, 7), "uint8"))
    line = (ext < 128) & (m > 128) & (np.indices(m.shape)[0] < 1030)
    rgb[line] = np.minimum(rgb[line], [110, 34, 22])


def belly():
    source = np.asarray(Image.open(HERE.parent / "v42/art/run.png").convert("RGB"))
    # Only the unoccluded arch of the belly from the airborne drawing.
    matte = mask(
        [
            (303, 481),
            (420, 420),
            (459, 435),
            (467, 521),
            (462, 554),
            (410, 571),
            (333, 567),
            (301, 548),
        ],
        source.shape[:2],
    )
    source = source.copy()
    for i in range(299, 470):
        t = round(529 + 0.001 * (i - 374) ** 2)
        source[414:t, i] = source[t, i]
    return source, cv.min(matte, silhouette(source))


belly_art = belly()

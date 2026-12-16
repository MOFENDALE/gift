"""冬青八姿。衣身在格纸上错行，抬袖时肩、肘、腕分开套准；脸和手换原稿。"""

from functools import lru_cache
from math import hypot

from palm import hand
from PIL import Image, ImageDraw
from portrait import head

from .cloth import Paper, coat, lower, neck, spray
from .dress import arm, shoe


@lru_cache(None)
def bodice(view):
    b = Paper()
    lower(b, view)
    coat(b, view)
    neck(b, view)
    if view == "back":
        b.weave("""#OABCDEFEDCB#
46 -9 -8 -6 -4 -3 -1 2 4 5 6 7 8 9 10
51 -14 -13 -12 -9 -8 -1 0 4 7 8 9 12 13 14
57 -19 -18 -16 -12 -9 -2 3 8 10 12 14 16 18 19
66 -20 -19 -17 -14 -8 -2 3 7 9 11 12 15 18 19
78 -19 -18 -15 -13 -9 -3 -2 1 6 11 14 15 17 18
92 -15 -14 -14 -10 -7 -4 -3 5 9 10 10 13 14 15
101 -14 -14 -13 -10 -7 -6 1 4 6 8 10 11 13 14""")
        for k, c in enumerate("quxyzyxvvq"):
            b.stitch(c, -14, 47 + k, -10, 50 + k, -3, 51 + k, 7, 51 + k, 14, 47 + k)
        b.stitch("C", 1, 61, 0, 84, 1, 102)
        b.stitch("D", -15, 76, -5, 85, -1, 87)
        b.stitch("C", -12, 99, -3, 94, 7, 93, 15, 88)
        spray(b, -1, 74)
        b.weave("""ABCDEFFEDCCB
115 -12 -11 -8 -7 -4 -3 -1 2 6 9 12 15 17
140 -18 -16 -12 -8 -7 -3 -2 1 5 11 13 16 20
166 -21 -20 -14 -13 -8 -6 -1 3 6 12 16 20 24""")
        b.stitch("D", -2, 116, -4, 148, -7, 166)
        b.stitch("D", 3, 117, 6, 130, 11, 139)
        for i, c in enumerate("AceaDOOO"):
            b.stitch(c, -19, 167 + i, -4, 169 + i, 7, 169 + i, 21, 166 + i)
    elif view == "side":
        b.weave("""ABCDEFEDCBA#
52 -8 -6 -5 -4 -1 3 6 7 8 9 10 11 12
62 -13 -12 -9 -6 -4 1 3 6 8 10 11 13 14
75 -16 -15 -11 -7 -5 0 5 11 14 16 18 19 20
82 -15 -14 -12 -10 -7 2 7 11 14 17 19 20 21
90 -15 -14 -12 -8 -7 0 5 7 10 13 15 16 17
101 -14 -14 -12 -10 -7 -2 4 6 9 12 14 15 16""")
        for i, c in enumerate("quvxyzyyxuq"):
            b.stitch(c, -11, 47 + i, -5, 49 + i, 3, 53 + i, 12, 61 + i)
        b.stitch("H", 11, 70, 16, 76, 17, 80)
        b.stitch("B", 9, 91, 15, 89, 18, 86)
        b.stitch("c", 14, 71, 19, 78, 18, 85, 14, 93, 14, 101)
        for y in (75, 86, 97):
            b.patch(15 if y == 86 else 12, y, "..e../cegga/.aab.")
        for y, start, end in [
            (49, 10, 11),
            (54, 11, 13),
            (60, 13, 14),
            (67, 14, 17),
            (76, 17, 21),
            (82, 21, 21),
            (86, 21, 19),
            (92, 19, 17),
            (100, 17, 16),
        ]:
            bottom = {49: 54, 54: 60, 60: 67, 67: 76, 76: 82, 82: 86, 86: 92, 92: 100, 100: 102}[y]
            for j in range(y, bottom):
                offset = round(start + (end - start) * (j - y) / (bottom - y))
                b.d.line((120 + offset, j, 160, j), fill=0)
                b.dot("#", offset - 1, j)
        b.stitch("A", 12, 59, 14, 64, 16, 68, 17, 73)
        b.stitch("c", 13, 66, 15, 71, 16, 74)
    elif view == "front":
        for j, c in enumerate("AaeCB"):
            b.stitch(c, 2 + j, 68, 6 + j, 74, 7 + j, 85, 6 + j, 103)
        b.stitch("B", -15, 75, -11, 84, -5, 88)
        b.stitch("G", -8, 77, -1, 80, 2, 80)
        b.stitch("D", 20, 71, 15, 77, 14, 87, 9, 91)
        b.stitch("A", 16, 90, 20, 83, 22, 74)
    return b.im


def segment(b, src, p, q, start, end):
    # A fold drawn across the elbow on both cut pieces covers the overlap.
    x, y = p
    dx = q[0] - x
    dy = q[1] - y
    r = hypot(dx, dy)
    assert r > 4
    l, t = min(x, q[0]) - 23, min(y, q[1]) - 23
    u, v = dy / r, -dx / r
    g, h = dx * (end - start) / r**2, dy * (end - start) / r**2
    a = src.transform(
        (abs(dx) + 46, abs(dy) + 46),
        Image.Transform.AFFINE,
        (u, v, 15.5 + (l - x) * u + (t - y) * v, g, h, start + (l - x) * g + (t - y) * h),
    )
    b.paste(a, l, t)


@lru_cache(None)
def pieces(near):
    a = arm(near)
    cap = a.crop((0, 0, 31, 47))
    fold = a.crop((0, 32, 31, 85))
    edge = ImageDraw.Draw(cap)
    for j, (left, right) in enumerate([(5, 25), (5, 24), (6, 24), (7, 23), (9, 22), (11, 20), (14, 18)]):
        edge.line((0, 40 + j, left, 40 + j), fill=0)
        edge.line((right, 40 + j, 30, 40 + j), fill=0)
    b = Paper(31, 53)
    b.paste(fold, -15, 0)
    # Turned inner seam: taper into the wrist, lift the elbow side of the facing.
    for j in range(8):
        m = [10, 8, 6, 5, 4, 3, 2, 1][j]
        b.d.line((0, j, m, j), fill=0)
        b.d.line((30 - m, j, 30, j), fill=0)
    b.stitch("B", -9, 5, -4, 2, 3, 2, 7, 5)
    b.stitch("D", -8, 7, -3, 4, 1, 4)
    b.stitch("A", -8, 12, -6, 10, 3, 8, 7, 9)
    b.stitch("E", -5, 12, 0, 10, 4, 10)
    b.stitch("C", 7, 6, 4, 8, 0, 9)
    b.stitch("E", 2, 11, 6, 9, 8, 9)
    b.stitch("A", -5, 4, 1, 2, 4, 3)
    return cap, b.im


def sleeve(b, points, near):
    sh, el, wr, key = points
    if key:
        b.paste(
            hand(key).transpose(0) if (key == "relax" and not near) or (key == "far" and near) else hand(key),
            wr[0] - 40,
            wr[1] - 40,
        )
    cap, fold = pieces(near)
    segment(b, cap, sh, el, 7, 40)
    segment(b, fold, el, wr, 8, 50)


def boot(b, x, y, far=False, tilt=0, reverse=False, back=False):
    leg = Paper()
    leg.weave("""#01210#
175 -11 -10 -9 -4 3 6 9 10
212 -8 -7 -6 -4 1 4 7 8
231 -7 -6 -5 -3 0 4 6 7""")
    leg.stitch("1", -6, 217, 1, 220, 5, 219)
    leg.stitch("3", -3, 221, 3, 222)
    if back:
        leg.patch(
            -8,
            225,
            "...#OOAAAOO#../..#ABCCCCBAO#./..#ABCDDCBBAO#/.#ABCDDDCCBBA#/.#AACCDBCCDBBO#/#ABCDCB0BCDCBA#/#ACDDCB0BCDCBA#/#ABCCCBOABCCBA#/#BOAAAOOOAAABO#/#AcgegegeegcaO#/#ABDDCCBCCCCBA#/#OABCCCCCCCBAO#/#qvyyyyyyxxvvq#/.#qvxxxvvvvvq#./..###########",
        )
    else:
        shoe(leg, 0, 239, far)
    a = leg.im.crop((94, 175, 147, 248))
    if reverse:
        a = a.transpose(0)
    if tilt:
        a = a.rotate(tilt, center=(26, 58))
    b.paste(a, x - 26, y - a.getbbox()[3] + 1)


def render(
    view="three",
    mood="calm",
    chest="three",
    lean=0,
    drop=0,
    shift=0,
    hem=0,
    near=None,
    far=None,
    feet=None,
    blink=0,
    gaze=0,
    swing=0,
    nod=0,
):
    b = Paper()
    back = chest == "back"
    side = chest == "side"
    front = chest == "front"
    if not feet:
        feet = [(12, 235, 0), (-14, 239, 0)] if not side else [(6, 235, 0), (-5, 239, 0)]
    for i, (x, y, tilt) in enumerate(feet):
        boot(b, x, y, not i, tilt, (front or back) and i, back)
    dx = lean + shift
    if not far:
        far = ((19 + dx, 62 + drop), (30 + shift, 96 + drop), (32 + shift, 132 + drop), "far")
    if not near:
        near = ((-20 + dx, 61 + drop), (-24 + shift, 96 + drop), (-25 + shift, 136 + drop), "relax")
    if front:
        far = ((21, 61), (29, 96), (30, 133), "far")
    if back:
        far = ((21, 62), (25, 95), (28, 132), "relax")
        near = ((-21, 61), (-27, 95), (-29, 136), "far")
    if not side:
        sleeve(b, far, False)
    src = bodice(chest)
    for j in range(32, 222):
        p = max(0, min(1, (117 - j) / 68))
        q = max(0, (j - 117) / 104)
        x = round(shift + lean * p + hem * q * q)
        y = j + drop
        b.paste(src.crop((72, j, 168, j + 1)), x - 48, y)
    if side:
        near = ((-3 + dx, 61 + drop), (-11 + shift, 96 + drop), (-10 + shift, 136 + drop), "relax")
    sleeve(b, near, True)
    h = head(view, mood, blink=blink, gaze=gaze, swing=swing)
    if nod:
        h = h.rotate(-nod, center=(48, 66))
    b.paste(h, dx - 48, -23 + drop + int(view == "down") * 3)
    return cleanup(b.im)


def cleanup(im):
    # 旋转后的袖缘和发钗偶有孤立点。只去断点，不填肘窝和发间负形。
    a = im.getchannel("A")
    ImageDraw.floodfill(a, (120, 103), 127)
    spurs = a.point([0] * 255 + [255])
    assert spurs.histogram()[255] < 24
    im.paste((0, 0, 0, 0), mask=spurs)
    return im


def poses():
    return {
        "front": render("front", chest="front"),
        "three": render(),
        "side": render("side", chest="side"),
        "back": render("back", chest="back"),
        "down": render("down", "warm", lean=6, drop=1, gaze=2, nod=6),
        "wave": render("half", "smile", far=((20, 59), (46, 81), (61, 46), "wave4"), shift=-1),
        "offer": render("down", "warm", lean=3, far=((22, 62), (33, 97), (62, 120), "offer"), gaze=2),
        "bend": render(
            "down",
            "focus",
            lean=25,
            drop=9,
            near=((3, 70), (-6, 104), (18, 135), "lift"),
            far=((41, 70), (44, 105), (56, 142), "far"),
            gaze=2,
            nod=12,
        ),
    }

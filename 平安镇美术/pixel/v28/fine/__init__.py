"""V2.8 O：192 原格上套准，384 内补笔。坐标均指像素中心。"""

from math import atan2, cos, sin

import numpy as np
from PIL import Image, ImageChops, ImageDraw

from . import stitch


def _blob(mask, left, top, right, bottom, radius):
    """在指定窗口找成团的颜色，取其中心，而非跟随某颗高光。"""
    crop = mask[top:bottom, left:right]
    h, w = crop.shape
    integral = np.zeros((h + 1, w + 1), dtype=np.int32)
    integral[1:, 1:] = crop.cumsum(0, dtype=np.int32).cumsum(1, dtype=np.int32)
    n = radius * 2 + 1
    sums = integral[n:, n:] - integral[n:, :-n] - integral[:-n, n:] + integral[:-n, :-n]
    j, i = divmod(int(sums.argmax()), w - n + 1)
    y, x = crop.nonzero()
    inside = (x - i - radius) ** 2 + (y - j - radius) ** 2 <= (radius + 1.8) ** 2
    if inside.sum() < radius * radius:
        return None
    return 2 * x[inside].mean() + 2 * left + 0.5, 2 * y[inside].mean() + 2 * top + 0.5


def _anchors(im):
    pixels = np.asarray(im).astype(np.int16)
    r, g, b, a = pixels.transpose(2, 0, 1)
    mirror = _blob((a > 0) & (b >= r - 8) & (g >= r - 4) & (r > 122), 42, 45, 98, 111, 5)
    top = im.getbbox()[1]
    cap = _blob((r > 146) & (r > g + 80) & (g < 144) & (a > 0), 38, top, 108, top + 21, 6)
    teal = (g > r + 30) & (b > r + 22) & (g > 65) & (a > 0)
    # 菱扣在青绦两翼之间，头部珠饰偏左，不拿带梢的摆动当结心位移。
    gold = (r > 224) & (g > 145) & (b < 185) & (a > 0)
    knot = _buckle(teal, gold)
    white = (r > 224) & (g > 178) & (b > 153) & (a > 0)
    tail = _blob(white, 145, 61, 192, 137, 6)
    toes = (r > 221) & (g > 137) & (b < 164) & (r > b + 76) & (a > 0)
    near = _blob(toes, 0, 138, 75, 192, 6)
    hind = _blob(toes, 122, 150, 192, 192, 5)
    return mirror, cap, knot, tail, near, hind


def _buckle(teal, gold):
    y, x = np.nonzero(gold[118:152, 119:144])
    if not len(x):
        return None
    x, y = x + 119, y + 118
    # 青翼会从横向翻到约 45 度。中心两侧同时扫到青色的方向最多。
    u, v = np.mgrid[-10:11, 4:13]
    ring = (u * u + v * v <= 144) & (u * u + v * v >= 42)
    dx, dy = v[ring], u[ring]
    hits = teal[y[:, None] + dy, x[:, None] + dx] & teal[y[:, None] - dy, x[:, None] - dx]
    count = hits.sum(1)
    i = count.argmax()
    if count[i] < 15:
        return None
    weight = count**2 * ((x - x[i]) ** 2 + (y - y[i]) ** 2 <= 13)
    return (2 * weight @ x / weight.sum() + 0.5, 2 * weight @ y / weight.sum() + 0.5)


def _wing(im, knot):
    u, v = knot
    x0, y0 = round(u / 2) - 16, round(v / 2) - 16
    r, g, b, _ = np.asarray(im.crop((x0, y0, x0 + 32, y0 + 32))).astype(np.int16).transpose(2, 0, 1)
    y, x = np.nonzero((g > r + 32) & (b > r + 23) & (g > 91))
    x, y = 2 * (x + x0) + 0.5 - u, 2 * (y + y0) + 0.5 - v
    # 取两翼的上翻折光，排除下垂绦末。
    k = (x * x + y * y < 28**2) & (y < 13) & (abs(x) > 5)
    left, right = k & (x < 0), k & (x > 0)
    if not (left.any() and right.any()):
        return 0
    return atan2(y[right].mean() - y[left].mean(), x[right].mean() - x[left].mean()) * 1.18


def _brush(draw, pivot, turn=0):
    x0, y0 = pivot
    c, s = cos(turn), sin(turn)

    def paint(ink, *coords, w=1, fill=False):
        points = []
        for i in range(0, len(coords), 2):
            x, y = coords[i : i + 2]
            points.append((round(x0 + x * c - y * s), round(y0 + x * s + y * c)))
        if fill:
            draw.polygon(points, ink)
        else:
            draw.line(points, ink, width=w)

    return paint


# 每笔是 384 工作格上的折线或色簇。颜色承接原狮：牙白、藕粉、绛、黄铜、松青。
LIGHT = "#fffbedb8"
PETAL = "#e4a99a94"
SHADE = "#b368648f"
BRASS = "#ffca5cce"
GILT = "#fff0a2dd"
RUST = "#a43e27ca"


def _crown(p, rich):
    # 以额镜心为原点。镜内只留原来的左上斜光，不添第二个光源。
    p("#8f4829cb", -16, 1, -16, 5, -13, 10, -8, 14, -3, 16, 4, 16, 11, 13, 15, 8, 17, 3, 17, -2)
    p(BRASS, -16, 0, -14, -7, -8, -13, -3, -15, 3, -15, 10, -12, 15, -6, 16, 1, 14, 7, 10, 12, 3, 15, -4, 15, -10, 12)
    p("#865130be", -13, 0, -11, -6, -5, -11, 3, -12, 9, -9, 13, -4, 13, 4, 9, 9, 2, 12, -5, 11, -10, 8, -13, 3, -13, 0)
    p(GILT, -15, -3, -11, -9, -6, -13, -2, -13)
    p(GILT, 13, 7, 10, 10, 7, 12)
    p("#fffdf4b8", -10, -2, -6, -7, 0, -9, -4, -5, -9, 0, fill=True)
    p("#76929a91", -5, 9, 3, 9, 10, 2, 11, -1, 10, 5, 5, 9, 0, 10, fill=True)
    p("#f6eee5ba", 4, 8, 8, 5, 10, 2)
    # 红额已有的卷云和冠套，断线留红底。
    if not rich:
        return
    p(BRASS, -38, -19, -32, -23, -26, -24, -18, -20, -17, -17, -20, -15, -23, -16, -24, -19)
    p(RUST, -35, -17, -30, -21, -26, -21, -22, -20)
    p(BRASS, 23, -18, 26, -22, 36, -25, 44, -29, 48, -33)
    p(BRASS, 24, -18, 23, -14, 26, -12, 29, -14, 28, -16)
    p("#ff9465b3", 30, -18, 38, -21, 45, -26)
    p(LIGHT, 1, -35, 7, -31, 15, -30, 24, -32, 32, -37)
    p(SHADE, 0, -31, 7, -28, 16, -27, 25, -29, 33, -34, 38, -40)
    p(BRASS, 8, -42, 17, -42, 24, -46, 28, -53)
    p("#dd8134cb", -17, -2, -17, 4, -15, 9, -10, 14, -4, 17, 3, 17, 11, 14)
    p(GILT, -13, 7, -10, 10, -8, 11)
    p("#fde1a9c6", 5, -14, 9, -12, 11, -10)
    p("#a73227aa", -24, -11, -20, -10, -17, -12)
    p("#e9994ac9", -33, -15, -30, -16, -28, -15)
    p("#ffe388bb", 32, -22, 36, -23, 39, -25)
    p("#ff9e54b2", -9, 19, -4, 21, 2, 21, 6, 19)


def _coin(p):
    # 近侧耳钱随颅骨而非耳尖转。
    p("#9b432db8", 106, 31, 109, 31, 113, 36, 114, 44, 113, 52, 110, 57, 106, 59, 101, 55, 99, 49, 99, 39, 101, 34, 106, 31)
    p("#ffc55ace", 105, 33, 102, 36, 101, 40, 101, 50, 104, 55, 106, 56, 109, 54)
    p("#ffe999df", 104, 39, 107, 36, 109, 39, 107, 42, 106, 47, 103, 44, fill=True)
    p("#be5528cd", 111, 44, 111, 49, 109, 53, 107, 54, 110, 49, fill=True)
    p("#ffe297cc", 107, 33, 110, 35, 111, 39)
    p("#eaa14ba9", 101, 51, 104, 56, 109, 57)


def _ear_fur(p):
    p("#eaa188b9", -55, -36, -53, -43, -49, -50, -51, -42, fill=True)
    p("#fff5dbc6", -63, -42, -59, -49, -52, -54, -57, -47, -57, -50, fill=True)
    p("#d16d5b96", -50, -44, -47, -37, -44, -36)


def _pom(p, rich):
    p("#ffb26fb8", -13, -4, -9, -10, -3, -13, -6, -10, -4, -11, -8, -6, -7, -9, fill=True)
    p("#ff7652c7", -13, 0, -9, -5, -4, -7, -7, -4, -3, -5, -9, 0, fill=True)
    p("#9426359a", -10, 8, -3, 12, 2, 11, 0, 13, 6, 11, 10, 7, 8, 12, 3, 14, -4, 14, fill=True)
    if rich:
        p("#f67546bd", 1, -10, 6, -11, 10, -8)
        p("#fd88629b", -9, 3, -5, 1, -6, 4, -2, 2)
        p("#c82e32bd", 7, 5, 11, 1, 12, -4)


def _tufts(p, rich):
    # 鬓须只在颊外侧挑毛，不触活动眉帘。
    p(LIGHT, 66, 84, 81, 80, 90, 74, 87, 80, 80, 84, 85, 83, 76, 88, fill=True)
    p(PETAL, 36, 86, 48, 92, 54, 93, 51, 89, 62, 94, 72, 94, 61, 96, 51, 95, 43, 92, fill=True)
    p(LIGHT, -50, 69, -63, 70, -75, 68, -83, 63, -80, 69, -73, 73, -78, 72, -71, 77, -64, 76, fill=True)
    p(PETAL, -85, 72, -80, 78, -70, 81, -74, 77, -62, 81)
    if rich:
        p("#f9d5bdac", -80, 63, -75, 66, -66, 67)
        p("#d497859f", 80, 89, 86, 86, 90, 81)
        p(LIGHT, 36, 77, 51, 83, 60, 83, 64, 86, 52, 85)
        p(PETAL, 61, 87, 68, 89, 74, 87)


def _bow(p, rich):
    # 青结的两片缎面有不同的收折，先压暗里子，边上挑一根亮丝。
    for side in (-1, 1):

        def wing(color, *xy, side=side, **kw):
            p(color, *(v * side if i % 2 == 0 else v for i, v in enumerate(xy)), **kw)

        wing("#163940df", 8, 2, 16, 1, 25, 4, 25, 9, 20, 7, 15, 5, fill=True)
        wing("#106060dc", 9, 2, 16, 2, 21, 4, 15, 4, fill=True)
        wing("#44d4bfcf", 9, -4, 16, -11, 21, -13, 24, -12, 26, -9)
        wing("#00615dcc", 8, -2, 14, -7, 20, -9, 24, -7)
        wing("#39b9a4d0", 8, -2, 15, -5, 22, -5, 14, -3, fill=True)
        wing("#0f393eda", 9, 1, 17, 6, 22, 10, 25, 10)
        wing(BRASS, 23, -12, 25, -11, 26, -7)
        if rich:
            wing("#95ebcbb6", 11, -6, 17, -10, 20, -10)
            wing("#50b3a0af", 12, 5, 19, 9, 22, 9)
            wing("#c59046cf", 25, -5, 25, 0, 24, 3)
            wing("#01343ac5", 10, 8, 17, 12, 22, 13)
    p("#75352be6", 0, -11, 11, 0, 0, 11, -11, 0, 0, -11, w=2)
    p("#ffc954f5", 0, -10, 10, 0, 0, 10, -10, 0, fill=True)
    p("#c4532cf4", 0, -8, 8, 0, 0, 8, -8, 0, fill=True)
    p("#ffe68cf6", 0, -6, 6, 0, 0, 6, -6, 0, fill=True)
    p("#fffbdbfe", 0, -5, 4, -1, 0, 3, -4, 0, fill=True)
    p("#fff2acfa", -8, -1, 0, -9, 5, -4)
    if rich:
        p("#e69a40c9", -3, 0, 0, -3, 3, 0, 0, 3, -3, 0)
        p("#fffce7ee", -2, -1, 0, -3)
    # 铃串紧随结，下面的摆带另循原画，不将硬扣拉长。
    p(RUST, -3, 10, 0, 12, 3, 10)
    p(BRASS, -1, 12, -1, 16, 1, 16, 1, 12)
    p(GILT, -3, 19, -2, 17, 1, 16, 3, 18)
    p(RUST, -4, 20, -2, 22, 3, 22, 4, 20)
    p("#fff0a1dc", -3, 26, 0, 25, 3, 26)
    p(RUST, -4, 31, -1, 33, 3, 32, 4, 30)


def _tail(p, rich):
    p(LIGHT, -15, -1, -12, 5, -8, 8, -10, 2, -7, 4, -8, -4, -10, 0, fill=True)
    p(PETAL, -8, 7, -6, -2, -3, -6, -4, -2, -4, 3, fill=True)
    p(LIGHT, -3, 5, 1, -7, 6, -14, 5, -10, 2, -2, 0, 0, 2, -5, fill=True)
    p(PETAL, 0, 7, 7, 0, 11, -8, 10, -2, 7, 3, 3, 6, fill=True)
    p(SHADE, -6, 11, 2, 11, 11, 7, 6, 11, -2, 13, -5, 13, fill=True)
    p(LIGHT, -1, 9, 8, 5, 13, 0, 11, 5, 5, 8, fill=True)
    if rich:
        p("#d5877caf", -12, 8, -9, 11, -7, 12)
        p("#ffd9c4be", 0, -9, 2, -13, 3, -17)
        p("#fffceebb", -4, 10, 2, 9, 7, 7)
        p("#d39184ae", 4, 14, 9, 12, 13, 8)


def _paw(p, hind, rich):
    if hind:
        p(RUST, -7, -4, -8, -1, -8, 4, -6, 7)
        p(RUST, 6, -4, 5, -1, 5, 4, 7, 6)
        p(GILT, -5, -5, 0, -6, 3, -5)
        p("#ffdf8ab7", 9, -5, 13, -7, 15, -7)
        if rich:
            p("#ffe294bc", -15, -4, -11, -5)
            p("#eb8e44b8", -5, 5, -1, 6, 3, 5)
    else:
        p(RUST, -12, -6, -14, -3, -16, 1, -16, 6)
        p(RUST, 2, -1, 0, 2, -2, 7, -2, 11)
        p(GILT, -11, -3, -6, -8, 0, -9, 4, -7)
        p("#ffe4a1c7", 3, 2, 8, -2, 13, -2)
        p("#ffab54a4", -10, 7, -7, 5, -3, 1, -5, 6, -9, 9, fill=True)
        if rich:
            p("#fff4bec6", -7, -4, -4, -6, 0, -6)
            p("#f99e56b9", 6, 9, 11, 7, 16, 3)
            p("#ffd986b9", -20, -1, -18, -5, -15, -7)


def _whiskers(white, mirror, turn):
    # 须端相对额镜既摆又缩。只在下颌以下的白绒上找尖，不以口缝为坐标。
    x, y = mirror
    s, c = sin(turn), cos(turn)
    yy, xx = white.nonzero()
    dx, dy = xx * 2 + 0.5 - x, yy * 2 + 0.5 - y
    u, v = dx * c + dy * s, -dx * s + dy * c
    k = (abs(u + 7) < 24) & (v > 113) & (v < 181)
    if not k.any():
        return None
    # 在中束收窄时停笔，防止后腕白边被误认成须尖。
    dense = np.histogram(v[k], bins=np.arange(142, 183, 4))[0]
    v0 = 147 + 4 * int(np.argmax(np.r_[dense < 10, True]))
    tips = k & (v > v0 - 16) & (v < v0 + 1)
    if not tips.any():
        return None
    u0 = float(u[tips].mean())
    return x + u0 * c - (v0 - 10) * s, y + u0 * s + (v0 - 10) * c


def _streamers(mask, knot, angle, p):
    # 两条软绦各自取色道中线，不能把结的转角直接用于延迟摆动的带梢。
    yy, xx = mask.nonzero()
    s, c = sin(angle), cos(angle)
    x = xx * 2 + 0.5 - knot[0]
    y = yy * 2 + 0.5 - knot[1]
    u, v = x * c + y * s, y * c - x * s
    for side in (-1, 1):
        points = []
        t = u * side
        for h in range(15, 68, 4):
            k = (abs(v - h) < 4) & (t > 4) & (t < 31)
            if k.sum() < 3:
                break
            points.append((side * t[k].mean(), h))
        if len(points) < 3:
            continue
        p("#093546a6", *(n for x, y in points for n in (x - 2, y)))
        p("#74e3baca" if side == 1 else "#3ab89ab2", *(n for x, y in points for n in (x + 1, y)))
        for j in (1, 5, 10):
            if j + 1 < len(points):
                x, y = points[j]
                p("#ffd976c8", x + 2, y, x + 3, y + 2, x + 3, y + 3)


def _lock(p):
    # 三个禁画区，按额镜局部坐标描过两眼开闭与上下颌的包络。
    p(0, -95, -45, -66, -40, -34, -21, -20, -7, -19, 57, -80, 58, -96, 29, fill=True)
    p(0, 19, 6, 44, -17, 117, -45, 117, 35, 101, 36, 97, 40, 93, 65, 32, 62, 18, 51, fill=True)
    p(0, -63, 69, -28, 64, 17, 67, 46, 81, 52, 112, 28, 133, -24, 136, -63, 113, fill=True)


def refine(im, grade="B"):
    """PIL RGBA 192 → 384，B 保形、C 加针。入参为未镜像、无景无影的原狮。"""
    if im.mode != "RGBA" or im.size != (192, 192) or grade not in ("B", "C"):
        raise ValueError("需要原狮 RGBA 192×192 与 B/C 档名")
    rich = grade == "C"
    out = im.resize((384, 384), Image.Resampling.NEAREST)
    if not im.getbbox():
        return out
    mirror, cap, knot, tail, near, hind = _anchors(im)
    if not (mirror and cap and knot):
        raise ValueError("未定位原狮额镜、绒球或青结，请先还原为原始朝向")
    turn = atan2(cap[0] - mirror[0], mirror[1] - cap[1]) - 0.15
    wing = _wing(im, knot)
    r, g, b, _ = np.asarray(im).astype(np.int16).transpose(2, 0, 1)
    white = (r > 195) & (g > 144) & (b > 132) & (r - b < 112)
    teal = (g > r + 22) & (b > r + 14)
    red = (r > 130) & (g < 180) & (r > b + 68) & (r > g + 41)
    lock = out.getchannel("A")
    _lock(_brush(ImageDraw.Draw(lock), mirror, turn))
    patch = Image.new("RGBA", out.size)
    draw = ImageDraw.Draw(patch)

    def sew(material=None):
        m = patch.getchannel("A")
        if material is not None:
            clip = Image.fromarray(material).resize(out.size, Image.Resampling.NEAREST).convert("L")
            m = ImageChops.darker(m, clip)
        out.paste(patch, mask=ImageChops.darker(m, lock))
        patch.paste((0, 0, 0, 0), (0, 0, *out.size))

    head = _brush(draw, mirror, turn)
    sash = _brush(draw, knot, wing)
    waist = _brush(draw, knot)
    paws = [(_brush(draw, pt), rear) for pt, rear in ((near, False), (hind, True)) if pt]
    stitch.cloth(waist, rich)
    for foot, rear in paws:
        stitch.cuff(foot, rear, rich)
    sew(red)
    stitch.edging(waist, rich)
    _tufts(head, rich)
    beard = _whiskers(white & (r > 216) & (g > 164) & (b > 148), mirror, turn)
    if beard:
        stitch.beard(_brush(draw, beard, turn), rich)
    if tail:
        _tail(_brush(draw, tail), rich)
    for foot, rear in paws:
        stitch.fluff(foot, rear, rich)
    sew(white)
    if rich:
        _streamers(teal, knot, wing, sash)
    sew(teal)
    for foot, rear in paws:
        _paw(foot, rear, rich)
    sew((r > 177) & (r - b > 69) & (g > 100))
    if rich:
        _coin(head)
        _ear_fur(head)
        sew((r > 141) & (r > b + 36))
    _crown(head, rich)
    _pom(_brush(draw, cap, turn), rich)
    _bow(sash, rich)
    sew()
    out.putalpha(im.getchannel("A").resize(out.size, Image.Resampling.NEAREST))
    return out

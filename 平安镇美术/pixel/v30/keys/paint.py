"""阿禾 · 认出我啦。依次套印裤脚、招狮袖、绣衣、近袖与头稿。"""

from hand import hand
from model import BLOOM, LEAF, PAL, TOGGLE, head

from .call import WAVE
from .drawings import BODY, NEAR
from .paper import Paper, between, expose
from .score import acting, expression


# 轮廓色块一行一笔，便于逐笔核对折点。
# fmt: off
def shoes(p, creases):
    l, y, r, v, a, b, c, d = creases
    q = p.flat
    q("k", 125, 180, 144, 180, c, d, c - 1, d + 8, 139, 225, 124, 225, a - 1, 211, a, b)
    q("A", 126, 181, 143, 181, c - 1, d, c - 2, d + 8, 138, 224, 125, 224, a, 211, a + 1, b)
    q("e", 127, 183, 142, 183, c - 2, d, c - 3, d + 6, 137, 216, 126, 216, a + 1, 211, a + 2, b)
    q("F", a + 2, b - 6, c - 5, d - 4, c - 3, d + 1, c - 4, d + 5, c - 7, d + 1, a + 3, b + 1)
    p.line("A", a + 3, b + 3, c - 7, d + 5, c - 3, d + 4)
    p.patch(
        124,
        219,
        "kDDDDDDDDDDDDDDk/kgyTTJJJJJTTygDk/kgfJHTTfJHJfyTDk/kaayyfffyyyaaqDk/kkqrrrrrrraqkkk",
    )
    p.patch(
        124,
        224,
        ".kqrmcccmmrqk/.karmvyfymrak/.krmcyfhfyrrqk/.krmfyfmfyrrraq/.krmmyrmrmrrrraqk/.krrmrrrrrrrrrrrak/.kfffyaaaaarrrrraakk/.kgggfffffffffffffgkk/..kgggggggggggggggggk/..kggggggggggggggggk/...kkkkkkkkkkkkkkkkk",
    )
    q("k", 101, 181, 120, 181, r - 1, v - 9, r, v, r - 3, v + 9, 115, 230, 100, 230, 100, 219, l, y)
    q("A", 102, 183, 119, 183, r - 2, v - 9, r - 1, v, r - 4, v + 9, 114, 229, 101, 229, 101, 219, l + 1, y)
    q("e", 103, 184, 118, 184, r - 3, v - 9, r - 2, v, r - 5, v + 9, 113, 226, 102, 226, 102, 219, l + 2, y)
    q("F", 104, 185, 115, 185, r - 5, v - 9, r - 4, v, r - 6, v + 7, 112, 225, 103, 225, 103, 219, l + 3, y)
    q("G", 105, 188, 111, 188, r - 7, v - 3, l + 7, y + 1, l + 10, y + 4, l + 4, y + 2)
    q("G", l + 4, y + 4, r - 7, v + 1, 111, 223, 104, 223, 104, 220)
    p.line("e", l + 3, y + 1, l + 7, y + 4, r - 7, v, r - 5, v + 2)
    p.line("K", l + 4, y - 4, l + 4, y - 2, l + 6, y)
    p.line("A", 102, 221, 106, 223, 112, 223, 115, 222)
    p.patch(
        100,
        224,
        "kDDDDDDDDDDDDDDk/kgyTJHJJTTTTyyDk/kffJHTTfJJHffTDk/kqgyyffyyyggqqDk/kkqrrrrrraqkkkkk",
    )
    p.patch(
        100,
        229,
        "..karmccmrrqk/.kqrmvyfymrak/karmcyfhfyrrqk/krrmfyfmfyrrrak/krrmmyrmrmrrrraq/krrrmrrrrrrrrrrqk/krfyaaaaarrrrrraaq/kgggffffhhhhhhhfgk/.kgggggggggggggggk/..kgggggggggggggk/...kkkkkkkkkkkkkk",
    )


def border(p, corners):
    (a, b), (c, d), (e, f), (g, h) = corners
    p.flat("q", a, b, c, d, g, h, e, f)
    # 只给手绘四角内的布面上色；斜纹不靠七条各自取整的断线拼接。
    px = p.im.load()
    ux, uy = c - a, d - b
    vx, vy = e - a, f - b
    area = ux * vy - uy * vx
    for y in range(min(b, d, f, h), max(b, d, f, h) + 1):
        for x in range(min(a, c, e, g), max(a, c, e, g) + 1):
            along = ((x - a) * vy - (y - b) * vx) / area
            depth = ((y - b) * ux - (x - a) * uy) / area
            if 0.05 <= along <= 0.95 and 0.05 <= depth <= 0.95 and px[x, y] == PAL["q"]:
                ink = "qyfTJJTfy"[round(8 * depth)]
                if 0.18 < along < 0.32 and 0.4 <= depth < 0.6:
                    ink = "H"
                px[x, y] = PAL[ink]
    p.line("q", a, b, c, d, g, h, e, f, a, b)
    cx, cy = between(between((a, b), (e, f), 0.5), between((c, d), (g, h), 0.5), 0.5)
    p.patch(cx - 1, cy - 1, ".y/fhf/.y")


def salute(p, points, key):
    x, y, a, b, c, d, e, f, u, v, w, z, i, j, k, l, s, t = points
    q = p.flat
    if b >= v:
        # 抬臂相：从袖山经内弯到袖缘，再沿外缘收住肘底。
        q("q", x - 14, y + 7, x - 6, y - 2, x + 2, y - 1, x + 6, y + 1, a - 3, b - 4, a, b - 3, u, v, w, z, c + 1, d - 2, c - 2, d + 1, c - 5, d + 2, c - 9, d + 2, e - 4, min(f + 2, d + 1), x - 11, y + 21)
        q("a", x - 13, y + 7, x - 6, y - 1, x + 2, y, x + 6, y + 2, a - 2, b - 2, a, b - 1, u, v, w - 1, z, c, d - 2, c - 3, d + 1, c - 8, d + 1, e - 4, min(f + 1, d), x - 10, y + 19)
        q("r", x - 12, y + 9, x - 3, y, x + 2, y + 1, x + 6, y + 3, a - 3, b - 1, a, b + 1, u, v, w - 3, z - 1, c - 2, d - 5, c - 5, d - 2, c - 10, d - 2, e - 4, f - 3, x - 9, y + 16)
        q("m", x - 2, y + 2, x + 4, y + 3, a - 4, b - 2, a - 2, b + 1, a - 7, b + 1, x + 3, y + 7)
        q("a", a - 4, b - 1, a, b - 2, a - 6, b + 7, a - 4, b + 2, a - 10, b)
        q("m", a - 5, b + 6, a, b - 2, u, v, *between((u, v), (w, z), 0.45), a + 1, b + 4)
        if b - v > 3:
            p.line("c", a + 1, b, a + 3, b - 2)
        p.line("a", a - 4, b + 5, a - 6, b + 8, a - 5, b + 11)
        p.line("m", a - 3, b + 4, a, b + 4, a + 1, b + 3)
        p.line("m", x + 2, y + 6, x + 3, y + 8, x + 7, y + 10)
    else:
        q("q", x - 14, y + 6, x - 5, y - 2, x + 1, y - 1, x + 4, y + 2, a, b - 1, u, v, w, z, c, d, e, f + 1, x - 12, y + 20)
        q("a", x - 12, y + 6, x - 5, y - 1, x, y + 2, a - 1, b + 1, u, v + 2, w - 1, z - 1, c, d - 1, e + 1, f - 1, x - 11, y + 18)
        q("r", x - 11, y + 5, x - 5, y, x - 1, y + 3, a - 2, b + 2, u, v + 3, w - 3, z - 2, c - 2, d - 3, e + 1, f - 4, x - 8, y + 16)
        q("m", x - 6, y + 2, x - 2, y + 4, a - 2, b + 3, a - 6, b + 1, x - 5, y + 7)
        q("m", a - 1, b + 2, u, v + 1, *between((u, v), (w, z), 0.43), *between((e, f), (a, b), 0.50))
        p.line("a", a - 2, b + 1, a - 4, b + 4, a - 3, b + 6)
        p.line("a", a - 7, b + 4, a - 3, b + 5, a - 4, b + 8)
    p.paste(hand(key), s - 24, t - 24)
    border(p, ((u, v), (w, z), (i, j), (k, l)))


def coat(p, sides, hem, design):
    l, m, r, n, a, b, c, d = sides
    x, y, h, j, u, v = hem
    tx, ty, bx, by, fx, fy = design
    q = p.flat
    q("q", l, m - 2, r, n - 2, r, n + 4, l, m + 6)
    q("q", l, m, r, n, c + 1, d - 7, c, d, u, v - 3, u - 2, v, h, j, x + 3, y, x, y - 3, a, b, a - 1, b - 8)
    q("a", l + 1, m + 1, r - 1, n + 1, c, d - 7, c - 1, d, u - 2, v - 4, h, j - 2, x + 2, y - 4, a + 2, b, a + 1, b - 7)
    q("r", l + 2, m + 2, r - 4, n + 1, c - 3, d - 6, c - 4, d, u - 6, v - 4, h, j - 4, x + 6, y - 4, a + 5, b, a + 4, b - 7)
    q("m", l + 4, m + 3, r - 7, n + 3, c - 8, d, u - 11, v - 5, h, j - 5, x + 9, y - 5, a + 9, b, a + 7, b - 8)
    q("c", l + 4, m + 8, tx - 1, ty + 3, tx + 3, ty + 11, a + 11, b - 2, a + 15, b, a + 9, b)
    q("r", a + 4, b - 1, fx - 1, fy - 12, tx + 3, ty + 14, fx - 1, fy - 15)
    q("c", a + 11, b + 3, fx + 2, fy - 11, bx - 5, by - 2, fx - 5, fy + 7, x + 10, y - 9)
    p.line("a", tx, ty + 1, tx + 6, ty + 5, bx + 1, by)
    p.line("y", tx - 1, ty + 1, tx + 5, ty + 5, bx, by)
    for i in range(3):
        xx, yy = between((tx + 6, ty + 4), (bx, by - 3), i / 2)
        p.patch(xx - 5, yy, TOGGLE)
    p.line("g", fx - 6, fy + 5, fx + 5, fy - 5, fx + 6, fy - 9)
    p.line("y", fx - 6, fy + 4, fx + 5, fy - 6, fx + 6, fy - 10)
    p.patch(fx - 2, fy - 10, LEAF)
    p.patch(fx - 4, fy - 3, BLOOM)
    p.patch(fx + 4, fy - 10, ".fy.y/yhfhf/.fgf/yy.hy/..g")
    for left, right in (((x, y), (h, j)), ((h, j), (u, v))):
        for xx in range(left[0], right[0]):
            t = (xx - left[0]) / (right[0] - left[0])
            yy = between(left, right, t)[1]
            if xx in (x, u - 1):
                continue
            p.patch(
                xx,
                yy - 10,
                "y/g/J/T/f/y/w/L/w/g/q" if (xx - h) % 8 else "h/f/y/g/f/y/w/L/w/g/q",
            )
    q("X", tx - 16, ty - 17, tx + 7, ty - 17, tx + 7, ty - 5, tx - 13, ty - 4)
    q("Y", tx - 14, ty - 15, tx + 4, ty - 13, tx + 4, ty - 4, tx - 13, ty - 5)
    q("Z", tx - 11, ty - 10, tx + 3, ty - 10, tx + 3, ty - 4, tx - 7, ty - 6)
    for i, col in ((2, "q"), (1, "Z"), (0, "w"), (-2, "L")):
        q(col, l, m + 1, l + 5, m - 3, tx, ty - 5, r - 3, n - 2, r + 1, n + 1, tx + 5, ty + i, tx, ty + 2 + i, l + 6, m + 7 + i)
    p.patch(l + 4, m + 2, "..0L/.00L/0LLL/.LLw")
    p.line("0", tx + 1, ty - 4, tx + 5, ty - 6, r - 4, n)
    p.line("L", l + 9, m + 3, l + 11, m + 5, l + 13, m + 5)
    p.patch(tx - 3, ty - 2, "..gyg/.gfHfg/gyJHJyg/.gTJfg/..gyg")


def sleeve(p, points, key):
    x, y, u, v, l, m, r, n, a, b, c, d, i, j = points
    q = p.flat
    p.paste(hand(key), i - 24, j - 24)
    q("q", x, y, u, v, u + 5, v + 5, u + 5, v + 12, r, n, c, d - 6, a, b - 6, l, m, l + 4, m - 7, x - 5, y + 5)
    q("a", x, y + 1, u, v + 1, u + 4, v + 5, u + 4, v + 11, r - 1, n, c - 1, d - 6, a + 1, b - 6, l + 1, m, l + 5, m - 7, x - 4, y + 6)
    q("r", x, y + 2, u - 1, v + 2, u + 3, v + 6, u + 2, v + 11, r - 3, n, c - 4, d - 6, a + 2, b - 6, l + 2, m, l + 7, m - 7, x - 3, y + 6)
    q("m", x + 1, y + 3, u - 2, v + 3, u + 1, v + 8, r - 5, n - 1, c - 7, d - 6, a + 3, b - 6, l + 3, m, x - 2, y + 7)
    q("c", x + 1, y + 4, u - 3, v + 4, u - 3, v + 10, l + 5, m - 1, l + 9, m - 7)
    q("c", l + 4, m + 2, r - 8, n + 2, c - 9, d - 7, a + 3, b - 7)
    p.line("r", l + 3, m, l + 8, m + 3, r - 3, n, r - 1, n - 2)
    p.line("a", r - 2, n - 2, r - 5, n + 2)
    q("r", l + 5, m - 2, l + 9, m, r - 2, n - 4, r - 5, n, r - 9, n - 1)
    p.line("m", l + 3, m + 2, l + 5, m + 2, l + 8, m + 4)
    p.line("c", x - 1, y + 5, x - 4, y + 8, x - 4, y + 10)
    p.line("v", x, y + 4, x + 2, y + 4)
    p.line("m", l + 2, m + 1, l + 8, m + 3, l + 10, m + 5)
    p.line("r", l + 4, m + 3, l + 7, m + 4)
    p.line("v", l + 4, m - 2, l + 6, m - 4)
    p.patch(x + 1, y + 5, BLOOM)
    border(p, ((a + 1, b - 8), (c + 1, d - 8), (a, b), (c, d)))


# fmt: on


def draw(f):
    yaw, mood, gaze, up, blink, left, right = acting(f)
    placement, sides, hem, design, folds = expose(BODY, f)
    x, y, tilt, swing = placement
    p = Paper()
    shoes(p, folds)
    salute(p, expose(WAVE, f), right)
    coat(p, sides, hem, design)
    sleeve(p, expose(NEAR, f), left)
    to, mix = expression(f)
    p.paste(head("A", yaw, mood, gaze, up, blink, swing, tilt, to=to, mix=mix), x, y)
    return p.finish()

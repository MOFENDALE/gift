"""岸边与过桥班子。桥上青狮是双人狮具，岸上红金狮是会自己走的神兽。"""

from ferry import *


def crown(d, x, y, r, red=False):
    shades = ["#0b1029", "#121e32", "#132c41", "#1e3c52", "#374e66", "#4e6580", "#7794ab"]
    if red:
        shades = ["#38152f", "#631938", "#932940", "#bf3840", "#e55046", "#fc8354", "#ffc972"]
    for k in range(23):
        xx = x + u(-0.88, 0.88) * r
        yy = y - r * sqrt(max(0, 1 - ((x - xx) / r) ** 2)) * u(0.03, 0.67)
        rad = r * u(0.21, 0.44)
        tone = ri(0, 2)
        oval(d, xx, yy, rad, rad * 0.68, shades[tone])
        for j in range(41):
            a = u(0, tau)
            l = u(0.18, 1) * rad
            bx = xx + cos(a) * l
            by = yy + sin(a) * l * 0.72
            w = rad * u(0.045, 0.27)
            oval(d, bx, by, w, w * 0.84, shades[max(0, tone + round(1.32 * (yy - by) / rad) + ri(0, 1))])
            if by < yy - rad * 0.23 and j % 3 == 0:
                line(
                    d,
                    [(bx - w, by - w * 0.57), (bx - w * 0.3, by - w), (bx + w * 0.6, by - w * 0.76)],
                    pick(shades[4:]),
                    w * 0.25,
                )


def tree(d, x, y, h):
    for sign in (-1, 1):
        for j in range(5):
            pts = [
                (x, y),
                (x - sign * 0.04 * h, y - h * 0.31),
                (x + sign * h * u(0.05, 0.23), y - h * 0.39),
                (x + sign * h * u(0.26, 0.57), y - h * u(0.59, 0.87)),
            ]
            line(d, pts, "#101227", h * 0.064)
            line(d, [(a - h * 0.018, b) for a, b in pts], "#39314a", h * 0.013)
            crown(d, *pts[-1], h * u(0.2, 0.34))
    crown(d, x - 0.05 * h, y - h * 0.84, h * 0.42)


def plum(img, x, y, k, dir=1):
    d = ImageDraw.Draw(img)

    def branch(points, width):
        pts = path([(x + a * k * dir, y + b * k) for a, b in points])
        for j in range(len(pts) - 1):
            r = k * width * (1 - j / 36)
            line(d, pts[j : j + 2], "#100f21", r)
            line(d, [(a, b - r * 0.34) for a, b in pts[j : j + 2]], "#49263b", r * 0.21)
            if u(0, 1) < 0.82:
                line(d, [(a, b - r * 0.48) for a, b in pts[j : j + 2]], "#7192ae", r * u(0.1, 0.25))
        return pts

    branch([(-50, 0), (340, 415), (420, 20), (981, 302)], 78)
    for pts in [
        [(237, 165), (334, 294), (486, 267), (671, 552)],
        [(346, 167), (489, 82), (583, 200), (707, 36)],
        [(724, 209), (797, 317), (985, 275), (1107, 361)],
        [(822, 238), (913, 126), (1050, 141), (1180, 165)],
        [(32, 66), (161, 315), (188, 381), (388, 473)],
    ]:
        sprig = branch(pts, 28)
        for j in range(2, 32, 4):
            a, b = sprig[j]
            e = a + dir * k * u(52, 143)
            f = b + k * u(-149, 141)
            line(d, [(a, b), ((a + e) * 0.5, b * 0.27 + f * 0.73), (e, f)], "#19152d", k * 5)
            for m in range(8):
                xx = e + u(-48, 52) * k
                yy = f + u(-32, 33) * k
                r = u(6, 24) * k
                line(d, [(e, f), (xx, yy)], "#28152d", k * 2)
                flower(d, xx, yy, r, "#421427", pick(["#fe7063", "#e94a4a", "#982043", "#ac2944", "#fa9e76"]))
                if m % 4 == 0:
                    oval(d, xx - r * 0.3, yy - r * 0.76, r * 0.64, r * 0.23, "#ffe0cd")


def water(p, y0, bed, scale, seed):
    """Sample the *painted* banks per column, then break their reflected silhouettes at ripples."""
    n = p.height - y0
    w = p.width
    y, x = np.ogrid[y0 : p.height, :w]
    shore = np.interp(np.arange(w), *zip(*bed)).astype("f")
    depth = (y - shore).astype("f")
    warp = (
        noise(w, n, 34, 1.85, seed)
        + noise(w, n, 145, 4.3, seed + 4) * 0.78
        + noise(w, n, 237, 15.8, seed + 8) * 0.3
    )
    strength = np.maximum(depth, 0) ** 0.57
    iy = np.clip(shore - depth * scale + warp * strength * 1.64, 0, p.height - 1).astype("int32")
    ix = np.clip(x + warp * strength * 0.74, 0, w - 1).astype("int32")
    orig = np.asarray(p)
    ref = orig[iy, ix].astype("f")
    # Deep water is cooler; shafts pick up more warmth than the face of a building.
    base = np.asarray(grad((w, n), [(0, "#487694"), (n * 0.48, "#19446b"), (n, "#10263f")])).astype("f")
    mask = np.minimum(0.86, 0.35 + np.maximum(0, ref[:, :, 0] - 79) / 247)
    v = base * (1 - mask[:, :, None]) + ref * mask[:, :, None]
    v += np.maximum(warp - 0.9, 0)[:, :, None] * np.array([7, 15, 17], dtype="f")
    p.paste(
        Image.fromarray(np.clip(v, 0, 255).astype("uint8")),
        (0, y0),
        Image.fromarray((depth >= 0).astype("uint8") * 255),
    )
    draw = ImageDraw.Draw(p, "RGBA")
    q = Random(seed)
    for i in range(int(w * n / 445)):
        a = q.randrange(w)
        b = q.randrange(y0, p.height)
        if b < shore[a]:
            continue
        col = (255, 202, 120) if ref[b - y0, a, 0] > 149 else (92, 193, 222)
        box(draw, a, b, q.uniform(3, 32), q.choice([1, 1, 1, 2, 3]), (*col, q.randint(18, 133)))


def boat(img, x, y, s, stroke=0, lift=0):
    d = ImageDraw.Draw(img)

    def pt(a, b):
        return x + a * s, y + b * s

    def l(points, c, t):
        line(d, [pt(a, b) for a, b in points], c, t * s)

    def shape(points, c):
        d.polygon([pt(a, b) for a, b in points], c)

    def e(a, b, r, h, c):
        oval(d, *pt(a, b), r * s, h * s, c)

    if img.mode == "RGB":
        light(img, x + 154 * s, y + 17 * s, 129 * s, "#ff9c46", 0.57, 90 * s)
        q = ImageDraw.Draw(img, "RGBA")
        for i in range(250):
            a = u(-310, 251)
            b = u(3, 47)
            box(q, *pt(a, b + 0.00033 * a * a), s * u(4, 50), s * ri(1, 3), (111, 180, 201, ri(30, 173)))
        for i in range(190):
            t = u(8, 187)
            a = 159 + u(-1, 1) * t * 0.41
            box(q, *pt(a, t), s * u(4, 26), s * u(1, 4), (255, ri(123, 221), 85, round(214 * (1 - t / 198))))
    e(0, 1, 215, 11, "#0e1b2e")
    shape(
        [
            (-256, -67),
            (-145, -38),
            (122, -41),
            (263, -91),
            (240, -47),
            (199, -7),
            (150, 0),
            (-164, 0),
            (-220, -21),
        ],
        "#100f22",
    )
    for j, c in enumerate(["#ae6342", "#4f2830", "#783d32", "#592f31"]):
        l(
            [
                (-248 + 11 * j, -61 + 11 * j),
                (-142, -35 + 7 * j),
                (124, -39 + 7 * j),
                (249 - 9 * j, -80 + 12 * j),
            ],
            c,
            6,
        )
    l([(-246, -61), (-142, -36), (124, -40), (254, -83)], "#ffe4a7", 2)
    # Reed hood. Several ribs sit in front of the little cabin window.
    shape([(-86, -40), (-85, -91), (-56, -137), (78, -144), (102, -129), (126, -44)], "#152139")
    for j in range(7):
        xx = -83 + j * 25
        ps = path([pt(xx, -39), pt(xx - 8, -92), pt(xx + 9, -140), pt(xx + 28, -149)], 12)
        if j < 6:
            d.polygon(ps + [(a + 25 * s, b) for a, b in ps[::-1]], pick(["#253048", "#1b2134", "#1f2d49"]))
        line(d, ps, "#98503b", 5 * s)
        line(d, ps[:9], "#9d6549", 2 * s)
        line(d, ps[7:], "#9ab9ce", 3 * s)
    shape([(64, -146), (92, -152), (125, -110), (130, -44), (63, -43)], "#0b1024")
    shape([(79, -138), (96, -129), (110, -105), (115, -51), (76, -49)], "#cd6e2e")
    for j in (0, 1, 2):
        l([(77 + 10 * j, -120), (77 + 10 * j, -53)], "#572631", 3)
    lean = 14 * stroke
    l(
        [(-152, -37), (-154, -106), (-132 + lean, -143), (-98 + lean, -129), (-110, -40), (-102, -39)],
        "#1b2540",
        19,
    )
    shape(
        [
            (-176, -96),
            (-156 + lean, -144),
            (-128 + lean, -151),
            (-99 + lean, -132),
            (-111, -102),
            (-111, -89),
        ],
        "#4a4051",
    )
    l([(-156, -38), (-172, -39)], INK, 9)
    l([(-114, -42), (-95, -42)], INK, 8)
    e(-136 + lean, -154, 15, 19, "#ba7551")
    shape([(-175 + lean, -152), (-133 + lean, -181), (-98 + lean, -161), (-151 + lean, -151)], "#b36a32")
    l([(-170 + lean, -157), (-135 + lean, -181), (-103 + lean, -164)], "#ffb15c", 4)

    # Turn the bamboo beneath both palms. Lift it clear on recovery.
    def pole(a, b):
        return a + 13 * stroke + (b + 114) * stroke * 0.30, b - lift * 29

    high, low = pole(-205, -140), pole(-177, -88)
    l([(-153 + lean, -131), (-181 + lean, -116 - lift * 16), high], "#734344", 14)
    l([(-125 + lean, -129), (-148 + lean, -107 - lift * 20), pole(-175, -88)], "#9b5841", 14)
    l([pole(-233, -202), pole(-127, 18)], "#321e27", 6)
    l([pole(-234, -201), pole(-128, 16)], "#c09365", 2)
    for a, b in (high, low):
        e(a, b, 7, 6, "#e7aa69")
    x += 52.6 * stroke * s
    for j in range(3 if lift < 0.5 else 0):
        d.arc(
            (*pt(-152 - 14 * j, 9 - j * 3), *pt(-91 + 14 * j, 24 + j * 3)),
            5,
            177,
            "#83a4b7",
            max(1, round(2 * s)),
        )
    x -= 52.6 * stroke * s
    l([(177, -55), (164, -168), (137, -172)], "#321d2c", 5)
    lamp(d, *pt(140, -128), 24 * s, True, True)
    light(img, *pt(140, -128), s * 138, "#ff8e2b", 0.8)


def passer(d, x, y, s, role, sign=1):
    def p(a, b):
        return x + sign * a * s, y - b * s

    def l(points, c, t=1):
        line(d, [p(a, b) for a, b in points], c, t * s)

    def e(a, b, r, h, c):
        oval(d, *p(a, b), r * s, h * s, c)

    def shape(points, c):
        d.polygon([p(a, b) for a, b in points], c)

    coat = (
        pick(["#aa2632", "#174856", "#ca6034", "#68364c", "#60403e", "#24696e"])
        if role == "guest"
        else "#b52129"
    )
    hem = mix(coat, INK, 0.46)
    lit = mix(coat, "#ffbb55", 0.42)
    skin = "#ffb071"
    a = u(-17, 7)
    for j, leg in enumerate([(-10, -14 + a, -23 + a), (8, 12 - a * 0.25, 18 - a * 0.5)]):
        hip, knee, foot = leg
        l([(hip, 75), (knee, 40), (foot, 9)], "#181431", 18)
        l([(foot - 9, 5), (foot + 11, 5)], INK, 11)
        l([(knee, 41), (foot + 3, 15)], "#563042", 7)
        l([(foot - 8, 1), (foot + 12, 1)], "#aba195", 3)
    shape(
        [(-27, 52), (-20, 91), (-26, 111), (-17, 118), (14, 118), (22, 107), (18, 88), (27, 53), (4, 47)], hem
    )
    shape([(-21, 63), (-16, 115), (11, 115), (15, 86), (19, 60), (-5, 55)], coat)
    l([(-21, 57), (2, 53), (22, 57)], lit, 3)
    l([(12, 114), (-10, 92), (-10, 59)], lit, 3)
    l([(-17, 78), (16, 80)], "#ffaf37", 5)
    e(2, 132, 17, 20, skin)
    e(-2, 143, 18, 14, "#151224")
    e(-13, 132, 6, 10, "#161326")
    e(17, 131, 4, 3, skin)
    e(10, 131, 2.3, 2.6, INK)
    l([(6, 138), (12, 139)], INK, 2)
    e(6, 128, 3, 1.5, "#e26e51")
    l([(16, 125), (11, 124)], "#a04e36", 1.6)
    if role == "guest":
        e(-12, 153, 8, 9, "#151226")
        e(-15, 150, 4, 4, "#f97a46")
    else:
        l([(-19, 146), (18, 147)], "#ef3920", 6)
        l([(-16, 143), (-31, 138), (-43, 148)], "#cd1b24", 5)
    for i, (bx, by, ex, ey) in enumerate(
        {
            "guest": [(19, 88, 32, 102), (-16, 82, 5, 80)],
            "gong": [(30, 113, 45, 119), (5, 96, 32, 87)],
            "drum": [(29, 111, 41, 127), (7, 86, 34, 96)],
            "flag": [(22, 86, 37, 103), (-2, 101, 34, 144)],
        }[role]
    ):
        l([(-11 + i * 21, 108), (bx, by), (ex, ey)], hem, 17)
        l([(-13 + i * 21, 111), (bx, by + 5), (ex, ey + 4)], coat, 12)
        e(ex, ey, 6, 6, skin)
    if role == "gong":
        l([(44, 122), (48, 111)], "#ee8028", 3)
        for r, c in ((28, "#503025"), (26, "#ffd65b"), (21, "#a65922"), (17, "#e79423"), (8, "#ffee9a")):
            e(48, 85, r * 0.75, r, c)
        l([(26, 86), (46, 78)], "#4e282b", 4)
        e(46, 78, 5, 5, "#952131")
    if role == "drum":
        for r, c in ((38, "#501623"), (35, "#c62128"), (32, "#e94928")):
            e(50, 56, r, r * 0.73, c)
        e(50, 81, 35, 11, "#ffd987")
        l([(34, 97), (65, 87)], "#e89d51", 4)
        l([(41, 127), (52, 166)], "#eead58", 4)
        for i in range(7):
            e(23 + i * 9, 69, 2, 2, GOLD)
    if role == "flag":
        l([(42, 9), (32, 266)], "#d9974e", 4)
        e(32, 269, 5, 8, GOLD)
        shape([(31, 262), (-21, 253), (-76, 278), (-63, 227), (-25, 186), (35, 178)], "#ba202a")
        l([(31, 257), (-19, 248), (-74, 276), (-56, 228), (-24, 191), (33, 183)], "#ff9531", 5)
        flower(d, *p(-8, 222), 19 * s, "#ef7a22", "#ffcf50")
        l([(-61, 230), (-100, 234), (-120, 249)], "#e63529", 6)


def lion_dance(d, x, y, s):
    # Two performers: under the mantle the front knee lifts while the tail dancer bears weight.
    def p(a, b):
        return x + a * s, y - b * s

    def l(points, c, t=1):
        line(d, [p(a, b) for a, b in points], c, t * s)

    def e(a, b, r, h, c):
        oval(d, *p(a, b), r * s, h * s, c)

    def shape(points, c):
        d.polygon([p(a, b) for a, b in points], c)

    cream = "#ffe2ad"
    white = "#fff7e3"
    blue = "#095260"
    bright = "#10ae9a"
    red = "#cf2825"
    shade = "#532437"
    for a, b, h in ((-6, -39, 94), (18, 24, 107), (147, 125, 77), (157, 183, 94)):
        l([(a, h), (a - 7, 49), (b, 10)], "#0f293d", 26)
        l([(a - 8, 51), (b, 11)], "#18857e", 18)
        l([(b - 16, 6), (b + 12, 6)], "#171326", 13)
        for i in range(3):
            e(b, 16 + 11 * i, 14, 5, cream if i == 0 else "#e79041")
    l([(5, 142), (40, 127), (86, 105), (142, 122), (172, 105)], "#172237", 78)
    for j in range(23):
        a = j * 7
        z = 140 - 27 * sin((j + 1) * pi / 24)
        for m, c in enumerate([shade, "#ce863d", white, bright, blue, cream, "#258375"]):
            e(a + m * 1.8, z - 40 + m * 12 + 6 * sin(j * 0.63), 13, 12, c)
    for j in range(6):
        a = 19 + 26 * j
        z = 149 - 27 * sin((j + 0.3) * pi / 6)
        for r, c in ((12, "#0c2a3e"), (10, "#efad42"), (7.5, red), (4, "#ffcf56")):
            e(a, z, r, r, c)
        l([(a - 7, z + 10), (a - 8, z + 16), (a + 6, z + 20), (a + 10, z + 17)], white, 3)
    l([(127, 151), (168, 169), (180, 154)], "#8a3b28", 22)
    l([(127, 151), (168, 169), (180, 154)], cream, 17)
    e(178, 161, 10, 12, red)
    for a, b, r, c in [
        (0, 174, 62, INK),
        (0, 179, 59, cream),
        (1, 181, 53, blue),
        (-15, 150, 46, shade),
        (-12, 139, 42, "#9f242e"),
        (7, 214, 27, "#f3ae40"),
        (24, 232, 14, "#d6252c"),
    ]:
        e(a, b, r, r * 0.82, c)
    for k in range(22):
        a = tau * k / 22
        e(57 * cos(a), 177 + 46 * sin(a), 9, 8, cream)
        e(59 * cos(a), 179 + 46 * sin(a), 7, 6, white)
    shape([(14, 217), (6, 235), (20, 247), (49, 256), (45, 231), (30, 215)], shade)
    shape([(14, 221), (9, 235), (42, 252), (34, 230)], GOLD)
    e(41, 250, 13, 13, red)
    e(37, 255, 6, 5, "#ff8a34")
    shape([(20, 209), (48, 229), (85, 233), (72, 205), (53, 187)], white)
    shape([(32, 209), (55, 223), (77, 227), (58, 207), (50, 195)], red)
    l([(43, 210), (64, 220), (54, 209)], GOLD, 3)
    for r, c in [(19, shade), (16, GOLD), (11, blue), (7, "#58d1c8")]:
        e(44, 177, r, r, c)
    e(42, 181, 4, 4, white)
    for r, c in ((13, shade), (10, "#ffc05c"), (7, "#2f8b86"), (3, white)):
        e(-24, 220, r, r, c)
    for a, b, f in [(-55, 193, 0.74), (-1, 187, 1)]:
        for r, c in [(26, shade), (22, "#ee902c"), (20, "#fff6dd"), (15, blue), (11, "#14142a")]:
            e(a - (26 - r) * 0.2, b, r * f, r, c)
        e(a - 8, b + 5, 5, 5, white)
        e(a - 1, b - 5, 2, 2, white)
        l(
            [
                (a - 23 * f, b + 5),
                (a - 13 * f, b + 19),
                (a + 12 * f, b + 24),
                (a + 27 * f, b + 22),
                (a + 41 * f, b + 35),
            ],
            INK,
            10,
        )
        for i in range(11):
            xx = a + f * (i * 6 - 22)
            yy = b + 19 + (i - 3) * 1.5 + 4 * sin(i * 0.7)
            l([(xx, yy), (xx + 8, yy + 11)], cream, 8)
            l([(xx, yy + 3), (xx + 10, yy + 13)], white, 4)
    for j in range(5):
        e(16 + j * 6, 166 + j * 3, 7, 5, pick([GOLD, "#df612b"]))
    e(-37, 134, 24, 9, red)
    for j in range(5):
        e(-55 + j * 9, 155 - j * 1.7, 6, 7, white)
    l([(-63, 154), (-38, 166), (-8, 151), (19, 152), (33, 162)], shade, 21)
    l([(-63, 154), (-38, 166), (-8, 151), (19, 152), (33, 162)], cream, 15)
    l([(-63, 156), (-38, 166), (-8, 154), (19, 155), (33, 164)], white, 8)
    for r, c in [(14, shade), (11, red), (6, "#ff8131")]:
        e(-42, 169, r * 1.4, r, c)
    e(-48, 174, 6, 2, white)
    l([(-55, 131), (-37, 120), (-1, 114), (26, 129)], "#c77732", 16)
    l([(-55, 131), (-37, 120), (-1, 114), (26, 129)], "#ffdb7c", 7)
    for j in range(15):
        a = -51 + 5 * j
        l([(a, 122), (a + 4, 103), (a + 16, 86 + 8 * sin(j * 0.51))], white if j % 3 else "#e7c596", 4)


def parade(img, x, y, s):
    # Feet follow the bridge crown. Leave a stretch without banners in front of the lamp.
    d = ImageDraw.Draw(img)

    def base(a):
        return x + a * s, y - s * (376 - 231 * (a / 790) ** 2)

    for a, role, side in [
        (-619, "guest", 1),
        (-558, "guest", 1),
        (-331, "guest", 1),
        (-234, "flag", -1),
        (-142, "gong", -1),
        (-43, "drum", -1),
        (321, "flag", -1),
        (471, "guest", -1),
        (547, "guest", -1),
        (655, "guest", -1),
    ]:
        xx, yy = base(a)
        passer(d, xx, yy, s * (u(0.7, 1.13) if role == "guest" else 1.07), role, side)
    lion_dance(d, *base(82), s * 1.06)

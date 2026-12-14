"""瓦垄、楼窗与廊下：四种不同的临水断面。"""

from ink import *

INK = "#0d172e"
GOLD = "#ffcf77"
ICE = "#adcfe1"


def lamp(d, x, y, r, tassel=True, paper=False):
    # Squeezed top and bottom rings, lit silk ribs and a loose tassel.
    line(d, [(x, y - 1.9 * r), (x, y - r)], "#41273a", r * 0.12)
    oval(d, x, y, r * 0.9, r * 1.11, "#751636")
    for k, c in [(1, "#d33124"), (0.77, "#fa551e"), (0.49, "#ff9a26"), (0.26, "#ffdb74")]:
        if paper:
            c = mix(c, "#fff2a8", 0.68)
        oval(d, x - r * 0.06, y, k * 0.84 * r, k**0.34 * r, c)
    if r > 10:
        for a in (-0.63, -0.31, 0.31, 0.63):
            line(
                d,
                [(x + a * r * (1 - 0.54 * t * t), y + t * r) for t in (i / 10 for i in range(-9, 10))],
                "#e26824",
                r * 0.028,
            )
        for a in (-1, 1):
            line(
                d,
                [
                    (x + t * r, y + a * (0.74 + 0.072 * (1 - t * t)) * r)
                    for t in (-0.52, -0.22, 0, 0.22, 0.52)
                ],
                "#ffcf6f",
                r * 0.06,
            )
    for a in (-1, 1):
        box(d, x - 0.46 * r, y + a * r - 0.08 * r, 0.92 * r, 0.18 * r, "#502434")
        line(d, [(x - 0.4 * r, y + a * r), (x + 0.4 * r, y + a * r)], "#ffad4a", r * 0.065)
    if tassel:
        line(d, [(x, y + r), (x, y + 1.78 * r)], "#ad2530", 0.16 * r)
        oval(d, x, y + 1.23 * r, 0.13 * r, 0.16 * r, "#ffce62")
        for i in range(3):
            line(
                d,
                [(x, y + 1.47 * r), (x + (i - 1.8) * 0.14 * r, y + u(1.81, 2.14) * r)],
                pick(["#ed4834", "#b62830", "#e87741"]),
                0.078 * r,
            )


def roof(d, x, y, w, h, style=0, pitch=0, top=0.62):
    """w 为半檐；y 为檐口中点。封火墙、歇山、攒尖的脊线不共用贴片。"""
    unit = max(0.5, min(w * 0.011, h * 0.046))
    fancy = style == 2
    cold = pick(["#6383a4", "#617da3", "#85a5c5", "#668fae"])
    end = {0: 0.078, 1: 0.28, 2: 0.49, 3: 0.14}[style]

    def at(s, t):
        reach = top + (1 - top) * (t ** (1.4 if fancy else 1))
        eave = end * (0.38 + 0.62 * t) * abs(s) ** (5 if fancy else 3.6)
        return x + s * w * reach, y + pitch * s * reach - h * ((1 - t) ** (1.54 if fancy else 1.23) + eave)

    def edge(t, offset=0):
        return [(a, b + offset) for a, b in (at(i / 28, t) for i in range(-28, 29))]

    outline = edge(1)
    d.polygon(outline + edge(1, unit * 5)[::-1], INK)
    line(d, edge(1, unit * 3.5), "#753733" if fancy else "#353044", unit * 1.7)
    if fancy:
        line(d, edge(1, unit * 4.4), "#fd9652", unit * 0.8)
    n = max(5, int(w / (unit * 2.45)))
    for j in range(-n, n):
        a = j / n
        b = (j + 1) / n
        s1 = [at(a, i / 8) for i in range(9)]
        s2 = [at(b, i / 8) for i in range(9)]
        dusk = abs(a) ** 4
        body = mix("#101b38", "#375374", u(0.07, 0.74) * (1 - dusk * 0.76))
        d.polygon(s1 + s2[::-1], body)
        line(d, s1, mix(body, cold, u(0.16, 0.61)), unit * 1.16)
        if w > 65:
            t0 = u(0.04, 0.85)
            t1 = min(1, t0 + u(0.06, 0.59))
            line(
                d,
                [at(a, t0 + (t1 - t0) * i / 5) for i in range(6)],
                mix(cold, ICE, u(0, 0.57)),
                unit * u(0.36, 1.23),
            )
            if w > 140:
                for k in range(1, 5):
                    t = k / 5
                    line(d, [at(a, t), at(b, t)], mix(body, "#50658c", u(0.06, 0.53)), unit * 0.32)
        xx, yy = s1[-1]
        oval(d, xx, yy + unit, 1.53 * unit, 1.47 * unit, "#10172a")
        oval(d, xx - unit * 0.2, yy + unit, 0.72 * unit, 0.72 * unit, "#a67452" if fancy else "#455673")
    line(d, outline, "#6892b7", unit * 1.13)
    for j in range(int(w * 0.095)):
        a = u(-1, 0.95)
        b = min(1, a + u(0.011, 0.15))
        t = u(0.89, 1)
        line(
            d,
            [at(a + (b - a) * k / 8, t) for k in range(9)],
            pick(["#89aeca", "#9eb7d3", "#cce0e8"]),
            unit * u(0.62, 2.15),
        )
    for sign in [-1, 1]:
        flank = [at(sign, i / 18) for i in range(19)]
        xx, yy = flank[-1]
        if style in (1, 2):
            flank.extend(
                path(
                    [
                        (xx, yy),
                        (xx + sign * h * 0.115, yy - h * 0.03),
                        (xx + sign * h * 0.152, yy - h * 0.16),
                        (xx + sign * h * 0.135, yy - h * 0.215),
                    ],
                    8,
                )
            )
        line(d, flank, INK, unit * 4.3)
        line(d, flank, cold, unit * 2.4)
        line(d, [(a, b - unit) for a, b in flank], ICE, unit)
        if fancy:
            line(d, [(a, b + unit * 1.5) for a, b in flank], "#e99d55", unit * 0.77)
            for q in (7, 11, 14, 16):
                a, b = flank[q]
                oval(d, a, b - unit * 1.86, 1.15 * unit, 1.65 * unit, "#c99554")
            a, b = flank[-1]
            oval(d, a, b, unit * 1.03, unit * 1.6, "#ffdc87")
            line(
                d, [(xx + sign * h * 0.06, yy), (xx + sign * h * 0.06, yy + h * 0.2)], "#744036", unit * 0.65
            )
            d.polygon(
                [
                    (xx + sign * h * 0.06 - 2 * unit, yy + h * 0.24),
                    (xx + sign * h * 0.06, yy + h * 0.14),
                    (xx + sign * h * 0.06 + 2 * unit, yy + h * 0.24),
                ],
                GOLD,
            )
    if top > 0.04:
        line(d, edge(0), INK, unit * 6)
        line(d, edge(0), cold, unit * 3.8)
        line(d, edge(0, -unit), ICE, unit * 1.6)
        for a in (-1, 1):
            xx, yy = at(a, 0)
            if style in (1, 2):
                line(
                    d,
                    [(xx - a * h * 0.08, yy), (xx, yy), (xx + a * h * 0.025, yy - h * 0.15)],
                    "#283659",
                    unit * 3,
                )
                line(d, [(xx, yy), (xx + a * h * 0.02, yy - h * 0.15)], "#edefcf", unit)


def pane(d, x, y, w, h, on, pattern=0):
    wood = pick(["#502438", "#442332", "#583539"]) if on else "#1a2037"
    box(d, x - 2, y - 2, w + 4, h + 4, INK)
    hi = (
        pick(["#ffd278", "#ffb453", "#fff3ae", "#ffc682", "#ffa45e"])
        if on
        else pick(["#414768", "#303656", "#293652"])
    )
    for i in range(7):
        box(d, x, y + i * h / 7, w, h / 7 + 1, mix(hi, wood, 0.66 * abs((i - 4) / 5) ** 1.7))
    t = max(1, w * 0.039)
    if w > 28 and on and u(0, 1) < 0.32:
        xx = x + w * u(0.31, 0.69)
        yy = y + h * u(0.41, 0.68)
        oval(d, xx, yy, w * 0.115, h * 0.102, "#9d573a")
        d.polygon(
            [
                (xx - 0.08 * w, yy + 0.061 * h),
                (xx + 0.075 * w, yy + 0.032 * h),
                (xx + 0.31 * w, y + h),
                (xx - 0.2 * w, y + h),
            ],
            "#98503c",
        )
    n = 3 if w >= 20 else 2
    for j in range(n + 1):
        box(d, x + j * w / n, y, t, h, wood)
    for f in (0, 0.23, 0.86, 1):
        box(d, x, y + f * h, w, t, wood)
    if w > 25:
        for j in range(n):
            a = x + w * j / n
            b = a + w / n
            if pattern == 0:
                line(d, [(a, y), (b, y + h * 0.23)], wood, t * 0.63)
                line(d, [(a, y + h * 0.23), (b, y)], wood, t * 0.63)
            elif pattern == 1:
                box(d, a + w / (n * 2), y, t * 0.76, 0.23 * h, wood)
                box(d, a, y + 0.122 * h, w / n, t * 0.78, wood)
            else:
                line(
                    d,
                    [
                        (a, y + h * 0.42),
                        ((a + b) * 0.5, y + h * 0.31),
                        (b, y + h * 0.42),
                        ((a + b) * 0.5, y + h * 0.53),
                        (a, y + h * 0.42),
                    ],
                    wood,
                    t * 0.65,
                )
        line(d, [(x, y + h + t), (x + w, y + h + t)], "#faac5d" if on else "#667891", t * 0.87)


def brackets(d, x, y, w, h, n):
    for j in range(n):
        xx = x - w + 2 * w * j / (n - 1)
        for k in range(3):
            a = h * (0.17 + 0.13 * k)
            b = y - h * 0.23 * k
            box(d, xx - a, b, 2 * a, h * 0.27, "#582130")
            box(d, xx - a, b + h * 0.04, 2 * a, h * 0.091, "#ea8c47")
            box(d, xx - a * 0.28, b, 2 * a * 0.28, h * 0.26, "#a44331")
            for s in (-1, 1):
                box(d, xx + a * s - h * 0.07, b - h * 0.054, h * 0.15, h * 0.22, "#e9b95f")


def rail(d, x0, x1, y, h, n, pitch=0, ceremony=False):
    for i in range(n * 3 + 1):
        x = x0 + (x1 - x0) * i / (n * 3)
        yy = y + pitch * (2 * i / (n * 3) - 1)
        r = h * (0.115 if i % 3 == 0 else 0.052)
        box(d, x - r, yy - h * 1.12, 2 * r, 1.18 * h, "#431f32")
        box(d, x - r, yy - h * 0.99, r * 0.61, h, "#cf6641" if ceremony else "#925345")
        if i % 3 == 0:
            oval(d, x, yy - h * 1.18, r, r * 1.41, GOLD if ceremony else "#99acba")
    for j in (0, 0.62, 1):
        a = [(x0, y - h * j - pitch), (x1, y - h * j + pitch)]
        line(d, a, "#4f2431", h * 0.17)
        line(d, a, "#f8ab57" if ceremony else "#8b6362", h * 0.069)


def house(img, x, y, w, levels, kind, angle=0, lit=0.58):
    """y = actual foot. Main shop floor, side bay and ridge have different vanishing slopes."""
    d = ImageDraw.Draw(img)
    h = w * ([0.34, 0.39, 0.46, 0.31, 0.36][kind])
    v = w * 0.5
    side = 1 if angle >= 0 else -1
    offset = w * angle
    pitch = -offset * 0.21
    unit = max(0.65, w * 0.009)
    a, b = x - v, x + v
    wall = (
        pick(["#737a91", "#808da2", "#717b8f", "#58677e", "#888697"])
        if kind in (0, 2, 4)
        else pick(["#472b39", "#593442", "#43293b"])
    )
    post = pick(["#392337", "#301f34", "#542438", "#251e2d"])

    def edge(xx):
        return pitch * (xx - x) / v

    def band(yy, t, c, l=a, r=b):
        line(d, [(l, yy + edge(l)), (r, yy + edge(r))], c, t)

    for floor in range(levels):
        yy = y - floor * h
        top = yy - h
        g = a if side == 1 else b
        far = g - offset
        d.polygon(
            [
                (g, yy + edge(g)),
                (far, yy + edge(g) - abs(offset) * 0.32),
                (far, top + edge(g) - abs(offset) * 0.32),
                (g, top + edge(g)),
            ],
            mix(wall, INK, 0.6),
        )
        if abs(offset) > w * 0.09:
            for k in (0.2, 0.57):
                aa = g - offset * k
                bb = g - offset * (k + 0.25)
                yt = top + edge(g) + h * 0.31
                d.polygon(
                    [
                        (xx, yt + t * h - abs(xx - g) * 0.32)
                        for xx, t in [(aa, 0), (bb, 0), (bb, 0.46), (aa, 0.46)]
                    ],
                    pick(["#121d34", "#1f2133", "#65353a", "#ee9143"]),
                )
        d.polygon([(a, yy - pitch), (b, yy + pitch), (b, top + pitch), (a, top - pitch)], wall)
        band(top + h * 0.119, 0.25 * h, mix(wall, INK, 0.68))
        band(yy - 0.04 * h, h * 0.12, INK)
        n = [3, 5, 2, 6, 4][kind]
        span = w / n
        pattern = ri(0, 2)
        for j in range(n):
            xx = a + span * j
            z = top + edge(xx + span * 0.5)
            if floor == 0 and ((j == 1 and kind in (0, 2, 4)) or kind == 3):
                box(d, xx + 0.08 * span, z + 0.23 * h, 0.82 * span, 0.73 * h, "#161830")
                if u(0, 1) < lit:
                    box(
                        d,
                        xx + 0.32 * span,
                        z + 0.28 * h,
                        0.42 * span,
                        0.68 * h,
                        pick(["#de6731", "#ffad4f", "#874235"]),
                    )
                    box(d, xx + 0.32 * span, z + 0.27 * h, 0.42 * span, 0.12 * h, "#612a33")
                    for q in (0.15, 0.79):
                        box(d, xx + q * span, z + 0.24 * h, unit * 2.3, 0.67 * h, "#c43126")
            elif u(0, 1) > 0.09 or kind == 1:
                pane(
                    d,
                    xx + span * 0.114,
                    z + h * 0.285,
                    span * 0.77,
                    h * (0.48 if kind == 2 else 0.57),
                    u(0, 1) < lit,
                    pattern,
                )
            if kind != 2 or not j % 2:
                box(d, xx - unit, top + edge(xx), 2 * unit, h, post)
                box(d, xx, top + edge(xx) + 0.22 * h, 0.66 * unit, 0.68 * h, "#99523d")
        box(d, b - unit, top + pitch, unit * 2, h, post)
        band(top + 0.205 * h, unit * 2.7, post)
        if kind == 1 or (floor == 1 and kind == 4):
            rail(d, a - w * 0.052, b + w * 0.052, yy - 0.024 * h, h * 0.21, n + 1, pitch)
        if floor:
            band(yy, unit * 5, INK, a - w * 0.06, b + w * 0.06)
            band(yy + unit * 1.5, unit, "#ac7457", a - w * 0.06, b + w * 0.06)
        if (kind in (1, 3, 4) or u(0, 1) < 0.4) and w > 75:
            for q in [0.06, 0.94] if kind != 3 else [0.1, 0.3, 0.7, 0.9]:
                xx = a + w * q
                z = top + 0.35 * h + edge(xx)
                lamp(d, xx, z, w * 0.041, True, kind == 4)
                light(img, xx, z, w * 0.19, "#ff7a27", 0.6)
        if floor < levels - 1 and kind in (1, 3, 4):
            roof(d, x, top + h * 0.105, w * 0.61, h * 0.32, 0, pitch * 1.2, 0.78)
    yy = y - h * levels
    roof(
        d,
        x - offset * 0.34,
        yy + h * 0.106,
        w * 0.61 + abs(offset) * 0.34,
        h * [0.77, 0.7, 0.89, 0.62, 0.75][kind],
        1 if kind == 1 else 0,
        pitch * 1.14,
        [0.86, 0.53, 0.82, 0.68, 0.87][kind],
    )
    if kind in (2, 4):
        # Narrow stepped fire wall, exposed only on the party side.
        x0 = x - v * side + 0.025 * w * side
        z = yy + edge(x0) + 0.04 * h
        ps = [
            (x0, z + 0.34 * h),
            (x0, z - 0.26 * h),
            (x0 - 0.052 * w * side, z - 0.26 * h),
            (x0 - 0.052 * w * side, z - 0.61 * h),
            (x0 - 0.111 * w * side, z - 0.61 * h),
            (x0 - 0.111 * w * side, z - 0.89 * h),
            (x0 - 0.2 * w * side, z - 0.89 * h),
            (x0 - 0.2 * w * side, z + 0.19 * h),
        ]
        d.polygon(ps, "#66768d")
        line(d, ps[:7], INK, unit * 2.2)
        for j in (1, 3, 5):
            line(d, ps[j : j + 2], ICE, unit * 1.47)
    if kind == 3:
        xx = x - w * 0.17
        yy = y - 0.69 * h + edge(xx)
        box(d, xx, yy, w * 0.34, h * 0.28, "#4c212b")
        line(d, [(xx, yy), (xx + w * 0.34, yy)], GOLD, unit)
        for j in range(3):
            oval(d, xx + w * (0.07 + 0.1 * j), yy + h * 0.135, unit * 1.4, unit * 2.1, GOLD)


def temple(img, x, y, s):
    d = ImageDraw.Draw(img)
    for j in range(5):
        w = (72 - j * 8) * s
        h = (36 - j * 2) * s
        box(d, x - w * 0.55, y - h, w * 1.1, h + 3, INK)
        for i in range(-2, 3):
            box(
                d,
                x + i * w * 0.208 - w * 0.059,
                y - h * 0.77,
                w * 0.12,
                h * 0.64,
                pick(["#ffa855", "#ffe28c", "#eca15b"]),
            )
        y -= h * 0.88
        roof(d, x, y, w, h * 0.81, 2, 0, 0.02 if j == 4 else 0.32)
        y -= h * 0.53
    line(d, [(x, y), (x, y - 45 * s)], INK, 3 * s)
    for j in range(4):
        oval(d, x, y - s * (13 + j * 7), s * (5 - j), s * 3, "#dda060")
    light(img, x, y + 110 * s, 146 * s, "#ff8141", 0.24)

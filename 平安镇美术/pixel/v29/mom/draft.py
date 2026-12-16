"""体块施工稿：前后肢不同明度；脊线、胸盆线、眼线、腕脚支点。"""

from math import cos, hypot, radians, sin

from PIL import Image, ImageDraw


def oval(d, c, w, h, color, line=None):
    x, y = c
    d.ellipse((x - w, y - h, x + w, y + h), color, line)


def band(a, b, pairs):
    x, y = a
    u, v = b[0] - x, b[1] - y
    l = max(hypot(u, v), 1)
    return [
        (round(x + u * t + v * r / l), round(y + v * t - u * r / l)) for t, r in pairs
    ]


def depth(p):
    return sorted(range(2), key=lambda i: (1 - 2 * i) * -sin(radians(p.chest_angle)))


def volume(p, size):
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    rim = "#302e47"
    gold = "#ffd27a"
    sky = "#98d9ee"
    coral = "#fa8664"

    def mass(a, b, r, w, c):
        d.polygon(
            band(a, b, [(0, -r), (0.48, -r - 1), (1, -w), (1, w), (0.56, r), (0, r)]),
            c,
            rim,
        )
        oval(d, a, r, r, c)
        oval(d, b, w, w, c)

    def side(i, arm):
        z = p.legs[i]
        far = i == order[0]
        c = "#636da5" if far else "#c0b0d6"
        light = "#aba4cf" if far else "#f3d2c1"
        if arm:
            mass(z.blade, z.shoulder, 6, 9, c)
            mass(z.shoulder, z.elbow, 9, 6, c)
            mass(z.elbow, z.wrist, 7, 4, light)
            mass(z.wrist, z.tip, 4, 3, c)
            points = [z.blade, z.shoulder, z.elbow, z.wrist, z.tip]
        else:
            mass(z.hip, z.knee, 11, 7, c)
            mass(z.knee, z.ankle, 8, 5, light)
            x, y = z.foot.sole
            dx = sin(radians(z.foot.yaw))
            a = z.foot.pitch
            heel = (x - round(dx * 6), y + min(0, a))
            toe = (x + round(dx * 17), y - max(0, a))
            d.polygon(
                [
                    (heel[0] - (-5 if dx < 0 else 5), heel[1]),
                    (heel[0] - (-5 if dx < 0 else 5), heel[1] - 6),
                    z.ankle,
                    (toe[0] + (-5 if dx < 0 else 5), toe[1] - 5),
                    (toe[0] + (-5 if dx < 0 else 5), toe[1]),
                    toe,
                    heel,
                ],
                c,
                rim,
            )
            points = [z.hip, z.knee, z.ankle, heel, toe]
        d.line(points, rim)
        for pt in points:
            oval(d, pt, 2, 2, gold if arm or not z.foot.lift else rim)

    order = depth(p)
    for i in order:
        side(i, False)
    side(order[0], True)
    mass(p.pelvis, p.waist, 17, 13, "#5195a9")
    mass(p.waist, p.lower, 13, 15, "#75b8bf")
    mass(p.lower, p.upper, 16, 19, "#75b8bf")
    mass(p.upper, p.collar, 17, 13, "#98d4ce")
    mass(p.collar, p.skull, 7, 8, "#efa08b")
    for pt in [p.pelvis, p.waist, p.lower, p.upper, p.collar, p.neck]:
        oval(d, pt, 3, 3, gold, rim)
    for parts in ["hip", "blade", "shoulder"]:
        d.line([getattr(leg, parts) for leg in p.legs], rim, 2)
    side(order[1], True)
    x, y = p.skull
    r = sin(radians(p.head_angle))
    cc = cos(radians(p.head_angle))
    tilt = radians(p.pitch)
    oval(d, (x, y), 20, 22, "#edac9c" if cc > -0.3 else "#ba8891", rim)
    oval(d, (x - round(r * 11) + round(tilt * 29), y - 26), 11, 11, "#ba8891", rim)
    if cc > -0.32:
        face = (x + round(r * 17), y + round(tilt * 16) + 1)
        d.line(
            [(face[0] - round(15 * cc), face[1]), (face[0] + round(15 * cc), face[1])],
            rim,
            2,
        )
        d.line([(x + round(r * 8 + tilt * 15), y - 19), face, p.chin], rim, 2)
        oval(d, face, 2, 2, gold)
    d.line([p.skull, p.neck, p.collar, p.upper, p.lower, p.waist, p.pelvis], coral, 3)
    d.line([p.legs[i].shoulder for i in range(2)], sky, 2)
    return im

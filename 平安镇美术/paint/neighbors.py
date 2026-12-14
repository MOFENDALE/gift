"""桥头市井小像。面向手里的事；摊主、鼓手、篾匠与过客分开画。"""

from town import ln, pl, box, ell, blend, glow, lamp, eave, pi, sin, cos
import town as p


def neighbor(x, y, h, mode='guest', coat='326e76', left=False):
    s = h / 90
    sign = -1 if left else 1

    def pt(u, v):
        return (round(x + sign * u * s), round(y + v * s))

    def line(pos, c, w):
        ln([pt(*q) for q in pos], c, max(1, w * s))

    def poly(pos, c):
        pl([pt(*q) for q in pos], c)

    def orb(u, v, a, b, c):
        ell(*pt(u, v), round(a * s), round(b * s), c)

    ink = '1b192c'
    dark = blend(coat, ink, 0.53)
    high = blend(coat, 'ffb565', 0.32)
    skin = 'f6b979'
    shade = 'b35840'
    gray = mode == 'bamboo'
    hair = '697487' if gray else '312033'
    if mode != 'cook':
        orb(2, -1, 22, 3, blend(p.ink, p.roof, 0.32))
    for side in (-1, 1):
        u = side * (10 if mode == 'drum' else 7)
        line([(u * 0.62, -31), (u, -17), (u, -5)], ink, 12)
        line([(u * 0.62, -31), (u, -17), (u, -5)], '343350', 8)
        line([(u - 3, -13), (u + 2, -12)], 'a88876', 2)
        orb(u + 3, -4, 8, 4, ink)
        line([(u - 4, -2), (u + 10, -2)], '977162', 1)
    poly([(-12, -57), (9, -58), (14, -42), (17, -20), (-15, -19), (-12, -33)], ink)
    poly([(-11, -55), (8, -56), (13, -39), (14, -23), (-13, -22)], dark)
    poly([(-5, -55), (8, -54), (12, -25), (4, -27), (-3, -23)], coat)
    line([(-6, -56), (5, -47), (11, -54)], 'ffc573', 2)
    line([(5, -47), (6, -34)], high, 2)
    line([(-13, -37), (12, -38)], '592037', 5)
    line([(-12, -39), (11, -40)], 'e2a147', 2)
    if mode == 'cook':
        poly([(-9, -51), (11, -52), (16, -18), (-13, -19)], 'd8b791')
    for a in [-9, -2, 7]:
        line([(a, -32), (a + 1, -26)], high, 1)

    def arm(a, b, c):
        line([a, b, c], ink, 12)
        line([a, b, c], dark, 10)
        line([(a[0], a[1] - 2), (b[0], b[1] - 2), (c[0], c[1] - 2)], coat, 7)
        line([(c[0] - 3, c[1] - 4), (c[0] - 1, c[1] + 3)], 'ffd778', 2)
        orb(*c, 4, 4, shade)
        orb(c[0] + 1, c[1] - 1, 3, 3, skin)

    if mode == 'drum':
        arm((8, -51), (17, -52), (24, -63))
        line([(21, -59), (39, -83)], '6e3437', 4)
        line([(21, -60), (39, -83)], 'efb356', 2)
    else:
        arm((9, -50), (16, -43), (19, -50))
    orbit = 4 if mode in ('cook', 'bamboo') else 0
    orb(orbit, -68, 16, 16, ink)
    orb(orbit, -69, 15, 14, hair)
    orb(orbit + 5, -65, 11, 11, shade)
    orb(orbit + 6, -66, 10, 10, skin)
    orb(orbit - 6, -65, 4, 4, shade)
    orb(orbit - 6, -65, 3, 3, skin)
    poly(
        [
            (orbit - 13, -68),
            (orbit - 6, -80),
            (orbit + 11, -80),
            (orbit + 15, -74),
            (orbit + 5, -75),
            (orbit - 3, -69),
            (orbit - 5, -64),
        ],
        hair,
    )
    line([(orbit + 4, -70), (orbit + 8, -71)], ink, 1.6)
    line([(orbit + 13, -71), (orbit + 15, -70)], ink, 1)
    for j in (7, 14):
        orb(orbit + j, -66, 1, 2, ink)
    line([(orbit + 2, -63), (orbit + 5, -63)], 'd56757', 2)
    line([(orbit + 8, -60), (orbit + 11, -60), (orbit + 12, -61)], 'a34c42', 1)
    if gray:
        line([(orbit - 5, -66), (orbit - 2, -60), (orbit + 4, -56), (orbit + 9, -57)], 'ebe0cc', 3)
        line([(orbit + 6, -62), (orbit + 11, -63), (orbit + 13, -62)], 'fbecd1', 2)
    if mode == 'cook':
        poly([(-14, -76), (-15, -83), (-7, -88), (9, -89), (19, -83), (18, -76)], 'ffdba0')
        line([(-14, -76), (16, -77)], 'ffefb8', 3)
    elif mode == 'drum':
        line([(-15, -74), (1, -77), (15, -77)], 'ed4826', 5)
        line([(-12, -74), (-23, -67), (-25, -61)], 'e22821', 4)
        orb(0, -76, 2, 2, 'ffd55d')
    else:
        orb(orbit - 5, -83, 7, 6, ink)
        orb(orbit - 5, -84, 6, 4, hair)
        line([(orbit - 11, -81), (orbit + 1, -81)], 'cda064', 2)
    if mode == 'drum':
        arm((-8, -49), (2, -42), (21, -46))
        line([(18, -46), (43, -52)], 'ba7244', 4)
        line([(21, -47), (44, -53)], 'fbd471', 2)
    elif mode == 'bamboo':
        arm((-9, -49), (-5, -39), (11, -44))
        line([(3, -43), (23, -52), (37, -54)], 'f8ce74', 2)
        line([(6, -35), (21, -55)], '77734c', 2)
        for j in range(5):
            line([(17, -44 - j), (29, -42 - j), (39, -29 - j)], 'c98843', 1)
    elif mode == 'cook':
        arm((-7, -51), (-4, -40), (8, -43))
        line([(8, -44), (27, -33)], '623538', 3)
        orb(28, -33, 5, 2, '8c5440')
    elif mode == 'fan':
        arm((-7, -51), (0, -44), (11, -48))
        line([(13, -46), (20, -65)], '9b5729', 2)
        orb(22, -62, 9, 10, '9c522c')
        orb(22, -63, 8, 9, 'f7dc95')
    else:
        arm((-8, -50), (-5, -42), (7, -46))


def audience(x, y, h, c, k):
    a = h / 20
    ink = '19172b'
    shade = blend(ink, c, 0.49)
    ell(x, y - 1, 4 * a, 0.7 * a, p.ink)
    for side in (-1, 1):
        u = x + a * side * 1.6
        ln([(u, y - 6 * a), (u, y - 1 * a)], ink, 2 * a)
        box(u - a, y - a, 2.4 * a, a, '846476')
    pl(
        [(x - 3 * a, y - 13 * a), (x + 3 * a, y - 13 * a), (x + 4 * a, y - 4 * a), (x - 4 * a, y - 4 * a)],
        shade,
    )
    pl([(x - 2 * a, y - 13 * a), (x + 2 * a, y - 13 * a), (x + 2 * a, y - 4 * a), (x - 2 * a, y - 5 * a)], c)
    ln([(x - 3 * a, y - 8 * a), (x + 3 * a, y - 8 * a)], 'cb8147', a)
    for side in [-1, 1]:
        ln(
            [(x + 2 * a * side, y - 12 * a), (x + 3.8 * a * side, y - a * (9 if side < 0 else 11))],
            c,
            a * 1.7,
        )
    ell(x, y - 15 * a, 3.8 * a, 3.9 * a, ink)
    ell(x - a * 0.5, y - 15.4 * a, 3 * a, 3 * a, '38213c')
    ell(x - 1.5 * a, y - 17 * a, 1.1 * a, 0.57 * a, '82505d')
    if k % 3 == 0:
        for i in (-1, 1):
            ell(x + 3 * i * a, y - 18 * a, 1.5 * a, 1.5 * a, ink)
    else:
        ell(x - a, y - 19 * a, 1.65 * a, 1.7 * a, ink)
    ln([(x - 2 * a, y - 12 * a), (x + 2 * a, y - 12 * a)], 'e59958', a * 0.74)


def theater():
    # 三开间戏台，两道侧帷和台口之间留出演员区；不复用会馆门脸。
    box(221, 132, 351, 145, '36172c')
    box(255, 165, 281, 99, '752431')
    for x in range(251, 548, 11):
        box(x, 150, 5, 111, '8d2e2a')
        box(x, 161, 2, 92, 'ac3824')
    ell(393, 211, 45, 43, 'b6572d')
    ell(393, 211, 42, 40, '672437')
    for i in range(7):
        a = i * pi / 3.5
        x = 393 + sin(a) * 23
        y = 211 + cos(a) * 23
        ell(x, y, 12, 13, 'd87938')
        ell(x, y, 9, 10, 'b22e26')
    ell(393, 211, 18, 18, 'ffaf37')
    ell(393, 211, 14, 14, '842339')
    for i in (-1, 1):
        x = 393 + i * 143
        box(x - 10, 130, 20, 138, '49152b')
        box(x - 7, 134, 13, 131, 'bc3020')
        box(x - 5, 140, 3, 120, 'e87739')
        for j in range(12):
            u = x - i * (15 + j * 3)
            ln(
                [(393 - i * j * 8, 148), (u, 185), (x - i * 24, 210), (u, 262)],
                ['e05229', 'ab211d', '7e2134'][j % 3],
                5,
            )
        box(x - 36, 205, 72, 5, 'f9b944')
        lamp(x + i * 23, 178, 12)
    for y, c in [(264, 'fcc36b'), (268, 'b54a2d'), (273, '54203c'), (280, 'cc5e31')]:
        box(207, y, 374, 6, c)
    eave(392, 145, 421, 89, 0.18, True)
    eave(393, 84, 284, 53, 0.18, True)
    for x in [314, 464]:
        neighbor(x, 265, 64, 'guest', '26938a' if x < 400 else 'd93728', x > 400)
        for j in range(-2, 3):
            ell(x + j * 5, 206 + abs(j) * 3, 3, 3, 'f6c444')
    for x in [239, 278, 511, 543]:
        lamp(x, 148, 8)
    glow(393, 212, 175, 'ff8525', 0.34)

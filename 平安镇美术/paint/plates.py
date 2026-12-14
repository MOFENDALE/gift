"""《雪夜归狮》画底与立体光照转绘。读取同库 Cycles 底片；不依赖联网和生成服务。"""

from town import (
    ROOT,
    W,
    H,
    Image,
    ImageDraw,
    ImageFilter,
    np,
    sin,
    cos,
    pi,
    blend,
    rgb,
    ln,
    ell,
    pl,
    box,
    lamp,
    lightpass,
    peakworld,
    tower,
    steps,
    tree,
    shinewater,
    reflected,
    home,
    eave,
    boat,
    finish,
    setim,
)
import life, town as p
from welcome import answer
import json

OUT = ROOT / 'film'
OUT.mkdir(exist_ok=True)


def save(pic, name, n=240):
    # 固定像素格上做不抖动的色带量化，透明图先预留无色区域。
    pic.quantize(n, dither=Image.Dither.NONE).save(OUT / (name + '.png'), optimize=True)


def layer():
    p.start('F')
    setim(Image.new('RGBA', (W, H)))


def landscape():
    save(p.compose('F', film=True), 'river')
    layer()
    boat(79, 62, 93)
    save(p.im.crop((0, 0, 144, 82)), 'boat')
    layer()
    box(0, 141, 316, 92, '151934')
    eave(153, 177, 414, 122, 0.103)
    eave(53, 131, 360, 126, 0.086)
    life.cat(144, 127)
    save(p.im.crop((0, 0, 367, 233)), 'tiles')
    layer()
    ln([(0, 0), (83, 16), (200, 26), (352, 22), (532, 0)], '121523', 5)
    for x, y, s in [(70, 114, 45), (202, 87, 30), (316, 69, 20), (417, 50, 14), (488, 30, 10)]:
        ln([(x, 9 if x < 120 else 20 if x < 370 else 7), (x, y)], p.ink, 3)
        lamp(x, y, s)
        for a in [-0.56, 0.56]:
            ln([(x + a * s, y - s * 0.62), (x + a * 1.32 * s, y), (x + a * s, y + s * 0.62)], 'b72120', 2)
        for z in [-1, 1]:
            ln(
                [(x - 0.74 * s, y + 0.39 * s * z), (x, y + 0.62 * s * z), (x + 0.74 * s, y + 0.39 * s * z)],
                'ffcd61',
                2,
            )
    save(p.im.crop((0, 0, 540, 226)), 'near')


def winter_scene(n):
    p.start('F', key=214 + n)
    peakworld()
    p.farbank(27 if n == 2 else 13)
    if n == 2:
        tower(451, 208, 0.94)
        steps(451, 209, 23, 31)
        for x in (17, 102, 181, 249, 328, 563, 641, 706, 777):
            home(x, 239, p.r.choice((77, 92, 85)), p.r.choice((1, 2, 2)), 1 if x < 400 else -1, False, True)
        life.quay(235, 28)
        lightpass()
        shinewater(264, H, lambda y: 430, lambda y: 400)
        for x in (66, 235, 438, 557, 715):
            reflected(x, 264, 64)
        boat(326, 297, 61)
    else:
        # 西桥头：城中灯火退至院墙外，近景让给爪尖和绣球。
        for x in range(4, 850, 91):
            home(x, 244, 92, 2, 1 if x < 400 else -1, False, True)
        tree(720, 260, 137)
        life.trunk(737, 256, 1.3, 'a43149')
    lightpass()
    p.air(215, 175, '7792c3', 0.22)
    a = np.array(p.im.filter(ImageFilter.GaussianBlur(0.55 if n == 2 else 0.95)), dtype='f')
    setim(Image.fromarray(np.uint8(a * [0.78, 0.81, 0.89] + [3, 2, 6])))
    life.stone(327 if n == 2 else 285, False)
    if n == 2:
        # 桥面平段。接触阴影在运行时独立随演员绘制。
        for x in (0, 763):
            box(x, 156, 24, 179, p.ink)
            box(x + 5, 158, 13, 172, '703131')
            box(x + 18, 159, 2, 164, 'ed8341')
            ln([(x - 35, 163), (x + 52, 163)], p.ink, 10)
            ln([(x - 30, 157), (x + 51, 157)], p.cap, 4)
            lamp(x + 51 if x < 50 else x - 34, 197, 20)
        for k in (285, 317):
            box(0, k, 800, 13, p.ink)
            box(0, k, 800, 6, '3c5173')
            box(0, k, 800, 3, '9bbdd5')
        for x in range(12, 812, 95):
            box(x, 270, 15, 60, '18233d')
            box(x + 2, 270, 7, 57, '364864')
            box(x - 2, 268, 19, 6, p.cap)
            box(x - 4, 266, 23, 4, 'adcbdc')
            ell(x + 7, 262, 6, 5, p.roof)
            ell(x + 6, 260, 6, 3, 'c4d9e4')
    else:
        box(0, 213, 800, 76, '334262')
        for j in range(6):
            for x in range(-30, 811, 51):
                z = x + 25 * (j % 2)
                box(z, 226 + j * 10, 50, 9, blend('303958', '62698b', p.r.random() * 0.41))
        for zz, c, h in [(213, p.ink, 14), (210, p.cap, 4), (207, 'a7c6e5', 3), (218, '2b3554', 5)]:
            box(0, zz, W, h, c)
        for x in range(2, 820, 7):
            box(x, 211, 2, 6, '516882')
        for x in range(0, 811, 147):
            box(x, 207, 18, 84, '293852')
            box(x, 209, 5, 80, p.cap)
            box(x - 3, 194, 24, 14, p.ink)
            box(x - 6, 191, 30, 6, p.cap)
            box(x - 9, 189, 37, 3, 'c9e4f4')
    # 雪只留在边缝和墙根。用不规则雪脊拉开接地面明度。
    for z in range(18):
        x = p.r.randrange(-48, 753)
        y = (332 if n == 2 else 294) + p.r.randint(-4, 19)
        w = p.r.randint(9, 87)
        ell(x, y, w, 5, '51658a')
        ell(x - 1, y - 2, w, 4, '819bb6')
        ell(x - 1, y - 3, w * 0.72, 2, 'a7c3d5')
    for i in range(326):
        x = p.r.randrange(0, 800)
        y = p.r.randrange(347, 450)
        if y < 415 and 95 < x < 686:
            continue
        ell(x, y, p.r.uniform(2, 31), p.r.uniform(0.5, 3.4), blend('96b8d7', '314464', p.r.random() * 0.65))
    if n == 2:
        box(0, 429, 800, 21, p.ink)
        box(0, 425, 800, 7, '506383')
        box(0, 424, 800, 5, '8094aa')
        for x in range(0, 800, 91):
            box(x, 424, 5, 26, p.ink)
    if n == 4:
        for x, y, w in [(447, 395, 90), (536, 383, 81), (694, 403, 52)]:
            for j in range(59):
                ell(
                    x + p.r.gauss(0, w * 0.51),
                    y + p.r.gauss(0, 5),
                    p.r.uniform(1, 14),
                    p.r.choice([1, 2]),
                    blend('4a6387', 'afcddd', p.r.random() * 0.49),
                )
    return finish(0.55)


def doorway(bg):
    # 16 张同机位真门扇透视；门框外锁第一格，不把渲染噪点带进静物。
    hinge = Image.open(ROOT / 'paint/hinge.png').convert('RGB')

    def panel(i):
        x = i % 4 * 480
        y = i // 4 * 320
        q = hinge.crop((x, y, x + 480, y + 320))
        a = np.asarray(q.filter(ImageFilter.MedianFilter(3))).astype('f')
        lum = a[:, :, 0]
        lut = ['101630', '1c2444', '37253b', '6c3033', 'a74627', 'e77c37', 'ffb460', 'ffdb86', 'fff3be']
        b = np.stack(
            [
                np.interp(lum, [0, 19, 41, 74, 109, 148, 188, 224, 255], [rgb(c)[j] for c in lut])
                for j in range(3)
            ],
            axis=2,
        )
        b = (b // 7 * 7) + 1
        return Image.fromarray(np.uint8(b))

    door = Image.new('RGB', (168 * 4, 256 * 5))
    flat = panel(0)
    for i in range(20):
        pic = panel(min(i, 15)).crop((116, 14, 284, 270))
        if i >= 3:
            actor = answer(i)
            pic.paste(actor, (0, 0), actor)
        door.paste(pic, (168 * (i % 4), 256 * (i // 4)))
    save(door, 'hinges', 128)
    p.start('F', key=8)
    setim(bg.copy())
    mask = Image.new('L', flat.size)
    ImageDraw.Draw(mask).polygon([(0, 0), (411, 0), (392, 183), (278, 219), (117, 270), (0, 307)], 255)
    p.im.paste(flat, (0, 13), mask)
    # 门前平台与四级踏步，以白模左右门槛的透视斜率为基线。
    for j in range(4):
        x = 435 + 21 * j
        y = 253 + 20 * j
        pl([(0, y + 95), (x, y), (x, y + 17), (0, y + 120)], '151b35')
        ln([(0, y + 97), (x, y)], '586788', 7)
        ln([(0, y + 95), (x, y - 2)], 'a5bbca', 3)
    pl([(0, 317), (124, 278), (283, 233), (389, 198), (450, 250), (0, 349)], '414461')
    for x in range(0, 420, 71):
        ln([(x, 311 - x * 0.29), (x + 15, 343 - x * 0.22)], '282f48', 2)
    for i in range(26):
        x = p.r.randrange(0, 433)
        z = 342 - x * 0.216
        ell(x, z, p.r.randrange(3, 26), 2, '98b7d3')
    for a, b in [(104, 284), (292, 235)]:
        box(a - 4, 0, 13, b, '24152b')
        box(a, 6, 5, b - 8, '973735')
        box(a + 4, 21, 2, b - 22, 'ff9751')
        box(a - 3, 74, 11, 134, 'aa1e25')
        box(a - 2, 74, 1, 132, 'f57030')
        for j in range(5):
            y = 90 + j * 23
            ln([(a - 1, y), (a + 2, y - 5), (a + 6, y), (a + 2, y + 5), (a - 1, y)], 'ffb253')
            box(a + 2, y, 2, 2, 'fdc778')
    for a in (1, 393):
        box(a, 0, 12, 200, p.ink)
        box(a + 1, 0, 4, 198, '7c3634')
    for x in (75, 322):
        ln([(x, 4), (x, 52)], p.ink, 3)
        lamp(x, 52, 23)
    eave(148, 8, 616, 128, 0.078)
    life.trunk(-76, 286, 0.78, 'bd2b43')
    life.fruit(31, 324, 1.76)
    base = finish(0.65)
    extra = Image.new('RGB', (896, H))
    extra.paste(base, (0, 0))
    extra.paste(base.crop((704, 0, 800, H)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (800, 0))
    setim(extra)
    # 东厢檐柱遮住扩景接缝。整段共享一块石阶和同一组投影位置。
    box(784, 0, 37, 321, '281932')
    box(786, 0, 24, 314, '65263b')
    box(789, 0, 4, 314, 'ae533d')
    box(780, 288, 52, 34, '303251')
    box(780, 290, 52, 5, '7282a5')
    box(764, 318, 88, 7, '475375')
    for x in (751, 836):
        ln([(x, 0), (x, 63)], '24132b', 3)
        lamp(x, 74 if x < 800 else 53, 19)
    p.lightpass()
    save(p.im, 'porch')
    # 取无遮挡门台开/闭差分，沿重绘的台阶向外投射，保留门框截光与石缝。
    a = np.asarray(hinge).astype('f')[:, :, 0]
    profile = np.clip((a[-67:-7, 1440:] - a[253:313, :480]) / 180, 0, 1)
    y, x = np.mgrid[:H, :W]
    v = (y - 274 + (x - 140) * 0.26) / 205
    u = (x - 108 - 248 * v) / (166 + 215 * v.clip(0, 1))
    du = (u + 0.1).clip(0, 1) * 375 + 55
    intensity = profile[(v.clip(0, 1) * 59).astype(int), du.astype(int)]
    k = (
        np.minimum(np.clip((u + 0.22) * 7, 0, 1), np.clip((1.34 - u) * 6, 0, 1))
        * np.clip(v * 31, 0, 1)
        * np.clip(1.15 - v * 0.71, 0, 1)
    )
    k *= np.clip((y - 279 + (x - 130) * 0.29) / 8, 0, 1)
    k *= np.clip((795 - x) / 160, 0, 1) * np.clip((451 - y) / 52, 0, 1)
    k *= 0.33 + intensity * 0.78
    for j in range(4):
        # 正面背光，踏面先受光，石眉上缘留亮线。
        nose = 348 + 20 * j - x * (95 / (435 + 21 * j))
        zone = x <= 435 + 21 * j
        k[zone & (y > nose + 2) & (y < nose + 16)] *= 0.26
        k[zone & (abs(y - nose) < 2)] *= 1.20
    a = np.asarray(Image.open(OUT / 'porch.png').convert('RGB').crop((0, 0, W, H))).astype('f')
    m = 1.15 - (a[:, :, 2] - 80) * 0.003
    b = (a + np.array([208, 92, 4]) * (m * k)[:, :, None]).clip(0, 255)
    warm = Image.fromarray(np.uint8(b))
    warm.putalpha(Image.fromarray(np.uint8((k > 0.004) * 255)))
    save(warm.crop((0, 221, W, H)), 'spill')


def cheek():
    # 以侧机位狮头、颌与前掌的红通道差分作为暖光权重。写在演员遮罩内，不染透背景。
    src = [np.asarray(Image.open(ROOT / f'space/cheek{i}.png').convert('RGB')).astype('f') for i in (0, 1)]
    red = (src[1] - src[0])[:, :, 0]
    m = Image.fromarray(np.uint8(np.clip(red * 1.56, 0, 255)))
    m = (
        m.crop((153, 60, 640, 472))
        .resize((145, 161), Image.Resampling.BILINEAR)
        .filter(ImageFilter.GaussianBlur(9))
    )
    yy, xx = np.mgrid[:192, :192]
    weight = np.array(m)[(yy - 23).clip(0, 160), (xx - 21).clip(0, 144)] / 255
    weight = (weight * 0.61 + 0.49) * np.clip((153 - xx) / 86, 0, 1)
    data = json.loads((ROOT / 'actor/motion.js').read_text().split('frames:')[1].split('}')[0])
    start = data[270][1]
    assert all(z[0] == 1 for z in data[270:])
    assert start >= 10
    sheet = Image.open(ROOT / 'actor/lion1.png').convert('RGBA')
    out = Image.new('RGBA', (1920, 1920))
    for n in range(start, 100):
        x = n % 10 * 192
        y = n // 10 * 192
        a = np.asarray(sheet.crop((x, y, x + 192, y + 192))).astype('f')
        edge = a[:, :, 3] - (np.roll(a[:, :, 3], 3, axis=1))
        k = (weight + 0.32 * np.maximum(0, edge / 255)) * (a[:, :, 3] / 255)
        a[:, :, :3] = np.clip(a[:, :, :3] * [1.09, 0.88, 0.55] + [83, 28, 5], 0, 255)
        a[:, :, 3] = np.minimum(k * 176, 255)
        out.paste(Image.fromarray(np.uint8(a)), (x, y))
    save(out.crop((0, start // 10 * 192, 1920, 1920)), 'rim', 128)
    print('光层首行', start // 10)


def brocade():
    # 两组织带绕球体转，阴影不随纹样走。固定 28 格等角速度取样。
    q = Image.new('RGBA', (64 * 7, 64 * 4))
    for i in range(28):
        a = i * pi / 14
        ox = i % 7 * 64 + 32
        oy = i // 7 * 64 + 32
        for y in range(-28, 29):
            for x in range(-28, 29):
                if x * x + y * y > 28**2:
                    continue
                X = (x * cos(a) + y * sin(a)) / 28
                Y = (y * cos(a) - x * sin(a)) / 28
                Z = (1 - X * X - Y * Y + 1e-9) ** 0.5
                d = abs(X) + abs(Y - 0.19 * Z)
                w = min(abs(X), abs(Y - 0.19 * Z))
                k = abs(d - 0.68)
                c = 'd62022' if X * (Y - 0.19 * Z) < 0 else 'ad1230'
                if d < 0.66:
                    c = 'f34924'
                if k < 0.074 or w < 0.076:
                    c = 'f4a22f'
                if k < 0.027 or w < 0.028:
                    c = 'ffe68c'
                if d < 0.28:
                    c = '146e71'
                if d < 0.15:
                    c = 'ffe893'
                light = max(0, (-x - y * 1.8) / 69 + Z * 0.47)
                col = blend('430e2a', c, min(1, light + 0.26))
                col = blend(col, 'fff2b7', max(0, light - 0.74) * 1.36)
                q.putpixel((ox + x, oy + y), col + (255,))
    save(q, 'ball')


if __name__ == '__main__':
    brocade()
    landscape()
    save(winter_scene(2), 'bridge')
    doorway(winter_scene(4))
    cheek()

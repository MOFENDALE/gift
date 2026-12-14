"""万家灯火 / 离线绘制母图、卡片和手机专用机位。python lanterns.py 输出目录 [A B C V]。"""

import sys
from evening import *


def granite(im, left, right, seed):
    rng.seed(seed)
    w, h = im.size
    d = ImageDraw.Draw(im)
    start = min(left, right)

    def edge(x):
        return left + (right - left) * x / w

    def pt(x, y):
        return x, y + edge(x)

    d.polygon([(0, left), (w, right), (w, h), (0, h)], "#112039")
    q = 0
    while q + (start - 12) < h:
        height = (29 + q * 0.15) * w / W
        a = -u(0, height * 3)
        while a < w:
            b = a + height * u(3.6, 7.8)
            c = 46 + (q + edge(a) - h) * 0.017
            rgb1 = mix("#19283e", "#6a7693", u(0.29, 0.67))
            tint = mix(rgb1, "#10142a", min(0.48, q / 1400))
            aa = a + (a - w * 0.5) * height / (q + h * 0.47)
            bb = b + (b - w * 0.5) * height / (q + h * 0.47)
            poly = [
                pt(a + 2, q + 1),
                pt(b - 2, q + 1),
                pt(bb - 2, q + height - 3),
                pt(aa + 2, q + height - 3),
            ]
            d.polygon(poly, tint)
            line(d, poly[:2], mix(tint, "#c2d0d5", u(0.13, 0.46)), 2)
            for j in range(round((b - a) * height * 0.0018)):
                x = u(a, b)
                y = q + u(0.08, 0.92) * height
                box(
                    d,
                    *pt(x, y),
                    u(2, height * 0.7),
                    u(1, max(1, height * 0.08)),
                    mix(tint, pick(["#8a94a8", "#121b33"]), u(0.11, 0.33)),
                )
            a = b
        q += height
    for j in range(4):
        line(d, [(0, left + j * 6), (w, right + j * 6)], ["#1a2336", "#98aac4", "#bcccd3", "#52627b"][j], 6)
    for j in range(273):
        x = ri(0, w)
        y = ri(0, 55) if j < 175 else ri(48, h - start)
        if y > 45 and 0.22 < x / w < 0.79:
            continue
        r = u(12, 97)
        c = pick(["#8199b1", "#c1d4e4", "#91adc2", "#738aa6"])
        for k in range(10):
            xx = x + u(-r, r)
            yy = y + u(-9, 11)
            oval(d, *pt(xx, yy), u(0.08, 0.36) * r, u(1, 7), c)
    # Lantern pools break into wet flecks on worn flagstones; the walls do not brighten with them.
    for x in [w * 0.134, w * 0.83]:
        y = edge(x) + 99
        light(im, x, y, w * 0.29, "#ff7720", 0.62, h * 0.18)
        d = ImageDraw.Draw(im, "RGBA")
        for i in range(540):
            xx = x + u(-1, 1) * u(0, w * 0.145)
            yy = edge(xx) + u(18, h - edge(xx))
            box(d, xx, yy, u(4, 89), u(1.2, 6), (255, 179, 82, ri(7, 73)))
        d = ImageDraw.Draw(im)


def actor(im, name, x, y, height, shadow=1.0, source=None):
    a = source if source is not None else Image.open(ROOT / name).convert("RGBA")
    ratio = height / a.height
    assert ratio <= 1, (name, "do not enlarge source")
    a = a.resize((round(a.width * ratio), round(height)), Image.Resampling.LANCZOS)
    left, top = round(x - a.width * 0.5), round(y - a.height)
    pair = name.startswith("family")
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(12):
        oval(
            d,
            x,
            y - height * 0.025,
            a.width * (0.61 - 0.02 * j),
            height * (0.098 - 0.006 * j),
            (9, 10, 32, int(30 * shadow)),
        )
    for px, py in (
        [(0.154, 0.985), (0.315, 0.944), (0.57, 0.993), (0.714, 1)]
        if pair
        else [(0.425, 0.995), (0.8, 0.967), (0.61, 0.92)]
    ):
        # A raised heel does not cast a solid strip; keep the other contact points narrow.
        opacity = 76 if source is None else 23 if pair and px == 0.57 else 53
        for k in range(6):
            oval(
                d,
                left + a.width * px,
                top + a.height * py,
                a.width * (0.16 - k * 0.013),
                height * (0.022 - k * 0.003),
                (9, 10, 30, opacity),
            )
    if not pair:
        for j in range(6):
            oval(
                d,
                left + a.width * 0.261,
                top + a.height * 0.989,
                a.width * (0.09 - j * 0.011),
                a.height * (0.021 - j * 0.003),
                (9, 13, 27, 22 if source is None else 11),
            )
    # Bounce from the tiles in the shadows. No colour shifts on the blank alpha rim.
    b = a.convert("RGB")
    b = ImageChops.screen(b, Image.new("RGB", b.size, (3, 5, 16)))
    im.paste(b, (left, top), a.getchannel("A"))
    if pair:
        light(im, left + a.width * 0.43, top + a.height * 0.79, height * 0.323, "#ff6d1d", 0.37)


def promenade(im):
    d = ImageDraw.Draw(im)
    # Separate the near quay from the landing, leaving an opening towards the boat.
    for x0, x1 in ((957, 1380), (2055, 2842)):
        for t, c, w in ((0, "#162337", 24), (-88, "#182337", 19), (-95, "#aab7c5", 7)):
            line(d, [(x0, 1568 + t), (x1, 1568 + t)], c, w)
        for x in range(x0, x1, 177):
            box(d, x - 11, 1456, 22, 115, "#172033")
            box(d, x - 8, 1456, 6, 109, "#58677c")
            box(d, x - 16, 1457, 32, 15, "#68758d")
            box(d, x - 17, 1454, 34, 5, "#d4e2e9")
    for j in range(4):
        box(d, 1424 + j * 17, 1538 + 10 * j, 518 - 32 * j, 10, "#20324e")
        box(d, 1424 + j * 17, 1538 + 10 * j, 518 - 32 * j, 3, "#bacade")
    for x in (1466, 1968):
        box(d, x - 19, 1494, 38, 83, "#18263a")
        box(d, x - 18, 1494, 18, 76, "#495d70")
        box(d, x - 19, 1490, 38, 8, "#cedde7")
        for j in range(3):
            box(d, x - 22, 1512 + j * 7, 44, 4, "#b28055")
    line(d, [(1967, 1523), (1946, 1543), (1893, 1553), (1846, 1558)], "#916650", 5)


def streets(im, name):
    if name == "C":
        granite(im, 1566, 1566, 505)
        promenade(im)
        for side, x in [("left", 0), ("right", W // 2)]:
            a = Image.open(ROOT / f"shops/{side}.png")
            assert a.getbbox()[0] >= 720 if x else a.getbbox()[2] <= 1200, (
                "Shop is facing away from the street"
            )
            im.paste(a, (x, 0), a)
        garland(
            im,
            [(393, -189), (1600, 146), (2073, -33), (2736, -140)],
            [(14, 74), (21, 63), (28, 52), (35, 42), (42, 35), (49, 28)],
        )
        actor(im, "family/pair.png", 1375, 2046, 749)
        actor(im, "shishi/girl.png", 2360, 2078, 747)
    elif name == "B":
        granite(im, 2101, 1388, 145)
        a = Image.open(ROOT / "shops/right.png").resize((1680, 1890), Image.Resampling.LANCZOS)
        im.paste(a, (2295, 0), a)
        plum(im, 3889, -95, 0.73, -1)
        garland(im, [(-134, 23), (506, 23), (712, -61), (1290, -181)], [(14, 92), (28, 66), (42, 49)])
        actor(im, "family/pair.png", 1585, 2091, 645)
        actor(im, "shishi/girl.png", 2580, 2053, 812)
    return im


def vertical(im, card=False):
    # The 4:5 card and 9:16 shot share the upstream view, not the landscape framing.
    h = 1350 if card else 1920
    w = 1080
    p = Image.new("RGB", (w, h), "#19223a")
    w0 = 2060 if card else 1560
    p.paste(
        im.crop((1920 - w0 // 2, 0, 1920 + w0 // 2, H)).resize(
            (w, round(H * w / w0)), Image.Resampling.LANCZOS
        ),
        (0, 0),
    )
    top = 917 if card else 1350
    if not card:
        extra = grad((w, 147), [(0, "#060d26"), (146, "#090f31")])
        p.paste(p.crop((0, 0, w, 1489)), (0, 128))
        p.paste(extra.crop((0, 19, w, 147)), (0, 0))
    granite(p, top + 75, top - 50, 365)
    plum(p, 1118, -28, 0.315 if card else 0.4, -1)
    garland(p, [(-50, 48), (154, 44), (307, 28), (559, -128)], [(14, 46), (41, 34), (60, 24)])
    if not card:
        for side, x in [("left", -449), ("right", 593)]:
            a = Image.open(ROOT / f"shops/{side}.png").resize((944, 1062), Image.Resampling.LANCZOS)
            p.paste(a, (x, 416), a)
    actor(p, "family/pair.png", 215, top + 300, 397 if card else 424)
    actor(p, "shishi/girl.png", 736, top + 404 if card else top + 466, 506 if card else 534)
    return p


def finish(im):
    p = glow(im, 0.75)
    # Air depth and night contrast. Retain one-pixel strokes in foreground (no resizing).
    w, h = p.size
    a = np.asarray(p)
    x = np.arange(w, dtype="f") / w - 0.5
    b = Image.new("RGB", p.size)
    for y in range(0, h, 200):
        raw = a[y : y + 200].astype("f") / 255
        v = np.arange(y, y + len(raw), dtype="f")[:, None] / h - 0.47
        falloff = np.clip(1 - 0.96 * (x**2 + v * v) ** 1.39, 0.56, 1)
        curve = np.clip(raw * (0.67 + raw * 0.51) - 0.155 * raw**6, 0, 1) * falloff[:, :, None]
        curve[:, :, 2] = curve[:, :, 2] * 0.97 + 0.039
        out = np.clip(curve * 255, 0, 255).astype("uint8")
        b.paste(Image.fromarray(out), (0, y))
    snow(b, 4818, round(w * h / 3777))
    return b


def render(target, shots, scratch):
    target.mkdir(exist_ok=True, parents=True)
    for name in shots:
        if scratch:
            im = Image.open(scratch / (name + "-base.png")).convert("RGB")
        else:
            im = make_scene(name)
        rng.seed(782)
        if name == "A":
            scenes = {"A": vista(im)}
        elif name == "V":
            scenes = {"vertical": vertical(im), "card": vertical(im, True)}
        else:
            scenes = {name: streets(im, name)}
        for stem, p in scenes.items():
            p = finish(p)
            assert p.size == {"card": (1080, 1350), "vertical": (1080, 1920)}.get(stem, (3840, 2160))
            p.save(target / (stem + ".png"), compress_level=4)
            if scratch:
                p.thumbnail((1800, 975), Image.Resampling.LANCZOS)
                p.save(scratch / (stem + "-look.jpg"), quality=95)
            print(stem, flush=True)


if __name__ == "__main__":
    render(Path(sys.argv[1]), sys.argv[2:] or SHOTS, None)

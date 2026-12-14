"""回灯渡 / 原画、原始取样与实景机位。所有检查图只读取已导出的帧。"""

from math import dist
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from quarter.shots import route, shots

BASE = Path(__file__).resolve().parent
ART = BASE / "art"
Q = BASE / "quarter"
INK, GOLD, TEA, ICE = "#10192b", "#ffca7d", "#f6eddf", "#aac2d6"
AA = Image.Resampling.LANCZOS


def text(canvas, x, y, msg, size=24, fill=TEA, anchor="lm"):
    f = ImageFont.truetype("msyh.ttc", size)
    ImageDraw.Draw(canvas).text((x, y), msg, font=f, fill=fill, anchor=anchor)


def board(w, h, label, caption):
    page = Image.new("RGB", (w, h), INK)
    text(page, 36, 53, label, 36, GOLD)
    text(page, w - 36, 54, caption, 22, ICE, "rm")
    return page


def fit(page, image, x, y, w, h):
    a = image.copy()
    a.thumbnail((w, h), AA)
    page.paste(a, (x + (w - a.width) // 2, y + (h - a.height) // 2), a if a.mode == "RGBA" else None)


def save(sheet, name):
    sheet.save(name, quality=94, subsampling=0)


def compare():
    page = board(
        1688, 1140, "平安镇   /   两次回到渡口", "同一取景意图，不是复用摄影机。两列在图中均宽 800 px。"
    )
    for i, (title, before, after) in enumerate([("山河", "night", "A"), ("街市", "street", "C")]):
        y = 149 + i * 504
        old = Image.open(BASE.parent / f"views/F-{before}.png")
        new = Image.open(ART / (after + ".png"))
        assert old.size == (800, 450) and new.size == (3840, 2160)
        for x, im, info in [
            (36, old, "V2.1     /     F     ·     800 × 450"),
            (852, new, f"V2.2     /     {after}     ·     3840 × 2160"),
        ]:
            page.paste(im.resize((800, 450), AA), (x, y))
            text(page, x, y - 27, info + "      " + title, 22)
    save(page, ART / "compare.jpg")
    page = board(
        1992, 1502, "同镜取样   /   缝里的光", "同一张 C、未移动相机。前两列模拟逻辑栅格，不是旧版原图。"
    )
    for i, (title, x, y) in enumerate(
        [("灯楼穿枋", 1752, 277), ("袖口与腕绳", 1062, 1556), ("眉睫与白绒", 1882, 1418)]
    ):
        for j, (w, h, name) in enumerate(
            [(130, 80, "800 × 450"), (312, 192, "1920 × 1080"), (624, 384, "3840 × 2160")]
        ):
            pos = (36 + 648 * j, 153 + 454 * i)
            clip = new.crop((x, y, x + 624, y + 384))
            if j < 2:
                clip = clip.resize((w, h), AA).resize((624, 384), Image.Resampling.NEAREST)
            page.paste(clip, pos)
            text(
                page,
                pos[0],
                pos[1] - 29,
                title + "   /   " + name + ("     原幅 1:1" if j == 2 else "     模拟"),
                22,
            )
    page.save(ART / "detail.png")
    page = board(1680, 1004, "收礼时，先看见谁？", "390 px 宽度排样   /   不加控件或安全区，非真机截屏")
    for i, (filename, name) in enumerate(
        [("C.png", "16:9  ·  全景"), ("card.png", "4:5  ·  礼卡"), ("vertical.png", "9:16  ·  竖镜")]
    ):
        frame = Image.open(ART / filename)
        x = 36 + 411 * i
        h = round(390 * frame.height / frame.width)
        ImageDraw.Draw(page).rectangle((x, 124, x + 389, 967), "#070f1c")
        page.paste(frame.resize((390, h), AA), (x, 124 + (844 - h) // 2))
        text(page, x + 18, 155, name, 19, GOLD)
        text(page, x + 18, 934, f"390 × {h}", 18, ICE)
    text(page, 1301, 252, "画幅之内", 31, GOLD)
    for i, s in enumerate(
        [
            "横幅保留店铺和河岸。",
            "礼卡把孩子与狮头并置，",
            "鱼灯和目光相接。",
            "",
            "竖镜留出上方山寺，",
            "桥下船只移往左岸，",
            "让开狮角上的红绒球。",
        ]
    ):
        text(page, 1301, 334 + i * 44, s, 22)
    save(page, ART / "phone.jpg")


def buildings():
    from ferry import tower, bridge, parapet, rng, glow

    page = board(3540, 1860, "一灯一桥   /   回灯渡的轮廓", "独立立面重绘   ·   不是施工图；下排为原幅取样")
    d = ImageDraw.Draw(page)
    for x in range(36, 3510, 66):
        d.line((x, 124, x, 1460), "#172339", 1)
    for y in range(124, 1460, 66):
        d.line((36, y, 3500, y), "#172339", 1)
    rng.seed(22021)
    tower(page, 696, 1442, 1.18)
    bridge(page, 2424, 968, 1.11)
    parapet(page, 2424, 968, 1.11)
    page = glow(page, 0.65)
    text(page, 1420, 182, "01     平安灯楼", 41, GOLD)
    text(page, 1420, 261, "交叉悬索留出一枚透空的菱心。明间通风，两翼是看水和守灯的小值房。", 30)
    text(page, 1420, 1068, "02     平安桥", 41, GOLD)
    text(page, 1420, 1140, "拱券沿弧分缝，桥头下水。栏间的回纹随桥面起伏，给狮队留出轮廓。", 30)
    text(page, 1420, 1255, "03     街巷取样", 41, GOLD)
    text(page, 1420, 1335, "从包子铺的蒸汽，到竹篾鱼灯的尾鳍。一条街，光从不同的地方透出来。", 30)
    for i, (x, y) in enumerate([(0, 1204), (647, 1082), (1760, 614), (3100, 588), (3167, 1218)]):
        page.paste(Image.open(ART / "C.png").crop((x, y, x + 672, y + 342)), (36 + 696 * i, 1480))
    save(page, ART / "landmarks.jpg")


def cameras():
    labels = [
        "渡口鸟瞰",
        "高处斜俯",
        "屋顶向桥",
        "桥头远景",
        "水面望洞",
        "沿街人眼",
        "桥上狮眼",
        "竹器铺门前",
        "西院外",
        "堂屋望桥",
        "灯楼下",
        "西院内",
    ]
    page = board(2016, 2028, "一个街区   /   十二次落镜", "同一份 quarter.blend  ·  在画册中按编号查看原片")
    for i, (k, (xyz, aim, lens, w, h, samples)) in enumerate(shots.items()):
        a = Image.open(Q / (k + ".png"))
        assert a.size == (w, h), k
        if k == "plan":
            break
        x, y = 36 + i % 3 * 656, 108 + i // 3 * 476
        fit(page, a, x, y, 632, 407)
        text(page, x, y + 436, f"{i + 1:02}   {labels[i]}", 24, GOLD)
        text(
            page,
            x + 632,
            y + 439,
            ("正交" if lens < 0 else f"{lens} mm") + f"   /   z {xyz[2]} m",
            19,
            ICE,
            "rm",
        )
    save(page, Q / "cameras.jpg")
    # The delivered orthographic view is 80 m wide, origin (0,1), north up.
    page = board(2110, 1585, "走一次回家的路", "上北下南   /   20 px 对应一米   /   水向南行")
    page.paste(a, (36, 108))
    d = ImageDraw.Draw(page)

    def point(x, y):
        return (round(836 + x * 20), round(828 + (1 - y) * 20))

    pts = [point(*p) for p in route]
    for color, size in [(INK, 12), (GOLD, 6)]:
        d.line(pts, color, size, joint="curve")
    stops = [
        (19, 17.8, "灯楼明间"),
        (19, 3.297, "南阶下"),
        (0, 0, "平安桥"),
        (-9.121, -11.927, "竹器铺"),
        (-11.8, 0, "西院门"),
        (-16.6, 0, "堂屋门"),
        (-18.125, 1.32, "饭桌旁"),
        (22, 0, "会馆正门"),
        (-5.9, -6, "西埠"),
        (14.85, -10.71, "茶栈"),
    ]
    for i, (x, y, name) in enumerate(stops):
        px, py = point(x, y)
        if i == 6:
            py -= 18
        d.ellipse((px - 18, py - 18, px + 18, py + 18), "#ae3421" if i < 7 else "#225a6e", TEA, 2)
        text(page, px, py - 1, str(i + 1), 19, TEA, "mm")
        text(page, 1680, 216 + 85 * i, f"{i + 1:02}    {name}", 23, GOLD if i < 7 else ICE)
        text(page, 1680, 250 + 85 * i, f"        x {x:.2f}     y {y:.2f}", 18, ICE)
    length = sum(dist(a, b) for a, b in zip(route, route[1:]))
    text(page, 1680, 1153, f"黄线  /  平面 {length:.1f} 米", 26, GOLD)
    for i, s in enumerate(
        [
            "从灯楼下台阶，往西过桥。",
            "先往南去铺前，原路回桥头，",
            "过院门进堂屋。",
            "红标为沿途，青标为街坊。",
        ]
    ):
        text(page, 1680, 1212 + i * 42, s, 21)
    d.line([(1682, 1460), (1882, 1460)], TEA, 5)
    text(page, 1902, 1460, "10 m", 20)
    save(page, Q / "route.jpg")


def track(folder):
    page = board(
        2184, 1470, "扑空   /   一掌先接住重量", "三维上色试片   ·   同一台跟拍相机，帧号沿用骨架时钟"
    )
    for i, (f, n) in enumerate(
        [
            (144, "进巷"),
            (185, "目标转到球上"),
            (212, "悬掌"),
            (225, "屈腿"),
            (233, "腾空"),
            (238, "近掌触地"),
            (243, "压肩"),
            (245, "后足收回"),
            (301, "回望门口"),
        ]
    ):
        frame = Image.open(folder / f"{f:03}.png")
        assert frame.size == (1920, 1080)
        x, y = 36 + i % 3 * 710, 103 + i // 3 * 451
        fit(page, frame, x, y, 692, 389)
        text(page, x, y + 416, f"F{f}     {n}", 23, GOLD)
    save(page, BASE / "reel/track.jpg")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        track(Path(sys.argv[1]))
    compare()
    buildings()
    cameras()

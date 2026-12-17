"""回灯渡 · 除夕竖屏空景。python -B street.py [输出目录]"""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "v33"))
from town import HD, h

W, H = 1080, 1920
FILTER = Image.Resampling.LANCZOS


def plate(town, x, y, scale):
    # 星幕上延；桥与塔等比同轴，店面不随远景切窗。
    p = h.grad((W, H), [(0, "#060b28"), (y, "#0c1334")])
    h.rng.seed(334)
    d = ImageDraw.Draw(p, "RGBA")
    for _ in range(150):
        h.oval(d, h.ri(0, W), h.ri(0, y), 0.6, 0.6, (204, 232, 255, h.ri(16, 115)))
    w = round(W / scale)
    l = 1930 - round(x / scale)
    view = town.crop((l, 0, l + w, town.height)).resize(
        (W, round(town.height * scale)), FILTER
    )
    mask = Image.new("L", view.size, 255)
    mask.paste(h.grad((W, 40), [(0, "#000000"), (39, "#ffffff")]).convert("L"), (0, 0))
    p.paste(view, (0, y), mask)
    return p


def quay(p, y, seed, landing):
    # 保留 V33 青石、湿痕；近处收掉碎亮，让出表演区。
    pavement = Image.new("RGB", (1800, round((H - y) * 5 / 3)))
    h.granite(pavement, 0, 0, seed)
    stone = pavement.resize((W, H - y), FILTER)
    glaze = h.grad(
        stone.size, [(0, "#000000"), (190, "#373737"), (H - y, "#777777")]
    ).convert("L")
    stone.paste("#293956", (0, 0, *stone.size), glaze)
    # 门外积雪止于埠口，近处碎雪只作残霜。
    stone.paste(
        stone.point(lambda c: min(c, 85 + max(0, c - 85) * 0.32)),
        (0, 0),
        h.grad(stone.size, [(86, "#000000"), (234, "#ffffff")]).convert("L"),
    )
    p.paste(stone, (0, y))
    # 门柱、低栏和落水踏步分一层，系船石留在桥下开口两侧。
    rail = Image.new("RGBA", (2880, 1600))
    h.promenade(rail)
    # 栏杆截到最后一根实柱。
    rail.paste((0, 0, 0, 0), (1327, 1440, 1382, 1582))
    edge = rail.crop((940, 1440, 2860, 1600)).resize((806, 67), FILTER)
    p.paste(edge, (landing - 324, y - 54), edge)
    for x in (130, 975):
        h.light(p, x, y + 174, 210, "#ff8439", 0.20, 325)


def shop(p, src, x, y, s, clear):
    a = src.resize((round(src.width * s), round(src.height * s)), FILTER)
    assert not a.crop((-x, clear - y, W - x, a.height)).getbbox()
    p.paste(a, (x, y), a)


def cakes(p):
    # 近景两排桂花米糕，压进原有竹箍。
    d = ImageDraw.Draw(p)
    h.rng.seed(404)
    for row, positions in enumerate(((0, 44, 88), (-5, 40, 85))):
        for x in positions:
            y = 964 + row * 16 - round((x - 42) ** 2 * 0.002)
            w = 44
            d.polygon(
                [
                    (x - 11, y + 12),
                    (x + 2, y + 1),
                    (x + w - 1, y + 1),
                    (x + w - 1, y + 22),
                    (x + w - 12, y + 34),
                    (x - 11, y + 34),
                ],
                "#c6752f",
                "#733122",
            )
            h.line(d, [(x + w - 13, y + 24), (x + w - 2, y + 12)], "#ee9f4b", 2)
            d.rounded_rectangle(
                (x - 12, y + 5, x + w - 11, y + 35), 5, "#ae5126", "#88371e", 1
            )
            d.rounded_rectangle((x - 10, y + 3, x + w - 12, y + 33), 5, "#e79c49")
            d.rounded_rectangle((x - 9, y + 4, x + w - 17, y + 31), 4, "#ffd783")
            d.polygon(
                [(x - 11, y + 14), (x, y), (x + w - 1, y), (x + w - 12, y + 15)],
                "#fff6cc",
                "#c57831",
            )
            h.line(d, [(x - 9, y + 16), (x + w - 14, y + 16)], "#fff4ba", 2)
            h.line(d, [(x - 10, y + 24), (x + w - 13, y + 24)], "#ee9f4b", 2)
            for _ in range(13):
                xx = x + h.ri(1, 30)
                yy = y + h.ri(3, 12)
                h.oval(d, xx, yy, 1.8, 1.1, h.pick(["#ffb520", "#eb8622", "#cf5718"]))
            h.flower(d, x + 17, y + 8, 4, "#d3501a", "#ffad1a")
            for _ in range(24):
                h.box(
                    d,
                    x + h.ri(-8, 26),
                    y + h.ri(17, 30),
                    2,
                    1,
                    h.pick(["#f5cd83", "#ffdfa4", "#edbb68"]),
                )
    h.light(p, 47, 976, 118, "#ffba6c", 0.15, 90)


def render(tower, u, out):
    left, right = [
        Image.open(u / f"{side}.png").convert("RGBA") for side in ("left", "right")
    ]
    p = plate(tower, 540, 196, 0.46)
    quay(p, 1054, 505, 540)
    shop(p, left, -493, 0, 0.68, 1300)
    shop(p, right, 292, 0, 0.68, 1300)
    h.rng.seed(234)
    h.garland(
        p,
        [(-38, 15), (272, 129), (432, 4), (667, -124)],
        [(16, 43), (33, 34), (50, 25), (65, 18)],
    )
    h.plum(p, 1102, -35, 0.36, -1)
    h.finish(p).save(out / "stage.png")
    p = plate(tower, 819, 165, 0.53)
    quay(p, 1062, 312, 819)
    shop(p, left, -222, -32, 0.69, 1350)
    cakes(p)
    h.rng.seed(441)
    h.garland(
        p,
        [(430, -105), (736, 38), (857, 90), (1144, 10)],
        [(34, 18), (50, 25), (68, 34), (82, 43)],
    )
    h.finish(p).save(out / "lane.png")


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        u = Path(tmp)
        subprocess.run(
            ["node", HD / "shops" / "shops.cjs", "--shops-only", u], check=True
        )
        # V33 的 C 镜头：把塔移到桥心，关闭远处节庆人群、船、烟花和成图飘雪。
        axis = ((1930, 1040, 0.79), *h.SHOTS["C"][1:])
        with patch.dict(h.SHOTS, C=axis):
            tower = h.make_scene("C", moving=True, empty=True)
        with patch.object(h, "snow", lambda *_: None):
            render(tower, u, out)


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)

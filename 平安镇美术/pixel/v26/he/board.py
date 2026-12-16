"""从 v26 运行 python -B -m he.board，生成独立站姿与八姿板。"""

from pathlib import Path

from PIL import Image, ImageDraw

from palm import hand
from plates import paper as page
from plates import put, text

from . import anchors, child
from .coat import CUFF, coat, loose, shade_hem
from .face import turned
from .ink import bands, paper, shade, stamp
from .legs import TOE, leg
from .sleeves import FIST, WAVE, reaching, rising

ROOT = Path(__file__).resolve().parent


def waving():
    im = paper()
    bands(
        im,
        """marctvtrm
124 33 34 35 36 37 40 44 46 48 49
127 29 30 31 32 36 40 44 46 48 49
135 14 15 16 22 28 35 41 44 46 47
139 13 14 15 21 29 33 40 43 45 46
144 15 16 18 24 34 38 39 41 43 44
148 23 24 26 30 35 37 38 39 40 41
150 30 31 32 33 33 33 34 35 36 37""",
    )
    stamp(im, 35, 108, WAVE)
    stamp(im, 31, 122, "/".join(reversed(CUFF.strip().splitlines())))
    stamp(im, 27, 137, "...tvtt/..ttvvt/...ctttt/...rcctv/.cccrr/..aarccc/...aaarr")
    stamp(im, 35, 133, "....y/..gyfy/...gy/.gyg")
    return im


def pose(name):
    if name == "stand":
        return child()
    if name == "tug":
        im = child(69)
        x, y, wx, wy = anchors(69)
        im.alpha_composite(hand("grip0"), (120 + wx - x - 58, 240 + wy - y - 56))
        return im
    # 上身偏向、沉髋、面向、视线与重心分开落笔。
    dx, dy, hx, hy, yaw, look, mood, up = {
        "stop": (4, 5, 8, 6, 2, 1, "wow", 0),
        "look": (-2, 0, -5, 0, -2, 1, "wow", 4),
        "point": (3, 0, 5, 0, 2, 1, "rest", 0),
        "hide": (-6, 4, -7, 6, 1, 1, "bashful", 0),
        "peek": (7, 3, 15, 4, 2, 1, "wow", 0),
        "wave": (2, -2, 4, -2, 2, 0, "laugh", 0),
    }[name]
    im = paper()
    if name == "stop":
        back = paper()
        bands(
            back,
            """OABCBBO
181 -9 -8 0 4 9 13 14 15
194 -6 -5 2 7 13 16 17 18
199 -9 -8 -1 5 12 15 16 17
202 -14 -13 -7 -1 9 12 13 14
205 -19 -18 -12 -7 5 8 9 10
209 -24 -23 -20 -15 -3 0 1 2
212 -25 -24 -21 -18 -12 -7 -6 -5
217 -23 -22 -19 -16 -15 -14 -13 -12""",
        )
        stamp(
            back,
            -24,
            210,
            "....T/..GTT/..JGTT/..TJGTT/.d.TJGTT/.ed.TJGTT/..ed.TJGT/..oed.TJT/....ed.TT/......ed.",
        )
        stamp(back, -26, 217, TOE)
        im.alpha_composite(shade(back))
        im.alpha_composite(leg((-6, 183), (18, 205), (13, 239)))
        im.alpha_composite(rising(4), (dx, dy))
    else:
        toe = name in ("wave", "peek")
        im.alpha_composite(leg((8, 178 + dy), (12, 202), (10, 235), True))
        if toe:
            im.alpha_composite(leg((-8, 178 + dy), (-2, 205), (-14, 239), False, TOE))
        else:
            im.alpha_composite(leg((-8, 178 + dy), (-8, 205), (-9, 239)))
        if name == "wave":
            im.alpha_composite(waving(), (dx, dy))
        elif name == "point":
            im.alpha_composite(reaching(8), (dx, dy))
        else:
            im.alpha_composite(shade(loose(True)), (128 + dx, 118 + dy))
    body = coat()
    if name == "look":
        shade_hem(body)
    im.alpha_composite(body, (dx, dy))
    if name in ("hide", "peek"):
        # 贴在母亲衣边的小拳：手掌内收，肘往后让。
        if name == "hide":
            stamp(im, dx - 9, dy + 134, FIST)
            bands(
                im,
                """marctvtram
130 -17 -16 -16 -16 -16 -15 -14 -13 -12 -11 -10
133 -21 -20 -19 -18 -16 -13 -10 -9 -8 -7 -6
142 -25 -24 -23 -22 -21 -17 -14 -12 -11 -10 -9
148 -26 -25 -24 -23 -22 -19 -15 -12 -8 -6 -5
153 -25 -24 -23 -21 -18 -13 -10 -7 -6 -5 -4
158 -23 -22 -21 -18 -16 -13 -12 -10 -9 -8 -7
162 -18 -17 -16 -15 -14 -13 -12 -11 -10 -9 -8""",
                dx,
                dy,
            )
            for j, row in enumerate(CUFF.strip().splitlines()[::-1]):
                stamp(im, dx - 16 - j // 3, dy + 141 + j, row)
        else:
            im.alpha_composite(rising(5).transpose(0), (dx, dy))
    else:
        arm = loose()
        swing = {"stop": -18, "look": -2, "point": -4, "wave": -9}[name]
        for j in range(130, 186):
            im.alpha_composite(
                arm.crop((90, j, 120, j + 1)),
                (90 + dx + round((j - 130) * swing / 56), j + dy),
            )
    im.alpha_composite(turned(yaw, mood, 0, look, 0, up), (hx, hy))
    return im


def build():
    names = ("stand", "stop", "look", "tug", "point", "hide", "peek", "wave")
    labels = (
        "自然站立",
        "蹦跳后停步",
        "抬头看娘",
        "拉母亲的手",
        "指向醒狮",
        "躲到身后",
        "探出头",
        "开心挥手",
    )
    board = page(
        1920,
        1660,
        "阿禾   /   娘，快看！",
        "七岁   ·   双丫髻，冬梅红袄。站高 154 格，颅顶至下颏 34 格。八姿按原格 3 倍排，末行看遮挡与原寸。",
    )
    draw = ImageDraw.Draw(board)
    poses = []
    for i, name in enumerate(names):
        im = pose(name)
        poses.append(im)
        if not i:
            assert im.getbbox()[1::2] == (86, 240)
            im.save(ROOT / "stand.png")
        alpha = im.getchannel("A")
        ImageDraw.floodfill(alpha, (120, 160), 0)
        assert not alpha.getbbox(), (name, alpha.getbbox())
        x = 258 + 468 * (i % 4)
        y = 144 + 600 * (i // 4)
        draw.rectangle((x - 222, y, x + 222, y + 519), "#595368")
        put(
            board,
            im.crop((45, 75, 195, 245)),
            x + (42 if i == 3 else -50 if i == 4 else 0),
            y + 6,
            3,
        )
        text(board, x - 200, y + 534, f"0{i + 1}    {labels[i]}", 27)
    with Image.open(ROOT.parent / "lin/B.png") as mother:
        for i, delta in enumerate((41, 57)):
            at = 36 + i * 250
            study = Image.new("RGBA", (232, 276), "#595368")
            study.alpha_composite(poses[5 + i], (delta - 26, 4))
            study.alpha_composite(mother, (-26, 15))
            board.paste(study, (at, 1360))
    text(board, 579, 1379, "原寸    /    脚底同线", 23)
    text(
        board,
        995,
        1382,
        "左图用晚娘 B 站姿试遮挡。第 04 姿含母亲的手，其余为阿禾独立层。",
        20,
        "#c4c5d0",
    )
    for i, im in enumerate(poses):
        put(board, im, 630 + 166 * i, 1380)
    board.save(ROOT / "board.png")


if __name__ == "__main__":
    build()

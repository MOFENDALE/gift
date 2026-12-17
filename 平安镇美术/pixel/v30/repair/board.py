"""直接读同窗旧新成片层；剪影只取 alpha。"""

import sys
from pathlib import Path

from PIL import Image
from v29.kid.check import read
from v29.kid.paint import frame
from v29.mom.board import GOLD, GREEN, INK, PEARL, RED, W, label, line, place

from . import HERE
from .motion import pose
from .paint import draw


def build(work):
    a = Image.new("RGB", (W, 3320), INK)
    label(a, 56, 71, "阿禾    /    脚停下来以后", 52, PEARL)
    label(
        a,
        W - 56,
        72,
        "回灯渡    ·    03.0      /      同窗原格      上旧   下新",
        27,
        GOLD,
        "rm",
    )

    def pair(y, frames, box):
        for i, f in enumerate(frames):
            x = 245 + i * 353
            p = pose(f)
            crop = box or (p.x - 53, p.y - 154, p.x + 61, p.y - 40)
            label(a, x, y, f"F{f:03}", 25, PEARL, "mm")
            for j, (folder, col) in enumerate([("kidOld", RED), ("kid", GREEN)]):
                top = y + 27 + j * 367
                place(a, read(work / folder, f).crop(crop), x, top, 3)
                if i == 0:
                    label(a, 43, top + 170, "新" if j else "旧", 24, col, "mm")

    line(
        a,
        183,
        "01    /    迈步、制动、腕尖跟随",
        "固定窗  ×3     ·     F345 不再突然回抽到身后",
    )
    pair(245, range(342, 348), (461, 297, 575, 411))
    line(
        a,
        1030,
        "02    /    远袖随肩，手背留在衣襟后",
        "随身窗  ×3     ·     回望、收拳、迈开小步",
    )
    pair(1092, [77, 100, 270, 310, 317, 327], None)
    line(
        a,
        1877,
        "03    /    离颊后，近手离膝、远手垂下",
        "随身窗  ×3     ·     眼先笑开，回看狮子时才咧嘴",
    )
    pair(1939, [470, 479, 490, 499, 504, 509], None)
    line(
        a,
        2726,
        "04    /    同一格的两种落势",
        "F509     ·     实色与剪影  ×2     /     原粒  ×1",
    )
    p = pose(509)
    p.pull = (-22, 161)
    p.left = (-18, 181)
    for i, (title, im) in enumerate(
        [
            ("原稿    腕折向腰间", read(work / "kidOld", 509)),
            ("试案    双臂松垂", frame(p, draw(p)[0])),
            ("取用    左收右松，指下留暗", read(work / "kid", 509)),
        ]
    ):
        x = 415 + i * 711
        label(a, x, 2797, title, 29, GREEN if i == 2 else PEARL, "mm")
        b = im.crop((470, 250, 584, 421))
        shadow = Image.new("RGBA", b.size, PEARL)
        shadow.putalpha(b.getchannel("A"))
        place(a, b, x - 196, 2830, 2)
        place(a, shadow, x + 44, 2830, 2)
        place(a, b, x + 236, 3001, 1)
    label(
        a,
        58,
        3247,
        "近腕停在衣前，肘仍在肩下。远腕晚四格放松；金边只在指尖下压暗，不把两只手摆成相同角度。",
        27,
        GOLD,
    )
    a.save(HERE / "board.png")


if __name__ == "__main__":
    build(Path(sys.argv[1]))

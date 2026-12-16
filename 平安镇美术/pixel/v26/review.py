"""直接从四镜的编码前 PNG 取格，以及从 Chrome 截图取原宽预览。"""

import sys
from pathlib import Path

from PIL import Image

from plates import paper, put, root, text


def crops(work):
    a = paper(
        1740,
        1440,
        "袖与手    /    动作中看接点",
        "原速 24 格。取编码前的合成画面，待机与招手原画已 2×。前三排窗口固定，末排跟手。",
    )
    for i, (title, key, fs, box, scale) in enumerate(
        [
            ("松指", "idle", [29, 30, 33, 59, 60, 63], (356, 256, 450, 368), 2),
            ("翻腕", "wave", [35, 38, 43, 49, 58, 65], (510, 64, 658, 252), 1),
            ("合握", "pair", [48, 59, 64, 69, 76, 82], (335, 237, 415, 312), 3),
            ("应门", "front", [16, 29, 52, 65, 71, 79], None, 3),
        ]
    ):
        y = 173 + 313 * i
        text(a, 30, y + 84, title, 24)
        for j, f in enumerate(fs):
            with Image.open(work / key / f"{f:03}.png") as p:
                x = [430, 460, 522, 522, 532, 536][j]
                t = p.crop(box or (x, 198, x + 85, 277))
            cx = 236 + 268 * j
            put(a, t.convert("RGBA"), cx, y + (235 - t.height * scale) // 2, scale)
            text(a, cx - 32, y + 247, f"F{f:03}", 22, "#c3cfdb")
    a.save(root / "motion.png")


def mobile(work):
    # 返回到每 CSS px 一份像素，避免把 DPR 3 的样张画得比 DPR 2 大一半。
    a = paper(
        1300,
        930,
        "三种屏宽    /    回灯渡",
        "Chrome 本地渲染，按 CSS 宽度并排。非微信或真机；放大请回画册查看原稿。",
    )
    for x, w, dpr in [(33, 360, 2), (424, 390, 3), (842, 430, 3)]:
        text(a, x, 142, f"{w} CSS px   ·   DPR {dpr}", 23)
        p = Image.open(work / "chrome" / f"phone-{w}.png")
        assert p.width == w * dpr
        a.paste(p.resize((w, round(p.height / dpr)), Image.Resampling.LANCZOS), (x, 185))
    a.save(root / "phone.png")


if __name__ == "__main__":
    crops(Path(sys.argv[1]))
    mobile(Path(sys.argv[1]))

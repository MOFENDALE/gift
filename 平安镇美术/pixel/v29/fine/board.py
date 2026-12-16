"""同一行只用一个底片；并列原粒与两个版本的 384 细格。"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from fine.check import check, pixel, poses, root

# isort: split
from reference.board import text
from v28.fine import refine as previous

BG = "#15212d"
PANEL = "#304457"
WARM = "#ffdfa6"
COOL = "#9fe1d2"
GRAY = "#bccdd5"
COLS = ("A   ·   原狮   192", "V2.8 B   ·   384", "V2.9 B   ·   384")


def sheet(title, note, w, h, rows):
    board = Image.new("RGB", (w * 3 + 112, 210 + (h + 60) * rows), BG)
    text(board, 40, 22, title, 36, WARM)
    text(board, 40, 83, note, 21, GRAY)
    for j, name in enumerate(COLS):
        text(board, 40 + (w + 16) * j, 137, name, 24, COOL if j == 2 else WARM)
    return board


def line(board, i, label, trio, box=None):
    scale = 4 if box else 1
    crop = box or (0, 0, 384, 384)
    w, h = crop[2] * scale, crop[3] * scale
    y = 182 + i * (h + 60)
    text(board, 40, y, label, 20, GRAY)
    for j, image in enumerate(trio):
        x = 40 + j * (w + 16)
        a, b = crop[:2]
        im = image.crop((a, b, a + crop[2], b + crop[3])).resize((w, h), 0)
        ImageDraw.Draw(board).rectangle((x, y + 36, x + w - 1, y + 35 + h), PANEL)
        board.paste(im, (x, y + 36), im)


def build(work):
    whole = sheet(
        "桥边初见    /    五姿认狮", "逐行对照同一张 O 原格。A 放大两倍，两版 B 都按实格排入；以眼、笑口和脚线认同一只狮。", 384, 384, 5
    )
    crops = sheet(
        "软绒与缎面    /    同窗看针脚", "每栏取同一窗口。A 放大八倍，B 放大四倍。前五行取自 O，末两行取自本轮桥镜。", 552, 352, 7
    )
    for i, (name, f, label, a, b, loc) in enumerate(poses()):
        prior = previous(a)
        with Image.open(pixel / f"v28/fine/B/{name}.png") as saved:
            assert prior.tobytes() == saved.tobytes()
        # 结心 56 × 32 内逐母格比较最强通道的子粒极差，不拿整体颜色变暗当柔化。
        x, y = [2 * round(v / 2) for v in loc[4:6]]

        def spread(im, x=x, y=y):
            p = np.asarray(im.crop((x - 28, y - 16, x + 28, y + 16))).reshape(16, 2, 28, 2, 4)
            return np.ptp(p, axis=(1, 3)).max(axis=2).mean()

        before, after = spread(prior), spread(b)
        print("结内极差均值", round(before, 2), round(after, 2))
        assert 0 < after < before
        trio = (a.resize((384, 384), 0), prior, b)
        line(whole, i, f"O   /   F{f}     {label}", trio)
        if not i:
            b.save(root / "stand.png")
        x, y = [loc[j : j + 2] for j in (0, 4, 8, 6, 0)][i]
        note = (
            "冠足绒边、额镜斜光与卷金",
            "两翼收褶、菱扣与红被",
            "探掌的金边、腕绒与趾节",
            "尾绒错层与尾箍",
            "闭帘笑眼，两眉间只动额饰",
        )[i]
        left = min(246, int(x) - 69)
        top = min(296, int(y) + (-63, -31, -59, -41, -25)[i])
        line(crops, i, f"O   /   F{f}     {label}     ·     {note}", trio, (left, top, 138, 88))
    for i, (f, label) in enumerate([(112, "试扑    ·    左翼下翻，吊珠与折口分开"), (424, "蹭手    ·    原须梢、颊与笑口不补色")], 5):
        with Image.open(work / f"lion/{f:03d}.png") as a:
            b, _, loc = check(a)
            trio = (a.resize((384, 384), 0), previous(a), b)
        x, y = loc[4:6] if i == 5 else loc[:2]
        box = (int(x) - 67, int(y) - 36, 138, 88) if i == 5 else (int(x) - 94, int(y) + 43, 138, 88)
        line(crops, i, f"桥镜   /   F{f}     {label}", trio, box)
    whole.save(root / "board.png")
    crops.save(root / "detail.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    build(parser.parse_args().work)

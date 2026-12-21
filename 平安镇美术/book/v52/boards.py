"""Print the two model sheets, or extract the motion board from the delivered reel."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
INK = "#552522"
GOLD = "#a0502c"
RED = "#a3211c"
PAPER = "#fbf1df"


def title(h, index, name, sub):
    im = Image.new("RGB", (2800, h), PAPER)
    label(im, 90, 63, "JINXIU     /     05.2      +      " + index, 32, GOLD)
    label(im, 90, 128, name, 76, RED)
    label(im, 2705, 164, sub, 34, INK, "ra")
    ImageDraw.Draw(im).line((92, 260, 2708, 260), GOLD, 3)
    return im


def label(im, x, y, s, n, col=INK, anchor="la"):
    font = ImageFont.truetype("msyhbd.ttc" if n >= 40 else "msyh.ttc", n)
    draw = ImageDraw.Draw(im)
    a, _, c, d = draw.textbbox((x, y), s, font=font, anchor=anchor)
    assert 0 <= a < c < im.width and d < im.height, s
    draw.text((x, y), s, col, font=font, anchor=anchor)


def pic(k):
    version = ROOT.parent / "v51" if k in ("01", "05", "07") else ROOT
    im = Image.open(version / "art" / f"{k}.png")
    assert im.size == (2048, 2048)
    return im.convert("RGB")


def inset(im, p, x, y, w):
    im.paste(
        p.resize((w, round(w * p.height / p.width)), Image.Resampling.LANCZOS), (x, y)
    )


def models(out):
    im = title(2110, "01", "八向 · 看它转过身", "朝向按画面左右标记　 /　 独立设定稿")
    for i, (k, t) in enumerate(
        zip(
            ["front", "reverse", "left", "rearL", "back", "rearR", "03", "01"],
            ["正面", "左斜前", "左侧", "左斜后", "正背", "右斜后", "右侧", "右斜前"],
        )
    ):
        x = 94 + 660 * (i % 4)
        y = 310 + 742 * (i // 4)
        inset(im, pic(k), x, y, 632)
        label(im, x, y + 650, f"0{i + 1}    {t}", 40)
    for i, (a, b) in enumerate(
        [
            ("认脸", "白眉包眼，近眼留主高光。侧面由鼻饰压住远眼。"),
            ("转背", "耳钱沉入颊毛，后脑的毛束分向颈窝两侧。"),
            ("识衣", "领边搭住云肩，腰片压住后摆，火尾从后摆下探出。"),
        ]
    ):
        x = 94 + i * 888
        label(im, x, 1840, a, 44, RED)
        label(im, x, 1920, b, 30)
    im.save(out / "turn.jpg", quality=95, subsampling=0)
    im = title(
        2560,
        "02",
        "穿与脱 · 红绒底下的分量",
        "上排穿戴　 /　 下排卸去披面、腹绣与腕饰，保留头饰",
    )
    for i, (k, t) in enumerate(
        zip(
            ("01", "02", "07", "08"),
            ("肩披搭住前胸", "颊毛压近掌", "侧摆顺髋收起", "腹绣让开腿窝"),
        )
    ):
        x = 94 + 660 * i
        inset(im, pic(k), x, 304, 632)
        label(im, x, 950, k + "    " + t, 39)
        inset(im, pic("off" + k[-1]), x, 1040, 632)
    for i, (k, xy, t, s) in enumerate(
        [
            (
                "01",
                (362, 1170, 1090, 1690),
                "一　前短后长",
                "前端藏在颈绒下，后摆顺胯外覆。",
            ),
            (
                "03",
                (726, 930, 1454, 1450),
                "二　绒边与侧缝",
                "金边顺披面转折，侧片向腹下收。",
            ),
            (
                "08",
                (345, 688, 1073, 1208),
                "三　腹绣与腿根",
                "卷纹只留在衣片，屈腿处留出余量。",
            ),
            (
                "08",
                (250, 266, 978, 786),
                "四　趾垫与腕绒",
                "三趾围住掌心，白绒随腕翻向背侧。",
            ),
        ]
    ):
        x = 94 + 660 * i
        inset(im, pic(k).crop(xy), x, 1760, 632)
        label(im, x, 2250, t, 42, RED)
        label(im, x, 2330, s, 31)
    label(
        im,
        94,
        2468,
        "肩领定位，侧襟接腹片，袖口单独收束。图中关系供造型与动作核对，裁缝纸样和逐针位置未定。",
        31,
        GOLD,
    )
    im.save(out / "wear.jpg", quality=95, subsampling=0)


def keys(out):
    import cv2 as cv

    cap = cv.VideoCapture(str(ROOT / "chase.mp4"))
    im = title(2440, "03", "尾尖跑了 · 动作分解", "追尾预演　 /　 30 fps　 /　 5.4 秒")
    shots = {
        0: "站定",
        18: "眼神先走",
        22: "耳尖回弹",
        31: "转过正面",
        46: "回望",
        61: "尾梢下绕",
        76: "压肩",
        91: "蓄势最低点",
        96: "后趾最后一蹬",
        102: "前掌伸出",
        109: "扑空",
        112: "近前掌落下",
        118: "近后掌跟进",
        129: "愣一下",
        140: "循尾转头",
        161: "侧耳再看",
    }
    i = 0
    for f in range(162):
        ok, frame = cap.read()
        assert ok and frame.shape == (1080, 1920, 3)
        if f not in shots:
            continue
        x, y = 94 + i % 4 * 660, 310 + i // 4 * 488
        inset(im, Image.fromarray(frame[:, :, ::-1]), x, y, 632)
        label(im, x, y + 378, f"F{f:03}     {shots[f]}", 37, RED)
        i += 1
    assert i == 16 and not cap.read()[0]
    cap.release()
    label(
        im,
        94,
        2290,
        "先看眼和尾，再看脚。远前掌先着地，胸口继续下沉，后脚晚一步收进来。",
        38,
        GOLD,
    )
    im.save(out / "keys.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--keys", action="store_true")
    a.add_argument("--out", type=Path, default=ROOT)
    args = a.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    (keys if args.keys else models)(args.out)

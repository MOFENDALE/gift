"""在 v30 下运行 python -m keys.build <临时帧目录> [--check]。"""

import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageDraw, ImageFont

from hand import hand
from model import PAL

from .call import WAVE
from .drawings import BODY, NEAR
from .paint import coat, draw
from .paper import Paper, expose, previous
from .score import acting, expression

ROOT = Path(__file__).resolve().parent
CUES = {
    0: "站",
    21: "听",
    25: "转面",
    30: "随肩",
    39: "凝神",
    49: "压颏",
    56: "探",
    60: "认出",
    68: "蓄势",
    73: "肘起",
    77: "平腕",
    83: "翻掌",
    88: "招",
    99: "小摆",
    110: "回勾",
    114: "展",
    124: "收",
    130: "落",
    143: "停",
    152: "等",
}
FEATURES = [0, 21, 37, 60, 70, 77, 86, 92, 112, 164]
CLOSE = [*range(72, 120), *range(124, 140)]
INK = "#f4d8aa"
JADE = "#83dfcd"
BG = "#162331"


def canvas(height, title, note):
    sheet = Image.new("RGB", (2160, height), BG)
    d = ImageDraw.Draw(sheet)
    d.rectangle((60, 44, 70, 132), fill=JADE)
    d.text((96, 30), title, font=ImageFont.truetype("msyhbd.ttc", 46), fill=INK)
    d.text((98, 100), note, font=ImageFont.truetype("msyh.ttc", 25), fill="#dccbbb")
    return sheet


def grid(sheet, frames, selection, top, cols, pitch, box, scale):
    label = ImageFont.truetype("consola.ttf", 16 if scale == 1 else 22)
    d = ImageDraw.Draw(sheet)
    for j, f in enumerate(selection):
        x = 60 + (j % cols) * pitch[0]
        y = top + j // cols * pitch[1]
        d.rectangle(
            (x, y, x + pitch[0] - 5, y + pitch[1] - 5),
            fill="#334051" if j % 2 else "#384456",
        )
        crop = frames[f].crop(box)
        w, h = crop.size
        pic = crop.resize((w * scale, h * scale), Image.Resampling.NEAREST)
        assert pitch[1] - pic.height - 9 > 26
        sheet.paste(
            pic, (x + (pitch[0] - pic.width) // 2, y + pitch[1] - pic.height - 9), pic
        )
        d.text((x + 7, y + 2), f"F{f:03}", font=label, fill=JADE if f in BODY else INK)


def boards(frames):
    im = canvas(
        3540,
        "阿禾  /  认出我啦！     01    全身曝光",
        "路线 B    ·    上栏 10 个动作取样 ×3        下栏 F000 – 164 全部原粒 1:1        青色帧号为衣身关键稿        30 fps  /  5.5 s",
    )
    grid(im, frames, FEATURES, 164, 5, (408, 534), (69, 78, 197, 244), 3)
    grid(im, frames, range(165), 1250, 15, (136, 204), (69, 80, 197, 244), 1)
    im.save(ROOT / "board.png")
    im = canvas(
        2860,
        "阿禾  /  认出我啦！     02    肩肘到指尖",
        "同窗原格 ×3    ·    上两行 072 – 087 起袖露掌     中四行 088 – 119 两摆、回勾与展指     下两行 124 – 139 收掌回落",
    )
    grid(im, frames, CLOSE, 166, 8, (255, 334), (112, 98, 195, 196), 3)
    im.save(ROOT / "detail.png")


def inspect(im, f):
    assert im.size == (240, 256) and im.mode == "RGBA"
    assert {c for _, c in im.getcolors()} <= set(PAL.values()) | {(0, 0, 0, 0)}
    left, top, right, bottom = im.getbbox()
    assert 69 <= left < right <= 197 and top >= 80 and bottom == 240, (f, im.getbbox())
    if f == 0:
        assert top == 86
    mask = im.getchannel("A")
    assert mask.crop((0, 239, 240, 240)).getbbox() == (103, 0, 117, 1)
    assert mask.crop((122, 234, 240, 235)).getbbox() == (5, 0, 22, 1)
    # 检查实际轮廓，不把孤点抹掉后再算。
    ImageDraw.floodfill(mask, (108, 239), 128)
    assert mask.getextrema()[1] == 128, ("断开", f)
    # 两手下垂时，袖外腕线以下每行与绣袄留两格净空。
    _, sides, hem, design, _ = expose(BODY, f)
    cloth = Paper()
    coat(cloth, sides, hem, design)
    silhouette = cloth.im.getchannel("A")
    for points, key in (
        (expose(NEAR, f), acting(f)[5]),
        (expose(WAVE, f), acting(f)[6]),
    ):
        x, y = points[-2:]
        if y < 164:
            continue
        a = hand(key).getchannel("A")
        for k in range(24):
            span = a.crop((0, k + 24, 48, k + 25)).getbbox()
            if span:
                assert not silhouette.crop(
                    (x - 26 + span[0], y + k, x - 22 + span[2], y + k + 1)
                ).getbbox(), ("手碰裾", f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("output", type=Path)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    start = perf_counter()
    frames = []
    ids = {}
    sig = sha256()
    path = ROOT / "atlas.png"
    csv_path = ROOT / "exposure.csv"
    if args.check:
        atlas = Image.open(path)
        assert atlas.size == (3600, 2816) and atlas.mode == "RGBA"
    else:
        args.output.mkdir(parents=True, exist_ok=True)
        atlas = Image.new("RGBA", (3600, 2816))
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(
        [
            "frame",
            "first_equal",
            "cue",
            "body_key",
            "near_key",
            "wave_key",
            "head_x",
            "head_y",
            "tilt",
            "swing",
            "yaw",
            "mood",
            "gaze",
            "up",
            "blink",
            "screen_left",
            "screen_right",
            "to",
            "mix",
            "near_x",
            "near_y",
            "wave_x",
            "wave_y",
        ]
    )
    for f in range(165):
        im = draw(f)
        frames.append(im)
        raw = im.tobytes()
        sig.update(raw)
        first = ids.setdefault(sha256(raw).digest(), f)
        w.writerow(
            [
                f,
                first,
                previous(CUES, f),
                int(f in BODY),
                int(f in NEAR),
                int(f in WAVE),
                *expose(BODY, f)[0],
                *acting(f),
                *expression(f),
                *expose(NEAR, f)[-2:],
                *expose(WAVE, f)[-2:],
            ]
        )
        x, y = f % 15 * 240, f // 15 * 256
        name = args.output / f"{f:03}.png"
        if args.check:
            inspect(im, f)
            with Image.open(name) as src:
                assert (
                    src.mode == "RGBA" and src.size == im.size and src.tobytes() == raw
                ), f
            assert atlas.crop((x, y, x + 240, y + 256)).tobytes() == raw, f
        else:
            im.save(name)
            atlas.paste(im, (x, y))
    if args.check:
        assert csv_path.read_text(encoding="utf-8") == out.getvalue()
    else:
        atlas.save(path)
        csv_path.write_bytes(out.getvalue().encode("utf-8"))
        boards(frames)
    print(
        len(BODY),
        len(NEAR),
        len(WAVE),
        len(ids),
        sig.hexdigest(),
        round(perf_counter() - start, 2),
    )


if __name__ == "__main__":
    main()

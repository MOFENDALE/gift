"""V3.2 静看。每镜是一条横排视频，单看只换取窗，不另起时钟。"""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "v31"
sys.path.insert(0, str(OLD))
import cut

s = cut.s
# 画幅只随镜头变。同镜三栏均为原场景整数裁窗，A 也从未压缩原画起。
BOX = {
    "walk": (198, 122, 790, 410),
    "wave": (336, 182, 592, 406),
    "touch": (294, 130, 768, 406),
}


def reference(u):
    from invite.ink import layers
    from invite.keys import draw_key
    from step.paint import bake, draw

    ref = u / "ref"
    bake(ref / "step", draw)
    for key in ["invite", "invitePalm"]:
        (ref / key).mkdir(exist_ok=True)
    for f in range(180):
        for name, im in zip(["invite", "invitePalm"], layers(draw_key(f)), strict=True):
            im.save(ref / name / f"{f:03}.png", compress_level=2)


def track(key, f):
    folder = "lion" if key in ("watch", "nuzzle") else key.rstrip("BC")
    r = s.table(ROOT / folder / (key + ".csv"))[f]
    assert int(r["frame"]) == f
    return r


def take(u, shot, version, f, plain, log=None):
    offset = 90 if shot == "wave" else 0
    if version == "A":
        return cut.stage(
            u / "ref", "invite" if shot == "touch" else "step", f + offset, plain, log
        )
    key = "walk" if shot == "walk" else shot + version
    lion = {"walk": "watch", "touch": "nuzzle"}.get(shot)
    palm = "palm" + version if shot == "touch" else None
    return cut.compose(u, f, plain, log, track, key, lion, palm, offset)


def strip(u, shot, order, f, plain, log=None):
    x, y, r, b = BOX[shot]
    result = Image.new("RGB", ((r - x) * len(order), b - y))
    for i, v in enumerate(order):
        measure = [] if shot == "touch" and log is not None else None
        pic = take(u, shot, v, f, plain, measure)
        result.paste(pic.crop(BOX[shot]), (i * (r - x), 0))
        if i:
            result.paste("#162130", (i * (r - x) - 1, 0, i * (r - x) + 1, b - y))
        if measure:
            log.append([v, *measure[0]])
    return result


def board(u):
    sheet = Image.new("RGB", (1836, 2440), "#101926")
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("msyh.ttc", 26)

    def label(x, y, text):
        d.text((x, y), text, fill="#ffdaae", font=font)

    label(
        28,
        18,
        "等它靠近    /    站稳以后，只看一只手。                          V3.2     全身 × 2　手部 × 5",
    )
    for col, name in enumerate(["A   原片", "B   轻动", "C   静看"]):
        label(28 + 600 * col, 75, name)
    for j, (shot, f) in enumerate(
        [
            ("wave", 22),
            ("wave", 44),
            ("wave", 56),
            ("touch", 89),
            ("touch", 111),
            ("touch", 143),
        ]
    ):
        for col, v in enumerate("ABC"):
            x, y = 22 + col * 600, 125 + j * 384
            p = take(u, shot, v, f, True)
            X = 396 if shot == "wave" else 342
            pic = p.crop((X, 207, X + 138, 393)).resize((276, 372), 0)
            sheet.paste(pic, (x, y))
            if shot == "wave":
                data = cut.row("step", f + 90) if v == "A" else track("wave" + v, f)
                wx, wy = int(data["farwristX"]), int(data["farwristY"])
            else:
                wx, wy = 467, 282
            hand = p.crop((wx - 30, wy - 32, wx + 30, wy + 32))
            sheet.paste(hand.resize((300, 320), 0), (x + 280, y))
            label(
                x + 285, y + 323, ("招呼" if shot == "wave" else "触颊") + f"   F{f:03}"
            )
    sheet.save(ROOT / "study.png")


def export(u, name):
    if name == "study":
        return board(u)
    if name == "ref":
        return reference(u)
    if name == "cover":
        take(u, "touch", "B", 119, False).crop(cut.WINDOW).resize((1152, 648), 0).save(
            ROOT / "cover.png"
        )
        return
    shot = name.split("-")[0]
    assert shot in BOX and name in (shot, shot + "-night")
    order = "AB" if shot == "walk" else "ABC"
    log = []
    s.prev.root = ROOT
    s.prev.encode(
        u,
        name,
        90 if shot == "wave" else 180,
        lambda f: strip(u, shot, order, f, shot == name, log),
    )
    if name == "touch":
        baseline = s.table(OLD / "contact.csv")
        assert len(log) == 540 and len(baseline) == 180
        for entry, source in zip(log[::3], baseline, strict=True):
            assert list(map(str, entry)) == ["A", *source.values()], entry
        with (ROOT / "contact.csv").open("w", newline="") as fp:
            w = csv.writer(fp, lineterminator="\n")
            w.writerow(["take", *baseline[0]])
            w.writerows(log)


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(ROOT.parents[2])
    for name in sys.argv[2:]:
        export(work, name)

"""从 v30 运行 python -B -m rig.export <仓库外工作根> [--check]。"""

import argparse
import csv
import itertools
from hashlib import sha256
from io import StringIO
from math import dist
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .board import board
from .draw import SIZE, draw
from .motion import N, sequence

ROOT = Path(__file__).resolve().parent


def measure(p, im, layers):
    f = p["frame"]
    mask = im.getchannel("A")
    assert (
        im.size == SIZE
        and mask.histogram()[0] + mask.histogram()[255] == im.width * im.height
    ), f
    assert mask.getbbox()[3] == 240 and (f or mask.getbbox()[1] == 86), f
    ImageDraw.floodfill(mask, (120, 150), 0)
    assert mask.getbbox() is None, f
    row = {}
    for k, v in p.items():
        if isinstance(v, tuple):
            row[k + "X"], row[k + "Y"] = v
        else:
            row[k] = v
    palm, sleeve, coat, other, cloth, head = [l.getchannel("A") for l in layers]
    blocked = ImageChops.lighter(coat, head).filter(ImageFilter.MaxFilter(5))
    for name, hand, cuff in [("near", other, cloth), ("far", palm, sleeve)]:
        assert not ImageChops.multiply(hand, blocked).getbbox(), (name, f)
        assert cuff.getpixel(p[name + "Wrist"]) and hand.getpixel(p[name + "Wrist"]), (
            name,
            f,
        )
        contact = ImageChops.multiply(hand, cuff).histogram()[255]
        assert contact >= 24, (name, f, contact)
        row[name + "Cover"] = contact
    row["rgba"] = sha256(im.tobytes()).hexdigest()
    return row


def check_motion(frames, rows):
    assert len(frames) == N
    shoes = frames[0].crop((0, 224, 240, 240)).tobytes()
    assert all(im.crop((0, 224, 240, 240)).tobytes() == shoes for im in frames)
    eye = ImageChops.difference(
        frames[20].convert("RGB"), frames[21].convert("RGB")
    ).getbbox()
    assert eye and 115 <= eye[0] < eye[2] <= 141 and 115 <= eye[1] < eye[3] <= 126
    for a, b in itertools.pairwise(rows):
        assert b["frame"] == a["frame"] + 1
        assert (
            dist((a["farWristX"], a["farWristY"]), (b["farWristX"], b["farWristY"])) < 7
        )
        if 74 <= a["frame"] < 87:
            assert b["farWristY"] < a["farWristY"]
        if 90 <= a["frame"] < 120:
            assert a["farElbowY"] - a["farShoulderY"] >= 5


def png(im, path, check):
    if not check:
        im.save(path)
    with Image.open(path) as saved:
        assert (
            saved.mode == im.mode
            and saved.size == im.size
            and saved.tobytes() == im.tobytes()
        ), path


def export(work, check):
    t = perf_counter()
    folder = (work / "rig").resolve()
    if ROOT.parents[3] in folder.parents:
        raise ValueError("逐帧目录必须在仓库外")
    if not check:
        folder.mkdir(exist_ok=True, parents=True)
    atlas = Image.new("RGBA", (15 * SIZE[0], 11 * SIZE[1]))
    frames = []
    rows = []
    digest = sha256()
    for p in sequence():
        im, layers = draw(p)
        f = p["frame"]
        rows.append(measure(p, im, layers))
        frames.append(im)
        atlas.paste(im, ((f % 15) * SIZE[0], (f // 15) * SIZE[1]))
        digest.update(im.tobytes())
    check_motion(frames, rows)
    for f, im in enumerate(frames):
        png(im, folder / f"{f:03}.png", check)
    print(
        f"PNG + checks: {perf_counter() - t:.2f}s / {len({r['rgba'] for r in rows})} distinct / {digest.hexdigest()}"
    )
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    table = ROOT / "exposure.csv"
    if not check:
        table.write_bytes(buf.getvalue().encode())
    assert table.read_text(encoding="utf8") == buf.getvalue()
    png(atlas, ROOT / "atlas.png", check)
    png(board(frames), ROOT / "board.png", check)
    print(
        f"Total: {perf_counter() - t:.2f}s / {len(atlas.getcolors()) - 1} colors + transparent"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--check", action="store_true", help="只读对照全部已有文件")
    options = parser.parse_args()
    export(options.work, options.check)

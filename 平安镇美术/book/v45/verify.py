"""Check the five shared-body films and take the key poses from the decoded master."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from deliver import read, timing
from film import LENGTH, score
from PIL import Image, ImageOps
from score import pose
from sheets import INK, RED, ROOT, font, page, save

KEYS = {
    0: "枕掌",
    35: "耳动",
    52: "抬眼",
    88: "歪头",
    119: "收前掌",
    135: "撑胸",
    145: "后掌换撑",
    164: "髋部抬起",
    184: "站稳",
    210: "起步",
    270: "交替承重",
    344: "放慢脚步",
    375: "末步悬掌",
    382: "前掌落地",
    414: "抬头",
    449: "提腕垂趾",
    457: "翻掌",
    472: "递给你",
    495: "闭眼笑",
    539: "收掌放松",
}


def check(root, write=False):
    assert (ROOT.parent / "v44/exposure.csv").read_text(
        encoding="utf8"
    ) == timing().decode()
    board, pen = page(
        2700,
        "03",
        "向你走来　·　二十个瞬间",
        "从 18 秒正片中取景，按角色轮廓居中放大。判断脚底有没有滑动，请看固定机位的原片。",
    )
    backs, floors = [], []
    for name, count in LENGTH.items():
        margins = []
        for f, im in enumerate(read(root / f"{name}.mp4", count, 1920)):
            x, y, w, h = cv.boundingRect(cv.inRange(im, (0, 0, 0), (175, 165, 255)))
            margins.append(min(x, y, 1920 - x - w, 1080 - y - h))
            assert w > 480 and h > 350 and margins[-1] > 8, (name, f, margins[-1])
            if name == "idle" and f == 0:
                rest = im
            if (name in ("idle", "01", "02") and f == count - 1) or (
                name == "02" and f == 0
            ):
                delta = cv.absdiff(im, rest).mean()
                assert delta < 1, ("idle seam", name, f, delta)
                print(name, f, "rest MAE", round(delta, 3))
            if name != "home":
                continue
            # The V4.4 pose, including all footprint and eye tracks, remains the control.
            p = score(name, f)
            original = pose(f)
            assert all(
                getattr(p, k) == v for k, v in vars(original).items() if k != "breath"
            ), f
            if f <= 50:
                backs.append(475 + np.flatnonzero(im[475:, 451, 1] < 140)[0])
                floors.append(
                    [
                        np.flatnonzero(im[:, k, 1] < 140)[-1]
                        for k in (510, 525, 540, 560, 570, 585, 600, 620)
                    ]
                )
            if f == 139:
                # A dark corner of the untrimmed fur plate once projected behind the hem.
                assert im[667:672, 353:358, 1].min() > 230, "exposed tail base"
            if f == 140:
                assert im[597:600, 717:722, 1].max() < 140, "open chest seam"
            if f in KEYS:
                row, col = divmod(list(KEYS).index(f), 4)
                cx, top = 324 + col * 504, 268 + row * 478
                crop = Image.fromarray(
                    cv.cvtColor(
                        im[y - 8 : y + h + 8, x - 8 : x + w + 8], cv.COLOR_BGR2RGB
                    )
                )
                pic = ImageOps.contain(
                    crop, (486, 393), method=Image.Resampling.LANCZOS
                )
                board.paste(pic, (cx - pic.width // 2, top + (393 - pic.height) // 2))
                pen.text((cx - 12, top + 428), f"F{f:03d}", RED, font(28, True), "rm")
                pen.text((cx + 12, top + 428), KEYS[f], INK, font(28), "lm")
        print(name, count, "minimum dark margin", min(margins))
    assert 530 <= min(backs) < max(backs) <= 555, backs
    assert (
        np.ptp(floors, axis=0).max() <= 1
        and np.min(floors) >= 762
        and np.max(floors) <= 768
    )
    print(
        "Back",
        min(backs),
        max(backs),
        "floor",
        np.min(floors, axis=0),
        np.max(floors, axis=0),
    )
    path = root / "keys.jpg"
    if write:
        save(board, path)
    with Image.open(path) as stored:
        assert stored.size == board.size
        assert cv.absdiff(np.asarray(stored), np.asarray(board)).mean() < 3, (
            "key sheet out of date"
        )


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT, "--keys" in sys.argv)

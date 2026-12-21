"""Contact prints for the review book. F numbers start at zero."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from movie import ROOT, chart, tail
from PIL import Image, ImageDraw

sys.path.append(str(ROOT.parent / "v52"))
from boards import GOLD, PAPER, RED, inset, label, pic


def title(h, no, name, hint):
    im = Image.new("RGB", (2800, h), PAPER)
    label(im, 88, 59, "JINXIU    /    05.3      +      " + no, 32, GOLD)
    label(im, 88, 118, name, 74, RED)
    label(im, 2710, 157, hint, 33, GOLD, "ra")
    ImageDraw.Draw(im).line((90, 248, 2710, 248), GOLD, 3)
    return im


def clips(path, keys, count):
    cap = cv.VideoCapture(str(path))
    assert abs(cap.get(cv.CAP_PROP_FPS) - 30) < 0.01
    result = {}
    for f in range(count):
        ok, im = cap.read()
        assert ok and abs(cap.get(cv.CAP_PROP_POS_MSEC) * 0.03 - f) < 0.05, (path, f)
        if f in keys:
            result[f] = Image.fromarray(im[:, :, ::-1])
    assert not cap.read()[0]
    cap.release()
    return result


def crop(im, box):
    return im.crop(tuple(round(a * im.width / 1280) for a in box))


def tailboard(file):
    pose = [0, 77, 102, 114]
    old = clips(ROOT.parent / "v52/chase.mp4", pose, 162)
    new = clips(file, pose, 162)
    im = title(
        2450,
        "01",
        "从尾根到焰尖",
        "同一段回望与扑空    /    只替换尾巴，保留上一版头身",
    )
    for i, (art, n) in enumerate(
        zip(
            ["01", "04", "05", "06", "07", "08", "back"],
            ["站稳", "回望", "绕到掌前", "腾空", "侧卧", "仰卧", "背面"],
        )
    ):
        x = 90 + i * 376
        inset(im, pic(art), x, 300, 356)
        label(im, x, 680, n, 32)
    label(im, 90, 790, "01    尾根藏在披下，沿骨盆后侧起弧", 42, RED)
    label(im, 1420, 790, "02    焰形毛束沿尾骨生长，尖端迟到", 42, RED)
    label(im, 90, 862, "静稿以轮廓为先。背面见得多，站立时梢向镜头卷，露得少。", 32)
    label(im, 1420, 862, "空间中心线等分 80 段，合长 406。圆点从根到尖等距取样。", 32)
    boxes = [
        (85, 135, 645, 555),
        (125, 289, 685, 709),
        (299, 265, 859, 685),
        (270, 263, 830, 683),
    ]
    for i, (f, box) in enumerate(zip(pose, boxes)):
        x = 90 + i * 660
        label(
            im,
            x,
            962,
            f"F{f:03}    " + ["站立", "蓄势", "扑了个空", "收回"][i],
            39,
            RED,
        )
        for j, frames in enumerate((old, new)):
            inset(im, crop(frames[f], box), x, 1038 + 505 * j, 640)
            label(im, x + 18, 1053 + 505 * j, ["5.2", "5.3"][j], 28, GOLD)
        p = chart.Pose(f)
        q = tail.spine(p)[:, :2]
        xy = [
            (x + (a - box[0]) * 640 / 560, 1543 + (b - box[1]) * 640 / 560)
            for a, b in q
        ]
        d = ImageDraw.Draw(im)
        d.line(xy, "#fff2c4", 3)
        for a, b in xy[::10]:
            d.ellipse((a - 7, b - 7, a + 7, b + 7), "#ffe092", RED, 2)
        label(
            im,
            x,
            2055,
            f"画面投影约 {np.linalg.norm(np.diff(q, axis=0), axis=1).sum():.0f}",
            34,
        )
    label(im, 90, 2190, "看尾巴怎么躲开", 45, RED)
    label(
        im,
        90,
        2280,
        "先扫到身前，尾梢掠过地面。身体扑出时，后足蹬向身后，尾尖已从爪边撤走。落地后尾根先挑起，梢再回卷。",
        36,
    )
    im.save(ROOT / "tail.jpg", quality=95, subsampling=0)


def measure():
    projection = []
    for f in range(162):
        p = chart.Pose(f)
        q = tail.spine(p)
        steps = np.diff(q, axis=0)
        assert np.allclose(np.linalg.norm(steps, axis=1), 406 / 80)
        assert np.allclose(q[0, :2] - p.hip, [-29, 22])
        projection.append(np.linalg.norm(steps[:, :2], axis=1).sum())
        ink = np.zeros((720, 1280, 3), np.uint8)
        tail.brush(ink, p)
        mask = np.uint8(ink[:, :, 0] > 55)
        assert cv.connectedComponents(mask)[0] == 2, f
        y, x = np.where(mask)
        assert x.min() > 32 and y.max() < 705 and y.min() > 15, f
    assert max(abs(np.diff(projection))) < 24
    print("projected length min/max", min(projection), max(projection))


if __name__ == "__main__":
    measure()
    tailboard(Path(sys.argv[1]))

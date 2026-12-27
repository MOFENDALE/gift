"""Verify gestures, contact and decoded frames, or compare two film folders."""

import argparse
from copy import copy
from pathlib import Path

import av
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import draw  # isort: skip
import silk as tail
from atelier60 import IDS, LIB, ROOT, V58, read
from rest58 import resting

FILMS = draw.ROOT / "films"
PROBES = {
    "red": ("金绣", (32, 47, 63), (39, 66, 82)),
    "black": ("玄雷", (22, 44, 56), (37, 72, 85)),
    "gold": ("曜阳", (43, 55, 66), (37, 55, 85)),
    "white": ("霜雪", (26, 62, 90), (47, 85, 98)),
    "jade": ("青岚", (31, 37, 50), (53, 73, 84)),
    "pink": ("桃夭", (21, 49, 74), (23, 70, 98)),
}


def check_eyes():
    import doze
    import knead
    import scent

    # 同姿禁用染瞳，直接拿原稿中高亮的睫、绒、眼白当参照。
    for pose, draw_base in (
        (doze.sequence()[94], doze.master),
        (scent.sequence()[44], doze.master),
        (knead.sequence()[65], knead.base),
    ):
        raw = draw_base(pose)
        x, y = np.rint(pose.face[:2] * 0.75).astype(int)
        window = np.s_[y - 70 : y + 70, x - 125 : x + 125, :3]
        pale = raw[window][:, :, 2] >= 108
        off = copy(pose)
        off.lid = 1
        for lion in ("black", "white"):
            ref = draw.paint(raw.copy(), off, lion, "doze")
            old = draw.paint(raw.copy(), pose, lion, "doze")
            new = draw.tint(raw.copy(), pose, lion, "doze", draw.paint)
            affected = np.any(cv.absdiff(ref[window], old[window]) > 12, axis=2)
            assert (affected & pale).sum() > 30
            assert np.array_equal(ref[window][pale], new[window][pale])
            assert np.count_nonzero(cv.absdiff(ref[window], new[window]) > 12) > 30
            assert np.array_equal(raw[:, :, 3], new[:, :, 3])


def check_flow():
    check_eyes()
    assert Path(__file__).with_name("data.js").read_text("utf8") == draw.metadata(FILMS)
    base = resting("stand")
    refs = [
        draw.original_layer(np.full((720, 1280, 3), c, np.uint8), base)
        for c in (0, 255)
    ]
    for lion in IDS:
        for name in draw.TAKES:
            seq = draw.sequence(lion, name)
            for p in (seq[0], seq[-1]):
                assert p.flow_gain == 0 and p.hem == base.hem and p.wag == base.wag
                assert np.array_equal(p.fan, base.fan)
                for bg, ref in zip((0, 255), refs):
                    img = draw.layer(np.full_like(ref, bg), p)
                    assert np.array_equal(img, ref), (lion, name, bg, "stand")
            # Use identical head, tail and feet to isolate the new torso.
            middle = seq[len(seq) // 2]
            assert middle.flow_gain == 1
            a = tail.bind(draw.original_layer)(
                np.zeros((360, 640, 3), np.uint8), middle
            )
            b = draw.layer(np.zeros_like(a), middle)
            assert not np.array_equal(a, b), (lion, name, "missing torso motion")
            spine = np.stack([tail.spine(p) for p in seq])
            lengths = np.linalg.norm(np.diff(spine, axis=1), axis=2)
            assert np.allclose(lengths, tail.LENGTH / len(tail.T))
            tip = spine[:, -1, :2] - spine[:, 0, :2]
            travel = np.ptp(tip[:, 1])
            step = np.linalg.norm(np.diff(tip, axis=0), axis=1).max()
            # 回应时先松尾再卷梢。旧版只挑 20–49 个工作像素。
            assert 116 < travel < 225 and step < 19, (lion, name, travel, step)
            print(lion, name, "tip rise / max step", round(travel, 2), round(step, 2))


def verify(lion, name, films):
    path = films / lion / (name + ".webm")
    n = draw.TAKES[name][lion]["n"]
    with av.open(path) as source:
        s = source.streams.video[0]
        assert len(source.streams) == 1 and s.name == "vp9" and s.average_rate == 30
        assert [j for j, p in enumerate(source.demux(s)) if p.is_keyframe] == list(
            range(0, n, 15)
        )
    poses = draw.sequence(lion, name)
    stance = poses[0]
    prev = None
    planted = {}
    suspended = []
    count = contacts = 0
    errs = []
    for i, image in enumerate(read(path)):
        assert abs(30 * image.time - i) < 0.016 and (image.width, image.height) == (
            960,
            540,
        )
        rgba = image.to_ndarray(format="rgba")
        assert not np.array_equal(prev, rgba), (path, i, "duplicate")
        prev = rgba
        alpha = rgba[:, :, 3]
        assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) < 5, (
            path,
            i,
            "clipped",
        )
        p = poses[i]
        support = {}
        for j, (xy, lift) in enumerate(p.feet):
            if lift == 0:
                assert xy[1] == p.ground[j]
                if j in planted:
                    assert np.array_equal(xy, planted[j]), (path, i, j, "sliding")
                support[j] = xy
            else:
                assert 0 < lift <= 1 and xy[1] < p.ground[j], (path, i, j, lift, xy)
        if not support:
            suspended.append(i)
        contacts += len(support)
        planted = support
        if i in (0, n - 1):
            for attr in ("hip", "chest", "face", "root", "fan"):
                assert np.array_equal(getattr(p, attr), getattr(stance, attr))
            assert all(
                np.array_equal(support[j], xy) for j, (xy, _) in enumerate(stance.feet)
            )
        if i in (0, n - 1, *PROBES[lion][1 if name == "tap" else 2]):
            original = draw.frame(lion, name, i)
            ink = original[:, :, 3] > 224
            assert ink.sum() > 85_000
            diff = cv.absdiff(alpha, original[:, :, 3])
            assert diff.mean() < 1
            # 跟着尾绣取样，垂尾低过髋线时也要核对毛边。
            x, y = np.rint(tail.spine(p)[61, :2] * 0.75).astype(int)
            assert 68 <= x <= 892 and 68 <= y <= 472
            plume = diff[y - 68 : y + 68, x - 68 : x + 68].mean()
            assert plume < 3, (path, i, "plume", plume)
            err = cv.absdiff(rgba[ink, :3], original[ink, :3]).mean()
            assert err < 10, (path, i, err)
            errs.append(err)
        count += 1
    assert count == n and len(errs) == 5
    flights = {"tap": range(34, 42), "gift": range(70, 78)}
    assert suspended == (list(flights[name]) if lion == "jade" else [])
    print(
        lion,
        name,
        n,
        "contacts",
        contacts,
        "max RGB error",
        round(max(errs), 3),
        flush=True,
    )
    return count, contacts


def paper(image):
    top = Image.fromarray(image.to_ndarray(format="rgba"))
    base = Image.new("RGB", top.size, "#f9ead3")
    base.paste(top, (0, 0), top)
    return base


def pairs(lion, name, font, films, before):
    old = (before or ROOT / "films") / lion / (name + ".webm")
    if before is None and lion == "red":
        old = V58 / LIB[name]["src"]
    earlier = read(old)
    title = draw.TAKES[name][lion]["title"]
    word = "点按" if name == "tap" else "收礼"
    for i, now in enumerate(read(films / lion / old.name)):
        page = Image.new("RGB", (1920, 600), "#f2dec1")
        pen = ImageDraw.Draw(page)
        a = next(earlier, None)
        if before:
            assert a is not None and a.time == now.time, (lion, name, i)
        if a is not None:
            left = paper(a)
        old_frame = f"F{i:03d}" if a is not None else "末姿停留"
        page.paste(left, (0, 60))
        page.paste(paper(now), (960, 60))
        pen.line((960, 0, 960, 600), fill="#c6a981")
        pen.text(
            (35, 11),
            f"{'原稿' if before else 'V6.0'}     {PROBES[lion][0]}  ·  {word}      {old_frame}",
            font=font,
            fill="#624431",
        )
        pen.text(
            (995, 11), f"V6.1     {title}      F{i:03d}", font=font, fill="#8e3022"
        )
        yield av.VideoFrame.from_image(page)
    assert next(earlier, None) is None


def compare(out, films, before):
    font = ImageFont.truetype("msyh.ttc", 25)
    with av.open(out, "w") as mux:
        stream = mux.add_stream("libx264", rate=30)
        stream.cctx.width, stream.cctx.height = 1920, 600
        stream.cctx.pix_fmt = "yuv420p"
        stream.cctx.thread_count = 1
        stream.cctx.options = {"crf": "17", "preset": "veryfast"}
        for lion in IDS:
            for name in draw.TAKES:
                for image in pairs(lion, name, font, films, before):
                    mux.mux(stream.encode(image))
        mux.mux(stream.encode())
    with av.open(out) as src:
        src.streams.video[0].cctx.thread_count = 1
        assert sum(1 for _ in src.decode(video=0)) == 1308
    print(out, "1308 frames", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--films", type=Path, default=FILMS)
    parser.add_argument("--before", type=Path, help="earlier V6.1 root for --compare")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--compare", type=Path, metavar="FILE.mp4")
    mode.add_argument(
        "--motion", action="store_true", help="check poses before encoding"
    )
    args = parser.parse_args()
    if args.before and not args.compare:
        parser.error("--before requires --compare")
    if args.compare:
        compare(args.compare, args.films, args.before)
    else:
        check_flow()
        if args.motion:
            raise SystemExit
        total = np.sum(
            [verify(lion, name, args.films) for lion in IDS for name in draw.TAKES],
            axis=0,
        )
        assert total[0] == 1308
        print("frames, contacts:", *total)

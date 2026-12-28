"""同尺角度稿、同姿双笔对照、旧片逐格还原和成片检查。默认只检查，不出图。"""

import argparse
import sys
from functools import lru_cache
from pathlib import Path

import av
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BOOK = ROOT.parent
sys.path.insert(1, str(ROOT))
import shoot  # isort: skip
import costume, drive, front61, head58, head62, steps  # isort: skip
from atelier60 import read  # isort: skip

PAPER = (255, 247, 228)
INK = "#572319"
RED = "#a82e1d"
GOLD = "#cb9956"
FOOT = "#885437"
TEST = (35, 36, 39, 40, 42, 43, 44, 45, 46)


@lru_cache
def font(n, face="simkai.ttf"):
    return ImageFont.truetype("C:/Windows/Fonts/" + face, n)


def sheet(size, title, note, subtitle, tag):
    w, h = size
    paper = Image.new("RGB", size, PAPER)
    line = ImageDraw.Draw(paper)
    unit = w / 3200

    def tab(x, y, t, pt, fill=INK, anchor="lm"):
        line.text(
            (round(x * unit), round(y * unit)),
            t,
            fill,
            font(round(pt * unit)),
            anchor=anchor,
        )

    def rule(y, lo=75, hi=3125):
        line.line(
            (round(lo * unit), round(y * unit), round(hi * unit), round(y * unit)),
            GOLD,
            max(1, round(2 * unit)),
        )

    tab(74, 116, title, 99)
    tab(691, 126, note, 48, FOOT)
    tab(3119, 117, tag, 46, RED, "rm")
    rule(211)
    rule(h / unit - 103)
    tab(80, h / unit - 51, subtitle, 38, FOOT)
    tab(3122, h / unit - 51, "平安镇    /    V6.2", 36, RED, "rm")
    return paper


def save(im, folder, name):
    file = folder / (name + ".jpg")
    im.save(file, quality=97, subsampling=0, optimize=True)
    with Image.open(file) as check:
        check.load()
        assert check.size == im.size and check.mode == "RGB"
    print(file.name, im.size, file.stat().st_size, flush=True)


def portrait(p, fn=head62.draw, z=2, mirror=False):
    # 复用画笔的 1280 坐标，只把头心移到正中。不从小片取样放大。
    p = drive.deepcopy(p)
    p.face[:2] = [640, 360]
    rgb = np.full((720 * z, 1280 * z, 3), PAPER, np.uint8)
    fn(rgb, p)
    window = rgb[80 * z : 640 * z, 360 * z : 920 * z]
    assert np.all(window[[0, -1]] == PAPER) and np.all(window[:, [0, -1]] == PAPER), (
        p.face
    )
    return Image.fromarray(cv.flip(window, 1) if mirror else window.copy())


def study(w):
    p = drive.pose("right", 0)
    p.face[2:] = [w, 0, 0, 0, 0.91]
    p.ear = p.lid = 0
    p.yaw = w
    return p


def angles(folder, left=False):
    degrees = (0, 15, 30, 45, 60, 75, 90, 135, 180)
    note = "从正面向左转至背面" if left else "从正面向右转至背面"
    page = sheet(
        (3648, 4020),
        "金绣转面",
        note,
        "同一头心与比例    /    双眼平视，耳部自然，收起佩饰",
        "原画设定    01",
    )
    line = ImageDraw.Draw(page)
    for i, angle in enumerate(degrees):
        x = 608 + 1216 * (i % 3)
        y = 254 + 1200 * (i // 3)
        p = study(angle / 45)
        if left and angle <= 45:
            p.face[2] *= -1
        page.paste(portrait(p, mirror=left and angle > 45), (x - 560, y))
        line.text((x, y + 1132), f"{angle}°", RED, font(57, "msyh.ttc"), "mm")
        for sign in (-1, 1):
            line.line((x + sign * 109, y + 1132, x + sign * 206, y + 1132), GOLD, 2)
    save(page, folder, "angles-left" if left else "angles")


def both(i, z=2):
    p = steps.pose("turn", i)
    # 本窗覆盖斜前至纯侧。这段在 stage 中统一以正角度画好再镜向。
    assert p.sign == -1 and p.face[2] > 1
    return [portrait(p, draw, z, mirror=True) for draw in (head58.face, head62.draw)]


def comparison(folder):
    page = sheet(
        (3360, 4096),
        "金绣转面",
        "同姿双笔    上为 V5.8，下为 V6.2",
        "两行都取 V6.2 转左的动作、视线和倾角，头心固定。请沿列检查同一格。",
        "局部对照    02",
    )
    line = ImageDraw.Draw(page)
    for j, i in enumerate((35, 36, 39, 40, 44, 45)):
        x = 560 + 1120 * (j % 3)
        y = 248 + 1850 * (j // 3)
        line.text((x, y + 47), f"F{i:03}", RED, font(48, "msyh.ttc"), "mm")
        for k, im in enumerate(both(i)):
            page.paste(im.crop((56, 61, 1064, 916)), (x - 504, y + 104 + k * 868))
    save(page, folder, "turn")


def on_paper(raw):
    a = raw[:, :, 3:] / np.float32(255)
    return np.uint8(
        raw[:, :, :3] * a + (1 - a) * np.array([251, 235, 209], dtype="f") + 0.5
    )


def decode(path, focus):
    seen = {}
    for f, frame in enumerate(read(path)):
        assert abs(frame.pts * frame.time_base * 30 - f) < 0.03
        if f in focus:
            seen[f] = frame.to_ndarray(format="rgba")
    assert f + 1 == 69 and sorted(seen) == list(focus)
    return seen


def old_gold(folder):
    # V6.0 以已解码的金绣为底，保留 V5.8 自身编码误差，隔离第二次编码的影响。
    indices = range(32, 44)
    old = decode(BOOK / "v58/mobile/turn.webm", indices)
    film = decode(BOOK / "v60/films/gold/turn.webm", indices)
    board = sheet(
        (3200, 2880),
        "曜阳转左",
        "左为上色后送编稿，右为原片实解",
        "V6.0 实片    /    两窗都从 V5.8 金绣透明片起算。按原片像素截取，二倍显示。",
        "编码复核    03",
    )
    labels = ImageDraw.Draw(board)
    for j, f in enumerate(indices):
        p = drive.pose("turn", f)
        pre = costume.paint(old[f].copy(), p, "gold", "turn")
        x, y = np.rint(
            ((p.face[:2] - [640, 360]) * p.scale + [640 + p.dx, 360 + p.dy]) * 0.75
        ).astype(int)

        def crop(raw, x=x, y=y):
            return on_paper(cv.flip(raw, 1)[y - 174 : y + 189, x - 181 : x + 195])

        a, b = crop(pre), crop(film[f])
        delta = cv.absdiff(a, b)
        print(
            "gold",
            f,
            round(delta.mean(), 4),
            round((delta.max(axis=2) > 32).mean(), 5),
            flush=True,
        )
        col = 40 + 1040 * (j % 3)
        row = 221 + 635 * (j // 3)
        labels.text((col + 520, row + 35), f"F{f:03}", RED, font(38, "msyh.ttc"), "mm")
        for k, rgb in enumerate((a, b)):
            win = Image.fromarray(cv.flip(rgb[53:332, 119:368], 1))
            board.paste(
                win.resize((498, 558), Image.Resampling.NEAREST),
                (col + 12 + 518 * k, row + 66),
            )
    save(board, folder, "gold")


def verify():
    # 只扫新头笔会收到负角的四段；若步谱改变，需重新核对补帧范围。
    windows = {}
    for key in steps.LEFT:
        at = [
            i
            for i in range(steps.clips[key][0])
            if 0.5 < steps.pose(key, i).face[2] <= 1
        ]
        if at:
            windows[key] = at
    assert windows == {
        "turn": list(range(19, 27)),
        "square": list(range(24, 31)),
        "halt": list(range(29, 36)),
        "glanceL": list(range(24, 40)),
    }, windows
    for w, eps in ((1, 1e-5), (1.4, 1e-5), (2, -1e-5)):
        for lid in (0, 1):
            p = study(w)
            p.lid = lid
            old = np.asarray(portrait(p, head58.face, z=1))
            current = np.asarray(portrait(p, z=1))
            # 鬃毛和下颌换稿，近眼和眉根应仍取原稿。45° 必须整张不变。
            delta = cv.absdiff(old, current)
            assert delta[161:300, 244:402].max() <= 5
            if w == 1:
                assert not delta.any()
            elif w == 2:
                assert (delta[190:370, :128].max(2) > 40).sum() > 5000
            p.face[2] += eps
            diff = cv.absdiff(current, np.asarray(portrait(p, z=1)))
            assert (diff.max(axis=2) > 40).sum() < 30, (w, lid)
    # 角尖、角箍及部分额绣。镜向侧稿在 45° 处接手。
    p = study(-1)
    target = np.asarray(portrait(study(1.00001), z=1, mirror=True))
    for fn in (front61.draw, head62.draw):
        delta = cv.absdiff(target, np.asarray(portrait(p, fn, z=1)))[25:154, 205:353]
        print(
            "crest",
            fn.__module__,
            round(delta.mean(), 3),
            (delta.max(axis=2) > 40).sum(),
        )
    assert delta.mean() < 3
    print("endpoints / left crest / step ranges OK", flush=True)


def film_check():
    # 先画同一份金绣母稿，复用产品上色顺序，取实解头部和暖纸同窗。
    for key, cast in (("turn", ("red", "gold", "white")), ("right", ("red",))):
        seq = shoot.poses(key)
        pose_ids = range(32, 48) if key == "turn" else TEST
        masters = {i: shoot.actor(seq[i]) for i in pose_ids}
        for lion in cast:
            focus = TEST if lion == "red" else pose_ids
            path = ROOT / "films" / lion / (key + ".webm")
            film = decode(path, focus)
            errors = []
            for i in focus:
                p = seq[i]
                x, y = np.rint(
                    (p.face[:2] - [640, 360]) * [0.75 * p.sign, 0.75] + [480, 270]
                ).astype(int)
                win = np.s_[y - 194 : y + 187, x - 203 : x + 203]
                a = on_paper(shoot.dress(masters[i], p, lion, key)[win])
                b = on_paper(film[i][win])
                diff = cv.absdiff(a, b)
                errors.append((diff.mean(), (diff.max(axis=2) > 32).mean()))
                assert errors[-1][0] < 6 and errors[-1][1] < 0.055, (
                    path,
                    i,
                    errors[-1],
                )
            print(
                lion,
                key,
                len(focus),
                np.round(np.min(errors, axis=0), 5),
                np.round(np.max(errors, axis=0), 5),
                flush=True,
            )


def movie(target):
    # 两窗按同一格同时呈现。慢放只用于观察笔触。
    frames = []
    for i in range(18, 49):
        if i < 27:
            p = steps.pose("turn", i)
            p.face[2:5] *= -1
            pair = portrait(p, front61.draw, 1), portrait(p, z=1)
        else:
            pair = both(i, z=1)
        frames.append(np.hstack([np.asarray(im) for im in pair]))
    target.parent.mkdir(parents=True, exist_ok=True)
    with av.open(str(target), "w") as out:
        video = out.add_stream("libx264", rate=30)
        video.cctx.width, video.cctx.height = 1120, 624
        video.cctx.pix_fmt = "yuv420p"
        video.cctx.thread_count = 1
        video.cctx.options = {
            "crf": "14",
            "x264-params": "threads=1:lookahead_threads=1",
        }
        for n, speed in ((1, "原速"), (2, "半速"), (4, "四分之一速")):
            for i, a in enumerate(frames, start=18):
                board = Image.new("RGB", (1120, 624), PAPER)
                board.paste(Image.fromarray(a), (0, 64))
                pen = ImageDraw.Draw(board)
                pen.text(
                    (26, 32), "左冠修前" if i < 27 else "V5.8 画笔", INK, font(28), "lm"
                )
                pen.text(
                    (560, 32), f"{speed}    F{i:03}", RED, font(24, "msyh.ttc"), "mm"
                )
                pen.text((1094, 32), "V6.2 画笔", INK, font(28), "rm")
                pen.line((560, 70, 560, 607), GOLD, 1)
                for _ in range(n):
                    for packet in video.encode(av.VideoFrame.from_image(board)):
                        out.mux(packet)
        for packet in video.encode():
            out.mux(packet)
    with av.open(str(target)) as check:
        check.streams.video[0].cctx.thread_count = 1
        assert sum(1 for _ in check.decode(video=0)) == len(frames) * 7
    print(target, len(frames) * 7, "frames decoded", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--boards", type=Path, help="另出四幅高清板的目录")
    cli.add_argument("--compare", type=Path, help="同谱左转对照片 MP4")
    cli.add_argument(
        "--films", action="store_true", help="解码当前金绣左右、曜阳及霜雪左转"
    )
    args = cli.parse_args()
    cv.setNumThreads(1)
    verify()
    if args.boards:
        args.boards.mkdir(parents=True, exist_ok=True)
        angles(args.boards)
        angles(args.boards, left=True)
        comparison(args.boards)
        old_gold(args.boards)
    if args.compare:
        movie(args.compare)
    if args.films:
        film_check()

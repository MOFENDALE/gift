"""从同一套 V5.4 表演取眼部局部，左边复用 V5.3 笔法。"""

import sys
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import produce  # isort: skip
import face53

import eyes

# 名称，标题，首帧，末帧（含），固定裁窗左上角。保留追尾的头部下沉。
CUTS = [
    ("idle", "常眨", 36, 55, 742, 130),
    ("tap", "歪头", 47, 66, 742, 130),
    ("pet", "轻抚", 3, 82, 742, 130),
    ("chase", "扑空", 106, 125, 1155, 190),
    ("gift", "致谢", 80, 109, 742, 130),
]


@lru_cache
def title(name):
    page = Image.new("RGB", (1920, 1080), produce.PAPER)
    d = ImageDraw.Draw(page)
    bold = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 46)
    small = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 34)
    for x, t in [(480, "V5.3   原眉睫"), (1440, "V5.4   新眉睫")]:
        d.text((x, 78), t, anchor="mm", font=bold, fill="#661b18")
    d.line((960, 146, 960, 930), fill="#d5b58e", width=2)
    d.text((62, 1003), name, anchor="lm", font=bold, fill="#8f2119")
    d.text(
        (1860, 1003), "同姿对照    /    半速", anchor="rm", font=small, fill="#775449"
    )
    return np.asarray(page)


def pair(item):
    (name, label, _, _, x, y), f = item
    p = produce.pose(name, f)
    out = title(label).copy()
    for x0, render in ((32, face53.face), (992, eyes.face)):
        image = np.full((1080, 1920, 3), produce.PAPER, np.uint8)
        render(image, p)
        out[146:930, x0 : x0 + 896] = cv.resize(
            image[y : y + 560, x : x + 640], (896, 784), interpolation=cv.INTER_CUBIC
        )
    cv.putText(
        out,
        f"F{f:03}",
        (205, 1018),
        cv.FONT_HERSHEY_SIMPLEX,
        1.34,
        (120, 72, 52),
        2,
        cv.LINE_AA,
    )
    if p.lid <= 0:
        assert np.array_equal(out[146:930, 32:928], out[146:930, 992:1888])
    return out


def encode():
    frames = [(cut, f) for cut in CUTS for f in range(cut[2], cut[3] + 1)]
    pipe = produce.encoder(ROOT / "eyes.mp4")
    try:
        for image in produce.stream(pair, frames):
            for _ in range(2):
                pipe.stdin.write(image)
    finally:
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("FFmpeg 编码失败")
    print("frames", 2 * len(frames))


def check():
    from concurrent.futures import ThreadPoolExecutor
    from hashlib import sha256

    def draw(p, render=eyes.face):
        img = np.full((1080, 1920, 3), produce.PAPER, np.uint8)
        render(img, p)
        return sha256(img).digest()

    for f in [0, 30, 33, 52, 93, 96, 115, 139, 144]:
        p = produce.pose("chase", f)
        p.lid = 0
        assert draw(p) == draw(p, face53.face), f
    assert draw(produce.pose("pet", 24)) == draw(produce.pose("pet", 60))

    # 同一头姿和视线混画四种表情。每次调用返回后再画旧笔，检出跨任务串色。
    def sample(mood):
        p = produce.pose("idle", 44)
        p.mood = mood
        p.lid = 1
        a = draw(p)
        assert a != draw(p, face53.face)
        p.face[4:6] = [-1, 1]
        assert a == draw(p)
        return a

    ref = {m: sample(m) for m in eyes.CLOSE}
    assert len(set(ref.values())) == 4
    jobs = list(ref) * 3
    with ThreadPoolExecutor(max_workers=3) as pool:
        assert list(pool.map(sample, jobs)) == [ref[m] for m in jobs]

    # 近眼长睫伸到眶外，检查最初漏掉的两笔。
    for mode in ref:
        for lid in (0.5, 1):
            patch = eyes.feather(0, lid, mode)
            ink = (patch[:, :32, 0] < 130) & (patch[:, :32, 3] > 0.95)
            assert ink.sum() > 100, (mode, lid, ink.sum())

    video = cv.VideoCapture(str(ROOT / "eyes.mp4"))
    assert video.get(cv.CAP_PROP_FPS) == 30
    i = 0
    err = []
    for cut in CUTS:
        _, _, start, end, _, _ = cut
        for f in range(start, end + 1):
            for repeat in range(2):
                ok, img = video.read()
                assert ok and img.shape == (1080, 1920, 3), i
                i += 1
                if repeat == 0 and f in (start, (start + end) // 2, end):
                    delta = cv.absdiff(
                        cv.cvtColor(img, cv.COLOR_BGR2RGB), pair((cut, f))
                    )
                    for x in (32, 992):
                        err.append(delta[146:930, x : x + 896].mean())
    assert not video.read()[0]
    video.release()
    assert max(err) < 9, max(err)
    print(f"3 workers, 4 moods; {i} frames, {len(err)} windows; max MAE {max(err):.3f}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif not sys.argv[1:]:
        encode()
    else:
        raise SystemExit("compare.py [--check]")

"""侧耳候萤。六套衣绣只用一次黑白底，30 fps，站起站收。"""

import argparse
import json
from pathlib import Path
from types import FunctionType

import av
import cv2 as cv
import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline

import draw  # isort: skip
import eyes
import face53
import rest58
import silk
from acting import ROOT, track
from art.pen import Pen
from atelier60 import IDS, read
from chart import key
from drive import ease
from encode import encode

N = 180
TITLE = "侧耳候萤"

# fmt: off
# 耳先动，眼跟过去，胸口稍后才迎上。萤落鼻尖时两次嗅探，一浅一深。
EAR = ((0,0),(2,-3),(5,18),(9,3),(13,11),(21,3),(34,6),(45,-3),(52,4),
       (58,-2),(64,2),(68,-10),(73,7),(79,1),(93,7),(103,2),(110,-2),
       (115,14),(121,3),(132,-3),(141,8),(149,2),(155,11),(162,-2),(172,3),(179,0))
HEAD = ((0,698,301,0,.91),(7,698,301,0,.91),(12,701,299,-1,.68),
        (20,720,279,-7,.31),(25,724,281,-6,.28),(33,740,293,1,.22),
        (42,727,311,8,.10),(47,712,315,6,.07),(53,710,313,6,.07),
        (57,716,308,4,.09),(60,713,310,4,.07),(64,727,304,2,.16),
        (71,686,288,-6,.46),(78,689,306,1,.23),(86,694,317,9,.14),
        (99,687,288,8,.18),(104,692,287,7,.21),(110,683,294,5,.13),
        (115,691,299,6,.15),(122,719,290,-2,.48),(131,751,294,-5,.67),
        (141,755,280,-9,.77),(149,748,282,-8,.68),(155,740,279,-7,.65),
        (160,731,285,-6,.65),(168,700,311,1,.82),(175,695,300,0,.94),(179,698,301,0,.91))
# hip, chest, pressure, hem offset
BODY = ((0,403,433,651,445,.08,0),(10,402,431,651,442,.06,-3),
        (24,409,436,664,431,.12,2),(33,416,435,673,442,.18,3),
        (48,408,438,659,449,.27,1),(56,406,436,658,446,.17,-2),
        (66,413,437,673,442,.19,1),(76,388,447,635,451,.47,5),
        (86,390,444,642,441,.30,0),(100,405,435,661,435,.14,-3),
        (108,401,438,651,440,.24,1),(114,398,437,650,442,.26,2),
        (124,410,438,671,438,.17,-1),(134,415,439,679,454,.57,4),
        (145,414,434,675,432,.11,-3),(156,411,437,669,434,.15,-2),
        (169,401,439,649,452,.29,4),(176,402,432,649,444,.07,0),(179,403,433,651,445,.08,0))
# V58 分层腕。先收肘，垂趾到抬腕中段；真正的试探短得多，随后趾先折。
PAW = ((81,651,643,0,611,536,0,0),(85,642,625,3,595,523,.22,.33),
       (90,666,579,10,571,502,.75,.68),(94,743,535,38,586,505,.97,.77),
       (101,878,481,93,649,507,1,.18),(104,887,473,102,660,511,1,.12),
       (110,808,506,67,613,514,1,.68),(114,839,495,82,628,516,1,.42),
       (118,802,510,55,611,512,1,.8),(124,690,554,20,564,515,.87,.74),
       (129,650,617,5,602,534,.30,.32),(132,651,643,0,611,536,0,0))
# 飞入、贴鼻、偷近爪尖、转身上升。中段按头部坐标修正。
FLIGHT = np.array([
    (15,996,130),(23,957,174),(29,971,222),(34,955,297),(39,901,332),
    (45,804,329),(52,788,323),(60,790,317),(65,831,313),(73,918,350),
    (81,958,424),(87,942,458),(95,913,433),(101,925,423),(107,912,448),
    (112,890,443),(116,917,409),(124,980,354),(130,995,259),
    (137,975,196),(143,968,136),(150,992,89),(155,1000,61)])
FLY = CubicSpline(FLIGHT[:,0], FLIGHT[:,1:])
# fmt: on


def pose(f):
    p = rest58.resting("stand")
    p.flow_gain = ease(min(f, N - 1 - f) / 12)
    p.far = p.ear
    if not p.flow_gain:
        return p
    p.face[[0, 1, 3, 6]] = key(f, *HEAD)
    hx, hy, cx, cy, p.load, hem = key(f, *BODY)
    p.hip[:] = hx, hy
    p.root[:] = hx - 25, hy - 12
    p.chest[:] = cx, cy
    p.hem += hem
    p.ear = key(f, *EAR)[0]
    p.far = key(f - 3, *EAR)[0] * 0.72 * ease((179 - f) / 7)
    p.lid = key(
        f,
        (0, 0),
        (66, 0),
        (70, 1),
        (71, 1),
        (75, 0),
        (160, 0),
        (165, 1),
        (168, 1),
        (174, 0),
    )[0]
    if 81 < f < 132:
        x, y, r, ex, ey, p.wipe, p.curl = key(f, *PAW)
        p.arc = np.deg2rad(r)
        p.elbow = np.array([ex, ey])
        p.feet[3] = (np.array([x + 10 * (1 - p.wipe), y]), p.wipe)
    # 按颅面反转到双眼本地坐标。近嗅时远瞳不跟近瞳一道向外滑。
    a = np.deg2rad(p.face[3])
    rotation = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    cling = ease((f - 41) / 7) * ease((69 - f) / 7)
    tip = p.face[:2] + rotation @ [68, -6]
    p.bug = FLY(np.clip(f, 15, 155)) * (1 - cling) + tip * cling
    dx, dy = rotation.T @ (p.bug - p.face[:2])
    strength = ease((f - 7) / 5) * ease((167 - f) / 8)
    gx = 0.93 * np.tanh((dx + 58) / 144)
    gy = np.tanh((dy + 26) / 87) * (1.22 if dy < -26 else 0.75)
    p.face[4:6] = strength * np.array([gx, gy])
    p.focus = strength * np.array([np.tanh((dx - 130) / 120), np.tanh((dy + 33) / 84)])
    return p


def listen_head(img, p):
    if not p.flow_gain:
        return rest58.head(img, p)

    def tips(w, accents):
        grid = face53.projection(w, accents).copy()
        y, x = np.ogrid[: grid.shape[0], : grid.shape[1]]
        rise = (p.far - p.ear) * ease((201 - y * 7) / 104) * ease((x * 7 - 559) / 65)
        grid[..., 0] += rise * (475 - x * 7) / 205
        grid[..., 1] += rise
        return grid

    def focus(n, x, y, lid):
        # 半睑仍用 V54 睫毛，远眼在同一张原画上单独换瞳向。
        if lid:
            tex = eyes.expression(n, x, y, lid)
            far = eyes.expression(n, *p.focus, lid)
            cut = face53.EYES[1][0] * 2
            tex[:, cut:] = far[:, cut:]
            return tex
        tex = face53.paint.portrait(n).copy()
        face53.eye(tex, 0, x, y, 0)
        face53.eye(tex, 1, *p.focus, 0)
        return tex

    painter = FunctionType(
        face53.face.__code__, dict(vars(face53), projection=tips, expression=focus)
    )
    token = eyes._mode.set("blink")
    try:
        painter(img, p)
    finally:
        eyes._mode.reset(token)


groom = FunctionType(rest58.groom.__code__, dict(vars(rest58), head=listen_head))
layer = silk.bind(
    FunctionType(
        draw.layer.__code__,
        dict(draw.layer.__globals__, head=listen_head, groom=groom),
        argdefs=draw.layer.__defaults__,
    )
)
paint = silk.bind(draw.paint)
pink = silk.bind(draw.paint_pink)


def sequence():
    poses = [pose(f) for f in range(N)]
    draw.girth61.prepare("red", poses, 1)
    silk.prepare("red", "listen", poses)
    return poses


def base(p):
    dark, light = (layer(np.full((720, 1280, 3), b, np.uint8), p) for b in (0, 255))
    return draw.produce.composite(dark, light)[1]


def firefly(f, p):
    """两翼不同相，脚尖停在鼻头时收翅。小腹的暖光只照亮身侧。"""
    fade = ease((f - 15) / 8) * ease((155 - f) / 10)
    if not fade:
        return None
    x, y = p.bug * 0.75
    l, t = round(x) - 42, round(y) - 42
    rest = ease((f - 46) / 6) * ease((65 - f) / 5)
    turn = 1 - 2 * ease((f - 108) / 10)
    flap = f * 1.56 + 0.72 * np.sin(f / 5)
    light = 0.5 + 0.5 * np.sin(f * 0.26 + 0.35 * np.sin(f / 2))
    slant = key(
        f,
        (16, -28),
        (30, -54),
        (41, 7),
        (52, -6),
        (63, 6),
        (78, -29),
        (93, 17),
        (109, -5),
        (122, -27),
        (132, -55),
        (141, -27),
        (155, -64),
    )[0]
    v, u = np.ogrid[:252, :252]
    tube = np.deg2rad(slant)
    r2 = (u - (x - l) * 3 - 18 * turn * np.cos(tube)) ** 2 + (
        v - (y - t) * 3 - 18 * turn * np.sin(tube)
    ) ** 2
    image = Image.new("RGBA", (252, 252), "#FFB928")
    image.putalpha(
        Image.fromarray(
            np.uint8((87 + 81 * light) * np.exp(-r2 / (1290 + 900 * light)))
        )
    )
    q = Pen(image).at((x - l) * 3, (y - t) * 3, 2.6 + 0.28 * rest, slant)
    ink = "663023"
    for i in (1, -1):
        wing = (0.71 + 0.23 * np.sin(flap + i * 0.6)) * (1 - rest)
        wing += (0.56 + 0.06 * np.cos(f * 0.52 + i)) * rest
        w = q.at(-3 * turn, -4, 1, turn * (34 * rest + 17) + i * 37, wing)
        w.path(
            "M0 0 C-13 -8 -9 -25 -1 -25 C8 -26 12 -8 0 0Z",
            (-4, -16, 17, 21, "FFFFFF", "A4F8EC", "4BC8BD"),
            1.85,
            "36595B",
            0.96,
        )
        w.line("M0 -2 Q-3 -13 0 -21", "FFFFFF", 1.8)
    q.oval(
        7 * turn, 0, 11, 9.5, (2, -3, 13, 15, "FFFFE0", "FFEF54", "EB6821"), 2, "9D4B19"
    )
    q.oval(8 * turn, -2, 5, 4, "FFFDE7", alpha=0.44 + 0.55 * light)
    q.oval(-1 * turn, 0, 5.5, 8.6, "AE4920", 1.4, ink)
    q.oval(
        -9 * turn, 0, 8, 7.6, (-3, -4, 13, 12, "AC5F32", "522728", "331B31"), 1.6, ink
    )
    q.oval(-12 * turn, -2.5, 2.2, 2.2, "FFF9C6")
    q.at(-9 * turn, -5, turn, 0, 1).line(
        "M-3 0 Q-5 -10 -11 -9 M0 0 Q-2 -9 0 -12", ink, 2
    )
    q.at(-4 * turn, 4, turn, 0, 0.55 + 0.4 * rest).line(
        "M-2 0 L-4 7 L-7 7 M2 0 L4 7 L1 8", ink, 1.7
    )
    img = image.resize((84, 84), Image.Resampling.LANCZOS)
    img.putalpha(img.getchannel("A").point(lambda a: a * fade))
    return l, t, img


def dress(lion, p, actor, bug):
    rgba = actor.copy()
    if lion != "red":
        painter = pink if lion == "pink" else paint
        draw.tint(rgba, p, lion, "wash" if p.wipe else "tap", painter)
        shadow = actor[405:, :, 3] < 160
        rgba[405:][shadow] = actor[405:][shadow]
    if bug:
        l, t, img = bug
        area = rgba[t : t + 84, l : l + 84]
        area[:] = Image.alpha_composite(Image.fromarray(area), img)
    return rgba


def metadata(poses):
    entry = {
        "n": N,
        "title": TITLE,
        "from": "stand",
        "to": "stand",
        "track": [track(p) for p in poses],
    }
    js = json.dumps(entry, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return f"for (const id of {json.dumps(IDS)}) window.Daily61[id].listen={js};\n"


def check_pose(poses):
    stand = rest58.resting("stand")
    supports = 0
    for f, p in enumerate(poses):
        for j, (xy, h) in enumerate(p.feet):
            if j == 3 and 81 < f < 132:
                assert 0 < h <= 1 and xy[1] < p.ground[j]
            else:
                assert h == 0 and np.array_equal(xy, stand.feet[j][0]), (f, j)
                supports += 1
        assert len(track(p)[4]) == 3
    assert supports == 670
    assert poses[5].ear > 15 and not np.any(poses[5].face[4:6])
    assert poses[12].face[5] < -0.7
    assert poses[54].focus[0] < 0 < poses[54].face[4]
    assert poses[104].feet[3][0][0] > poses[110].feet[3][0][0] + 60
    assert poses[142].face[5] < -0.65
    for bg in (0, 255):
        ref = rest58.layer(np.full((720, 1280, 3), bg, np.uint8), stand)
        for p in (poses[0], poses[-1]):
            assert track(p) == track(stand)
            assert np.array_equal(layer(np.full_like(ref, bg), p), ref)
    print("180 poses, 670 contacts, two joins on black / white", flush=True)


def verify(path, original):
    with av.open(path) as src:
        stream = src.streams.video[0]
        assert (
            len(src.streams) == 1 and stream.name == "vp9" and stream.average_rate == 30
        )
        assert [
            f for f, pkt in enumerate(src.demux(stream)) if pkt.is_keyframe
        ] == list(range(0, N, 15))
    prev = None
    errs = []
    count = 0
    for f, img in enumerate(read(path)):
        assert abs(img.time * 30 - f) < 0.016
        pixels = img.to_ndarray(format="rgba")
        assert pixels.shape == (540, 960, 4)
        alpha = pixels[:, :, 3]
        assert max(alpha[[0, -1]].max(), alpha[:, [0, -1]].max()) < 5, (path, f, "edge")
        assert not np.array_equal(pixels, prev), (path, f, "duplicate")
        prev = pixels
        if f in original:
            ref = original[f]
            ink = ref[:, :, 3] > 224
            err = cv.absdiff(pixels[ink, :3], ref[ink, :3]).mean()
            assert err < 10 and cv.absdiff(alpha, ref[:, :, 3]).mean() < 1, (
                path,
                f,
                err,
            )
            errs.append(err)
        count += 1
    assert count == N and len(errs) == len(original)
    print(path.parent.name, count, "max RGB mean", round(max(errs), 3), flush=True)


def run(out):
    poses = sequence()
    check_pose(poses)
    marks = (0, 21, 54, 70, 104, 132, 142, N - 1)
    # 单进程内只存一份原画。逐格无损压缩，逐狮单独编码，不落帧。
    pool = {}
    for f in range(N) if out else marks:
        source = base(poses[f])
        ok, buf = cv.imencode(".png", source, [cv.IMWRITE_PNG_COMPRESSION, 1])
        assert ok
        pool[f] = buf, firefly(f, poses[f])

    def frame(lion, f):
        buf, bug = pool[f]
        return dress(lion, poses[f], cv.imdecode(buf, cv.IMREAD_UNCHANGED), bug)

    for lion in IDS:
        path = (out or ROOT / "films") / lion / "listen.webm"
        refs = {f: frame(lion, f) for f in marks}
        assert np.array_equal(refs[0], refs[N - 1])
        if out:
            encode(
                path, (frame(lion, f) for f in range(N)), 17 if lion == "jade" else 23
            )
        verify(path, refs)
    if out:
        (out / "listen.js").write_text(metadata(poses), encoding="utf8", newline="\n")
    else:
        assert Path(__file__).with_suffix(".js").read_text("utf8") == metadata(poses)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="库外复建目录，省略时复核正式六片")
    args = parser.parse_args()
    if args.out and args.out.resolve().is_relative_to(ROOT.parents[2]):
        parser.error("请先向库外工作目录导出。")
    run(args.out)

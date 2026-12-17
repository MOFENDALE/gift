"""V3.0 同机位试镜。只读 V2.9 的景、狮、足谱、合成与编码工具。"""

import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "v29"))
import shoot as s

sys.path.pop(0)
from reference.board import text

# 盲场固定次序，单看只改变取景，不开第二个媒体时钟。
ORDER = ("cels", "rig", "keys")
FOOT = (336, 404)
CROP = (260, 140, 836, 464)


def cast(bg, p, x, y):
    box = p.getbbox()
    assert box
    part = p.crop(box)
    xy = (x - 120 + box[0], y - 240 + box[1])
    light = part.convert("RGB")
    s.tint(light, 504 - xy[0], 326 - xy[1], 164, 100, (10, 4, 0))
    bg.paste(
        light.resize((2 * part.width, 2 * part.height), 0),
        tuple(2 * i for i in xy),
        part.getchannel("A").resize((2 * part.width, 2 * part.height), 0),
    )


def stand(bg, x, y):
    for dx, dy in [(-12, 0), (12, -5)]:
        s.spot(bg, 2 * (x + dx + 2), 2 * (y + dy), 21)


def crop(bg):
    return bg.crop(tuple(2 * i for i in CROP))


def designs(u):
    out = Image.new("RGB", (1776, 1420), "#182339")
    text(out, 28, 16, "回灯渡    /    同一盏灯下的阿禾", 36)
    text(out, 1080, 27, "上   原格  1:1       下   轮廓与衣褶  3:1", 24, "#92cbbd")
    for j, (k, label) in enumerate(
        zip("ABC", ["短袄与斜襟", "圆髻与团花", "长裙与披肩"])
    ):
        left = 12 + 588 * j
        text(out, left + 12, 91, f"{k}    {label}", 24)
        bg = s.scene(u, 179, empty=True)
        stand(bg, 418, 404)
        with Image.open(ROOT / f"model/{k}.png") as p:
            cast(bg, p, 418, 404)
            out.paste(crop(bg).resize((576, 324), 0), (left, 140))
            pose = p.crop((45, 69, 195, 249))
            fg = Image.new("RGB", pose.size, "#384054")
            fg.paste(pose, mask=pose)
            out.paste(fg.resize((450, 540), 0), (left, 492))
            mask = pose.getchannel("A")
            sil = Image.new("RGB", pose.size, "#d8b894")
            sil.paste("#161628", (0, 0, *pose.size), mask)
            out.paste(sil.crop((18, 0, 134, 180)), (left + 454, 492))
            out.paste(fg.crop((18, 0, 134, 180)), (left + 454, 676))
            out.paste(
                pose.crop((28, 16, 122, 76)).resize((564, 360), 0),
                (left, 1042),
                pose.getchannel("A").crop((28, 16, 122, 76)).resize((564, 360), 0),
            )
    out.save(ROOT / "fitting.png")


def trials(u, f, plain=False):
    w, h = (480, 512) if plain else (1152, 648)
    strip = Image.new("RGB", (3 * w, h), "#30374c")
    if not plain:
        bg = s.scene(u, f, empty=True)
        stand(bg, *FOOT)
    for j, key in enumerate(ORDER):
        p = s.load(u / key, f)
        assert p.size == (240, 256) and p.mode == "RGBA"
        if plain:
            a = s.neutral(p)
            a = a.resize((480, 512), 0)
        else:
            a = bg.copy()
            cast(a, p, *FOOT)
            a = crop(a)
        strip.paste(a, (j * w, 0))
    return strip


def defects(u, f):
    # 身体原粒，固定世界取窗。逐帧移动窗口反而会隐藏头部的反跳。
    window = (70, 88, 630, 448)
    out = Image.new("RGB", (1120, 396), "#172338")
    for j, post in enumerate(["Old", ""]):
        g = s.load(u / "grip", f) if f < 308 else Image.new("RGBA", (960, 540))
        for name in ("mom", "kid"):
            g.alpha_composite(s.load(u / (name + post), f))
        out.paste(s.neutral(g.crop(window)), (560 * j, 36))
        text(
            out,
            20 + 560 * j,
            4,
            ("V2.9    原稿" if not j else "V3.0    技术修复") + f"        F{f:03}",
            18,
        )
    return out


def mother(u, f):
    bg = s.scene(u, f, empty=True)
    p = s.load(u / "adult", f)
    assert p.size == (480, 270)
    r = s.table(ROOT / "adult/adult.csv")[f]
    for foot in ("far", "near"):
        s.spot(
            bg,
            2 * (int(r[foot + "X"]) + 117),
            2 * (int(r[foot + "Y"]) + 140),
            30,
            int(r[foot + "Lift"]),
        )
    bg.paste(
        p.resize((960, 540), 0), (228, 278), p.getchannel("A").resize((960, 540), 0)
    )
    # 娘的视线落点。孩子在画面右侧听见招呼才抬眼，不和成人同时摆手。
    from model import head
    from model.figure import arm, coat, leg

    child = Image.new("RGBA", (240, 256))
    leg(child, "A", 132, 234, 2, True, True)
    leg(child, "A", 108, 239, 3, False, False)
    arm(child, "A", 136, 140, True, "rest")
    coat(child, 4, -1)
    arm(child, "A", 105, 139, False, "rest")
    look = min(3, max(0, (f - 35) // 4))
    lid = {32: 1, 33: 3, 34: 3, 35: 2, 104: 2, 105: 3, 106: 1}.get(f, 0)
    child.alpha_composite(
        head(
            "A",
            4 + look,
            "rest" if f < 36 else "curious" if f < 90 else "warm",
            2 if f >= 28 else 0,
            min(look, 2),
            lid,
            0,
            -look,
        ),
        (56, 64),
    )
    for x, y in ((503, 416), (479, 411)):
        s.spot(bg, x * 2, y * 2, 20)
    cast(bg, child.transpose(Image.Transpose.FLIP_LEFT_RIGHT), 491, 416)
    return bg


def chime(u, name, n):
    # 两下远铃。短片与正片同声点；不借用外部录音。
    t = np.arange(n * 1600) / 48000
    sound = np.zeros_like(t)
    for when, hz, gain in [(0.65, 1255, 0.09), (0.78, 1674, 0.048)]:
        dt = np.maximum(0, t - when)
        for r, vol, decay in [(1, 1, 4), (2.73, 0.34, 9), (4.16, 0.11, 12)]:
            sound += (
                gain
                * vol
                * np.sin(2 * np.pi * hz * r * dt)
                * np.exp(-dt * decay)
                * np.minimum(1, dt * 270)
            )
    with wave.open(str(u / "bell.wav"), "wb") as stream:
        stream.setparams((1, 2, 48000, 0, "NONE", "NONE"))
        stream.writeframes(np.int16(sound * 32767).tobytes())
    subprocess.run(
        [
            s.prev.ff,
            "-v",
            "error",
            "-y",
            "-i",
            u / (name + ".mp4"),
            "-i",
            u / "bell.wav",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            ROOT / "film" / (name + ".mp4"),
        ],
        check=True,
    )


def render(u, name):
    if name == "design":
        return designs(u)
    if name == "play":
        from play import shot

        n, draw = 510, lambda f: shot(u, f)
    else:
        n, draw = {
            "tests": (165, lambda f: trials(u, f)),
            "plain": (165, lambda f: trials(u, f, True)),
            "delta": (510, lambda f: defects(u, f)),
            "fixed": (510, lambda f: s.scene(u, f)),
            "mother": (150, lambda f: mother(u, f)),
        }[name]
    s.prev.root = ROOT
    s.prev.encode(u, name, n, draw, 2 if name == "delta" else 1)
    if name in ("tests", "play"):
        chime(u, name, n)


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    assert work.is_dir() and not work.is_relative_to(ROOT.parents[2])
    for key in sys.argv[2:]:
        render(work, key)

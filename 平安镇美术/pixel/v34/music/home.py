"""《灯回家》原创声画谱。30 fps 零基；NumPy + 带 libmp3lame 的 FFmpeg。"""

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

SR, FPS = 48000, 30
STEP = SR // FPS
N = 480 * STEP
OUT = Path(__file__).with_name("home.mp3")
EAR, LOW, LEAP, LAND, SHAKE1, SHAKE2, BOW, RISE, LIGHT, HOME = (
    210,
    240,
    260,
    282,
    296,
    306,
    328,
    351,
    402,
    420,
)


def sin(cycles):
    return np.sin(2 * np.pi * cycles)


def clock(seconds):
    return np.arange(round(seconds * SR)) / SR


def db(x):
    return 20 * np.log10(max(x, 1e-12))


def rms(x):
    return np.mean(x * x) ** 0.5


# 延续 hd/music 的短窗标定、独立随机种子和等功率声像；时间统一改为画格。
class Bus:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.lr = np.zeros((N, 2))
        self.send = np.zeros(N)

    def air(self, t, hz, width=0.8):
        f = np.fft.rfftfreq(len(t), 1 / SR)
        band = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / hz) / width) ** 2)
        x = np.fft.irfft(np.fft.rfft(self.rng.normal(size=len(t))) * band, n=len(t))
        return x / rms(x)

    def add(self, frame, x, level, pan=0, wet=0.24, onset=0.002):
        start = round(frame * STEP)
        assert 0 <= start < N and abs(pan) <= 1
        t = clock(len(x) / SR)
        x = x * np.minimum(t / onset, 1) * np.minimum(t[::-1] / 0.012, 1)
        w = min(SR // 40, len(x))
        energy = np.cumsum(np.r_[0, x * x])
        x *= 10 ** (level / 20) / np.sqrt((energy[w:] - energy[:-w]).max() / w)
        x = x[: N - start]
        self.lr[start : start + len(x)] += x[:, None] * np.sqrt([1 - pan, 1 + pan])
        self.send[start : start + len(x)] += wet * x

    def finish(self, life):
        # 早期反射错开，亮部比低频先收。尾声最后约 300 ms 淡出。
        t = clock(life * 6)
        n = 1 << (N + len(t) - 2).bit_length()
        source = np.fft.rfft(self.send, n)
        for ch, taps in enumerate(((0.022, 0.056, 0.115), (0.031, 0.069, 0.097))):
            ir = self.air(t, 810, 1.32) + self.air(t, 2860) * np.exp(-t / 0.11)
            ir *= np.exp(-t / life) * np.clip((t - 0.026) / 0.055, 0, 1)
            ir *= 0.55 / np.linalg.norm(ir)
            for dt, gain in zip(taps, (0.47, 0.31, 0.19)):
                ir[round(dt * SR)] += gain
            self.lr[:, ch] += np.fft.irfft(source * np.fft.rfft(ir, n), n)[:N]
        end = np.linspace(0, 1, round(0.315 * SR))
        self.lr[-len(end) :] *= np.cos(end * np.pi / 2)[:, None] ** 2
        return self.lr


def hz(key):
    step = {"D": -7, "E": -5, "F": -3, "A": 0, "B": 2}[key[0]]  # F 写作升 F
    return 440 * 2 ** (int(key[1]) - 4 + step / 12)


def silk(b):
    def pick(frame, key, level=-24, decay=0.35, slide=0):
        t = clock(decay * 5)
        p = hz(key) * (t + 0.0006 * (1 - np.exp(-t / 0.038)))
        # 按弦小滑音；两根弦略错调，高次谐波退得更快。
        p += hz(key) * slide * 0.028 * np.logaddexp(0, (t - 0.092) / 0.028)
        x = (sin(p) + 0.38 * sin(p * 1.0037 + 0.08)) * np.exp(-t / decay)
        for ratio, mag, tail in [
            (2.001, 0.67, 0.68),
            (3.005, 0.43, 0.5),
            (4.013, 0.23, 0.36),
            (5.023, 0.17, 0.24),
            (7.056, 0.11, 0.18),
        ]:
            x += mag * sin(p * ratio + 0.11 * ratio) * np.exp(-t / (decay * tail))
        x += (
            0.22 * sin(212 * t) + 0.25 * sin(366 * t) + 0.2 * b.air(t, 2120)
        ) * np.exp(-t / 0.016)
        b.add(frame, x, level, -0.24 if key[1] == "3" else 0.28, 0.41, 0.003)

    def flute(frame, key, frames, level, grace=0):
        t = clock(frames / FPS)
        # 竹管音：指孔过音、气头、延迟揉音、少量膜噪。
        f = hz(key) * (
            1 + grace * np.exp(-((t / 0.039) ** 2)) - 0.021 * np.exp(-t / 0.032)
        )
        p = f.cumsum() / SR + 0.042 * sin(5.38 * t) * np.minimum(t / 0.25, 1)
        body = (
            sin(p)
            + 0.35 * sin(2 * p + 0.17)
            + 0.16 * sin(3 * p)
            + 0.088 * sin(4 * p + 0.12)
            + 0.046 * sin(5 * p)
        )
        breath = b.air(t, 2250, 0.93) * (
            0.041 + 0.11 * np.exp(-t / 0.048) + 0.027 * sin(2 * p)
        )
        shape = (
            np.minimum(1, t / 0.046)
            * np.minimum(1, t[::-1] / min(0.13, 0.39 * frames / FPS)) ** 0.77
        )
        b.add(
            frame,
            (body + breath) * shape * (1 + 0.042 * sin(t * 5.2)),
            level,
            -0.16,
            0.46,
        )

    # D 宫，5→1→2→3。夜景先给半句，走街才把四音连起来。
    for note in [
        (2, "D3", -24, 0.75),
        (3.6, "A3", -26, 0.65),
        (6, "A4", -22, 0.47),
        (21, "D5", -22, 0.48),
        (28.5, "E5", -26, 0.35),
        (36, "B3", -25, 0.52),
        (51, "F4", -26, 0.49),
        (66, "A3", -25, 0.48),
        (73.5, "E4", -27, 0.32),
        (81, "A4", -24, 0.28),
        (87, "B4", -27, 0.17, 0.064),
    ]:
        pick(*note)
    flute(34.5, "F5", 15, -23, -0.11)
    flute(48, "E5", 22, -24)
    for f, root, answer in [
        (90, "D3", "A3"),
        (120, "B3", "F4"),
        (150, "E3", "B3"),
        (180, "A3", "E4"),
    ]:
        pick(f, root, -23, 0.43)
        pick(f + 14.7, answer, -26, 0.27)
        pick(f + 22.5, "A4" if f != 180 else "E5", -29, 0.19)
    for note in [
        (90, "A4", 9, -23),
        (97.5, "D5", 15, -21, -0.08),
        (111, "E5", 9, -23),
        (119, "F5", 18, -21, -0.105),
        (136, "E5", 8, -23),
        (143, "D5", 8, -22),
        (150, "B4", 16, -22, 0.085),
        (164, "A4", 18, -22),
        (181, "E5", 17, -23, -0.1),
    ]:
        flute(*note)
    pick(194, "D5", -23, 0.31)
    # 锣鼓主奏，腾空留白，只挑几根上行弦。
    for f, key in [(EAR, "D3"), (LOW, "A3"), (LAND, "D3"), (BOW, "D3"), (RISE, "A3")]:
        pick(f, key, -25, 0.42)
    for i, key in enumerate(["D4", "F4", "A4", "D5", "E5", "F5", "A5"]):
        pick(LEAP - 1 + 1.58 * i, key, -29 + i * 0.8, 0.185)
    for f, key in [
        (315, "A4"),
        (319, "F4"),
        (323, "E4"),
        (328, "D4"),
        (351, "D4"),
        (356, "A4"),
        (362, "B4"),
    ]:
        pick(f, key, -25, 0.285)
    # 探头时收掉鼓，留一根悬着的五度。灯先响，家人镜才答完。
    pick(373, "A3", -27, 0.48)
    pick(378, "D4", -26, 0.38)
    pick(383, "A4", -28, 0.24)
    pick(LIGHT, "D3", -25, 0.73)
    pick(407, "A3", -26, 0.65)
    pick(412, "D4", -23, 0.41)
    for note in [
        (413, "A4", 9, -23),
        (HOME, "D5", 9, -21, -0.11),
        (427.5, "E5", 8, -22),
        (434, "F5", 12, -21, -0.1),
        (445, "E5", 7, -23),
        (451, "D5", 23, -21, 0.08),
    ]:
        flute(*note)
    for note in [
        (HOME, "B3", -25, 0.44),
        (435, "A3", -24, 0.48),
        (442, "E4", -26, 0.33),
        (450, "D3", -22, 0.58),
        (451.6, "A3", -24, 0.51),
        (453, "F4", -25, 0.43),
        (455, "A4", -24, 0.43),
        (458, "D5", -25, 0.36),
    ]:
        pick(*note)
    return b.finish(0.32)


def drums(b):
    def hit(f, level, high=False):
        t = clock(0.64)
        pitch = (151 if high else 96) * b.rng.uniform(0.977, 1.023)
        p = pitch * t + 1.34 * (1 - np.exp(-t / 0.026))
        body = (sin(p) + 0.56 * sin(1.58 * p + 0.1) + 0.3 * sin(2.12 * p)) * np.exp(
            -t / (0.069 if high else 0.118)
        )
        attack = (
            0.35 * b.air(t, 980) + 0.24 * sin(712 * t) + 0.17 * b.air(t, 2270)
        ) * np.exp(-t / 0.019)
        b.add(f, body + attack, level, 0.16 if high else -0.075, 0.26, 0.0012)

    def gong(f, level):
        t = clock(1.65)
        p = t + 0.0052 * (1 - np.exp(-t / 0.14))
        x = sum(
            g * sin(p * h + 0.06 * sin(7 * t)) * np.exp(-t / d)
            for h, g, d in [
                (224, 0.64, 0.52),
                (340, 1, 0.45),
                (346, 0.55, 0.45),
                (532, 0.66, 0.34),
                (843, 0.49, 0.26),
                (1226, 0.41, 0.23),
                (2130, 0.14, 0.132),
            ]
        )
        b.add(
            f, x + 0.66 * b.air(t, 1120) * np.exp(-t / 0.031), level, -0.22, 0.36, 0.004
        )

    def clang(f, level, life):
        t = clock(5 * life)
        x = b.air(t, 4300, 0.69) + 0.42 * b.air(t, 1750, 0.52)
        for h in [1863, 2091, 2466, 2618, 4323, 5710]:
            x += 0.29 * sin(h * t + 0.12 * sin(31 * t))
        b.add(f, x * np.exp(-t / life), level, 0.27, 0.32, 0.001)

    hit(90, -27)
    hit(150, -28)
    for f, v in [
        (EAR, -18),
        (225, -20),
        (232, -22),
        (LOW, -18),
        (LEAP, -17),
        (LAND, -16),
        (LAND + 5, -20),
        (SHAKE1, -20),
        (SHAKE2, -20),
        (318, -22),
        (BOW, -18),
        (RISE, -20),
        (HOME, -24),
        (450, -23),
    ]:
        hit(f, v)
    for f, v in [
        (215, -25),
        (218, -22),
        (229, -25),
        (235, -23),
        (244, -24),
        (248, -23),
        (251, -22),
        (254, -21),
        (256, -23),
        (258, -21),
        (290, -22),
        (301, -23),
        (314, -23),
        (321, -23),
        (324, -22),
        (342, -24),
        (346, -23),
    ]:
        hit(f, v, True)
    for f, v in [(EAR + 0.35, -24), (LAND + 0.4, -22), (BOW + 0.2, -23), (RISE, -26)]:
        gong(f, v)
    for f, v, d in [
        (EAR, -27, 0.16),
        (225, -29, 0.094),
        (LOW, -27, 0.106),
        (LEAP, -25, 0.12),
        (LAND, -24, 0.218),
        (SHAKE1, -26, 0.12),
        (SHAKE2, -26, 0.14),
        (BOW, -25, 0.19),
        (RISE, -28, 0.116),
    ]:
        clang(f, v, d)
    return b.finish(0.205)


def foley(b):
    def rustle(f, duration, hz, level, pan):
        t = clock(duration)
        b.add(f, b.air(t, hz) * np.sin(np.pi * t / duration) ** 1.44, level, pan, 0.18)

    def foot(f, level, pan):
        t = clock(0.24)
        x = (
            sin(147 * t + 0.52 * (1 - np.exp(-t / 0.015)))
            + 0.34 * sin(292 * t)
            + 0.42 * b.air(t, 537)
        ) * np.exp(-t / 0.043)
        b.add(f, x, level, pan, 0.16)
        rustle(f + 0.21, 0.129, 2360, level - 8, pan)

    def bell(f, key, level, pan, life):
        t = clock(life * 5)
        x = sum(
            a * sin(hz(key) * t * r) * np.exp(-t / (life * d))
            for r, a, d in [
                (1, 1, 1),
                (1.004, 0.46, 0.83),
                (2.013, 0.51, 0.7),
                (2.73, 0.32, 0.44),
                (4.18, 0.21, 0.23),
            ]
        )
        b.add(
            f, x + 0.23 * b.air(t, 3650) * np.exp(-t / 0.009), level, pan, 0.47, 0.0018
        )

    # 河岸细浪、滴水，进街后渐远。
    for f, p, d in [(0, -0.44, 2.8), (25, 0.41, 3.15), (88, -0.21, 2.72)]:
        rustle(f, d, 552, -37, p)
        rustle(f + 1, d * 0.81, 2780, -43, p)
    for f in [9, 12, 15.5, 39, 40, 53, 62, 64, 66, 77, 82, 91]:
        t = clock(0.14)
        x = sin(b.rng.uniform(443, 1030) * (t + 2.6 * t * t)) * np.exp(-t / 0.028)
        b.add(f, x, b.rng.uniform(-41, -34), b.rng.uniform(-0.59, 0.1), 0.34)
    # 对位 ../lion/score.cjs steps 四行的 off。后掌先到，前掌更实，末两步收轻。
    fore = [107, 121, 135, 149, 163, 177, 191, 204]
    hind = [101, 115, 129, 143, 157, 171, 185, 197]
    for i, (back, front) in enumerate(zip(hind, fore, strict=True)):
        pan = 0.27 - 0.051 * i
        foot(back, -32 if i < 7 else -35, pan + 0.05)
        foot(front, [-28, -26, -28, -25, -28, -26, -29, -30][i], pan - 0.06)
    for f, p in [(112, 0.19), (139, 0.12), (166, 0.01), (194, -0.08)]:
        bell(f, "A5", -31, p, 0.137)
        bell(f + 1.63, "D6", -35, p - 0.07, 0.094)
    rustle(LOW - 8, 0.35, 1140, -31, 0.07)
    foot(LEAP, -24, -0.2)
    rustle(LEAP - 3, 0.48, 1175, -25, -0.2)
    rustle(LEAP + 5, 0.45, 1830, -29, 0.24)
    bell(LEAP + 6, "D6", -27, 0.23, 0.215)
    foot(LAND, -20, 0.08)
    foot(LAND + 2, -24, -0.08)
    foot(LAND + 4, -26, 0.18)
    foot(LAND + 5, -23, 0.08)
    # 拜前踏稳、挪近灯面、探掌回来和末镜收脚。
    for f, level in [(323, -28), (378, -30), (420, -27), (435, -32), (445, -33)]:
        foot(f, level, -0.05)
    for f, p in [(SHAKE1, -0.33), (SHAKE2, 0.33), (RISE, 0.08)]:
        rustle(f - 3, 0.178, 1630, -29, p)
        bell(f, "A5", -24, p, 0.16)
        bell(f + 1.47, "D6", -30, p, 0.102)
    rustle(322, 0.36, 1080, -30, -0.08)
    # 狮须扫过纸，灯芯噗响，清脆三点从灯心向外散开。
    rustle(374, 0.43, 1885, -32, 0.16)
    rustle(391, 0.248, 1280, -35, 0.1)
    t = clock(0.35)
    fire = (
        b.air(t, 1040) + 0.6 * b.air(t, 3430) + 1.6 * sin(322 * t - 261 * t * t)
    ) * np.exp(-t / 0.054)
    b.add(LIGHT, fire, -25, 0.04, 0.17, 0.001)
    bell(LIGHT, "D6", -21, 0.03, 0.362)
    bell(LIGHT + 2.74, "F6", -26, -0.25, 0.286)
    bell(LIGHT + 6, "A6", -29, 0.29, 0.26)
    # 尾段的远处焰火，不用人声或现场样本。
    for f, p in [(421, -0.44), (440, 0.46)]:
        t = clock(0.89)
        boom = b.air(t, 94, 0.59) + 0.39 * b.air(t, 195) + 0.12 * b.air(t, 1485)
        b.add(f, boom * np.exp(-t / 0.191), -30, p, 0.5, 0.013)
        for offset in b.rng.uniform(2, 14, 14):
            t = clock(0.1)
            b.add(
                f + offset,
                b.air(t, 2540) * np.exp(-t / 0.018),
                -43 - offset * 0.3,
                p + b.rng.uniform(-0.26, 0.26),
                0.25,
            )
    return b.finish(0.235)


def check(master, decoded):
    assert decoded.shape == (N, 2) and np.isfinite(decoded).all()
    mono = decoded.mean(axis=1)
    peak = db(abs(decoded).max())
    fold = db(rms(mono) / rms(decoded))
    print(
        f"{N} samples/channel; {N / SR:.3f} s; peak {peak:.2f} dBFS; mono {fold:.2f} dB"
    )
    assert peak < -1 and fold > -2
    for f in [EAR, LOW, LEAP, LAND, SHAKE1, SHAKE2, BOW, RISE, LIGHT, HOME]:
        i = f * STEP
        ref = master[i : i + 3 * STEP].mean(axis=1)
        lag = (
            np.argmax(np.correlate(mono[i - STEP : i + 4 * STEP], ref, "valid")) - STEP
        )
        print(f"F{f} lag {lag:+d} samples")
        assert abs(lag) < 12
        # 合成信号本身也要落在画点上；只校验编码延迟，查不出配器漏拍。
        step = db(rms(mono[i : i + STEP])) - db(rms(mono[i - STEP : i]))
        assert step > 1, (f, step)
    assert db(rms(mono[-STEP:])) < -50


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stems", type=Path, help="另存三轨及混音 24 位 WAV 的目录")
    ap.add_argument("--out", type=Path, default=OUT, help="成品 MP3 路径")
    args = ap.parse_args()
    ffmpeg = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not ffmpeg:
        from imageio_ffmpeg import get_ffmpeg_exe

        ffmpeg = get_ffmpeg_exe()
    ff = [ffmpeg, "-nostdin", "-v", "error", "-xerror"]
    pcm = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0"]
    buses = {
        fn.__name__: fn(Bus(i + 3400)) for i, fn in enumerate([silk, drums, foley])
    }
    master = sum(buses.values())
    gain = 0.778 / max(abs(track).max() for track in [*buses.values(), master])
    print(f"gain {db(gain):+.2f} dB")
    with tempfile.TemporaryDirectory(prefix="lantern-") as tmp:
        mp3 = Path(tmp) / "home.mp3"
        subprocess.run(
            ff + pcm + ["-c:a", "libmp3lame", "-b:a", "192k", mp3],
            input=(master * gain).astype("<f4").tobytes(),
            check=True,
        )
        data = subprocess.check_output(ff + ["-i", mp3, "-f", "f32le", "pipe:1"])
        check(master * gain, np.frombuffer(data, "<f4").reshape(-1, 2))
        if args.stems:
            args.stems.mkdir(exist_ok=True, parents=True)
            for name, x in {**buses, "mix": master}.items():
                subprocess.run(
                    ff
                    + pcm
                    + ["-y", "-c:a", "pcm_s24le", args.stems / (name + ".wav")],
                    input=(x * gain).astype("<f4").tobytes(),
                    check=True,
                )
        if not args.out.exists() or mp3.read_bytes() != args.out.read_bytes():
            shutil.copyfile(mp3, args.out)
        print(args.out, args.out.stat().st_size)


if __name__ == "__main__":
    main()

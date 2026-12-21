"""《接福》 二十秒鼓乐与动作声。示例命令见同目录 README。"""

import argparse
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48_000
STEP = SR // 30
N = 600 * STEP
TAU = 2 * np.pi


def time(seconds):
    return np.arange(round(seconds * SR)) / SR


def sin(cycles):
    return np.sin(TAU * cycles)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-10))


def rms(x):
    return np.mean(x * x) ** 0.5


class Stage:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.mix = np.zeros((N, 2))
        self.room = np.zeros(N)

    def noise(self, t, lo, hi):
        filt = butter(2, [lo, hi], fs=SR, btype="bandpass", output="sos")
        x = sosfilt(filt, self.rng.standard_normal(len(t)))
        return x / rms(x)

    def play(self, f, x, level, pan=0, wet=0.25, attack=0.001):
        # 每个事件按自身最响的 20 ms 定标，短纸响与长锣尾可用同一尺度写谱。
        start = round(STEP * f)
        assert 0 <= start < N and -1 <= pan <= 1
        t = time(len(x) / SR)
        x = x * np.minimum(1, t / attack) * np.minimum(1, t[::-1] / 0.015)
        power = np.cumsum(np.r_[0, x * x])
        w = min(SR // 50, len(t))
        x *= 10 ** (level / 20) / np.sqrt(np.max(power[w:] - power[:-w]) / w)
        x = x[: N - start]
        self.mix[start : start + len(x)] += np.outer(x, np.sqrt([1 - pan, 1 + pan]))
        self.room[start : start + len(x)] += wet * x

    def finish(self):
        # 门廊两侧的反射错开，亮部先收，以免钹尾盖住下一掌。
        t = time(1.28)
        for i, echoes in enumerate(((0.018, 0.048, 0.083), (0.025, 0.056, 0.091))):
            ir = self.noise(t, 230, 2700) + 0.73 * self.noise(t, 2600, 6900) * np.exp(
                -t / 0.135
            )
            ir *= np.exp(-t / 0.205) * np.clip((t - 0.024) / 0.058, 0, 1)
            ir *= 0.83 / np.linalg.norm(ir)
            for delay, g in zip(echoes, (0.48, 0.31, 0.26), strict=True):
                ir[round(SR * delay)] += g
            self.mix[:, i] += fftconvolve(self.room, ir)[:N]
        self.mix[-9 * STEP :] *= np.linspace(1, 0, 9 * STEP)[:, None] ** 2
        return self.mix


def troupe(b):
    def drum(f, level, edge=False):
        # 同一张鼓皮。鼓边击点抬高第二、三模态，交替左右槌。
        t = time(0.78)
        tone = b.rng.uniform(0.98, 1.023)
        p = tone * (99 * t + 0.64 * (1 - np.exp(-t / 0.021)))
        skin = 0
        for ratio, g, decay in [
            (1, 0.23 if edge else 1, 0.161),
            (1.57, 0.83 if edge else 0.65, 0.11),
            (2.11, 0.88 if edge else 0.42, 0.103),
            (2.39, 0.56, 0.061),
            (2.96, 0.41, 0.048),
            (4.18, 0.25, 0.03),
            (5.45, 0.18, 0.036),
        ]:
            skin += g * sin(ratio * p) * np.exp(-t / decay * (1.38 if edge else 1))
        wood = sin(722 * t * tone) + 0.38 * sin(1190 * t * tone) + b.noise(t, 520, 2600)
        skin += wood * (0.59 if edge else 0.39) * np.exp(-t / 0.013)
        skin += 0.28 * b.noise(t, 96, 390) * np.exp(-t / 0.105)
        b.play(f, skin, level, b.rng.uniform(-0.19, 0.18), 0.32, 0.0008)

    def stick(f, level, pan):
        t = time(0.15)
        x = sum(
            sin(h * t) * np.exp(-t / d)
            for h, d in [(848, 0.021), (1440, 0.016), (2094, 0.008)]
        )
        b.play(
            f,
            x + 0.53 * b.noise(t, 1200, 5500) * np.exp(-t / 0.007),
            level,
            pan,
            0.32,
            0.0004,
        )

    def gong(f, level):
        # 中心音下沉，外圈金属泛音双峰有拍频，锣心稍后开响。
        t = time(2.35)
        p = t + 0.016 * (1 - np.exp(-t / 0.145))
        x = 0.48 * b.noise(t, 740, 3100) * np.exp(-t / 0.032)
        # 泛音从锣边涌出来，在直击声之后留下铜色。
        bloom = (1 - np.exp(-t / 0.042)) * np.exp(-t / 0.32)
        for h in (628, 927, 1045, 1341, 1607, 2172, 2590, 3304):
            x += 0.32 * sin(h * p + 0.24 * sin(17 * t + h)) * bloom
        for h, g, d in [
            (192, 0.78, 0.51),
            (293, 1, 0.64),
            (298, 0.65, 0.58),
            (441, 0.31, 0.47),
            (509, 0.7, 0.32),
            (688, 0.58, 0.335),
            (943, 0.38, 0.28),
            (1355, 0.4, 0.21),
            (1800, 0.22, 0.20),
            (2373, 0.21, 0.14),
            (3028, 0.16, 0.107),
        ]:
            phase = h * p + 0.053 * sin(6 * t + h * 0.07)
            x += g * sin(phase) * np.exp(-t / d) * (1 - 0.65 * np.exp(-t / 0.041))
        b.play(f, x, level, -0.34, 0.46, 0.003)

    def clash(f, level, life):
        # 短钹合刹，开钹带一段宽阔的铜响。
        for k, pan in enumerate((0.42, -0.16)):
            t = time(life * 5)
            x = b.noise(t, 2100, 7200) * np.exp(-t / (life * 0.62))
            x += 0.46 * b.noise(t, 830, 2210) * np.exp(-t / life)
            for h in [804, 1132, 1520, 1767, 1912, 2252, 2725, 3112, 3793, 4588, 5910]:
                g = b.rng.uniform(0.13, 0.31)
                hz = h * b.rng.uniform(0.98, 1.02)
                x += (
                    g
                    * sin(hz * t + 0.086 * sin((29 + 12 * k) * t))
                    * np.exp(-t / (life * b.rng.uniform(0.58, 1.2)))
                )
            b.play(f + k * 0.19, x, level - k * 2.5 - 2, pan, 0.34, 0.0008)

    # 闻鼓，三声试槌。跑动以两句大鼓和两句切分钹推进。
    for f, g in [
        (4, -16),
        (18, -19),
        (23, -16),
        (56, -21),
        (60, -17),
        (72, -18),
        (84, -16),
        (96, -18),
        (108, -17),
        (118, -19),
        (128, -17),
        (138, -16),
        (147, -20),
        (155, -19),
        (165, -14),
        (179, -23),
    ]:
        drum(f, g)
    for f in [
        14.6,
        16,
        52,
        54,
        67,
        77.5,
        80.7,
        91,
        101.8,
        104.6,
        113,
        122.9,
        124.8,
        133,
        144,
        151,
        158,
        160,
        162.4,
        175,
    ]:
        drum(f, -22 if f % 1 == 0 else -24, True)
    for f in [39, 43, 48, 197, 202.5, 222, 249, 253, 275, 277, 369, 371, 486.5]:
        stick(f, -28 if 193 <= f < 255 else -24, 0.23)
    for f, level in [(23, -23), (84, -26), (138, -27), (165, -20)]:
        gong(f, level)
    for f in [23, 60, 66, 78, 84, 90, 102, 108, 118, 128, 138, 147, 155]:
        clash(f, -25 if f in (23, 84, 138) else -28, 0.122 if f % 12 == 0 else 0.069)
    clash(165, -21, 0.32)

    # 探爪后蓄势，渐密的边花收在 302。腾空给纸响让位。
    for f, level in [
        (261, -23),
        (280, -21),
        (288, -19),
        (296, -18),
        (302, -17),
        (312, -16),
        (332, -15),
        (339, -19),
        (346, -16),
        (355, -22),
    ]:
        drum(f, level)
    for i, f in enumerate([282, 285, 290, 292, 294, 297.6, 299, 300.5]):
        drum(f, -27 + i * 0.82, True)
    clash(280, -29, 0.085)
    clash(302, -27, 0.077)
    clash(312, -25, 0.092)
    gong(332.28, -22)
    clash(332, -23, 0.158)
    clash(346, -25, 0.124)

    # 衔信走近，落信前撤鼓。拜礼收慢，回看再开锣。
    for f in [369, 387, 401, 419, 434, 451]:
        drum(f, -19 if f in (369, 401, 434) else -21)
        drum(f + 5, -25, True)
        if f < 451:
            drum(f + 10, -24, True)
            clash(f + 7.5, -28, 0.084)
    for f, level in [
        (489, -19),
        (501, -20),
        (513, -21),
        (522, -16),
        (546, -21),
        (553, -16),
        (568, -21),
    ]:
        drum(f, level)
    for f in (494, 497, 506, 509, 516, 518.6, 541, 544, 549.5, 551):
        drum(f, -24, True)
    for f in (489, 501, 513):
        clash(f, -28, 0.092)
    gong(522, -24)
    clash(522, -26, 0.125)
    gong(553.3, -21)
    clash(553, -22, 0.29)
    return b.finish()


def silk(b):
    # G 宫，打击以外的短句。低八度的应答跟到近景，展开时才奏全。
    def note(f, midi, level, decay=0.43, pan=-0.12, bend=0):
        t = time(5 * decay)
        freq = 440 * 2 ** ((midi - 69) / 12)
        p = freq * (
            t
            + 0.00048 * (1 - np.exp(-t / 0.027))
            + bend * 0.03 * np.logaddexp(0, (t - 0.088) / 0.03)
        )
        s = 0.15 * b.noise(t, 960, 4800) * np.exp(-t / 0.012)
        for i in range(1, 11):
            n = i * (1 + 0.00011 * i * i)
            s += (
                (sin(n * p) + 0.52 * sin(1.0025 * n * p + 0.08))
                * np.exp(-t * i**0.55 / decay)
                * np.sin(0.71 * i)
                / i**0.56
            )
        b.play(f, s, level, pan, 0.49, 0.002)

    # 两处停顿只落零星几音，让出试掌与咬纸。
    for f, midi, level in [
        (26, 55, -26),
        (28, 62, -26),
        (30, 67, -23),
        (38, 69, -25),
        (49, 74, -24),
        (65, 67, -25),
        (74, 71, -26),
        (84, 74, -25),
        (102, 76, -25),
        (110, 74, -25),
        (121, 71, -26),
        (131, 67, -24),
        (165, 55, -25),
        (167, 62, -24),
        (171, 79, -25),
    ]:
        note(f, midi, level)
    note(193, 71, -24, 0.33, 0.02)
    note(204, 74, -25, 0.38, 0.21, 0.058)
    note(217, 76, -24, 0.41, 0.26)
    note(261, 62, -25, 0.46, 0.12)
    note(277, 59, -28, 0.24)
    # 提气一拂，留空口。
    for i, m in enumerate((50, 55, 59, 62, 67, 69, 71, 74)):
        note(306 + i * 1.15, m, -30 + i * 0.9, 0.145, 0.048 * i)
    # 回家一段，让脚步下方有回应。
    for f, lo, hi in [(369, 55, 67), (401, 52, 64), (434, 50, 62)]:
        note(f, lo, -22, 0.48, -0.24)
        note(f + 0.7, hi, -24, 0.38, 0.12)
    for f, m in [
        (363, 74),
        (369, 79),
        (382, 76),
        (387, 74),
        (393, 71),
        (401, 69),
        (417, 67),
        (419, 71),
        (428, 69),
        (434, 67),
        (446, 62),
    ]:
        note(f, m, -23, 0.28, 0.2, 0.012)
    note(489, 50, -23, 0.66, -0.24)
    note(491, 62, -26)
    note(496, 67, -24, 0.33, 0.13)
    note(505, 69, -26, 0.32, 0.19)
    note(514, 71, -25, 0.31)
    note(522, 55, -23, 0.54)
    for f, m in [
        (538, 67),
        (542, 71),
        (546, 74),
        (550, 76),
        (553, 79),
        (563, 74),
        (568, 71),
        (575, 67),
    ]:
        note(f, m, -22, 0.42, 0.12)
    for i, m in enumerate((43, 55, 62, 71, 79)):
        note(575 + i * 1.35, m, -25, 0.46, -0.28 + 0.11 * i)
    return b.finish()


def foley(b, score):
    def swish(f, d, hz, level, pan):
        t = time(d)
        x = b.noise(t, 0.57 * hz, hz * 1.9) * sin(t / (d * 2)) ** 2
        b.play(f, x, level, pan, 0.13)

    def bell(f, hz, level, pan):
        t = time(1.1)
        x = sum(
            a * sin(hz * r * t) * np.exp(-t / d)
            for a, r, d in [
                (1, 1, 0.214),
                (0.48, 1.005, 0.158),
                (0.5, 2.13, 0.13),
                (0.24, 3.74, 0.075),
            ]
        )
        b.play(
            f, x + 0.19 * b.noise(t, 2600, 6400) * np.exp(-t / 0.012), level, pan, 0.45
        )

    def paw(f, level, pan):
        t = time(0.208)
        pitch = b.rng.uniform(0.94, 1.06)
        x = sin(145 * pitch * t + 0.38 * (1 - np.exp(-t / 0.012))) + 0.44 * sin(
            281 * pitch * t
        )
        x = (x + 0.65 * b.noise(t, 187, 796)) * np.exp(-t / 0.038)
        x += 0.35 * b.noise(t, 1020, 3230) * np.exp(-t / 0.021)
        b.play(f, x, level, pan, 0.14)
        swish(f + 0.21, 0.109, 2140, level - 13, pan)

    def paper(f, level, pan, span):
        # 纸角拍下，褶皱沿纸身分次弹回。
        t = time(0.128)
        x = b.noise(t, 275, 920) + 0.64 * b.noise(t, 1220, 3640) + 0.54 * sin(347 * t)
        b.play(f, x * np.exp(-t / 0.022), level, pan, 0.17)
        swish(f, span, 2250, level - 11, pan)
        for i in range(13):
            t = time(0.056)
            off = (i + rand()) * span / 14
            b.play(
                f + off * 30,
                b.noise(t, 1410, 6260) * np.exp(-t / 0.007),
                level - 10 - 10 * rand(),
                pan + 0.1 * rand(),
                0.12,
                0.00045,
            )

    rand = b.rng.random
    # 掌点直接跟随当轮脚谱，声像用落地瞬间投影后的横坐标。
    land = {
        165: -23,
        261: -24,
        332: -20,
        335: -23,
        339: -24,
        342: -24,
        463: -26,
        514: -25,
    }
    contacts = []
    for i, steps in enumerate(score.STEPS):
        for _, f, *_ in steps[1:]:
            p = score.pose(f)
            pt, h = p.feet[i]
            assert h == 0 and score.pose(f - 1).feet[i][1] > 0
            x = score.screen(pt, p.scale)[0]
            level = land.get(f, (-28 if i % 2 else -33) + (p.scale - 0.8) * 9)
            paw(f, level, (x - 640) / 760)
            contacts.append(f)
    assert land.keys() <= set(contacts)
    print("落掌", len(contacts), sorted(contacts))
    # 低声的院风，耳钱、披料和悬绳。
    for f in range(0, 590, 62):
        swish(f, 3.85, 505, -48, rand() - 0.5)
    for f, pan in [
        (8, -0.19),
        (39, -0.23),
        (113, 0.03),
        (149, 0.06),
        (167, -0.22),
        (173, 0.2),
        (194, 0.2),
        (234, 0.33),
        (252, 0.28),
        (310, 0.22),
        (348, 0.34),
        (439, 0.02),
        (510, 0.04),
        (542, 0.02),
    ]:
        swish(f - 3, 0.212, 1440, -34 if f not in (149, 173, 310, 542) else -30, pan)
    for f, pan in [
        (11, -0.22),
        (57, -0.25),
        (98, 0.06),
        (159, -0.25),
        (172, 0.23),
        (236, 0.39),
        (264, 0.24),
        (344, 0.25),
        (409, 0.06),
        (453, 0.04),
        (527, 0.07),
        (558, 0.03),
    ]:
        bell(f, 1174.66, -31 if f not in (172, 236, 527) else -27, pan)
        bell(f + (6.7 if f == 236 else 1.51), 1568, -35, pan - 0.13)
    swish(170, 0.94, 1660, -33, 0.43)
    swish(212, 0.38, 2830, -39, 0.45)
    swish(230, 0.36, 847, -33, 0.34)
    swish(307, 0.53, 710, -25, 0.25)
    swish(312, 0.31, 1890, -30, 0.4)
    # 信封随口，压上、抬离、带着走、放下与展平。
    paper(322, -20, 0.34, 0.155)
    bell(322.7, 1568, -26, 0.29)
    swish(323, 0.37, 2550, -32, 0.43)
    for f in [336, 345, 369, 401, 419, 434]:
        paper(f, -34, 0.21 if f < 400 else 0.035, 0.093)
    swish(465, 0.41, 940, -34, 0.11)
    paper(478, -23, 0.12, 0.187)
    paper(483, -29, 0.17, 0.215)
    swish(514, 0.48, 730, -28, 0.08)
    paper(557, -26, 0.23, 0.45)
    swish(558, 0.5, 2111, -30, 0.2)
    bell(574, 784, -26, 0.16)
    bell(578, 1174.66, -30, 0.27)
    return b.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="临时工作区中的 WAV 路径")
    args = parser.parse_args()
    if args.out.suffix.lower() != ".wav":
        parser.error("输出文件须为 .wav")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import score

    assert score.N * STEP == N
    mix = troupe(Stage(551)) + 0.75 * silk(Stage(552)) + foley(Stage(553), score)
    mix = 0.785 * np.tanh(1.92 * mix)
    assert 0.5 < abs(mix).max() < 0.8
    print(
        "peak",
        db(abs(mix).max()),
        "rms",
        db(rms(mix)),
        "mono",
        db(rms(mix.mean(1)) / rms(mix)),
    )
    frame = db(np.sqrt((mix.reshape(600, STEP * 2) ** 2).mean(1)))
    # 咬信、落信要留出明显的起音，避免被鼓花和余响淹没。
    assert frame[322] - frame[321] > 4 and frame[478] - frame[477] > 12
    for f in (4, 165, 236, 261, 302, 312, 322, 332, 346, 478, 483, 522, 553, 574):
        print(f"F{f:03d} {frame[f]:.1f} dBFS {frame[f] - frame[f - 1]:+.1f}")
    pcm = (
        np.rint(mix * (2**23)).astype("<i4").view("u1").reshape(-1, 4)[:, :3].tobytes()
    )
    assert pcm[:6] == pcm[-6:] == bytes(6)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(args.out), "wb") as out:
        out.setparams((2, 3, SR, N, "NONE", "not compressed"))
        out.writeframes(pcm)
    with wave.open(str(args.out), "rb") as check:
        assert check.getparams()[:4] == (2, 3, SR, N)
        assert check.readframes(N) == pcm


if __name__ == "__main__":
    main()

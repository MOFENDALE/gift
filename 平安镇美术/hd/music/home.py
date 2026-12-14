"""《过桥，回家》· 18 秒 / 30 fps。只需 NumPy、FFmpeg；--stems 将分轨另存系统临时目录。"""

import argparse
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

import numpy as np

SR, FPS, FRAMES = 48000, 30, 540
N = FRAMES * SR // FPS
OUT = Path(__file__).with_name("home.mp3")


def time(duration):
    return np.arange(round(duration * SR)) / SR


def sin(cycles):
    return np.sin(2 * np.pi * cycles)


def rms(x):
    return np.mean(x * x) ** 0.5


def db(x):
    return 20 * np.log10(max(x, 1e-12))


class Track:
    """分轨自带空间尾声；一条推子不改变别轨的噪声种子或混响。"""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.lr = np.zeros((N, 2))
        self.send = np.zeros(N)

    def noise(self, t, hz, width=0.65):
        f = np.fft.rfftfreq(len(t), 1 / SR)
        band = np.exp(-0.5 * (np.log2(np.maximum(1, f) / hz) / width) ** 2)
        x = np.fft.irfft(np.fft.rfft(self.rng.normal(size=len(t))) * band, n=len(t))
        return x / rms(x)

    def put(self, at, x, level, pan=0, wet=0.18, attack=0.003):
        # 对齐最响的 25 ms，长短音用同一标尺。pan 左负右正，允许逐样本移动。
        i = round(at * SR)
        if not 0 <= i < N or np.max(np.abs(pan)) > 1:
            raise ValueError((at, pan))
        t = time(len(x) / SR)
        x = x * np.minimum(1, t / attack) * np.minimum(1, t[::-1] / 0.014)
        w = min(len(t), SR // 40)
        power = np.cumsum(np.r_[0, x * x])
        x *= 10 ** (level / 20) / np.sqrt((power[w:] - power[:-w]).max() / w)
        n = min(N - i, len(t))
        self.lr[i : i + n, 0] += (x * np.sqrt(1 - pan))[:n]
        self.lr[i : i + n, 1] += (x * np.sqrt(1 + pan))[:n]
        self.send[i : i + n] += x[:n] * wet

    def space(self, decay):
        t = time(decay * 6)
        size = 1 << (N + len(t) - 2).bit_length()
        source = np.fft.rfft(self.send, size)
        for side, taps in enumerate(((0.027, 0.064, 0.108), (0.035, 0.058, 0.131))):
            ir = self.noise(t, 790, 1.32) + 0.56 * self.noise(t, 2650) * np.exp(-t / 0.095)
            ir *= np.exp(-t / decay) * np.clip((t - 0.032) / 0.058, 0, 1)
            ir *= 0.42 / np.linalg.norm(ir)
            for dt, amp in zip(taps, (0.46, 0.30, 0.19)):
                ir[round(dt * SR)] += amp
            self.lr[:, side] += np.fft.irfft(source * np.fft.rfft(ir, size), size)[:N]


def music(track):
    put, noise = track.put, track.noise
    # G 宫，问句 3–2–5。低弦偏左，亮弦偏右；同音的两根弦略有失谐。
    G, A, B, D, E = 392.0, 440.0, 493.883, 587.33, 659.255

    def string(at, note, level, decay):
        t = time(5 * decay)
        p = note * (t + 0.00056 * (1 - np.exp(-t / 0.037)))
        x = (sin(p) + 0.34 * sin(1.0031 * p + 0.09)) * np.exp(-t / decay)
        for k, strength, life in (
            (2.001, 0.50, 0.69),
            (3.006, 0.43, 0.46),
            (4.013, 0.13, 0.37),
            (5.025, 0.15, 0.23),
        ):
            x += strength * sin(k * p + 0.067 * k) * np.exp(-t / (decay * life))
        x += (0.25 * sin(227 * t) + 0.18 * sin(413 * t) + 0.17 * noise(t, 1640)) * np.exp(-t / 0.017)
        put(at, x, level, -0.21 if note < G else 0.18, 0.35, 0.004)

    def pipe(at, note, duration, level):
        t = time(duration)
        # 入音略低，收尾才有揉音；气流与竹管共鸣不完全同步。
        p = note * (t + 0.00175 * np.exp(-t / 0.05)) + 0.039 * sin(5.25 * t) * np.minimum(1, t / 0.29)
        breath = noise(t, 1610, 0.91) * (0.048 + 0.15 * np.exp(-t / 0.065))
        x = sin(p) + 0.28 * sin(2 * p + 0.14) + 0.12 * sin(3 * p) + 0.05 * sin(5 * p) + breath
        put(at, x * np.sin(np.pi * t / duration) ** 0.64, level, -0.13, 0.47)

    def beat(at, level):
        t = time(0.42)
        q = 104 * t + 1.18 * (1 - np.exp(-t / 0.028))
        x = sin(q) * np.exp(-t / 0.091) + (0.57 * sin(1.61 * q) + 0.38 * sin(2.16 * q)) * np.exp(-t / 0.063)
        put(at, x + 0.32 * noise(t, 850) * np.exp(-t / 0.02), level, -0.13, 0.23)

    # 河面两回摇橹。第二回留下一个空拍给水声，管子接下半句。
    for at, note, level, d in [
        (0.048, G / 2, -23, 0.67),
        (0.109, D / 2, -27, 0.57),
        (0.18, B, -20, 0.38),
        (0.516, A, -23, 0.32),
        (1.179, D, -20, 0.55),
        (1.86, E / 2, -25, 0.43),
        (2.53, A / 2, -25, 0.52),
        (2.866, B, -24, 0.41),
        (3.536, D / 2, -23, 0.31),
    ]:
        string(at, note, level, d)
    pipe(1.49, E, 0.67, -26)
    pipe(2.06, D, 0.78, -23)
    pipe(2.77, A, 0.89, -25)

    # 铺里改短拍。两根竹板只在开盖前、吹凉后答话。
    for at, level in [(4.01, -24), (4.255, -27), (5.013, -25), (5.757, -26), (7.51, -24), (7.768, -27)]:
        t = time(0.13)
        put(
            at,
            (sin(773 * t) + 0.58 * sin(1332 * t) + 0.48 * noise(t, 2060)) * np.exp(-t / 0.019),
            level,
            0.23,
        )
    for at, note in [
        (4.04, G),
        (4.278, B),
        (5.026, D),
        (5.277, E),
        (5.528, B),
        (5.775, A),
        (6.031, G),
        (6.172, D / 2),
        (7.51, B / 2),
        (7.774, D / 2),
    ]:
        string(at, note, -22, 0.155)
    pipe(5.18, G, 0.95, -28)

    # 探掌，后坐。三下催鼓缩短间距；离地后不替它庆功。
    for at, note, level in [
        (8.019, A / 2, -23),
        (8.87, B, -24),
        (9.32, A, -24),
        (9.97, D / 2, -22),
        (10.31, E / 2, -23),
    ]:
        string(at, note, level, 0.20)
    for at, level in [(8.69, -28), (9.15, -26), (9.77, -27), (10.163, -24), (10.451, -21)]:
        beat(at, level)

    # 屋里放宽拍距，先是低弦，后是袖子。16.2 的气声单独留口。
    for at, note, level, d in [
        (13.96, G / 2, -24, 0.56),
        (14.027, D / 2, -27, 0.44),
        (14.48, B, -21, 0.42),
        (14.929, A, -22, 0.37),
        (15.451, D, -21, 0.36),
        (15.96, D / 2, -27, 0.36),
        (16.62, G / 2, -23, 0.64),
        (16.664, D / 2, -26, 0.56),
        (16.72, G, -19, 0.62),
        (17.024, B / 2, -26, 0.47),
    ]:
        string(at, note, level, d)
    pipe(14.39, D / 2, 0.71, -26)
    pipe(15.02, E / 2, 1.06, -24)
    pipe(16.59, G, 1.34, -27)
    track.space(0.29)


def ambience(track):
    put, noise, rand = track.put, track.noise, track.rng.uniform
    t = time(18)
    air = np.interp(
        t,
        [0, 1.6, 3.8, 4.24, 7.9, 8.3, 11.7, 12.25, 13.4, 14.6, 18],
        [0.54, 1, 0.71, 0.22, 0.27, 0.46, 0.33, 0.085, 0.085, 0.22, 0.15],
    )
    for p in (-0.78, 0.78):
        water = noise(t, 246, 0.82) + 0.47 * noise(t, 782) + 0.12 * noise(t, 2270)
        put(0, water * air * (1 + 0.15 * sin(0.49 * t + p)), -40, p, 0)
    # 灶眼热浪，开门前是外面的极弱底噪；开后才听得见堂屋火声。
    for at, duration, level in [(3.94, 4.22, -42), (13.54, 4.41, -44)]:
        t = time(duration)
        glow = noise(t, 173) + 0.34 * noise(t, 550) + 0.075 * noise(t, 2350)
        put(at, glow * np.minimum(1, t / 0.75) * np.minimum(1, t[::-1] / 0.38), level, -0.28, 0.07)
        for k in rand(0.26, duration - 0.19, 13):
            u = time(0.061)
            put(at + k, noise(u, rand(920, 3100)) * np.exp(-u / 0.011), rand(-52, -43), -0.27, 0.10)
    # 远烟花以低处回声起头，碎星向两侧散开。
    for at, pan, level in [(3.17, -0.39, -25), (17.25, 0.36, -24)]:
        t = time(0.94)
        cloud = noise(t, 92, 0.49) + 0.44 * noise(t, 217) + 0.093 * noise(t, 1260)
        put(at, cloud * np.exp(-t / 0.205), level, pan, 0.60, 0.011)
        for dt in rand(0.06, 0.51, 23):
            u = time(0.09)
            put(
                at + dt,
                noise(u, rand(1100, 3420)) * np.exp(-u / 0.018),
                level - 11 - 16 * dt,
                pan + rand(-0.42, 0.42),
                0.31,
            )
    track.space(0.34)


def foley(track):
    put, noise, rand = track.put, track.noise, track.rng.uniform

    def rub(at, length, hz, level, pan, power=1.4):
        t = time(length)
        x = noise(t, hz) + 0.38 * noise(t, hz * 2.06, 0.46)
        put(at, x * np.sin(np.pi * t / length) ** power, level, pan, 0.10)

    def knock(at, hz, level, pan, d=0.034):
        t = time(d * 6)
        x = sin(hz * t) + 0.48 * sin(hz * 1.89 * t) + 0.38 * noise(t, 3.24 * hz)
        put(at, x * np.exp(-t / d), level, pan, 0.21, 0.002)

    # 灯穗先绷后松。木榫、入水、回水和离橹水滴依次错开。
    rub(0.18, 0.40, 1650, -33, 0.44)
    rub(0.58, 0.19, 2330, -36, 0.23)
    for at, pan in [(0.90, -0.33), (2.23, 0.05)]:
        t = time(0.24)
        put(at, (sin(331 * t - 143 * t * t) + 0.32 * noise(t, 608)) * np.exp(-t / 0.068), -27, pan)
        rub(at + 0.042, 0.52, 526, -29, pan)
        rub(at + 0.29, 0.39, 1580, -34, pan + 0.08)
        for off in (0.357, 0.413, 0.534, 0.565, 0.633):
            t = time(0.073)
            put(at + off, sin(rand(690, 1280) * (t + 2.2 * t * t)) * np.exp(-t / 0.014), -37, pan + 0.11)

    # 巷口的小锣先响，孩子才抬眼。敲击后偏音略降，不随节拍重复。
    t = time(1.05)
    chime = sum(weight * sin(hz*t + 1.7*(1-np.exp(-t/.113))) * np.exp(-t/decay)
                for weight,hz,decay in [(1,524,.28),(.59,815,.225),(.31,1303,.181),(.22,2170,.092)])
    put(4.015, chime, -24, .37, .34, .003)

    # 竹屉揭盖，蒸汽先窄后宽。吹凉是两小口气，不采人声。
    knock(4.60, 421, -20, -0.38)
    knock(4.664, 675, -26, -0.32, 0.022)
    t = time(1.18)
    steam = noise(t, 3300) * np.exp(-t / 0.245) + 0.63 * noise(t, 1470) * np.exp(-t / 0.43)
    put(4.643, steam * (1 + 0.13 * sin(17 * t - 6 * t * t)), -26, -0.29, 0.12, 0.044)
    rub(6.50, 0.283, 942, -24, -0.12, 0.78)
    rub(6.789, 0.196, 757, -29, -0.10, 0.85)
    for at, pan in [(7.13, -0.36), (7.29, -0.57)]:
        knock(at, 561, -28, pan, 0.016)
        rub(at + 0.011, 0.096, 2780, -32, pan)

    # 绣球滚动减速，耳朵跟过去。擦过而不是碰中：落地只有软垫、碎雪和披挂。
    t = time(0.843)
    roll = (
        (noise(t, 432) + 0.39 * noise(t, 1370)) * (0.57 + 0.43 * sin(18 * t - 8 * t * t)) * np.exp(-t / 0.39)
    )
    put(8.11, roll, -26, 0.49 - 1.04 * t, 0.12)
    rub(9.038, 0.111, 1750, -31, 0.24)
    rub(9.526, 0.22, 785, -31, 0.14)
    rub(10.128, 0.32, 524, -34, 0.15)
    for at, level, pan in [
        (10.70, -23, 0.28),
        (11.15, -18, -0.16),
        (11.211, -23, -0.04),
        (11.354, -28, 0.18),
    ]:
        t = time(0.26)
        pad = sin(136 * t + 0.69 * (1 - np.exp(-t / 0.018))) + 0.43 * sin(282 * t)
        crunch = (0.63 * noise(t, 465) + 0.34 * noise(t, 1810)) * (0.87 + 0.13 * sin(43 * t))
        put(at, pad * np.exp(-t / 0.041) + crunch * np.exp(-t / 0.064), level, pan, 0.115)
    t = time(0.408)
    rub(10.731, 0.408, 468, -26, 0.33 - 1.36 * t)
    rub(11.247, 0.244, 1690, -32, -0.08)
    t = time(0.92)
    p = 1182 * t
    brass = sin(p) + 0.67 * sin(1.0057 * p) + 0.48 * sin(1.592 * p) + 0.24 * sin(2.37 * p) * np.exp(-t / 0.12)
    put(11.60, brass * np.exp(-t / 0.147), -23, 0.12, 0.25, 0.002)

    # 骨架 F275 前一格，先给很轻的一声门内木碰；等它回头才抽闩。
    knock(12.333, 373, -29, 0.36, 0.021)
    # 先松闩、再滑开、木轴吃力，接着两次宽袖；右侧的兽鼻用胸腔气流收声。
    knock(13.40, 268, -20, -0.42, 0.045)
    rub(13.419, 0.173, 1050, -28, -0.41)
    knock(13.558, 472, -27, -0.40, 0.021)
    t = time(0.789)
    p = 276 * t - 68 * t * t + 0.043 * sin(11 * t) + 0.013 * sin(35 * t)
    axis = (sin(p) + 0.43 * sin(2.04 * p) + 0.39 * noise(t, 718)) * (0.74 + 0.26 * sin(23 * t - 10 * t * t))
    put(13.587, axis * np.sin(np.pi * t / 0.789) ** 0.81, -28, -0.35, 0.19)
    for at, duration, level in [
        (14.40, 0.24, -29),
        (14.743, 0.175, -32),
        (15.11, 0.233, -31),
        (15.445, 0.196, -34),
    ]:
        rub(at, duration, 1710, level, -0.36, 0.87)
    t = time(0.442)
    air = noise(t, 815, 0.82) + 0.35 * noise(t, 1710) * np.exp(-t / 0.14)
    throat = sin(146 * t + 96 * t * t + 0.55 * sin(2.5 * t)) + 0.32 * noise(t, 285, 0.52)
    put(16.20, (air * np.exp(-t / 0.23) + 0.64 * throat) * np.sin(np.pi * t / 0.442) ** 0.88, -22, 0.20, 0.13)
    track.space(0.17)


# 锁点按秒而不是取整到整帧。频带是对应动作的特征，不能只用全片时长替代对齐检查。
CUES = [
    (0.90, 250, 380),
    (2.23, 250, 380),
    (3.17, 50, 125),
    (4.015, 503, 565),
    (4.60, 390, 490),
    (6.50, 730, 1900),
    (7.13, 480, 680),
    (8.11, 680, 1490),
    (10.70, 125, 232),
    (11.15, 125, 232),
    (11.60, 1150, 1220),
    (12.333, 342, 445),
    (13.40, 236, 323),
    (14.40, 1360, 3100),
    (16.20, 740, 1650),
    (17.25, 50, 127),
]


def check(master, decoded, default):
    assert decoded.shape == (N, 2) and np.isfinite(decoded).all()
    peak = db(np.abs(decoded).max())
    mono = decoded.mean(axis=1)
    fold = db(rms(mono) / rms(decoded))
    print(
        f"{len(mono) / SR:.3f}s / {len(mono)} samples / {FRAMES} frames; {peak:.2f} dBFS, mono {fold:.2f} dB"
    )
    assert peak < -1 and fold > -2
    # 允许重新混音有意压低某条轨道；原推子的声画锁点另查前后频带。
    h = round(0.10 * SR)
    window = np.hanning(h)
    freq = np.fft.rfftfreq(h, 1 / SR)
    pad = SR // FPS
    for at, lo, hi in CUES:
        i = round(at * SR)
        ref = master[i : i + h].mean(axis=1)
        cross = np.correlate(mono[i - pad : i + h + pad], ref, "valid")
        lag = np.argmax(cross) - pad
        corr = cross[pad] / (h * rms(ref) * rms(mono[i : i + h]))
        spectra = np.fft.rfft(mono[i - h : i + h].reshape(2, h) * window)
        b, a = np.linalg.norm(spectra[:, (freq >= lo) & (freq < hi)], axis=1)
        jump = db(a / b)
        print(
            f"{at:5.2f}s F{at * FPS:05.1f}  corr {corr:.4f}  lag {lag:+3} smp  {lo}-{hi} Hz {jump:+5.1f} dB"
        )
        assert corr > 0.94 and abs(lag) < 12, at
        if default:
            assert jump > 3, at
    quiet = db(rms(mono[round(12.4 * SR) : round(13.36 * SR)]))
    print(f"12.40-13.36s: {quiet:.2f} dBFS RMS")
    if default:
        assert -92 < quiet < -42 and -12 < peak


def render():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stems", action="store_true", help="在 TEMP 的独立目录留下三个 WAV")
    parser.add_argument(
        "--db", type=float, nargs=3, metavar=("MUSIC", "AMBIENCE", "FOLEY"), default=(0, 0, 0)
    )
    args = parser.parse_args()
    if not all(-60 <= v <= 12 for v in args.db):
        parser.error("每轨推子范围为 -60 到 +12 dB")
    ffmpeg = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not ffmpeg:
        from imageio_ffmpeg import get_ffmpeg_exe

        ffmpeg = get_ffmpeg_exe()
    ff = [ffmpeg, "-nostdin", "-v", "error", "-xerror"]
    pcm = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0"]
    fade = np.interp(time(18), [0, 0.035, 17.62, 17.985], [0, 1, 1, 0])[:, None]
    stems = {}
    for i, part in enumerate((music, ambience, foley)):
        track = Track(22021 + i)
        part(track)
        stems[part.__name__] = track.lr * fade * 10 ** (args.db[i] / 20)
    master = sum(stems.values())
    peak = max(np.abs(x).max() for x in [master, *stems.values()])
    gain = min(1.62, 0.77 / peak)
    master *= gain
    print(f"Common gain {db(gain):+.2f} dB")
    with tempfile.TemporaryDirectory(prefix="pingan-mix-") as tmp:
        mix = Path(tmp) / OUT.name
        subprocess.run(
            ff + pcm + ["-c:a", "libmp3lame", "-b:a", "192k", mix],
            check=True,
            input=master.astype("<f4").tobytes(),
        )
        data = subprocess.check_output(ff + ["-i", mix, "-f", "f32le", "pipe:1"])
        check(master, np.frombuffer(data, "<f4").reshape(-1, 2), not any(args.db))
        if args.stems:
            folder = Path(tempfile.mkdtemp(prefix="pingan-18s-"))
            for name, x in stems.items():
                subprocess.run(
                    ff + pcm + ["-c:a", "pcm_s24le", folder / (name + ".wav")],
                    check=True,
                    input=(gain * x).astype("<f4").tobytes(),
                )
            print("WAV:", folder)
        # 先完整编码与回读，缺编码器或校验失败不会动已有声音。
        if not OUT.exists() or OUT.read_bytes() != mix.read_bytes():
            shutil.copyfile(mix, OUT)
        print("MP3:", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    render()

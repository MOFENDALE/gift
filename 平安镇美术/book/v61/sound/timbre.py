"""借《接福》的单件乐器和院响，不跑原来的乐句与足谱。"""

from pathlib import Path
from runpy import run_path
from types import CellType, CodeType, FunctionType, SimpleNamespace

import numpy as np
from scipy.signal import resample_poly

_v55 = run_path(str(Path(__file__).resolve().parents[2] / "v55/music/eve.py"))
SR, STEP = _v55["SR"], _v55["STEP"]
time, sin = _v55["time"], _v55["sin"]


def _instruments(section, room):
    # V55 的单击音色是写在乐段内的局部函数。只给它们装入本轨的声场和随机源。
    parent = _v55[section]
    local = {"b": room, "rand": room.rng.random}
    for code in parent.__code__.co_consts:
        if isinstance(code, CodeType) and not code.co_name.startswith("<"):
            cells = tuple(CellType(local[key]) for key in code.co_freevars)
            local[code.co_name] = FunctionType(code, parent.__globals__, closure=cells)
    return SimpleNamespace(**local)


class Stage(_v55["Stage"]):
    def __init__(self, seed, frames, size=(1, 1)):
        super().__init__(seed)
        self.length = frames * STEP
        if not 0 < self.length <= len(self.mix):
            raise ValueError("演出须在 V55 声场的 600 帧内")
        self.size = size

    def play(self, f, x, *args):
        if not 0 <= round(STEP * f) < self.length:
            raise ValueError(f"声音越过片尾 F{f}")
        if self.size != (1, 1):
            x = resample_poly(x, *self.size)
        super().play(f, x, *args)

    def finish(self):
        # V55 固定取二十秒。保留同一院响，按本场尾格收住余声。
        track = super().finish()[: self.length].astype(np.float32)
        track[0] = 0
        track[-5 * STEP :] *= np.linspace(1, 0, 5 * STEP)[:, None] ** 2
        return track


class Band:
    def __init__(self, room):
        self.kit = _instruments("troupe", room)
        self.gong = self.kit.gong

    def drum(self, *frames, level=-18):
        for f in frames:
            self.kit.drum(f, level, False)

    def edge(self, *frames, level=-23):
        for f in frames:
            self.kit.drum(f, level, True)

    def sticks(self, *frames, level=-26):
        for i, f in enumerate(frames):
            self.kit.stick(f, level - i % 2, 0.27 if i % 2 else -0.16)

    def cymbal(self, *frames, level=-27, ring=0.078):
        for f in frames:
            self.kit.clash(f, level, ring)

    def roll(self, start, stop, count, level=-20):
        # 槌距渐密，最后一槌落在 stop；左右手稍有轻重。
        for i, u in enumerate(np.linspace(0, 1, count)):
            f = start + (stop - start) * (1.34 * u - 0.34 * u**2)
            self.kit.drum(f, level - 9 * (1 - u) - 1.4 * (i % 2), True)

    def open(self, f, level=-15, ring=0.21):
        self.drum(f, level=level)
        self.cymbal(f, level=level - 8, ring=ring)
        self.gong(f + 0.28, level - 7)


class Foley:
    def __init__(self, room):
        self.room = room
        kit = _instruments("foley", room)
        self.bell, self.swish = kit.bell, kit.swish
        self.paw, self.paper = kit.paw, kit.paper

    def breeze(self, frames, hz=480):
        for f in range(0, frames, 60):
            self.swish(f, 4, hz, -48, self.room.rng.uniform(-0.35, 0.35))

    def cloth(self, f, pan=0, level=-32):
        self.swish(f - 3, 0.2, 1240, level, pan)
        self.swish(f, 0.18, 2430, level - 7, pan * 0.7)

    def footsteps(self, lion):
        import stage61

        poses, prints = stage61.build(lion)
        act = stage61.CAST[lion]
        _, catch, drop, _ = act["beats"]
        # 衔信后的小跳按两只前掌的实际着地顺序加重。下桩仍按下面的固定重音收尾。
        bounce = {}
        for kick, moves, _ in act["air"]:
            if catch < kick < drop:
                front = sorted((b, i) for i, _, b in moves if i % 2)
                bounce.update(zip(front, (3, 1), strict=True))
        for f, x, y, i in prints:
            # 掌号随狮过正，近远跟 wrist61.body 换边。横坐标已经在终屏上。
            pan = (x - 640) / 800
            far = i < 2 if poses[f].turn >= 0 else i >= 2
            g = -27 + (y - 570) / 37 - far - 3 * (i % 2 == 0)
            g += bounce.get((f, i), 0)
            if 0 <= drop - f <= 2:
                g -= 7
            if lion == "white":
                if 171 <= f <= 183:
                    g = -22 - (f - 171) * 0.44
                self.snow(f, pan, g)
                continue
            if lion == "red" and 229 <= f <= 239:
                g = -21 - (f - 229) * 0.4
            elif lion == "black" and f in (101, 127, 203, 207):
                g = -21
                self.wood(f, 178, -23, pan)
            elif lion == "jade" and 100 <= f <= 254:
                # 每根桩各有一只短短的共鸣腔，后桩面较低沉。
                hz = (256 if f < 157 else 309) * (1 if i % 2 else 0.84)
                self.wood(f, hz, -20 if i % 2 else -23, pan)
                g = -26
            elif lion == "jade" and 285 <= f <= 297:
                g = -21 - (f - 285) * 0.4
            elif lion == "pink" and f < 200:
                if f < 45 or f > 164:
                    g -= 6
                elif 141 <= f <= 149:
                    g = -26 - (f - 141) * 0.54
            self.paw(f, g, pan)

    def contacts(self, lion):
        import stage61

        self.footsteps(lion)
        appear, catch, drop, opening = stage61.CAST[lion]["beats"]
        above = (stage61.pin(lion, catch)[0] - 640) / 800
        floor = (stage61.pin(lion, drop)[0] - 640) / 800
        right = (stage61.info(lion, opening)["knot"][0] - 640) / 800
        self.swish(appear, 0.41, 1680, -35, above)
        self.paper(catch, -20 if lion == "black" else -22, above, 0.148)
        self.paper(drop, -22, floor, 0.14)
        self.paper(drop + 4.6, -30, floor + 0.04, 0.16)
        self.swish(drop + 7, 0.32, 1330, -35, right)
        self.paper(opening, -23, right, 0.29)
        self.swish(opening, 0.33, 1720, -28, right + 0.06)

    def wood(self, f, hz, level, pan):
        # 桩面先啪一下，随后是中空木柱短促的低响。
        t = time(0.43)
        x = 0.82 * self.room.noise(t, 860, 4910) * np.exp(-t / 0.006)
        for ratio, amp, decay in ((1, 1, 0.08), (2.77, 0.6, 0.047), (5.43, 0.4, 0.021)):
            x += amp * sin(ratio * hz * t) * np.exp(-t / decay)
        self.room.play(f, x, level, pan, 0.24, 0.0004)

    def snow(self, f, pan, level):
        # 松雪从压实到碎粒外散，短脉冲渐稀；掌底的钝声放在下面。
        self.paw(f, level - 9, pan)
        t = time(0.255)
        grains = self.room.noise(t, 1450, 5530)
        envelope = np.zeros_like(t)
        for peak in self.room.rng.exponential(0.063, 24):
            envelope += np.exp(-(((t - peak - 0.013) / 0.0024) ** 2))
        x = self.room.noise(t, 210, 880) * np.exp(-t / 0.092)
        x += 0.25 * grains * envelope * np.exp(-t / 0.134)
        self.room.play(f, x, level - 3, pan, 0.09, 0.021)

    def leaf(self, f, pan):
        # 叶梗折断，薄叶随后抖两次。
        self.wood(f, 615, -23, pan)
        self.swish(f, 0.122, 2920, -25, pan)
        self.swish(f + 3, 0.21, 1570, -29, pan - 0.12)

    def sneeze(self, inhale, out, pan):
        # 吸气上扬，气流骤散后降成低频喘息，全用滤波噪声。
        span = (out - inhale - 1) / 30
        t = time(span)
        u = t / span
        air = (1 - u) * self.room.noise(t, 490, 900) + u * self.room.noise(
            t, 1010, 1440
        )
        self.room.play(inhale, air * np.sqrt(u), -23, pan, 0.06)
        t = time(0.45)
        x = self.room.noise(t, 2650, 6900) * np.exp(-t / 0.026)
        x += self.room.noise(t, 860, 2220) * np.exp(-t / 0.037)
        x += 0.74 * self.room.noise(t, 280, 640) * np.exp(-t / 0.057)
        self.room.play(out, x, -20, pan, 0.12, 0.004)
        self.swish(out + 1.6, 0.141, 1850, -21, pan - 0.08)
        self.swish(out + 3.8, 0.21, 589, -23, pan - 0.17)

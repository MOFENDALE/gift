"""金绣 · C 局部表演（原图坐标）。

face(smile, blink, gaze_x, gaze_y) 只返回新 RGB 底图，姿态、耳朵和颏尖归外层。
smile 从藏牙至张口，0…0.35 藏齿，1 为母版。blink 0 睁、1 闭。
视线参数为原像素，范围 ±10，右下为正。运行 python -B face.py 作无写入自检。
"""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

_BOOK = Path(__file__).resolve().parents[1]
_C = Image.open(_BOOK / 'v41/art/C.png').convert('RGB')
assert _C.size == (1280, 1280)


def _ease(x):
    a = np.clip(x, 0, 1)
    return a * a * (3 - 2 * a)


def _curve(t, points):
    return np.interp(t, *zip(*points)).astype(np.float32)


def _mix(a, b, t):
    t = t.astype(np.float32, copy=False)
    return cv2.blendLinear(a, b, 1 - t, t)


def _sample(data, x, y):
    return cv2.remap(data, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


# 固定上须遮住上收的下颌。牙列和朱漆边每列整段平移，只有颏绒内侧吸收位移。
_JAW = (650, 630, 1060, 1000)
_jaw = np.asarray(_C.crop(_JAW))
_y, _x = np.mgrid[630:1000, 650:1060].astype(np.float32)
_col = _x[:1]

# fmt: off
_whisker = _curve(_col, [(650,746),(680,736),(695,729),(700,732),(710,729),(720,724),
    (735,716),(745,708),(760,702),(780,694),(800,683),(820,675),(840,668),(855,661),
    (871,652),(884,646),(888,645),(895,650),(911,658),(935,662),(956,672),(963,671),
    (970,672),(990,682),(1010,686),(1040,696),(1060,700)])
_lip = _curve(_col, [(650,747),(670,772),(700,799),(730,816),(760,825),(800,832),
    (840,835),(895,829),(940,818),(980,798),(1005,780),(1015,764),(1021,744),(1025,721),(1030,699),(1060,698)])
_stop = _curve(_col, [(650,785),(665,831),(690,858),(705,864),(750,885),(776,872),
    (800,905),(841,944),(872,964),(913,913),(948,875),(969,844),(988,843),
    (1005,819),(1020,788),(1044,762),(1060,728)])
_shift = _curve(_col, [(650,0),(655,16),(677,74),(701,112),(736,156),(770,177),
    (810,181),(848,180),(882,178),(946,179),(980,176),(1003,167),(1015,157),(1026,113),
    (1046,8),(1059,0)])
# fmt: on
_shift = cv2.GaussianBlur(_shift, (31, 1), 6) * _ease((_col - 650) / 8)
_mask = _ease((_y - _whisker + 0.8) / 2.2) * _ease((_x - 654) / 2) * _ease((1058 - _x) / 6)


def _mouth(amount):
    lift = (1 - amount**1.73) * _shift
    start = _lip + 5 - lift
    stay = 1 - np.clip((_y - start) / (_stop - start), 0, 1)
    # 暗缝在上须下缘，不跟下颌一起移动。
    jaw = _sample(_jaw, _x - 650, _y - 630 + lift * stay)
    shadow = (1 - amount) * 0.66 * _ease(1 - (_y - _whisker) / 14)
    jaw = _mix(jaw, np.full_like(jaw, (54, 10, 10)), shadow)
    return _mix(_jaw, jaw, _mask)


class _Eye:
    """C 的瞳、高光和下圈；V42 的象牙色活动帘与外梢。"""

    def __init__(self, closed, far):
        # fmt: off
        if far:
            self.box = (956, 335, 1100, 548)
            left = [(335,1003),(359,986),(412,964),(434,962),(450,970),(464,972),
                    (479,971),(496,962),(510,969),(521,979),(532,998)]
            right = [(335,1072),(370,1089),(410,1093),(491,1094),(509,1097),(539,1065)]
            top = [(956,436),(966,410),(980,378),(1000,353),(1028,337),(1063,340),(1100,364)]
            bottom = [(956,496),(973,518),(995,534),(1020,538),(1055,537),(1082,525),(1100,512)]
            opened = [(956,455),(965,440),(975,412),(991,385),(1008,368),(1028,360),(1046,360),(1078,367)]
            shut = [(960,476),(975,484),(1000,495),(1024,499),(1040,500),(1060,496),(1074,492),(1094,507)]
            iris = (1003, 455, 50, 70)
        else:
            self.box = (500, 362, 738, 577)
            left = [(362,510),(385,504),(425,508),(481,514),(526,524),(570,570)]
            right = [(362,680),(406,705),(456,728),(489,732),(516,722),(536,699),(565,672)]
            top = [(500,382),(546,380),(583,369),(624,365),(663,377),(694,397),(723,440),(738,477)]
            bottom = [(500,480),(523,518),(548,543),(585,567),(623,573),(659,570),(685,557),(710,540),(735,505)]
            opened = [(510,397),(530,404),(555,402),(583,391),(610,386),(641,392),(665,405),(690,424),(712,454),(727,491)]
            shut = [(510,512),(540,515),(559,502),(576,498),(600,505),(630,508),(654,505),(682,498),(712,485),(730,486)]
            iris = (645, 476, 70, 78)
        # fmt: on
        x0, y0, x1, y1 = self.box
        y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        self.x, self.y = x - x0, y - y0
        self.source = np.asarray(_C.crop(self.box))
        cx, cy, rx, ry = iris
        self.move = _ease((1 - np.hypot((x - cx) / rx, (y - cy) / ry)) / 0.36)
        # 不让远瞳的偏移牵动鼻饰、眼角和固定下环。
        self.move *= _ease((x - _curve(y, left) - 1) / 20)
        if far:
            self.move *= _ease(
                (
                    x
                    - _curve(
                        y, [(360, 966), (410, 961), (430, 964), (452, 971), (473, 971), (493, 966), (530, 983)]
                    )
                )
                / 16
            )
        self.visible = _ease((x - _curve(y, left)) / 6) * _ease((_curve(y, right) - x) / 6)
        floor = _curve(x, bottom) - y0
        self.visible *= _ease((y - _curve(x, top)) / 8) * _ease((floor - self.y) / 6)
        self.move *= _ease((self.visible - 0.93) / 0.07)
        self.up, self.down = _curve(x, opened) - y0, _curve(x, shut) - y0
        patch = _sample(closed, (x + 0.5) * 0.625 - 0.5, (y + 0.5) * 0.625 - 0.5)
        # 将原画的睫梢和绒底分开。旧帘缝只在局部补绒，不移动眉根。
        dist = self.y - self.down
        corner = _ease((x - 967) / 5) if far else _ease((730 - x) / 10)
        self.ink = (
            np.clip((238.0 - patch[:, :, 0].astype(np.float32)) / 177.0, 0, 1)
            * _ease((26 - abs(dist)) / 6)
            * corner
        )
        before = _sample(patch, self.x, self.down - 37)
        after = _sample(patch, self.x, self.down + 26)
        velvet = _mix(before, after, _ease((dist + 18) / 39))
        clean = _mix(patch, velvet, _ease((27 - abs(dist)) / 8))
        # 奶油色母版比 V42 偏暖，外缘用 C 本身的明暗接色。
        warmth = np.array([1, 13, 23], np.float32)
        tone = 0.32 + 0.62 * _ease((self.up + 45 - self.y) / 55)
        self.fur = np.clip(clean - tone[..., None] * warmth, 0, 255).astype(np.uint8)
        self.ink_color = np.full_like(patch, (65, 13, 10))
        if not far:
            peach = _ease((566 - x) / 50) * _ease((507 - y) / 69)
            self.fur = _mix(self.fur, np.full_like(patch, (217, 174, 153)), peach)
            self.ink *= _ease((x - 534) / 7)
        # C 的下圈弧线，临合前不随眼睫动。
        # fmt: off
        self.arc = _curve(x, ([(959,461),(971,496),(989,514),(1008,523),(1026,524),(1043,521),
                 (1056,516),(1066,504),(1078,482),(1088,461)] if far else
                 [(510,440),(530,462),(540,498),(554,522),(574,542),(595,553),(614,558),
                 (635,558),(653,556),(675,548),(697,535),(715,512),(724,486)]))-y0
        # fmt: on
        self.arc = cv2.GaussianBlur(self.arc, (15, 1), 4)
        self.outside = _ease((x - 1066) / 15 if far else (550 - x) / 13)
        self.ink[:3, :] = self.ink[-3:, :] = 0
        self.ink[:, :3] = 0
        self.ink[:, -3:] = 0

    def draw(self, blink, dx, dy):
        eye = self.source
        if blink < 1 and (dx or dy):
            eye = _sample(eye, self.x - dx * self.move, self.y - dy * self.move)
        if not blink:
            return eye
        line = self.up + (self.down - self.up) * blink
        d = self.y - line
        # 上帘落下，下绒临合时才内收；睫毛以原厚度沿外弧移动。
        ink = _sample(self.ink, self.x, self.down + d)
        close = _ease((blink - 0.6) / 0.4)
        gap = self.arc + (self.down - self.arc) * close - self.y
        lower = _ease(1 - gap / 5) * _ease((blink - 0.55) / 0.18)
        upper = _ease((7 - d) / 6)
        layer = _mix(eye, self.fur, np.maximum(np.maximum(upper, lower), self.outside * _ease(blink / 0.44)))
        rim = _ease((3.2 - abs(gap - 1)) / 1.8) * _ease((blink - 0.58) / 0.15) * (1 - _ease((blink - 0.78) / 0.18))
        rim *= (1 - self.outside) * _ease((d - 4) / 10)
        color = _mix(layer, self.ink_color, np.clip(ink + rim, 0, 1))
        return _mix(eye, color, self.visible * _ease(blink / 0.065))


_closed = np.asarray(Image.open(_BOOK / 'v42/art/bliss3.png').convert('RGB'))
assert _closed.shape == (800, 800, 3)
_eyes = [_Eye(_closed, far) for far in (False, True)]
del _closed


def face(smile, blink, gaze_x, gaze_y):
    """返回独立的 1280×1280 RGB；smile 1 与 blink 0 为 C，视线向右下为正。"""
    smile, blink = (max(0.0, min(1.0, float(v))) for v in (smile, blink))
    dx, dy = (max(-10.0, min(10.0, float(v))) for v in (gaze_x, gaze_y))
    out = _C.copy()
    if smile < 1:
        out.paste(Image.fromarray(_mouth(smile)), _JAW)
    if blink or dx or dy:
        for eye in _eyes:
            out.paste(Image.fromarray(eye.draw(blink, dx, dy)), eye.box)
    return out


if __name__ == '__main__':
    original = np.asarray(_C)
    assert np.array_equal(face(1, 0, 0, 0), original)
    assert np.array_equal(face(0, 1, -10, 10), face(0, 1, 10, -10))
    assert np.all(_stop > _lip + 5)
    for t in (0.0, 0.35, 0.6, 1.0):
        frame = face(t, 1 - t, 10, -10)
        assert frame.size == _C.size and frame.mode == 'RGB'
        delta = np.any(np.asarray(frame) != original, axis=2)
        for eye in _eyes:
            x0, y0, x1, y1 = eye.box
            assert delta[y0:y1, x0:x1].any()
            delta[y0:y1, x0:x1] = False
        delta[630:1000, 650:1060] &= _y >= _stop
        assert not delta.any()

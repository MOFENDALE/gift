"""六狮色板与可拆纹样。RGB 输入、无遮底的直通 RGBA 纹样。"""

from functools import lru_cache

import cv2 as cv
import numpy as np

# 朱墨、背光、绸面、向阳、眉绒、扣金、点翠、瞳下光。
_TABLE = {
    "red": "580F10 A1241F E34828 F77B49 FFF7DD FBBB51 B72715 FFBB48",
    "black": "1F1426 26243B 3C4057 666686 787190 EFA641 F45533 E78630",
    "gold": "692216 BE5C1E F9A327 FFD967 FFF5CC F2AA37 168F83 B05C1F",
    "white": "38253E 8491BA D8E8F6 FFF9F3 FFFDF6 DDA64C 3579C8 41ACE0",
    "jade": "132B35 095353 0C9785 65D3A7 FFF6D8 E3B741 C9EB7A 45C49E",
    "pink": "562036 BE365A F57391 FFB2AF FFF3E8 F7BC57 419E89 C34C68",
}


def palette(lion):
    return dict(
        zip(
            ["ink", "deep", "main", "light", "fur", "gold", "gem", "iris"],
            _TABLE[lion].split(),
        )
    )


def _color(s):
    return tuple(bytes.fromhex(s))


@lru_cache(maxsize=6)
def _ramp(lion, part):
    t = palette(lion)
    colours = [t[k] for k in ("ink", "deep", "main", "light")]
    # The short pile on the ears and tail has a lighter face than the satin cape.
    faces = {
        "head": [47, 102, 147, 191],
        "body": [47, 107, 153, 193],
        "tail": [46, 97, 136, 181],
    }
    stops = [0] + faces[part] + [245]
    lo = _color(colours[0])
    h = _color(colours[-1])
    samples = [
        (lo[0] * 0.36, lo[1] * 0.36, lo[2] * 0.36),
        *map(_color, colours),
        tuple((c + 255) * 0.5 for c in h),
    ]
    return np.uint8(
        np.stack([np.interp(np.arange(256), stops, a) for a in zip(*samples)], axis=1)
    )


def tint(rgb, lion, part="body"):
    """Dye the red fibres. Neutral paper, speculars and gilt edging stay put."""
    if lion == "red":
        return rgb.copy()
    r, g, b = cv.split(rgb)
    # The original uses warm red in shadow and scarlet orange in the lit planes.
    val = cv.transform(rgb, np.float32([[0.54, 0.32, 0.14]]))
    dye = _ramp(lion, part)[val]
    x = cv.subtract(r, g)
    y = cv.subtract(g, b)
    sat = cv.LUT(x, np.uint8(np.clip((np.arange(256) - 11) * 8, 0, 255)))
    ochre = cv.LUT(y, np.uint8(np.clip((79 - np.arange(256)) * 7, 0, 255)))
    a = cv.min(sat, ochre)
    # Preserve cream shadow planes, even next to rose silk and blue ink.
    warm = cv.LUT(b, np.uint8(np.clip((np.arange(256) - 70) * 3, 0, 225)))
    neutral = cv.LUT(x, np.uint8(np.clip((110 - np.arange(256)) * 5, 0, 255)))
    a = cv.min(a, cv.bitwise_not(cv.min(warm, neutral)))
    mask = cv.cvtColor(a, cv.COLOR_GRAY2RGB)
    return cv.add(
        cv.multiply(dye, mask, scale=1 / 255),
        cv.multiply(rgb, cv.bitwise_not(mask), scale=1 / 255),
    )


def motif(lion, kind, size=256):
    """The caller places and foreshortens the straight-alpha brush impression."""
    if lion == "red":
        return np.zeros((size, size, 4), np.uint8)
    from .silk import stamp

    return stamp(lion, kind, size)

"""逐张描线纸。只配对画面坐标；不推算关节、肢长或转角。"""

from bisect import bisect_right

from PIL import Image, ImageDraw

from model import PAL, stamp


def between(a, b, t):
    if isinstance(a, tuple):
        return tuple(between(x, y, t) for x, y in zip(a, b, strict=True))
    return round(a + (b - a) * t)


def expose(bank, f):
    keys = list(bank)
    assert keys == sorted(keys)
    i = bisect_right(keys, f)
    lo = keys[max(i - 1, 0)]
    hi = keys[min(i, len(keys) - 1)]
    if f == lo or lo == hi:
        return bank[lo]
    return between(bank[lo], bank[hi], (f - lo) / (hi - lo))


def previous(bank, f):
    return bank[max(k for k in bank if k <= f)]


class Paper:
    def __init__(self):
        self.im = Image.new("RGBA", (240, 256))
        self.d = ImageDraw.Draw(self.im)

    def flat(self, colour, *xy):
        self.d.polygon(xy, PAL[colour])

    def line(self, colour, *xy):
        self.d.line(xy, fill=PAL[colour])

    def patch(self, x, y, s):
        stamp(self.im, x, y, s)

    def paste(self, img, x, y):
        self.im.alpha_composite(img, (x, y))

    def finish(self):
        # 斜袖、领口的整数错阶至多产生窄缝。只在封闭缝内垫暗绒；不碰外轮廓和指尖。
        box = (70, 108, 198, 197)
        mask = self.im.getchannel("A").crop(box)
        ImageDraw.Draw(mask).rectangle(
            (0, 0, mask.width - 1, mask.height - 1), outline=0
        )
        ImageDraw.floodfill(mask, (0, 0), 128)
        assert mask.histogram()[0] <= 20
        self.im.paste(PAL["q"], box, mask.point(lambda v: 255 if not v else 0))
        return self.im

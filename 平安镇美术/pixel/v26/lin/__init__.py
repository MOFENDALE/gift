from functools import lru_cache

from palm import hand
from PIL import Image
from portrait import head

from .cloth import Paper, coat, lower, neck
from .dress import arm, shoe


@lru_cache(None)
def torso(view):
    b = Paper()
    lower(b, view)
    coat(b, view)
    neck(b, view)
    return b.im


def stand(style="B", height=240, view="three", mood="calm"):
    n, _top, wide, shift = {
        "A": (41, 14, 1.1, 9),
        "B": (35, 23, 1, 0),
        "C": (33, 25, 0.95, -2),
    }[style]
    b = Paper(240, max(256, height + 16))
    s = height / 240

    def piece(a, x, y, w, h):
        b.paste(
            a.resize((round(w * s), round(h * s)), 0)
            if a.size != (round(w * s), round(h * s))
            else a,
            round(x * s),
            round(y * s),
        )

    sy = 1 - shift / 174
    for x, y, far in [(13, 235, True), (-15, 239, False)]:
        leg = Paper()
        leg.weave("""#01210#
195 -10 -9 -8 -3 2 5 8 9
224 -8 -7 -6 -3 1 4 6 7
231 -7 -6 -5 -3 0 4 6 7""")
        shoe(leg, 0, y, far)
        piece(leg.im.crop((109, 195, 141, y + 1)), x - 11, 195, 32, y - 194)
    size = {160: 16, 240: 24, 320: 32}[height]

    def sleeve(near):
        x = (-24 if near else 31) * wide
        y = 136 + shift * 0.65 - (0 if near else 1)
        b.paste(
            hand("relax" if near else "far", size), round(x * s) - 40, round(y * s) - 40
        )
        a = arm(near)
        if not near:
            g = Image.new("RGBA", (42, 85))
            for j in range(85):
                t = round(min(1, j / 48) * 10 + max(0, (j - 48) / 37))
                g.paste(a.crop((0, j, 31, j + 1)), (t, j))
            piece(g, x - 24 * wide, 56 + shift, 39 * wide, y + 3 - 56 - shift)
        else:
            piece(a, x - 14 * wide, 54 + shift, 29 * wide, y + 3 - 54 - shift)

    sleeve(False)
    piece(
        torso(view).crop((72, 32, 168, 223)),
        -48 * wide,
        32 + shift,
        96 * wide,
        191 * sy,
    )
    sleeve(True)
    n = {160: 23, 320: 47}.get(height, n)
    b.paste(head(view, mood, size=n), -48, -{41: 14, 35: 23, 33: 25, 23: 39, 47: 7}[n])
    return b.im

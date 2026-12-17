"""阿禾童手 · 腕 (24, 24)，无底色与袖，贴好后再压近侧袖沿。"""

from PIL import Image

from .dots import DOTS

INK = {
    k: tuple(bytes.fromhex(c)) + (255,)
    for k, c in zip(
        "xstpLH", ("672e3a", "af5050", "e77e64", "ffb07e", "ffd19b", "ffedc1")
    )
}


def hand(key):
    x, y, dots = DOTS[key]
    image = Image.new("RGBA", (48, 48))
    pixels = image.load()
    for j, row in enumerate(dots.strip().splitlines(), y):
        for i, k in enumerate(row, x):
            if k != ".":
                pixels[i, j] = INK[k]
    return image

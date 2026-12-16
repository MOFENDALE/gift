"""林晚娘 · 腕锚 (40, 40)，牵手时阿禾腕锚 (58, 56)。"""
from PIL import Image

from .dots import ACTING, CELLS

_HANDS = CELLS | ACTING

INK = {swatch[0]: tuple(bytes.fromhex(swatch[1:] + 'ff')) for swatch in (
    'x633940', 'sa75c52', 'tda896d', 'pf2af86', 'Lffd1a3', 'Hffe1b3',
)}


def hand(key='relax', size=24):
    """返回独立的 80×80 RGBA 原格；仅 relax 和 far 另有 16、32 档。"""
    x, y, dots = _HANDS[size, key]
    canvas = Image.new('RGBA', (80, 80))
    for j, line in enumerate(dots.strip().splitlines(), y):
        for i, c in enumerate(line, x):
            if c != '.':
                canvas.putpixel((i, j), INK[c])
    return canvas

"""门后的人。复用外婆的五向脸稿，另画扶门、探身、招手的小全身。"""

import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '醒狮拜年小程序/tools/poses'))
from supper import portrait


def answer(i):
    # 左右门边取自同机位第 3–15 格，门扇始终挡住身后人物。
    edges = [
        (79, 80),
        (77, 83),
        (71, 85),
        (62, 81),
        (53, 82),
        (44, 86),
        (38, 88),
        (31, 91),
        (25, 94),
        (20, 99),
        (18, 102),
        (17, 104),
        (17, 107),
    ]
    l, r = edges[min(i, 15) - 3]
    phase = max(0, min(i - 9, 10))
    mx = [59, 60, 62, 64, 66, 67, 68, 69, 69, 68, 68][phase]
    up = [0, 1, 3, 5, 9, 12, 14, 16, 10, 7, 9][phase]
    img = Image.new('RGBA', (168, 256))
    d = ImageDraw.Draw(img)
    ink = '#401d30'
    cut = '#77243a'
    lit = '#c44a3c'
    gold = '#ffba53'
    peach = '#ffce8d'

    def band(a, b, c, w):
        d.line([a, b], c, w)

    d.ellipse((30, 197, 83, 204), '#ad522d')
    d.ellipse((38, 198, 82, 203), '#803533')
    for x in (46, 66):
        j = x - 3 if x < 50 else x + 4
        d.line([(x, 163), (x + 2, 181), (j, 199)], ink, 14)
        d.line([(x, 169), (x + 2, 182), (j, 196)], '#48405a', 10)
        x = j
        d.ellipse((x - 7, 195, x + 11, 202), ink)
        band((x - 5, 200), (x + 10, 200), '#d68855', 2)
    d.polygon([(40, 127), (mx - 2, 119), (mx + 12, 128), (79, 177), (32, 177)], cut, ink, 2)
    d.polygon([(50, 131), (mx + 8, 126), (71, 163), (45, 168)], lit)
    d.polygon([(53, 133), (67, 132), (73, 172), (44, 175)], '#c27758', ink, 1)
    band((45, 170), (72, 167), '#f5b56a', 2)
    band((51, 126), (64, 136), gold, 3)
    # 扶左侧扇的手收回身畔；另一只腕先抬，指尖再向掌内勾。
    a = (43, 134)
    b = (37, 149)
    c = (max(l + 2, 31), 140 + phase)
    for j, k in [(a, b), (b, c)]:
        band(j, k, ink, 13)
        band(j, k, lit, 10)
    d.ellipse((c[0] - 4, c[1] - 3, c[0] + 2, c[1] + 5), peach)
    e = (76, 152 - up // 3)
    w = (83 + min(6, up // 2), 151 - up)
    for size, color in [(15, ink), (12, '#a33237'), (8, '#d3523e')]:
        d.line([(mx + 2, 132), e, w], color, size, joint='curve')
    band((w[0] - 5, w[1] - 4), (w[0], w[1] + 4), gold, 3)
    x, y = w
    d.ellipse((x - 1, y - 5, x + 8, y + 2), ink)
    d.ellipse((x, y - 4, x + 7, y + 1), peach)
    band((x + 5, y - 2), (x + 10 - (i == 17) * 4, y - 3 - up // 3), peach, 3)
    band((x + 2, y - 1), (x + 1, y - 7), peach, 2)
    m = 'down' if i < 9 else 'warm' if i < 13 else 'soft' if i < 16 else 'joy' if i < 19 else 'soft'
    head = portrait(6 + phase // 3, 1, m).resize((55, 55), Image.Resampling.LANCZOS)
    img.alpha_composite(head, (mx - 27, 84 + phase // 4))
    larger = img.resize((197, 302), Image.Resampling.NEAREST)
    img = Image.new('RGBA', (168, 256))
    img.alpha_composite(larger, (-4, -26))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, l - 1, 256), 0)
    d.rectangle((r, 0, 167, 256), 0)
    return img

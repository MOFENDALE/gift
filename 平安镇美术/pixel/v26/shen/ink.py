"""沈阿婆 · 240×256 原粒画纸。点阵句点留底，横织谱右端不含。"""

from PIL import Image, ImageDraw

SWATCH = '''
#21182e 022203c 12c304c 2344962 3466380 4688899
5463954 6686076 7928da0 8c4c2ce 9eee9dd !fff6d9
X633940 Ya75c52 Zda896d Uf2af86 Vffd1a3 Wffe1b3 Lfff5d6 I412031
nF79878 oDB6654 j894031
k43253c a581f39 b782039 c9e2540 dc33343 ee55146 ff77a52
q713b3b r9e533a sbc723f tdc9854 uf4bb68 vffe28c
A153047 B173f53 D176d71 E168578 G52b894 Hbdffe1
'''
INK = {s[0]: (*bytes.fromhex(s[1:]), 255) for s in SWATCH.split()}


class Paper:
    def __init__(self):
        self.im = Image.new('RGBA', (240, 256))
        self.draw = ImageDraw.Draw(self.im)

    def dots(self, x, y, rows):
        for j, row in enumerate(rows.strip().replace('/', '\n').splitlines(), y):
            for i, c in enumerate(row, x):
                if c != '.':
                    self.im.putpixel((i, j), INK[c])

    def silk(self, color, *points):
        self.draw.line(points, INK[color])

    def bands(self, score):
        # 每行给一条横向配色和各色起笔列。折点之间逐行织，不缩放成图。
        for block in score.strip().split(';'):
            colors, *rows = block.strip().splitlines()
            prev = None
            for line in rows:
                y, *xs = map(int, line.split())
                assert len(xs) == len(colors) + 1 and xs == sorted(xs), (colors, line)
                if prev is None:
                    last, prev = y - 1, xs
                assert y > last
                for j in range(last + 1, y + 1):
                    row = [a + round((b - a) * (j - last) / (y - last)) for a, b in zip(prev, xs)]
                    for c, l, r in zip(colors, row, row[1:]):
                        if l < r and c != '.':
                            self.draw.line((l, j, r - 1, j), INK[c])
                last, prev = y, xs

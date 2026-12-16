"""阿禾的格纸。x 从脚锚算，y 从画框顶算，. 保留纸下的颜色。"""

from PIL import Image

SWATCH = """k180f21 b271b30 p37283e u514058 s736081 w967785
O21182e A222c46 B304160 C405572 D587390 E8495aa
X633940 Ya75c52 Zda896d Uf2af86 Vffd1a3 Wffe1b3
Lfff5d6 I412031 i894031 nfa9a77 jdc705e
m421d37 a661c37 r942038 cbe2b3c tdf3b39 vfa5540 hff8260
q753638 gd1803a yffb744 fffe28c zfff6c7
l815059 oae6e5b eda9962 dffc983 Kffdd9f Nffedbf
T173f53 G176d71 J249584 H52d7ba"""
INK = {v[0]: bytes.fromhex(v[1:] + "ff") for v in SWATCH.split()}


def paper():
    return Image.new("RGBA", (240, 256))


def stamp(im, x, y, dots):
    for j, row in enumerate(dots.strip("\n").replace("/", "\n").splitlines(), y):
        for i, c in enumerate(row, x + 120):
            if c != ".":
                im.putpixel((i, j), tuple(INK[c]))


def bands(im, data, x=0, y=0):
    """每行给出颜色起点和最右开边，跨行长褶只在原格换阶。"""
    for block in data.strip().split(";"):
        key, *lines = block.strip().splitlines()
        prev = None
        for line in lines:
            j, *marks = map(int, line.split())
            assert len(marks) == len(key) + 1, (key, j, marks)
            if prev is None:
                prev, last = marks, j - 1
            for k in range(last + 1, j + 1):
                runs = [
                    a + round((b - a) * (k - last) / (j - last))
                    for a, b in zip(prev, marks)
                ]
                for c, left, right in zip(key, runs, runs[1:]):
                    if left < right and c != ".":
                        im.paste(
                            tuple(INK[c]),
                            (120 + x + left, y + k, 120 + x + right, y + k + 1),
                        )
            last, prev = j, marks


def shade(im):
    tint = {
        tuple(INK[c]): tuple(INK[b])
        for c, b in zip("hvtcrKNDCJHfyUV", "vtcraeKCBGJygZU")
    }
    im.putdata([tint.get(px, px) for px in im.get_flattened_data()])
    return im

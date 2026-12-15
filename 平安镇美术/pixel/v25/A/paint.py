"""牡丹纸狮 / A。逐格选取原片底色，在 192 的格子上直接落笔。"""

from pathlib import Path
from PIL import Image

P = Path(__file__).resolve().parent
# 稿纸的字母是落色，不擦掉空格下的旧毛。
INK = dict(
    zip(
        "eabcdfkmpvxnorguGhLjWiTt",
        """fff9e8 fff1d9 f5d9c5 e7b7a6 b97968 854137
381e25 532a2c 49202a 65222c 8e2b32 774033 ca8050 b33e32 e69738 d36635 ffc568 973732 ffe39a f98a72 fff7d5 df594c 36c4aa 158b80""".split(),
        strict=True,
    )
)
# 旧图烘焙得到的相近中间色合并成团；暖绒、粉颊、锈红漆与暗金不要混在同一条灰阶。
colors = (
    list(INK.values())
    + """f5e5d0 f4dfd5 ebc9bd d59c91 be887d 9f605c 864643 753939 612c2e 642b23 a54c3b c3624f d5776a e99386 f6ab94 fcc2aa f6a882 f6996d ffc387 f8ae5a fbd192 f6b560 e6924e d37e45 c36c3c b15636 a94b2b 873826 762932 982d28 c1432c d74b2f ea5533 f86b42 f68a4b f9ab57 f3ca69 9a4738 b13727 c43429 d74430 79382c 46222b 642f32 7b443a 91513d 975b51 ae766b 937267 c1a39a dac7b8 90716a d9cabc ebdccb f2e4cd f6e7c5 dbe5d7 bfd0cc 9eaeae 82898b 62757b 1d3939 254448 075352 056555 078070 109688 32af93 60d1b3 506c58 96734e c99a5b b7aba0 6b5050""".split()
)
RGB = {i: tuple(bytes.fromhex(c)) + (255,) for i, c in INK.items()}
book = {}
for line in (P / "brush.txt").read_text("utf8").splitlines():
    if line.startswith(":"):
        tag = line[1:]
        book[tag] = []
    else:
        book[tag].append(line)


def base(src):
    pal = Image.new("P", (1, 1))
    pal.putpalette(bytes.fromhex("".join(colors)))
    im = src.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE).convert("RGBA")
    im.putalpha(src.getchannel("A"))
    im.paste((0, 0, 0, 0), mask=src.getchannel("A").point(lambda a: 255 - a))
    return im


def stamp(im, tag, x, y):
    for dy, row in enumerate(book[tag]):
        for dx, c in enumerate(row):
            if c not in " .":
                im.putpixel((x + dx, y + dy), RGB[c])


def draw(key):
    pose = {"rest": "ball", "side": "stand", "shut": "stand", "squint": "stand"}.get(key, key)
    src = Image.open(P.parent / "O" / f"{pose}.png")
    im = base(src)

    def paint(tag, x, y):
        stamp(im, tag, x, y)

    if pose == "stand":
        paint("beard", 44, 122)
        paint("jaw", 48, 123)
        paint("shimmer", 63, 127)
        paint("quiet", 46, 112) if key != "shut" else paint("throat", 46, 112)
        paint("tuft", 95, 62)
        paint("fluff", 37, 61)
        paint("lash", 93, 70)
        paint("root", 91, 74)
        paint("almond", 91, 80)
        paint("amber", 46, 78)
        paint("mist", 34, 103)
        paint("fluff", 102, 110)
        paint("nose", 65, 89)
        paint("pad", 40, 181)
        paint("tip", 154, 102)
        paint("thread", 104, 139)
        paint("silk", 137, 143)
        paint("petal", 129, 133)
        paint("gold", 111, 143)
        if key == "side":
            paint("glint", 96, 83)
            paint("glint", 47, 81)
            paint("iris", 88, 81)
            paint("far", 43, 78)
        if key == "squint":
            paint("down", 90, 72)
            paint("eyefold", 87, 78)
            paint("down", 35, 71)
            paint("tassel", 37, 76)
    elif pose == "ball":
        paint("beard", 42, 128)
        paint("jaw", 46, 128)
        paint("quiet", 44, 119) if key != "rest" else paint("throat", 44, 119)
        paint("far", 41, 90)
        paint("iris", 92, 95)
        paint("nose", 64, 98)
        paint("mist", 35, 111)
        paint("lash", 91, 82)
        paint("root", 89, 88)
        paint("shimmer", 96, 79)
        paint("tuft", 94, 74)
        paint("fluff", 104, 117)
        paint("petal", 131, 134)
        paint("silk", 140, 144)
        paint("tip", 158, 101)
        paint("shimmer", 68, 144)
    else:
        tilt = pose == "tilt"
        x = 46 if tilt else 48
        y = 108 if tilt else 102
        paint("beard", x - 3, y + 10)
        paint("jaw", x + 2, y + 12)
        paint({"tilt": "listen", "up": "kiss", "joy": "laugh"}[pose], x, y)
        if tilt:
            paint("shag", 76, 136)
            paint("shimmer", 58, 125)
        if pose == "joy":
            paint("smile", 49, 112)
            paint("cheek", 95, 106)

        if tilt:
            paint("amber", 45, 72)
            paint("almond", 91, 84)
            paint("lash", 94, 72)
            paint("root", 92, 76)
            paint("fluff", 103, 111)
            paint("tuft", 99, 65)
            paint("mist", 35, 98)
            paint("nose", 67, 86)
        elif pose == "joy":
            paint("lid", 91, 75)
            paint("soft", 96, 85)
            paint("join", 93, 89)
            paint("turn", 91, 87)
            paint("fold", 97, 94)
            paint("farclose", 43, 73)
        else:
            paint("sun", 52, 65)
            paint("iris", 97, 78)
            paint("tuft", 105, 62)
            paint("lash", 99, 66)
            paint("root", 97, 70)
        paint("petal", 130, 132)
        paint("silk", 140, 140)
        paint("tip", 157, 103)
    if pose == "stand" and key != "shut":
        paint("curve", 47, 118)
    if key == "ball":
        paint("curve", 45, 125)
    if key == "rest":
        paint("closefur", 49, 125)
    if key == "shut":
        paint("closefur", 51, 118)
    paint("hock", 102 if pose == "stand" else 104, 172)
    if pose != "ball":
        paint("heel", 132 if pose == "stand" else 140, 179)
        paint("rim", 57, 157)
    else:
        paint("claw", 29, 170)
    im.putalpha(src.getchannel("A"))
    return im


if __name__ == "__main__":
    for name in ("stand", "tilt", "ball", "joy", "up", "side", "shut", "rest", "squint"):
        draw(name).save(P / f"{name}.png")

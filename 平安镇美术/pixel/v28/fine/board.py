"""从 O 重绘 B/C 与四张对照；不改 O、不写出中间序列。"""

from check import POSES, check, old, pixel, root
from PIL import Image, ImageDraw
from reference.board import text

INK = "#192538"
PANEL = "#34475b"
SEA = "#90d7cc"
PAPER = "#fff1d8"
DUST = "#b4c7d1"
GRADES = ("A    原狮  /  192", "B    保形  /  384", "C    加针  /  384")


def place(sheet, im, x, y, size):
    patch = im.resize(size, Image.Resampling.NEAREST)
    sheet.paste(patch, (x, y), patch)


def sheet(title, subtitle, w, h, gap=12):
    width = w * 3 + gap * 2 + 72
    p = Image.new("RGB", (width, h * 5 + gap * 4 + 201), INK)
    text(p, 36, 23, "回灯渡    /    " + title, 35, PAPER)
    text(p, 37, 82, subtitle, 21, DUST)
    for j, label in enumerate(GRADES):
        x = 36 + j * (w + gap)
        text(p, x, 128, label, 24, SEA if j == 1 else "#f4ce8c")
    return p


def cell(canvas, i, j, w, h, label):
    x, y = 36 + j * (w + 12), 177 + i * (h + 12)
    d = ImageDraw.Draw(canvas)
    d.rectangle((x, y, x + w - 1, y + h - 1), PANEL)
    text(canvas, x + 14, y + 10, label, 18, DUST)
    return x, y


def build():
    all_poses = sheet("同格看五姿", "A 整数放大两倍，B、C 以原尺寸排入。脚线、透明边界与每一格的表情都以 A 为准。", 384, 394)
    faces = sheet("认脸", "同一取窗，A 四倍、B 和 C 两倍。看眉帘、眼珠、嘴角和乳牙；只比较同一行。", 512, 518)
    detail = sheet("顺着原画落针", "每行从同一幅站姿截取 120 × 80 细格。A 八倍，B 和 C 四倍。", 480, 368)
    phone = Image.new("RGB", (390, 858), INK)
    text(phone, 12, 10, "回灯渡   /   手机宽度模拟", 19, PAPER)
    text(phone, 12, 46, "按 960 宽场景中 250 宽角色框折算为 102 格", 14, DUST)
    for j, label in enumerate(("A   原狮", "B   保形", "C   加针")):
        text(phone, 31 + j * 130, 85, label, 16, SEA if j == 1 else "#f4ce8c")
    for i, (name, f, word) in enumerate(POSES):
        src = Image.open(pixel / f"v25/O/{name}.png")
        assert old(f).tobytes() == src.tobytes()
        images, _ = check(src)
        label = f"F{f}    {word}"
        yy = 122 + i * 139
        ImageDraw.Draw(phone).rectangle((6, yy, 383, yy + 131), PANEL)
        text(phone, 14, yy + 3, label, 13, DUST)
        for j, im in enumerate([src, *images]):
            if j:
                path = root / "ABC"[j]
                path.mkdir(exist_ok=True)
                im.save(path / (name + ".png"))
            x, y = cell(all_poses, i, j, 384, 394, label)
            place(all_poses, im, x, y + 4, (384, 384))
            x, y = cell(faces, i, j, 512, 518, label)
            unit = 1 if j else 2

            def crop(x0, y0, w, h, image=im, unit=unit):
                return image.crop((x0 // unit, y0 // unit, (x0 + w) // unit, (y0 + h) // unit))

            place(faces, crop(46, 48, 256, 240), x, y + 36, (512, 480))
            place(phone, im, j * 130 + 14, yy + 23, (102, 102))
            if not i:
                for k, (xx, top, tag) in enumerate(
                    (
                        (100, 92, "额镜  /  金口与斜光"),
                        (88, 244, "收须  /  绒尖叠色"),
                        (194, 248, "红被  /  折结、铃串与绣边"),
                        (62, 302, "前掌  /  腕口和趾缝"),
                        (248, 186, "尾帚  /  三束交叠"),
                    )
                ):
                    x, y = cell(detail, k, j, 480, 368, tag)
                    place(detail, crop(xx, top, 120, 80), x, y + 42, (480, 320))
    text(phone, 12, 818, "390 像素宽   ·   最近邻一次采样   ·   非真机", 14, DUST)
    for name, canvas in [("board", all_poses), ("face", faces), ("zoom", detail), ("phone", phone)]:
        canvas.save(root / (name + ".png"))


if __name__ == "__main__":
    build()

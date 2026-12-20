"""Make the six-way reference print. Check the shared plate and every export."""

from itertools import combinations

from PIL import Image, ImageChops, ImageDraw, ImageFont
from studio import ART, HERE, NAMES, PAPER, POSES, SIZE


def load(pose, k):
    pic = Image.open(ART / f"{pose}-{k}.png")
    pic.load()
    assert pic.size == SIZE and pic.mode == "RGB"
    return pic


def check():
    # Changes must stay inside the belly window. The face and toes are registration marks.
    for pose, box in zip(
        POSES,
        [
            (330, 1020, 1330, 1520),
            (590, 935, 1430, 1370),
            (335, 955, 1150, 1500),
            (340, 425, 1400, 1320),
        ],
    ):
        group = [load(pose, k) for k in NAMES]
        for a, b in combinations(group, 2):
            delta = ImageChops.difference(a, b)
            x, y, r, t = delta.getbbox()
            assert x >= box[0] and y >= box[1] and r <= box[2] and t <= box[3], (
                pose,
                x,
                y,
                r,
                t,
            )
        print(pose, "OK")


def sheet():
    canvas = Image.new("RGB", (6480, 1440), PAPER)
    pen = ImageDraw.Draw(canvas)
    title = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 44)
    small = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 28)
    for i, (k, name) in enumerate(
        {"44": "纯红原版", "45": "乳白层绒", **NAMES}.items()
    ):
        pic = load("rest", k)
        x = i * 1080
        label = "V4." + k[-1] if k.isdigit() else k
        pen.text((x + 55, 28), label + "   " + name, font=title, fill="#822917")
        pen.text(
            (x + 1026, 60), "金绣  /  同姿卧稿", font=small, fill="#9b6a4a", anchor="rm"
        )
        canvas.paste(pic.resize((1080, 810), Image.Resampling.LANCZOS), (x, 104))
        canvas.paste(pic.crop((303, 1070, 1323, 1530)), (x + 30, 945))
        if i:
            pen.line((x, 28, x, 1404), fill="#e2c5a1", width=2)
        pen.line((x + 30, 918, x + 1050, 918), fill="#e2c5a1", width=2)
    canvas.save(HERE / "six.png")


if __name__ == "__main__":
    sheet()
    check()

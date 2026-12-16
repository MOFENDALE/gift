"""着装前可独立运行。实测关节、鞋与头胸转面；虚线是髋心垂投而非重心。"""

from acting import HERE, pose, pt
from PIL import Image, ImageDraw, ImageFont
from v27.wave.step import boot
from v28.mom.rig import offset, point

GOLD = "#ffd479"
BG = "#172035"
TYPE = "#fee3be"
TEAL = "#8ce5cc"


def label(d, x, y, t, n=28, c=TYPE, font="msyh.ttc"):
    d.text((x, y), t, fill=c, font=ImageFont.truetype(font, n), anchor="lm")


def model(f):
    r = pose(f)
    im = Image.new("RGB", (220, 270), "#28334a")
    d = ImageDraw.Draw(im)

    def xy(p):
        return offset(p, -130, 0)

    def dot(p, w, h, c):
        x, y = p
        d.ellipse((x - w, y - h, x + w, y + h), c)

    def strip(a, b, widths, c):
        u = []
        v = []
        x, y = b[0] - a[0], b[1] - a[1]
        length = (x * x + y * y) ** 0.5
        for i, (left, right) in enumerate(widths):
            p = point(a, b, i / (len(widths) - 1))
            u.append(offset(p, -left * y / length, left * x / length))
            v.append(offset(p, right * y / length, -right * x / length))
        d.polygon(u + v[::-1], c)

    root = r["rootX"] - 130
    pelvis = (root + r["hip"], 151 + r["drop"])
    waist = (pelvis[0] + round(r["lean"] / 3), 129 + r["drop"])
    rib = (root + r["lean"], 103 + r["drop"] - r["breath"])
    neck = offset(rib, 0, -21)
    head = offset(neck, round(r["lean"] / 3), -29 + r["nod"])
    for x in range(0, 220, 20):
        d.line((x, 10, x, 255), "#303c53")
    d.line((0, 255, 220, 255), "#9193a0")
    for j in range(153, 256, 5):
        d.line((pelvis[0], j, pelvis[0], j + 1), TYPE)
    for s, c in [("far_", "#9e5778"), ("near_", "#ef947b")]:
        hip, knee, ankle = [xy(pt(r, s + q)) for q in ("hip", "knee", "ankle")]
        strip(hip, knee, [(9, 10), (11, 12), (10, 10), (7, 8), (6, 6)], c)
        dot(knee, 6, 6, c)
        strip(knee, ankle, [(5, 5), (7, 6), (7, 6), (5, 4), (4, 3)], c)
        dot(knee, 3, 3, TYPE)
        key = r[s + "boot"]
        a = boot(key.removeprefix("r_"), key.startswith("r_"), s == "near_")
        im.paste(c, (ankle[0] - 24, r[s + "soleY"] - 19, ankle[0] + 24, r[s + "soleY"] + 1), a)
        if r[s + "plant"]:
            x, y = xy(pt(r, s + "foot"))
            d.line((x - 5, y + 1, x + 5, y + 1), GOLD, 2)

    def arm(s, c):
        sh, el, wr = [xy(pt(r, s + q)) for q in ("shoulder", "elbow", "wrist")]
        strip(sh, el, [(7, 7), (8, 7), (6, 6), (5, 5)], c)
        dot(sh, 7, 7, c)
        dot(el, 5, 5, c)
        strip(el, wr, [(5, 5), (5, 6), (4, 4), (3, 3)], c)
        dot(el, 2, 2, TYPE)
        dot(wr, 3, 3, GOLD)
        vec = point(el, wr, 1.55)
        strip(wr, vec, [(3, 3), (5, 5), (2, 4)], TYPE)

    arm("far_", "#458999")
    strip(waist, pelvis, [(15, 15), (20, 20), (21, 21)], "#c46387")
    dot(pelvis, 21, 11, "#c46387")
    d.line([xy(pt(r, q + "_hip")) for q in ["near", "far"]], TYPE, 2)
    strip(neck, waist, [(9, 10), (22, 22), (19, 20), (16, 17), (15, 15)], "#8094d2")
    dot(rib, 20, 19 + r["breath"], "#849de1")
    strip(neck, head, [(7, 8), (6, 7), (6, 7)], "#e1a37a")
    d.line([pelvis, waist, rib, neck], "#534982", 2)
    d.line([xy(pt(r, q + "_shoulder")) for q in ["near", "far"]], TYPE, 2)
    chest = ["front", "half", "three", "between", "edge", "side"].index(r["chest"])
    d.line([offset(neck, 0, 5), offset(rib, chest * 3, 0), offset(waist, chest * 2, 0)], "#ceddee", 2)
    arm("near_", TEAL)
    face = ["front", "bias", "half", "oblique", "three", "between", "edge", "side"].index(r["view"])
    dot(head, 17, 21, TYPE)
    dot(offset(head, -face, -23), 10, 9, "#e2a56c")
    dot(offset(head, face * 2, 8), 6, 10, TYPE)
    p = offset(head, face * 2, 3)
    d.line((p[0] - 9, p[1], p[0] + 7 - abs(face) // 2, p[1]), "#663751", 2)
    dot(offset(p, 3 * r["gaze"], 0), 2, 1 if r["blink"] else 3, BG)
    return im


if __name__ == "__main__":
    out = Image.new("RGB", (2420, 2610), BG)
    d = ImageDraw.Draw(out)
    label(d, 60, 75, "冬青袄   /   见人先回首，落跟再抬臂", 61, font="simkai.ttf")
    label(
        d,
        65,
        164,
        "林晚娘   ·   着装前排练     /    蓝胸线   粉胯线   青臂   橙腿   金色承力点    ·    虚线为髋心垂投    ·    掌只示长轴",
        30,
        TEAL,
    )
    fs = [0, 5, 13, 20, 26, 32, 36, 46, 55, 62, 70, 75, 82, 92, 103, 115, 122, 129, 135, 149]
    for i, f in enumerate(fs):
        x, y = 55 + i % 5 * 466, 207 + i // 5 * 596
        r = pose(f)
        out.paste(model(f).resize((440, 540), 0), (x, y))
        label(
            d,
            x + 6,
            y + 562,
            f"F{f:03}   "
            + [
                "侧望",
                "眼动",
                "转颈",
                "压左",
                "探右",
                "着地",
                "沉髋",
                "追脚",
                "双撑",
                "提肘",
                "送臂",
                "过平",
                "立掌",
                "邀请",
                "再展",
                "内收",
                "回肘",
                "指落",
                "摆回",
                "看定",
            ][i],
            27,
        )
        label(d, x + 215, y + 562, "膝 " + str(r["near_kneeX"]) + "  腕 " + str(r["far_wristY"]), 22, TEAL)
    out.save(HERE / "body.png")

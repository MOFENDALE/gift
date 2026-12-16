"""按演员左右链分深度绘制；共握单层。"""

from math import radians, sin

from PIL import Image, ImageDraw
from v27.mom.face import COLORS, MARKS, portrait, stamp
from v28.palm import grip

from .clothes import arm, boot, fingers, jacket, skirt
from .draft import depth
from .pose import pick


def reveal(a, yaw):
    """画左回头：从颧骨后先见睫根，额簪先见枝再见珠。反向同格退回。"""
    if 106 <= yaw <= 122:
        # 后脑稿：鬓角、耳垂按先后向右让出脸，保留原坠子的摆幅。
        step = 1 if yaw >= 117 else 2 if yaw >= 112 else 3
        a.paste(a.crop((40, 32, 57, 61)), (40 + step, 32))
        hair = a.crop((40, 0, 74, 15))
        a.paste((0, 0, 0, 0), (40, 0, 74, 15))
        a.paste(hair, (40 + step, 0))
        stamp(a, 39, 43, "kbbk/" * 2 + "kbpk/" * 4 + "kbbk/" * 9 + "kbk/kk")
        if step == 1:
            stamp(
                a,
                31,
                34,
                "kaax/adhhd/adhhhh/ahhhhh/akhhhh/akxlhh/axihhh/adhhhh/adhhhh/adhhdd/adxddd",
            )
        elif step == 2:
            stamp(
                a,
                30,
                32,
                "kkaax/kaxhda/axdhhhd/ahhhhhh/ahhhhhh/ahhhhhhh/akaxhhhhh/axkklhhhh/adIihhhhd/ahxhhhhhhd/ahhhhhhhd/ahhnnnhdd/ahhhhnnhd/.adhhhhhd/.adhhhhhd/..adhhhhd/..addhhhd/...axdhhd/...addhhd/....ahhd/....adhd/.....add/......aa",
            )
        else:
            stamp(
                a,
                29,
                30,
                "kkkkaak/kkahhhdak/kaadhhhhd/kaaxxxhhhd/.adhhlhhhd/.ahhlllhhhd/.ahlllllhhd/.ahxxallhhhd/.abkkkalhhhd/.axkWkllhhhd/.adIIkllhhhd/.ahiidhhhhhd/.ahhhhhhhhdd/ahLhhnnnhhdd/aLLhhhnnnhdd/axhhhhhhhhdd/.ahhhhhhhhdd/..ahhhhhhhdd/..adhhhhhhdd/..adhhhhhhdd/..axchhhhhdd/..aoxhhhhhdd/...adhhhhhdd/...adhhhhdx/...adhhhdx/....adhdx/.....aax",
            )
            stamp(
                a,
                31,
                49,
                "adhhhhhhdd/axcchhhhdd/axohhhhhdd/.adhhhhhdd/.ahhhhhddx/.adhhhddx/..adhddx/..addxa/...aaa",
            )
    elif 97 <= yaw < 106:
        # 尚未正侧，鼻尖先出两粒，眼尾藏在鬓边。
        stamp(
            a,
            31,
            31,
            "kkadhhhhhdaa/kadhhhhhhhhdd/adxaaaxhhhhhh/adhhlhxahhhhh/ahhllllllhhhh/ahhllllllhhhh/ahhhxaxllhhhh/.abkkkkaxlhhh/.akWkkWkllhhh/.akIIkWdllhhh/.ahiikhlllhhh/ahhddhllllhhh/ahhhhnnnnhhhh/ahhhhhnnhhhhh",
        )
        stamp(a, 43, 33, "hhhhhd/" * 12 + "hhhhhd")
        if yaw >= 100:
            # 鬓角随颧骨打开，耳坠留在耳垂下，不把完整侧脸提前亮出。
            stamp(
                a,
                33,
                27,
                "bkkkaakpppppp/bkkaakkkpppppp/bkdddaakkpppppp/kadhhhhdaakppppppk/adhhhhhhdaakbpppppk",
            )
            stamp(
                a,
                42,
                31,
                "aakpppppppk/daakppppppk/hdaakpppppk/hhdaakppppk/hhhdakbpppk/"
                + "hhhdakbbppk/" * 16
                + "hhdxakbbppk/hdxakbbpppk/dxakbbpppk/xakbbpppk/akbbpppk/kbbpppk/kbbppk/kbbpk/kbbk/kkk",
            )
            a.paste((0, 0, 0, 0), (27, 43, 30, 48))
            stamp(a, 30, 43, "aLh/aLL/ahh/axd/.aa")
            stamp(a, 32, 38, "abkkkaxl/akWkkWdl/aiIkWdhh/ahixhhh")
        else:
            stamp(a, 40, 30, "hhhhhdddaaak/hhhhhhdxddaak/hhhhhhhdddaaak/hhhhhhhhhhhdak")
            stamp(a, 47, 34, "hhhdak/" * 15 + "hhdxak/hdxak/dxak/xak/ak/k")
            stamp(a, 32, 33, "dhxaaaxlhhh/haxdlllaahh/hldlllllhxh/hlllllllllh")
            stamp(a, 33, 44, "hhhnnonnhh/llhhnnhhhl/hhllllllhh/hhllllllhh")
    elif 57 <= yaw <= 69:
        if yaw >= 65:
            stamp(a, 33, 15, "..cc/..cycc/.cggygcc/cgygccc/.cc")
        elif yaw >= 61:
            stamp(
                a,
                29,
                12,
                "...cc/..cygc/.cgrgyc/.cygmgc/cgmyggccc/cygggygygccc/.cggccgggygc/.cg...cccc/.cy/.g/.y/.tt/tjvt/tev/.t",
            )
        else:
            stamp(
                a,
                24 if yaw <= 58 else 26,
                11,
                "....ccc/...cyygc/...cgrgcc/..cgyfgyyc/..cgrmrggc/.cygmfgcc/...cgygygcccggc/.cygmrgcgyfyygygc/.cgggcccygygggcc/..cg.cg.ccccc/..cy..y/..yg..g/..cg..y/..tt..g/.tjvt.t/.tjet/..tv/..t",
            )
            stamp(
                a,
                29,
                33,
                "aaxax/aahlhx/aahllll/aahllll/aahxax/aabkkkal/aaxkWkWl/aahkIIkl/aahiiddl/aahhhhdl/ahhllnnhl/ahhhhnnLl/ahhhllLLl/aahhhhdxl/aahhhhhll/.ahhhhhh",
            )
            if yaw <= 58:
                stamp(
                    a,
                    29,
                    37,
                    "aahxaxl/aabkkkkal/aaxkWkkWl/aahkIIkWl/aahiikLll/aahhhdlll/aahhlnnhl/ahhllhnlL/ahhllllLL/aahhllldL/aahhhhhxl/.ahhhlllx",
                )
                stamp(a, 31, 49, "ahhhllllll/adhxonnolh/adhxccccch/.ahhdonod/.adhhhFF")


def head(p):
    angle = p.head_angle
    v = pick(
        abs(angle),
        [
            (0, "front"),
            (7, "bias"),
            (16, "half"),
            (26, "oblique"),
            (36, "three"),
            (57, "between"),
            (70, "edge"),
            (80, "side"),
            (106 if angle < 0 else 109, "rear"),
            (153, "back"),
        ],
    )
    if v in ("oblique", "three") and abs(p.pitch) >= 12:
        v = "down"
    mood = "curious" if p.mood == "attend" else p.mood
    left = angle < 0
    # 左侧转身只对调脸底，簪花固定演员右，转到远面隐去；衣、足另画。
    key = (
        "left-" + v if left and v in ["bias", "half", "oblique", "three", "down"] else v
    )
    a = portrait(key, mood, p.lid, p.gaze, p.swing, round(p.swing * 0.5)).copy()
    if v in MARKS:
        x, r, _n, m, _c = MARKS[v]
        y = 40 if v == "down" else 37
        if p.gaze == 2 and not p.lid and mood != "laugh":
            stamp(
                a, x, y, "...xxxa/abkkkkkkax/.akWWWWIIx/..dWWWkFWk/...hWWkiid/....hddxx"
            )
            if v in ("edge", "side", "between"):
                stamp(
                    a,
                    x,
                    y,
                    "...xxxa/abkkkkkkax/.akWWWkkkx/..dWWWkWkk/...hWWkiIk/....hddxx",
                )
            if p.mood == "attend":
                stamp(
                    a,
                    x,
                    y,
                    "...xxxa/daxaaaaxax/.abkkkkkkax/..dLWLIkkk/...hLLkWIk/....hxiia",
                )
            if r and v not in ["edge", "between"]:
                stamp(
                    a,
                    r,
                    y + int(v == "down"),
                    "..xax/..akkkkb/.aWWIIka/.LWWkFi/..hkiid/...hd",
                )
        if mood in ["smile", "laugh", "warm"]:
            stamp(a, x + 1, y + 7, "hnnonnh/.dnno")
        if mood == "curious" and v not in ["edge", "side", "between"]:
            stamp(a, m, 50 + 2 * (v == "down"), "..nnoo/.xcccax/..dooF")
    if left and v not in ("back", "front"):
        if key == v:
            for y in range(9, 31):
                for x in range(10, 48):
                    if a.getpixel((x, y)) in [COLORS[k] for k in "cgyfrmtvje"]:
                        a.putpixel(
                            (x, y), COLORS["p"] if x > 30 and y < 21 else (0, 0, 0, 0)
                        )
            stamp(a, 29, 13, "..cgcyggggcc/.cyfgccgggcyc/.cygcc..cycc/..cc")
        a = a.transpose(0)
        reveal(a, -angle)
    # 补绾发根，不把侧边发簪的挑金当成悬空花屑。
    bx = 48 - round(10 * sin(radians(angle)))
    root = Image.new("RGBA", a.size)
    ImageDraw.Draw(root).ellipse((bx - 10, 9, bx + 10, 25), COLORS["b"])
    root.alpha_composite(a)
    a = root
    if p.pitch:
        a = a.rotate(-p.pitch, center=(48, 37))
    return a


def actor(p, size):
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    far, near = depth(p)
    # 斜远时肩已经换边，承重腿仍在前。以地面纵深遮住另一只靴。
    boots = [far, near]
    if p.hip_angle < -90:
        boots.sort(key=lambda i: p.legs[i].foot.y)
    for i in boots:
        boot(d, p.legs[i], i == far)
    arm(im, d, p, far, True)
    skirt(d, p)
    jacket(d, p)
    if p.frame >= 412:
        # 远手指端绕至身前才越过衣侧；腕口仍由滚边压住。
        side = Image.new("RGBA", size)
        fingers(side, p, 0)
        x, y = p.legs[0].wrist
        im.alpha_composite(side.crop((x - 22, y - 6, x - 5, y + 21)), (x - 22, y - 6))
    arm(im, d, p, near, False)
    im.alpha_composite(head(p), (p.skull[0] - 48, p.skull[1] - 37))
    # 去掉斜转落在剪影外的零星针脚，整簇脱落必须回到原稿检查。
    box = im.getbbox()
    alpha = im.crop(box).getchannel("A")
    ImageDraw.floodfill(alpha, (p.upper[0] - box[0], p.upper[1] - box[1]), 127)
    assert alpha.histogram()[255] <= 10, (p.frame, alpha.histogram()[255])
    im.paste((0, 0, 0, 0), box, alpha.point([0] * 255 + [255]))
    return im


def link(p, size):
    layer = Image.new("RGBA", size)
    if p.grip >= 0:
        x, y = p.legs[0].wrist
        layer.paste(grip(p.grip), (x - 40, y - 40))
    return layer

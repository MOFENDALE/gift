"""软团 · 原格补绘。点阵句点留底。"""

from bisect import bisect_right
from pathlib import Path
import sys
from PIL import Image, ImageColor, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from reference.board import old  # noqa: E402

inks = {
    "W": "fffefa",
    "w": "fff9e8",
    "i": "ffefd6",
    "u": "ffdfc4",
    "p": "f8c9b6",
    "r": "eaa692",
    "s": "c87c70",
    "d": "954956",
    "t": "7d3435",
    "b": "4b2029",
    "k": "301721",
    "n": "653627",
    "j": "914d37",
    "a": "663039",
    "m": "9f4730",
    "o": "da713e",
    "g": "ffb357",
    "h": "ffda88",
    "e": "fff1af",
    "y": "ed9553",
    "v": "ad5b41",
    "f": "81382d",
    "R": "c54737",
    "S": "f67151",
    "c": "ff9582",
    "l": "ffb6a0",
    "A": "776060",
    "B": "bea29a",
    "C": "ead5c3",
    "T": "ffa491",
}
C = {k: ImageColor.getrgb("#" + v) + (255,) for k, v in inks.items()}


def put(im, x, y, block):
    for j, line in enumerate(block.strip().split()):
        for i, ink in enumerate(line):
            if ink != ".":
                im.putpixel((x + i, y + j), C[ink])


def align(im, layer, dx, dy, columns=(), rows=()):
    """眉心到下颌分列分行套准。只移动实色，不作插值。"""
    left, top, right, bottom = layer.getbbox()
    for x in range(left, right):
        sy = dy + bisect_right(columns, x)
        for y in range(top, bottom):
            pixel = layer.getpixel((x, y))
            if pixel[3]:
                sx = dx - bisect_right(rows, y + sy)
                im.putpixel((x + sx, y + sy), pixel)


def listen(im):
    # 让右耳垂到肩前，胸前绒仍压在领口下。首列是 F300 旧头分界。
    clear = im.getpixel((0, 0))
    head = im.copy()
    for x, y, stop in (
        (0, 128, 51),
        (51, 135, 57),
        (57, 139, 69),
        (69, 138, 82),
        (82, 135, 89),
        (89, 130, 96),
        (96, 128, 116),
        (116, 124, 127),
        (127, 112, 135),
        (135, 98, 149),
        (149, 0, 192),
    ):
        head.paste((0, 0, 0, 0), (x, y, stop, 192))
        im.paste(clear, (x, 0, stop, y))
    align(im, head, 23, -13, range(27, 140, 4), range(18, 143, 4))


def expression(im, pose):
    if pose == "up":
        put(
            im,
            36,
            89,
            """
...............uup
...iuiuuuuiuiuupp
..pppppppppppppr
..srrpuuuuuuprs
...rssrpppprrs
.....rssrrrss
""",
        )
        put(
            im,
            92,
            92,
            """
...................uup
.............iiiuuuup
.........iiiuupppprr
....iuuuuuppppprrrs
...prppppuuuuuupps
..ssrrrpuuuiiuuprs
....ssrpppuuupprs
......ssrrprrrs
""",
        )
        put(im, 94, 81, "bbw\nawWWb\nbwWWb\n.bab")
    elif pose in ("ball", "tilt"):
        put(im, 53, 120, HUSH)
    elif pose == "joy":
        put(im, 53, 115, LAUGH)
        put(im, 46, 70, FAR_FOLD_EDGE)
        put(im, 111, 74, FOLD_EDGE)


def seams(im, pose):
    if pose == "tilt":
        put(im, 43, 119, LISTEN)
        put(im, 46, 55, "bb")
        put(im, 47, 56, "bb")
        put(im, 55, 39, "spp")
        put(im, 55, 40, "pupu")
        put(im, 81, 133, "srrpppp\nrpppuui")
        put(im, 59, 38, "rr")
    elif pose == "ball":
        put(im, 31, 68, "pi")
        put(im, 24, 84, "ba")
        put(im, 42, 129, "sp")
        put(im, 47, 130, PURSE)
    elif pose == "up":
        put(im, 40, 55, "bb")
        put(im, 45, 41, "sp")
    elif pose == "stand":
        put(im, 27, 75, "bb")
        put(im, 31, 59, "spp")


def face(pose):
    im = Image.new("RGBA", (192, 192))
    put(im, 27, 55, CREAM)
    if pose == "joy":
        put(im, 30, 69, SHUT)
        put(im, 84, 67, FOLD)
    else:
        left, right = {
            "stand": ((39, 77), (92, 80)),
            "tilt": ((39, 76), (91, 79)),
            "ball": ((38, 80), (90, 83)),
            "up": ((37, 74), (89, 76)),
        }[pose]
        put(im, *left, FAR)
        put(im, *right, PUPIL)
        put(im, 25, 64, FAR_LASH)
        put(im, 89, 68, LASH)
    put(im, 23, 96, FAR_TIP)
    put(im, 108, 100, TIP)
    put(im, 46, 101, PADS)
    expression(im, pose)
    return im


def paint(pose, frame):
    im = old(frame)
    if pose == "stand":
        align(im, face(pose), 0, 0)
    elif pose == "ball":
        align(im, face(pose), -2, 9, (), (82, 130))
    elif pose == "tilt":
        align(
            im,
            face(pose),
            9,
            -9,
            range(34, 125, 10),
            (42, 53, 63, 73, 83, 93, 103, 113, 123, 133),
        )
        listen(im)
    else:
        align(
            im,
            face(pose),
            17,
            -20 if pose == "up" else -18,
            range(31, 127, 5),
            range(38, 129, 5),
        )
    if pose == "ball":
        put(im, 23, 159, PAW)
    else:
        put(im, 35, 170, PAW)
    seams(im, pose)
    put(im, {"stand": 129, "ball": 127}.get(pose, 137), 175, BACK)
    return im


POSES = {"stand": 180, "tilt": 300, "ball": 217, "up": 324, "joy": 339}


CREAM = """
......s.......s
......ss.....sp.ds
......spisssspi.dppss
......spiiiuuuiiduwipss................................................................dsr
.......rpiiiwiiiiiwwiiipps.........................................................sssrurs
....s..driwwwwwwwwwwwwwwiius.............................................sssss.sssrpuwsrpu
....spssriiwwwwwwwWwwwwwwwiius........................................ssruiiiiruiwwwsruwiu..s
.....rpiiwwwWWWWwwWWWWwwwwwiius.....................................sruwwWWwwwwwwwspuiwwiussr
.....suiwwWWWWwwwwwWWWWwwwwwiius..................................sriwwWWWwiiiiiiiuiwwwiuiip
.....ruiwWWWwwwwiwwwwWWWWwwwwiius................................ruwwwWwiuuuuuiiiiwwwwiiwwis
....sruwwwwwwiiiiiiwwwwWWwwwwwiius..............................ruwwwwiuuiiiiwwwwwwwiiiwwwwius
....suiwwiiuuwwwwiiiiwwwwWWwwwiius.............................piwwwwiiiiwwwWWWWWWwwwwwwwwwwips
...spiwiiuppuuiiwwwwiiwwwwWWwwiups............................siwwwWwwwWWWWWWWWWWWwwwwwwwwwiiips
...suwiuiiiiiwwwwWWwwiiiwwwWwwiiup...........................suwwwWWWWWWWWWWwwwwwwwwwwwwwwiipius
...sauuiwtwwwwwwwwwwwiiuiiwwwwwiiu..........................siwwwWWWWWwwwwwwwiiuuuwwwwwwiiuiipups
....bauiwbawwwiiuuiiiiiiuuiiwwwiiu..........................piwwWWWWwwwiiiuuuppppuwwwwiiuuiiiiips
....abbwwbkbauppprpuuuuiipuiiwwiiup........................riwwWWWWwwwiiuuppprsrrrwwwwwiiiuwwiiup
.....bbbbkkkbsssdssrrpppuupuiiwiiup........................piwwWWWwwiiuupprrssdsssrppuiiiwwwwiiup
.....abkkkkkkbttttddsssrpppuuiiiup........................suwwWWWwwiuupprssdttbbttssrppuuitiiiiurs
...a..sbkkkdbbbbbbbbbbtdsrrpuuiiups.......................siwWWWwwiuuprssdabbkkkkbbtdsrpatbuuiups
...bbbbkkkkbkkkkkkkkkkbbtdsrpuuups........................rwwWWwwiuprsdtabkkkkkkkkkbbadsbbpppaprs
....abkkkbbkkbbbaaaaabbkbbtdsrppps........................uwwwwiuprsdabkkkbbbbbbbbkkkbabkbssbars
.....abbbakbbAABBBBAAAbbkkbdssrrs........................piwwwiuprsdabkkbaAAABBBBAbbkbkkkbbbbas
......abakbABCCCCCCCBBAbbkbbdssd.........................piwwiuprsdbkkbaABCCCCCCCBBAabkkkkkbabt
.......akbABCCiiiiiCCCBAakkbbtd..........................uiiiuupssbkkbaBCiiiiiiiiiCCBbkkkkbabta
.......bbABCCiiiiiiiiiCBAabkkbd..........................uiiiuprsbkkbaBCiiiwwwwwwwiiCBkkkbbbbaat
.......bbACCiiiiiiiiiiiCCBabkbt..........................uiiuuprbkkbABCiwwwwwwwwwwwiiCBkkkkbbat
.......baBCiwwwwwwwwwiiiCBAakb...........................uuiupsbkkbaBCiwwwwwwwwwwwwiiCCBkkbbbb
.......baBCiwwwwwwwwwwwiiCBabt...........................puuprdbkbaBCiwwwwwwwwwwwwwwiiCBbbabt
.......baBCiwwwwwwwwwwwiiiBaab...........................rupssbkkbBCiwwwwwwwwwwwwwwwiiiCAbkbbtt
.......abBCiwwwwwwwwwwwiiiCab............................sppsdkkbACiwwwwwwwwwwwwwwwwiiiCBbkbbt
.......abBCiwwwwwwwwwwwiiiCBa............................srrtbkkaBCiwwwwwwwwwwwwwwwwiiiCBbkbb
.......abBCiwwwwwwwwwwwiiiCBa............................srsdbkbaBCiwwwwwwwwwwwwwwwwwiiCBbkb
.......abBCiwwwwwwwwwwwiiiCBa.............................sdtbkbaBCiwwwwwwwwwwwwwwwwwiiCBbkb
........abBCiwwwwwwwwwwiiiCA...............................tabkbaBCiwwwwwwwwwwwwwwwwwiiCBbba
........abBCiwwwwwwwwwiiiCBA...............................tabkbaBCiwwwwwwwwwwwwwwwwiiiCBbba
.......suabCCiwwwwwwwiiiCBa.................................abkbaBCiwwwwwwwwwwwwwwwwiiiCAbba
.......rp.aBCCiiiiiiiiiCBa..................................tabbaBCiwwwwwwwwwwwwwwwiiiCBAbba
.......rps.aABCCiiiiCCBAa....................................abbaBCiiwwwwwwwwwwwwwiiiiCAbba
.......rpps.abAABBBBBAaa.....................................sabbABCiiwwwwwwwwwwwwiiiCBabba
....srrppppsssssabbaa.........................................sabbABCiiwwwwwwwwwiiiiCAabba
...srlcppllllllpsss............................................sabaABCCiiiwwwwiiiiCCBrrba
..srlillcccllllllclrs...........................................ssaabABCCiiiiiiCCCBArrsa
.srlicllcSScccllclllu............................................sssaabbABBBBBBBBAabpppr
.srlupuuulccccclluuui............s...............................rss.saabbbbbbbbbarrpppprc
srliiuiiullclllluwwwi...........su...............................pprrrssssssssssssrplllprcssl
piwwiuwuupllluuiiiwwi........sssuip......srpppprsss..............pllllrrrrrrrrrplllllllpsccccss..sr
piwwwuiiiuuiiiwwwwwwi.....sspuuuuiip.....riiiiiiuuprsss.........rpllllllcclllllllllcccllrlccccclspl
uiiwwwwwwwwwwwwwwwwwi...spuiwwwwwiius....piwwwwwwiiiiiuus........rclccSScccllllcSSccclllrccccclluuips
uiiiwwwwwwwwwwwwwwwwi.spuiwwWWWWWwwips...uiwwwwwwwwwwwiiups......rrlccccccccccccccllllllpSccclluiwwus
puuuiwwwwwwwwwwwwwwwspuiwwWWWWWWWWwwips..uiwwwwwwwwwwwwwiiupss....rrllcccccclllllllllluuccclluiwwwip
ppiuiwiiwwwiiuwwwwwuiiwwWWWWWWWWWWWwwip..uiwwwwwwwwwwwwwwwwirrrs...srpiiiiiiuiiiuuuuupppppuuiwwwwiup
rpuuuuuiiiuuiiwwwwwwWwwWWWWWWWWuWWuwwips.piwwwwwwwwwwwwwwwwssrppssriiwWWWWwwwwwwwwwiiuiiwwwwwwwwiius
sriwwwiuiiwwwwwwwwwWWWWWWWWwwuwwwwwwiiupspiwwwwwwwwwwwwwwwwsrrppuupsWWWWWWWWWWWWWWwwwwwwwwwwwWwwiups
sruwwwwuiiiwwwwwwwwwWWWWWWwwwwwwwuuwwiuudrrpiiwwwwwwwwwwwwwrpuiiiiiiiiiiWWWWWWWWWWwwwwwwwwwwwwiuppus
.ruiiiuiiiiiiiiiwwiwwwwwwwwwwwwuwwwwiiuukrruiiiwwwwwwwwwwwppuiiwwwwwwwWWWWWWWWWWWWwwwwwwwwwiiupppuius
..rpuiiiiiiiiwwwwwwiiiiiiwwwwwwwwwwiwiuursruiiiwwwwwwwwwwuiiiiwwwwwwwwwWWWWwwwwwwwwwwwwiiiuppppuiwius
....ruiwwwwwwwwwwwwwwwwwwwwwwwwwwiwwiiuursruiiiwwwwwwwwwwwwwWWWWWWWWWWWwwwwwwwwwwwwwiiiiiiiiiiwwwwwip
.....uiiwwwwwwwwwwwwwwwwwwwwwwwwiiwwiuprdsruiiwwwwwwwwwwwwWWWWWWWWWWWWWwwwwwwwwwiiiiiiwwwwwwwwwwwwius
.....iiiiiwwwiiiiiwuwwwwwwwwwwwiwwiiuprstsruuiwiwwwwwwwwwwwWWWWWWWWuWWWwwuwwwiiiiiwwwwwwwwwwwwwwwwiup
.....ruuuuuuiiuiiuuwwwwwwwwwwwwiiiuuprstdsrpuuiiiiwwwwwwwwwwwwWWWWWWWuWwwwwwwwwwwWWiiiiiiwwwwwwwiius
......spppuuuupuupwwwwwwwwwiiiiiuupprsdttdsrpuuuiiiiwwwwwwwwwwwwwwwwwwwwwwwwwwwwwiiuuuuuiiiiiuuuupps
........ssrppuuuuuupiwiiiiiuiuuupprrsdbbbtdsrppuuiiiwwwwwwwwwwwwwwwwwwwwwwwwwwiiiiiiiiuuuuuuuppprius
..........ssrrpppprpuwiuuuuuuppprssdtabbbbatdsrpuuiiiwwwwwwwiwwwwwwwwwwwwwwwwiwwwwwwwwwwwwwwiuuiiup
.................ssrsuuuppppprrssdtabbbbbbbatdsrpuuiiiwwwwwwuiiwwwwwwwwwwwwwwwwwwwwwwwwwwiiiiiipprs
.....................pprrrrsssdtbbkkkkkkkkbbbatsrpuuiiiiwwwwpuiiwwwwwwwwwwwwwwwiiiiiiiiiiiuuuupprs
.....................rrssssdtbbkkkkkkkkkkkkkbbatsrrpuuiiiiiisrpuuiiwwwwwwwwwwwwwiiiiuuuuppprrsuus
.....................iiuurrssddtbbkkkkkkkkkkkkkkbbssrpppuuuusssrppuuiiiwwwwwwwwwwwwwiiiiiiiiuups
.....................iiiursdbkkkkkkkbbbaaaaabbbkkkkkkssrrppprpurssrppuiiiiiiiwwwwwwwwwwiiiupprs
...................spuiiiiiiiukkkkbbaaaaaaaaaaabbkkkkkkbtdssrpiiurrssrpuiiuiiiiiiiiiiiuuprrprs
...................spuiiiiiiiibkbbaaaattttttttaaaabkkkbbdsrrpiiiup.ssrprppppuuuupuuupprrsrs
...................spuiiiiiiiibbbaattRRRRRRRRRtttaabbbbdssrpuuuuup....ssrrsrprrrprrrrrss
....................spiiiiiiiiidbattRScclllllccSRRttbbdsrppuuuuupr.........sssrrss
....................spuiiiiiiiisdttSclllTTlllllcSSRtddsrpuuiiuuprs
.....................suiiiiiiiirsdtRSccllllllllccSRtdsrpuiiiiuppss
.....................rpuiiiiiiippsdtRRSScclllccSRRtdsrpuuiiiupprss
.....................srpuiiiiiiiipssdtRRRSSSSRRRttdsrpuuiiiupprs
.......................rpuiiiiiiiuppssdddttttttddsrrpuiiiiuprss
........................rpuiiiiiiiiuuiiiiiiiuupppppppuuuuiiiiii
.........................rrpuiiiiiiiiiiiiiiiiuuuuuuuuuuuiiiiii
..........................srppuiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii
............................srppuiiiiiiiiiiiiiiiiiiiiiiiiiiiu
..............................srppuiiiiiiiiiiiiiiiiiiiiiiiu
...................................iiiiiiiiiiiiiiiuuuuuup
...................................uuuiiiiiiiiuuuppppprs
...................................prpppuuuuuppprrs
.
"""

PADS = """
...........sruu
........sspuuips..........ip
.......ruwwwiiiuu.........uuuups
.....spuwwWWWwwiu.........iwwiiups
....ruwwWWWWWwwiuu.......uwwwwwiius
..ssuiwwWWWwwwwwwuu...s..iwwWWWwwiup
..suiwwwWwwwwwwwwwuup.spiwwwWWWWWwiip
..uiwwwwwwwwwwwwwwiupsruiwwwwWWWWwwiiu
.iiwwwwwwwwwwwwwwwiiussuiwwwwwwwwwwwii
.iwwwwwwwwwwwwwwwwwuursuiwwwwwwwwwwwwii
iwwwwwuwwwwwwwwwwwwuursuiiwwwwwwwwwwwwi
iwwwwuupwwwwwwuwwwwiursruiwwwwwwwwwwwww
iwwwwwuwwwwwwuuwwwwiuprsuiwwwwwuwwwwwww
wwwwwwwwwwwwwwwwwwiiuprsuiiwwwupuwwwwwww
wwwwwwwwwpuwwwwwwwiupssrpuiwwwwuwwwwpuww
wwwwwwwwwuwwwwwwwiiupsdssuiwwwwwwwwwuwww
wwwwwwwwwwwwwwwwiiuprsdtrpuiwwwwwuwwwwww
wwwwwwwwwwwwwwwiiuprsdtbdrpuiwwwuupwwwww
iwwwwwwwwwwwwwiiuuprdtbbtdrpuuiwwwwwwwww
iiiwwwwwwwwwiiiuuprsdbbbtdsrpuuiwwwwwwww
uuuiiiiwwiiiiuuprrsdbbbbbtdsrpuuiiwwwwii
pppuuuiiiiuuupprsdabkkkkbbtdsrpuuiiiiiiup
sssrrpppuuppprsdabkkkkkkkkbbtdsrpuuuuuppr
..ssrrpppprrsdabkkkkkkkkkkkkbbdsrrpppprrs
.....ssssddtabbkkbaaaaaaaaabbkbbtdssrrss
"""

HUSH = """
iiiuuuprsdtbbsrpuiiwwwwwww
iuupprrssdbbbtdsrpuuiiwwwwww
uuppprsdtabbbbtdsrpuuiiwwwwwww
pprrsddbbbaaaabbbdsrpuuiiiiiiiii
rrsddbbbasrrrrsdaabddsrpuuiiiuuu
ssdbbaaarrpuuupprssaaatssrruuuppr
srsddssrpuuiiiiuuupprrssdddssrrss
uuprrppuiiiiiiiiiiuiiuupprssssrpuu
iuuuuuiiiwwwwwiiiiiiiiuupppppuuui
iiiiiiiwwwwwwwwwwwiiiiiiiiiuuuuii
iiiiiwwwwwwwwwwwwwwwiiiiiiiiiiiu
wiiwwwwwwwwwwwwwwwwwwwwiiiiiiiiu
wwwwwwwwwwiiiiiwwwwwwwwwwiiiiiii
wwwwwwwwiiiiiiiiiiiwwwwwiiiiiiiii
wwwwiiiuuuuuuiiiiwwiiiiiiiiiiiiii
wwwwiiiuupuuuuiiiiiiiiiiiiiiiiiii
"""

LAUGH = """
.............ssrpuuuiiii
............rrssrpuuiiwww
...........ssdtdsrpuiiwwww
..........rsdatbdsrpuuiiiwww
........rssdabbbtdsrpuuuuiii
.....prrsdabbkkkbbtdsrpppuuuppppprssd
ssrrssdtabbkkkkkkkbbttddssrrrrrrssdaaa
tttttbbkkkkkkkkkkkkkkkkbbbbbbbbbbbbbat
aabkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkas
abkkkkkkkbbbaaaaaaaaaaaaaaaaabkkkkkbar
baakkkkbbaaaaaaaaaaaaaaaaaaaabbkkkbbsr
rdbbkkbaaaatttttttttttttttttaaabkkbadp
rsdababaaatRRRRRRRttRRRRRRRRtaabkbadsu
prsdabatRScclllllcRRcllllllcRtabaadspu
uprsdatSccllllTTTlllllTTTllccRatadsrpu
iuprsdtSclllTTTTTTTTTTTlllllcRtdsrpui
iiuppsdtRSclllllTTTTTTllllccRtdsrpuii
iiiuprsdtRSccccclllllllccSRRtdsrpuui
iiiiuuprsdtRRRSSScccccSSSRootdsrpuui
wiiiuuprrssdttRRRRRRRRRRttdsrrpuiii
wwiiiuuuppprssddttttttddssrrppuiii
wwwiiiiiuuuppprrrsssssrrrpppuuuiii
"""

SHUT = """
..sssssssssss
..rrpppuuiuuprr
..pppuuiiiiuuupps
sruuuiiiuuuuuipppr
prppuuuiuuupppppppr
rppprrrssssrrrrppprr
rpprrrppprrrssrppppr
spppuuuuuuupprrrrppp
srpuuiiiiiiiuuppprppp
.rpuuuuuiiiiiuuuppppp
..rrpppppuuuppppppppp
..srppprrrrrrssrrpppp
...rpuprppppprrrrprpp
...rpuppuiiuuuupppppu
...srpuiiiiiiiuupppup
.b.srpuiiiiiiiiuuuupp
.ab.arppuuiiuuuppprrr
a.bbaarrppprrrrsssssr
abbkkbnjjjjjnjjjjdsrr
.abbkkbbnnkkkkkkkbnnn
..abkkkkkkkkbbnbbbbbbn
.aanbbkkbbnndsssssjnbb
..aabbbnjssrrpppppprs
....srrppuuuuuiuuuppr
.....srppppuuuuppprs
.......ssrrrppprrs
...........sssrr
"""

FOLD = """
...........rprrrss
........sspuuupprrrssss
.....ssruiwwiiiiuuuuppprr
...sssuiiwwwwwwwwwwiiiiuups
..ssruuiiiiiiiiiiwwwwwwwiiup
.spuiippprrrrpppuuuuiiwwwwwus
suiiurssddsssssrrpppuiiiwwwiup
puuuprssrrrrsssssrrpuuuiiwwiups
uiiippuuuiiuppprrrssrpuuiwwiups
puuuuuiiiiiiiiuuuuppprrrpuiwwiup
rpuiiiiiwwwwwwiiuuuppprrppuiwiups
sruuiiwwwwwwwwwwiiiupppprrpuiwiup
sruuiiiwwwwwiiiiiiiuuuuuurrpuuiius
sppuppuuuiiiiiuuupppppppuupprpuiup
.rppppppppppprrrrrrrrppppuuuprpuup
.srppprrrrrsssssssssrrrpppuuuuppup
..srpprrrpppppppppprrrrssrppuuuppp
..srpprpuuiiiiiiiiuuupprrrspuuuupp
a..sprpuuiiiiiiiiiiiiuupprrpuiiupp
ba.spupuiiiiwiiiiiiiiiuuupprpuiuup
.bb.rpuuuiiiiiiwwwwwiiiuiuppuiiupp
.abbaspppuuiiiiiiiiiiiiuuuuuuuuupr
..abbbsrrpppppprrrrrppprrpprppppra
....nnbnnjjssssssrrssssssjsrrrrsra..a
.....nnbbnnnnnbbbbbbbnnnnnnbbbbaa..aa
....nnbbbkkkkkkkkkkkkkkkkkkkbbbaaabb
.....nnbbkkkkkkbbbbbbbbkkkkkkkkkkba
.......nnbbbnnnnnjjjjjjjdnbbkkkkkbbbaa
........sjnjjssrrrppppprrrssjnnbbkkbbbaa
.......ssrprrpppuuuuuuuuuppprrrssnnbbbba
........ssrrpppuuuuiiiiiuuuupprrsssnn
..........ssrrrpppppuuuuuppppprrss
.............ssrrrrpppppppppprss
..................ssrrrrrrsss
"""

LISTEN = """
sruuiiiiiiiiiiiiupp
sppuiiiiwwwwwwiiiuup
rspuiiiwwwwwwwwwwwwiu
rspuiiwwwwwwwwwwwwwwi
srpuiwwwwwwwwwwwwwwwww
.sruuiwwwwwwiiiiiiwwwwww
.srpuiiwwwwiiiiiiiiiiiiii
.ssrpuiiwwwwwwwwwwwwwiiiiiiiuiiiiiiiiiipp
..srpuiiiwwwwwwwwwwwwwwwwiiiiiiiiiiiiiupr
...sruuiiiwwiiiiwwwwwwwwwiiiiiiiiiiiiupr
...srpuuiiiiiiiiiiiiiiiiiiiiiiiiiiiuups
....srpuuuiiiiiiiiiiiiiiiiiiiiiiiuupps
......rrppuuiiiiiiiiiiiiiiiiiiuuuppprs
......srrpppuuuiiiiiiiiiiiiiuuppprrsspp
.......sprrpppuuuuuuiiiiiuupppprrsrpppi
.......spuupppprrppppppppprrrrrpppppiii
........prpuuuppprrrrrrrrssrpppuuiiiup
........rpuiiiiiuuuppprrpppuuiiiiiiiip
.........ruiiiiiiuiuuuuuupuiiiwwwwwwi
.........spiwwwwiuiiuiiiiuiiiwwwwwwi
..........riwwwwiiiiiiiiiiiiiwwwwii
"""

PAW = """
...........sssssrrrpss
.........sspiwiuuiiiiiss
.......spiwwwiiiiiwiiuups
......spiwwwiuiuwiiuupprrs
......riwwiupupuuupprssrrs
.....suwiupyssooyupvyyvsrrs
.....puppyyghhhhhgyyghgyorrs
....srvogheeheeeehhggghhgyvs
....vyghehggghhhhhhhggghhgov
...vghhhgggggghhhhhhhgggggyv
..vghhhgggyghhhhhhhgggyggggov
.vyghhgggyghheehhhggyggggggov
.vghggggyygheehhhhgyyghhhhhgo
foghggggygghhhhhgggyyghhhgggo
fygghggoygghhhggggoygghgggggo
fygghggoygggggggggoyggggggyov
voggggyoyggggggggyoygggggyyov
vyoogyvvoyygggggyovoyygyyovv
.fvoovffvooyyyyovvffvooovvf
...fff..ffffvvfff...ffffff
"""

BACK = """
......rrrpppppprrrrrss
.....sruiiiuuuuuupprrss
....sruwwwiiiuuuiiiiiups
....prrssssssrrrppuprrss
....svyggggggggoovvvorss
...vgyghhhhhhgggggggggov
..vghhggggghhhhghhhhhggy
.vghhgggghhhhhhggggghhgyv
.vghgggyghheehhgygghhhggy
fygghggygghhhhggogghhhggy
voghggoygghhggggoyggggggyv
vogygyoygggggggyoygggggyov
vooyyvvoygggggyovoyggyyoov
.fvoovfvooyyyovvfvooooovf
...ff..ffvvvvff..ffffff
"""

PUPIL = """
......abbbbbba
....bbkkkkkkkbb
...bkkkkkkkkkkkb
..bkkkkkkkkkkkkba
.abkkbwbkkkkkkkkb
.bkkwWWWbkkkkkkkb
akkbwWWwkkkkkkkkkb
bkkkbbbbkkkkkkkkkb
bkkkkkkkkkkkkkkkkb
bkkkkkkkkkkkkkkkkb
bbkkkkkkkkkkkkkkbb
bbkkkkkkkkkkkbbbba
babbkkkkkkkkbbaamb
.baabbkkkkkbaammma
.bmaaaabbbaamommaa
..ammaaaaaaammoma
...ammmoomaammma
....aamommaaaa
......aabbbba
"""

FAR = """
....abbbbba
...bkkkkkkkb
..bkkkkkkkkkb
.bkkbwwbkkkkba
.bkkwWWwkkkkkb
akkkwWWbkkkkkb
bkkkkbbkkkkkkb
bkkkkkkkkkkkkb
bkkkkkkkkkkkkb
bkkkkkkkkkkkkb
babkkkkkkkkbab
baabbkkkkbbama
.aamaabbbaammb
.amaaaaaamoom
..amoommaamma
...aammmaaa
.....abbaa
"""

FAR_LASH = """
.............s
.............a
........b....b
........ab...ba
........bba..bb..a
........akba.bba.a
...b....abkbabkbba
...bba...bkkbkkbbnnaass
....abbbabbkkbbnnjnnnjjjs
.....abkkkbkkbkkbbnnnnnnnnjs
..n...nbkkkkkkkkkkkkkkknnnnnja
...bbnbbkkkbbkkkkkkkkkkkkbbnbjn
....anbbnnnnnn...n.........nbbnn
.....annnnnba..............nnbbkn
.......abkkkbb...............abbb
.........bkbj.................nbb
"""

LASH = """
..........................t
......................s...b
......................b..ab.....a
......................b..bb....ab
.....................ab.abba..abb
....................abbabkb..abba..a
...................abbkbkkbaabkba.ab
...............s.jnnkkbbkkbaabkbabb
..........njjjjnjnbbkkkbbkbbkkkkbb
........jnnbnnnkkkkkkkkkkkkkkknna
......nbbkkkkkkkkkkkkkkkkkkkkkbn...a
.....nbbknnnn.......nbkkkbnnbbnnaab
....nbkkbn...........nbkkknnnbnbbn
...nbkkbn.............nbkkkknbnn
..jbkkbn...............nbkkkkbbn
.jbkkbn..................nbkkbn
"""

PURSE = """
....uiupprrsdatttadssrpuuiii
..uppprrssdttRRRRRttdssrpppuu
uuppprrsdtRRRRRRRRRtttddssrrppp
rrrssdtRRRRSSSSccSSSSRRRttddssrr
pprrrrsdtRSccclllllccSRtdssrrppuu
uuuuuupppsdtRSSSSSSSRtdsrpuiiiiui
iiiiiuuupprssstttttssrrpuiiiiiiui
iiiiiiiiuuuppprrrrrpppuuiiiiiiiui
wwiiiiiiiuuupppppuuuiiiiiiiiiuiii
"""

FAR_TIP = """
..s
..rs
..pis
..uius
..riuips
s.rwwwius
psriwwwiiuus
riuiwwwwwiiiup
.riwwWWWWwwiiiiuu
.spwwwwwwwwwwiiiiiuu
.suiiiiiwwwwwwwwwwww
..ruiiuiiiiiwwwwwwww
..sriwwiiiiiiiiuuiii
...suiiwwwwiiiiiii
....sruiiiiiwwwwww
......srppuiiiiiii
.........ssrrppuuui
"""

TIP = """
..................s
.................ss
................sps
...............ruis
.............sriwis
............puwwiprrss
..........spiwWwiussrr
........sriwwWWiiuuiur
......suiwwWWWWwwwwwp
...ppuiwwWWWWWWwwwips
..puiwwwWWWWwwwiiupsi
uuiwwwWWwwwwiiuuuiip
wwwwwwwwiiiiiiwwwwwp
wwwwwiiiiiiwwwwwwiip
wwiiiiuuiiwwwwiiuup
uwiiiiiiiiiiuuupps
wwwwwwwwwwwwwiiup
"""

FAR_FOLD_EDGE = """
rrppppppp
rpppuiiiuu
.rpppuiiiup
..rppuuuuup
..prpppiiup
..ppuppuuup
..ppppppupp
..rpuuppppp
..ppppppupr
..pppuupppr
..pppuuppps
..ippuppprr
..uipppprs
..uuppppr
..uuppprr
..pppprr
..pppss
"""

FOLD_EDGE = """
uiwwwwwwwiii
puiiiwwwwwiu
puuiiiwwwwi
rppuuiiiiiiup
srrppuuiiiiup
rrrppuuiiupp
uprrppuupppuu
uuprrrpppuuiup
pupprrrpuiiiiup
rpuuprppuuiiupp
puuuupppupppr
iiiuuupppuuiiui
uuiuuuppuuiiiups
uuuuupppuuuuuup
puuupppprrrss
uppppprrppprr
ppprrrrrsrrsr
prrrsssssrrs
ssrdbbaaa
bbkkkbbaaaaa
"""


if __name__ == "__main__":
    for name, frame in POSES.items():
        pic = paint(name, frame)
        pic.save(HERE / f"{name}.png")
        with Image.open(HERE / f"{name}.png") as check:
            assert check.mode == "RGBA" and check.size == (192, 192)
            assert check.tobytes() == pic.tobytes()
        mask = pic.getchannel("A")
        assert {value for count, value in mask.getcolors()} == {0, 255}
        assert mask.getbbox()[3] == 190
        foot = (0, 189, 192, 190)
        assert (
            mask.crop(foot).tobytes() == old(frame).getchannel("A").crop(foot).tobytes()
        )
        # 头顶毛尖不能散，领口不能漏底。
        ImageDraw.floodfill(mask, (0, 0), 128)
        ImageDraw.floodfill(mask, (74, 85), 128)
        assert mask.getextrema() == (128, 128), name

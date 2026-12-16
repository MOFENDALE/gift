"""绣梅红袄。肩线、短腰、前襟和下摆独立换向。"""

from functools import lru_cache

from v26.he.coat import DROP, FUR
from v26.he.ink import bands, paper, shade, stamp
from v26.he.legs import FLAT

from .head import HEIGHT

PLUM = """
....oyg
....yfyg
.oygfffgyg
ofyffgyfyfg
.gyygygfyg
..gyfgfyg
..fygygfg
...g...g"""


@lru_cache(16)
def jacket(size, turn):
    im = paper()
    collar = HEIGHT[size] - 42
    bands(
        im,
        """XYZZVUZX
123 -7 -6 -5 -3 0 4 6 7 8
134 -8 -7 -6 0 2 4 6 7 8
142 -9 -8 -5 -1 5 6 7 8 9;
Omarctvtcrm
133 -14 -13 -13 -12 -9 -6 4 8 11 12 13 14
136 -20 -19 -18 -15 -11 -6 9 14 16 18 19 20
140 -22 -21 -20 -17 -13 -9 10 14 18 20 21 22
145 -23 -22 -21 -19 -14 -10 11 16 18 21 22 23
150 -22 -21 -20 -18 -13 -6 9 17 18 20 21 22
154 -21 -20 -19 -16 -12 -2 11 15 18 19 20 21
157 -21 -20 -18 -14 -10 0 10 15 17 19 20 21
159 -21 -20 -18 -16 -15 -7 4 11 17 19 20 21
162 -20 -19 -18 -16 -13 -6 7 13 16 18 19 20
165 -21 -20 -19 -16 -12 -4 7 13 16 18 20 21
171 -23 -22 -20 -17 -13 -6 8 13 17 19 21 22
177 -25 -24 -21 -18 -14 -8 9 14 18 21 23 24
182 -27 -26 -23 -19 -15 -9 9 16 19 23 25 26
188 -27 -26 -23 -19 -15 -10 9 16 19 23 25 26""",
    )
    stamp(
        im,
        -16,
        147,
        "....ctt/..rcccttttt/...rcccttttttv/.....rccctttttvvh/.......rccccttvvv/.........rrccttt",
    )
    stamp(im, -15, 157, "......ctttvvv/....rccttvvvvvttt/..rrrccctttttvvv/..ctt/.ctv")
    stamp(im, -9, 166, "....cttvv/.cttvv/.ctv/.ct/.tv/.t")
    stamp(im, 0, 147, ".......hv/......v/.....vv/....vv/....v/..vt")
    # 袄下金水脚与雪绒，从绣梅下转到背后。
    for x in range(-26, 26):
        y = 180 - max(0, (abs(x) - 7) // 5)
        for j, c in enumerate("qgyqTJGTeKNNdeolO"):
            stamp(im, x, y + j, c)
    stamp(
        im,
        -26,
        184,
        "looo/edddo/eeddKed/oedKedoodKK/loeddoedKodKdKd/KoloooedKKeK/..loleodoe/.l..loolo",
    )
    stamp(
        im,
        -16,
        188,
        "...e.K...dKN.....N.KK..d..ede/...KdK.KdKNKK.KKKNNNNK.eKdK..d...K/..KNdK.KNKKNKNNNKKKNKdNNKN.NdKNK/..ddK.KdddKdNNNNdNNNKdKddddde..de/..ede..eodddKKddK.KKeded..d...o..e/..o.o.eeo.o.eeedeeo.ooo.e.oeolol",
    )
    stamp(
        im,
        -18,
        181,
        "....g....f....f....g....g/.ggggyyyyyyyyyyyffffffyyygyyyg/..TGT...TJT...TGT...TJT...TGT/..GJG...JHJ...JHJ...JHJ...GJG/..GTG...GJG...GJG...GJG...GTG",
    )
    stamp(
        im,
        -18,
        163,
        ".............gff/...........gyyg/...........gg/.........ggg/........gyg/.......gy.g.ygy/......gy..ggfy/.....yg....gy/.gy.gyg/.gfyyg....gfg/...gy..gygfg/..gygyggg/..gg/.yg/.g",
    )
    stamp(im, -10, 160, PLUM)
    stamp(im, -19, 169, PLUM)
    for y in range(139, 181):
        x = turn + 9 - min(2, (y - 141) // 12) + max(0, (y - 166) // 6)
        stamp(im, x, y, "qryga")
        if y in (145, 155, 165, 175):
            stamp(im, x - 4, y - 3, "....gg/..ggffg..g/.gfygyfyyyf/.yggygggqq/..qqqq")
    stamp(
        im,
        15,
        135,
        "mmmmm/aarrramm/rrccrrram/rrccctcrrm/rccttccctram/rrcrcttcttcm/rrarcttttcc/rrarcrrcttt/rrarcrrrct/rrarcrrcc/rrarrrrc/rrarrr/rrar/raa/ma/am",
    )
    stamp(im, -15, 130 + collar, FUR)
    stamp(im, -13, 137 + collar, "..Ke.d/..KNKNN/..dKKNd/....odKdod")
    stamp(im, -4, 139 + collar, "..gTTg/.qgyygg/ggyffyg/.ggyygg/..gTTg/...J/..THJ/...T")
    return im


BORDER = """
..qggg.........gggq
.OgyyyyggggggyyyyygO
OqgyyfffffffffffyygqO
OTTTTGGGGGGGGGGGTTTTO
OGGJJJJJJyyJJJJJJJGTO
OTGJJGGGyfyfGGGJJGGTO
OTGGGTTTTyyTTTTGGGGTO
OqgTTTgggggggggTTTggO
OedddKKKKKKKKKKKdddeO
OdeKKdKNNNNKNKKKKKdeO
.oeddKKKNKNNKKKddeel
..looeeddKKKdeoolll
....lloooeeoolll"""


@lru_cache(None)
def sleeve(far=False):
    im = paper()
    bands(
        im,
        """Omactvtcam
135 -20 -19 -19 -19 -18 -17 -16 -15 -15 -14 -13
137 -23 -22 -21 -20 -19 -18 -14 -12 -12 -11 -10
141 -25 -24 -23 -22 -20 -18 -13 -10 -9 -8 -7
147 -27 -26 -25 -23 -22 -20 -13 -10 -9 -8 -7
152 -28 -27 -26 -24 -21 -17 -15 -11 -10 -9 -8
154 -28 -27 -26 -23 -20 -15 -13 -12 -11 -10 -9
157 -28 -27 -26 -24 -22 -19 -14 -12 -11 -10 -9
159 -29 -28 -27 -25 -21 -17 -12 -11 -10 -9 -8
163 -29 -28 -27 -24 -20 -15 -13 -11 -10 -9 -8
169 -29 -28 -27 -24 -20 -17 -12 -11 -10 -9 -8
173 -29 -28 -27 -25 -21 -17 -13 -11 -10 -9 -8""",
    )
    stamp(im, -24, 136, ".....vtt/...tvhhv/..tvv..hv/.tc/..c")
    stamp(
        im,
        -24,
        149,
        "..tt/..cttt/.ccctttttt/..cctttttrrr/..rrrrccc/....tccctvvtt/..ttvvt...t/..t",
    )
    stamp(im, -22, 160, "....f/..gfy/.yyf./..gfgg/..g.gfy/.g..yg/.y")
    stamp(im, -25, 176, DROP)
    stamp(im, -29, 168, BORDER)
    if far:
        return shade(im.transpose(0))
    return im


def leg(hip, knee, foot, shoe=FLAT, far=False):
    im = paper()
    hx, hy = hip
    k, j = knee
    x, y = foot
    # 裤脚在短腿折起时往膝窝上收，后侧暗于前侧。
    j = min(j, y - 18)
    bands(
        im,
        f"""OABCDBAO
{hy} {hx - 11} {hx - 10} {hx - 7} {hx - 2} {hx + 5} {hx + 8} {hx + 9} {hx + 10} {hx + 11}
{j - 2} {k - 10} {k - 9} {k - 7} {k - 2} {k + 5} {k + 8} {k + 9} {k + 10} {k + 11}
{j} {k - 10} {k - 9} {k - 6} {k + 2} {k + 5} {k + 6} {k + 8} {k + 9} {k + 10}
{j + 1} {k - 10} {k - 9} {k - 7} {k - 5} {k + 2} {k + 3} {k + 7} {k + 8} {k + 9}
{y - 15} {x - 9} {x - 8} {x - 6} {x - 2} {x + 3} {x + 5} {x + 6} {x + 7} {x + 8}
{y - 10} {x - 8} {x - 7} {x - 5} {x - 2} {x + 2} {x + 4} {x + 5} {x + 6} {x + 7}""",
    )
    stamp(
        im,
        k - 7,
        j - 3,
        "....CC...DD/.....BBBBCCDD/..A.....BBBCC/..BBBCCCAAA/...ABBBBB/....CCC",
    )
    stamp(
        im,
        x - 8,
        y - 17,
        "..AAB....DDD/...ABCCC/..TGGJJJJJJJGGT/.OTTTTGGHHGGTTTO/.loedKKKNNKdol/..oedKKKNKKdeol/..loedddKddoll/...looeeell",
    )
    stamp(im, x - 8, y - len(shoe.split()) + 1, shoe)
    if far:
        return shade(im)
    return im


def stand(size):
    from .head import face

    im = paper()
    offset = HEIGHT[size] - 42
    im.alpha_composite(leg((8, 183), (12, 204), (9, 233), far=True))
    im.alpha_composite(leg((-8, 183), (-9, 207), (-12, 239)))
    arm = sleeve(True)
    for j in range(135, 192):
        im.alpha_composite(
            arm.crop((120, j, 155, j + 1)),
            (127 + round(7 * (j - 135) / 55), j + 2 + offset // 2),
        )
    body = jacket(size, 0).copy()
    # 垂手在侧时衣角多露一列；转腰时收进侧缝，避免金边悬空。
    stamp(body, -27, 176, "/".join("qgyqTJGTeKNNdeolO"))
    stamp(
        body,
        -27,
        183,
        "mmTGGGGTG/OTTTTTTTGO/Oloollllooo/Oooeoeoeeolo/Oloeedodedeol/Oloedddoeedl/Oloeoeeeeoel/Oooooolooool/Oolllolllll/Olllooooll/.Ommmmqqq",
    )
    im.alpha_composite(body)
    im.alpha_composite(sleeve(), (-2, offset // 2))
    im.alpha_composite(face(size))
    return im

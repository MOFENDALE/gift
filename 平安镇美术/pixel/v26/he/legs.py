"""棉裤与虎头布鞋。鞋锚在足弓偏后，鞋底从 y 倒数。"""

from .ink import bands, paper, shade, stamp

FLAT = """
...Ommarram
..maarrccram
..mrccccyycamm
..mrcctyfyyccrmm
.Oarqgfygyyvttcrrm
.OaqyycgytyyvvvvrmO
.OrggctttvvvvtttcraO
.OmarrcccccccccraamO
.OoeeedddddKKKKKdeo
..OOOlleeeeeeeeooO
.......OOOOOOO"""


def leg(hip, knee, foot, far=False, shoe=FLAT):
    x, y = foot
    hx, hy = hip
    k, j = knee
    im = paper()
    bands(
        im,
        f"""OABCDCAO
{hy} {hx - 10} {hx - 9} {hx - 5} {hx} {hx + 4} {hx + 7} {hx + 9} {hx + 10} {hx + 11}
{j - 4} {k - 9} {k - 8} {k - 6} {k} {k + 5} {k + 7} {k + 8} {k + 9} {k + 10}
{j - 1} {k - 8} {k - 7} {k - 5} {k + 2} {k + 6} {k + 7} {k + 8} {k + 8} {k + 9}
{j} {k - 9} {k - 8} {k - 4} {k + 4} {k + 6} {k + 6} {k + 7} {k + 8} {k + 9}
{j + 2} {k - 9} {k - 8} {k - 7} {k - 4} {k} {k + 3} {k + 6} {k + 7} {k + 8}
{y - 18} {x - 8} {x - 7} {x - 4} {x - 2} {x + 3} {x + 5} {x + 6} {x + 7} {x + 8}
{y - 16} {x - 8} {x - 7} {x - 6} {x + 1} {x + 5} {x + 6} {x + 6} {x + 7} {x + 8}
{y - 14} {x - 7} {x - 6} {x - 5} {x - 2} {x + 3} {x + 4} {x + 6} {x + 7} {x + 8}
{y - 9} {x - 6} {x - 5} {x - 4} {x - 2} {x + 2} {x + 4} {x + 5} {x + 5} {x + 6}""",
    )
    stamp(
        im,
        k - 7,
        j - 3,
        "....CC...DD/.....BBBBCCDD/..A.....BBBCC/..BBBCCCAAA/...ABBBBB/....CCC",
    )
    stamp(
        im,
        x - 7,
        y - 17,
        "..AB....DD/...BCCC/.....ABBCCCC/.TGGJJJJJJJGT/.OTTTTGGGGTTT/..oeddKKKdo/..loddKKdeo",
    )
    stamp(im, x - 7, y - len(shoe.strip().splitlines()) + 1, shoe)
    if far:
        return shade(im)
    return im


# 蹬起压前掌，脚尖随后翻过，落跟时翘起。
HEEL = """
.....Omaa
....mrrccm....mmO
...OmttttmmmyyyrmO
..marcccttyfyvgcrO
..mrccttygtyvvtraO
..mrcctyfvvttcraeO
.OarqgfytccrameeO
.OaqycccrameeeOO
.OrggccameeeOO
.OmarameeeOO
.OoeedeeOO
..OOOOOOO"""
TOE = """
......Ommma
....OmmarraO
...marrcccra
..Omarctttcra
..Oarycctvyyrm
.OmaygcttyyfycO
.Ooyggctvtygyvcm
.OeOarcttctyttvcm
.OO.OmrcctvvvvtcaO
.....OeamrccttcraO
......OeeoamrrramO
.......OOeeddddddo
..........OOOOOOO"""
ROLL = """
.....Ommmaa
...Omrrccca
..Oarccctcam
..mrccttyyccm
.Oarqgcyfyyctcm
.Oaygygygytvvcrm
.Ooggtctytvvvtcrm
.OemarctttvtttccaO
.OOoeamrrcttccraaO
...OOeeoamrrrraamo
......OOeeddKKKdeo
........OOOOOOO"""


def feet(f):
    """先按世界坐标排脚掌，返给两条腿的都是绝对鞋锚。"""
    from .timing import track

    # 帧、鞋轴、底行、鞋形。F040 收步时先坐到近脚，远脚只抬一次。
    near = [
        (0, 314, 391, HEEL),
        (2, 314, 391, FLAT),
        (10, 314, 391, FLAT),
        (12, 314, 391, TOE),
        (14, 327, 383, TOE),
        (16, 344, 379, ROLL),
        (18, 361, 383, FLAT),
        (20, 370, 391, HEEL),
        (22, 370, 391, FLAT),
        (30, 370, 391, FLAT),
        (32, 370, 391, TOE),
        (34, 382, 383, TOE),
        (36, 396, 380, ROLL),
        (38, 411, 384, FLAT),
        (40, 420, 391, HEEL),
        (42, 420, 391, FLAT),
    ]
    far = [
        (0, 286, 388, FLAT),
        (2, 286, 388, TOE),
        (4, 299, 380, TOE),
        (6, 316, 376, ROLL),
        (8, 333, 380, FLAT),
        (10, 342, 388, HEEL),
        (12, 342, 388, FLAT),
        (20, 342, 388, FLAT),
        (22, 342, 388, TOE),
        (24, 355, 380, TOE),
        (26, 372, 376, ROLL),
        (28, 389, 380, FLAT),
        (30, 398, 388, HEEL),
        (32, 398, 388, FLAT),
        (40, 398, 388, FLAT),
        (41, 398, 388, TOE),
        (43, 410, 382, TOE),
        (45, 425, 379, ROLL),
        (47, 438, 384, FLAT),
        (48, 441, 388, HEEL),
        (50, 441, 388, FLAT),
    ]
    for keys in near, far:
        x, y = track(f, [k[:3] for k in keys])
        yield (x, y, next(k[3] for k in reversed(keys) if f >= k[0]))

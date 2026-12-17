"""丹绫袄 · 240 格角色共用的原粒配色和小绣片。"""

from PIL import ImageColor

RAMPS = {
    "kbpusd": "1e172b 2e2039 432d49 603d55 885465 c77c72",  # 墨发
    "XYZUVW": "672e3a af5050 e77e64 ffb07e ffd19b ffedc1",  # 肤
    "nijl": "f78a73 e45762 a13248 401933",  # 腮口
    "qarmcv": "521932 831d35 b32637 e33935 fa5440 ff8960",  # 丹绫
    "gyfh": "a75031 ee973c ffce62 fff1a2",  # 金
    "DTJH": "143449 146361 24a387 63dcc1",  # 玉
    "AeFGK": "212039 2c2c4e 394367 51608a 818cad",  # 裤
    "wL0": "e8c5a3 fff4d4 fffff2",  # 绒
}
PAL = {
    c: ImageColor.getrgb("#" + s) + (255,)
    for keys, values in RAMPS.items()
    for c, s in zip(keys, values.split(), strict=True)
}


def stamp(im, x, y, rows):
    """点阵左上取绝对坐标；串用 / 分行，句点留底。"""
    if isinstance(rows, str):
        rows = rows.split("/")
    pix = im.load()
    for j, row in enumerate(rows, y):
        if 0 <= j < im.height:
            for i, c in enumerate(row, x):
                if c != "." and 0 <= i < im.width:
                    pix[i, j] = PAL[c]


BLOOM = "...yy/...fhg/gy.gy.yg/yhyg.yhf/.yf.h.fg/..yfyf/..hf.yh/..y...y"
TOGGLE = ".g.....g/gyfyyyfygg/yhygffghfg/.gg....gg"
LEAF = "....J/..JHH/.JHT/.TT"
CUFF = "gyyyyyyyyyyg/ffhhfffffffy/DTTTTJJTTTTD/TJHJTfyTJJHT/TJT.yhfy.TJT/DTTTTffTTTTD/gfhhhfffffyg"
PLUM = "....qqq/...rcvca/.qqmvmmqq/qmvryfrvcq/rcmfhhycmq/armgyfmrrq/.qcmrmcmq/..ra.qmr"

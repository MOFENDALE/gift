"""Six hand-registered surfaces in a common 800-unit head space. No frame mixing."""

import cv2 as cv
import numpy as np
from PIL import Image
from render import a, ease, turn
from score import beat


def ink(name):
    # Bring the hot reds a little closer to the C print. Leave highlights cream.
    raw = np.array(Image.open(a.HERE.parent / f"v42/art/{name}.png").convert("RGB"))
    q = np.clip((raw[:, :, 0] * 1.0 - raw[:, :, 1] - 60) / 124, 0, 1)[..., None]
    return np.rint(raw * (1 - 0.075 * q) + q * [0, 5, 5]).astype("uint8")


front = ink("front3")
reverse = ink("reverse2")
plume = ink("rear2")
shut_eye = ink("bliss3")
dome = ink("back7")


def cut(img, points):
    m = cv.min(a.silhouette(img), a.mask(points, img.shape[:2]))
    return img, m


# fmt: off
# The two ears and two drum covers come from the actual opposing views.
left_ear=cut(a.C.copy(),[(330,100),(599,90),(596,226),(556,272),(501,323),(464,346),(460,388),(418,409),(330,393)])
right_ear=cut(reverse,[(424,167),(427,120),(463,94),(592,85),(589,283),(509,277),(474,269),(472,221),(447,209),(450,203),(414,193)])
left_coin=cut(a.C,[(441,434),(458,436),(475,452),(486,478),(491,518),(485,562),(474,591),(461,606),(447,611),(428,607),(415,596),(404,574),(390,550),(390,475),(420,441)])
right_coin=cut(reverse,[(460,349),(465,323),(476,306),(491,297),(502,297),(517,302),(538,329),(538,390),(518,392),(509,401),(498,406),(488,405),(480,400),(468,388),(462,372)])

tail=cut(plume,[(40,316),(184,324),(208,437),(222,450),(235,457),(252,459),(266,461),(276,465),(285,473),(290,482),(292,493),(291,503),(286,511),(277,519),(264,526),(258,527),(245,521),(229,523),(209,529),(179,529),(155,524),(50,533)])

skull=cut(dome,[(241,300),(246,251),(265,208),(286,178),(316,146),(347,130),(380,121),(425,120),(460,127),(495,143),(523,174),(535,187),(547,205),(556,224),(563,245),(568,268),(571,299),(565,339),(547,375),(529,399),(430,374),(295,397),(267,366),(250,341)])
# The moustache stays above the jaw. Only the neck below this matte is missing.
upper=cut(front,[(201,389),(207,391),(206,378),(210,370),(216,363),(223,359),(231,358),(231,337),(225,324),(229,305),(225,287),(221,264),(218,233),(225,219),(225,200),(241,196),(245,188),(276,183),(303,184),(338,157),(364,151),(343,55),(484,51),(473,146),(499,157),(521,174),(549,173),(573,172),(566,183),(583,185),(587,191),(600,199),(593,198),(604,205),(603,216),(606,243),(601,259),(595,282),(598,297),(604,310),(601,332),(599,356),(611,359),(620,368),(625,378),(624,390),(634,386),(631,400),(626,412),(617,424),(609,432),(600,436),(606,439),(598,447),(582,452),(555,456),(532,454),(511,448),(500,441),(487,438),(489,433),(479,437),(471,432),(453,425),(435,416),(415,406),(405,412),(379,422),(351,435),(339,439),(341,434),(318,446),(294,455),(278,457),(256,453),(238,449),(223,439),(212,429),(197,410)])
beard=cut(front,[(285,402),(551,399),(557,459),(553,482),(554,513),(547,529),(534,540),(524,559),(508,568),(487,584),(488,569),(464,586),(451,592),(415,619),(405,595),(367,576),(361,566),(365,582),(345,572),(331,555),(339,570),(310,552),(294,522),(290,534),(281,515),(277,493),(279,471),(287,458)])
# fmt: on


# Finish the inside of the ear behind the brow. The socket can turn out from under it.
for (img, matte), lo, hi in [(left_ear, 351, 555), (right_ear, 416, 568)]:
    for x in range(lo, hi):
        yr = np.flatnonzero(matte[:, x] > 125)
        if yr.size < 15:
            continue
        terminal = yr[-1]
        while terminal > yr[0] and (
            img[terminal, x, 1] > 165 or img[terminal, x, 2] > 120
        ):
            terminal -= 1
        if terminal > yr[0]:
            img[terminal + 1 : yr[-1] + 1, x] = img[terminal, x]

# Trim the print halo above the turning skull, outside the decorated brow.
dome[skull[1] > 0] = np.minimum(dome[skull[1] > 0], [232, 83, 63])


def eyes(p):
    """Keep the two lower rims fixed. The painted red upper line follows the lid."""
    img = front.copy()
    for side in (-1, 1):
        # Work from inside of orbit (x=0 on nasal side) towards the outer corner.
        x0 = 294 if side < 0 else 531
        y0 = 303 if side < 0 else 301
        y, x = np.mgrid[-64:63, -52:52].astype("float32")
        x *= side
        patch = front[y0 - 64 : y0 + 63, x0 - 52 : x0 + 52]
        iris = np.hypot((x + 12) / 36, (y - 5) / 40)
        glass = ease((1.21 - iris) * 4.8) * ease((x + 39) / 9)
        u = x - (p.gx * side * 0.9 + 7.5 - 1.8 * side * p.yaw) * glass
        v = y - p.gy * 0.65 * glass
        raw = cv.remap(
            patch, u * side + 52, v + 64, cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE
        )
        shut = p.blink
        if shut > 0:
            # Sample the eyelid and its lash as one piece; the downward sweep occludes the iris.
            q = x / 47
            top = -55 + 16 * q * q
            line = top * (1 - shut) + (19 - 9 * q * q) * shut
            bound = np.hypot((x - 1) / 49, (y + 2) / 56)
            bottom = 65 - (69 + 8 * q * q) * ease((shut - 0.56) / 0.39)
            # The lower rim meets the lid, hiding the pupil without fading it out.
            lid = np.maximum(ease((line - y + 8) / 3), ease((y - bottom + 1) / 3))
            edge = ease((1.12 - bound) * 10) * ease((x + 47) / 6) * lid * ease(shut * 8)
            white = cv.remap(
                shut_eye,
                397 - 1.01 * x,
                np.clip(316 + (y - line) + np.minimum(0, -q * q * 12), 236, 338),
                cv.INTER_LINEAR,
            )
            raw = np.rint(raw * (1 - edge[..., None]) + white * edge[..., None]).astype(
                "uint8"
            )
        img[y0 - 64 : y0 + 63, x0 - 52 : x0 + 52] = raw
    return img


def draw(stage):
    p = stage.p
    yaw = p.yaw
    angle = p.roll
    mag = abs(yaw)
    size = 1.695

    def local(x, y):
        return turn((x - p.X) / size, (y - p.Y) / size, angle)

    def layer(src, uv, rect=(-364, -370, 364, 353)):
        box = [(p.X if i % 2 == 0 else p.Y) + q * size for i, q in enumerate(rect)]
        stage.paint(*src, box, uv)

    for side, ear, coin in ((-1, left_ear, left_coin), (1, right_ear, right_coin)):
        depth = -side * yaw
        flick = beat(p.f, 20, 25, 26, 35) if side < 0 else beat(p.f, 26, 31, 32, 43)
        flick += 0.8 * beat(p.f, 143 + side * 2, 152, 153, 160) + 0.52 * beat(
            p.f, 181, 191, 192, 202
        )

        def ear_uv(x, y, side=side, depth=depth, flick=flick):
            u, v = local(x, y)
            u, v = turn(
                u - side * (133 - 11 * mag) + yaw * 13,
                v + 110 - 12 * depth,
                side * (12 * flick + 3 * p.breath),
            )
            u /= 1 + 0.075 * depth
            if side < 0:
                return 534 + 1.675 * u, 311 + 1.69 * v
            return 448 + 0.91 * u, 222 + 0.93 * v

        layer(ear, ear_uv, (-380, -390, 380, 89))

    # Red temple beneath the two rotating gold cups.
    def skull_uv(x, y):
        u, v = local(x, y)
        return 406 + (u + 4 * yaw) * 0.786, 298 + v * 0.955

    layer(skull, skull_uv, (-266, -250, 266, 241))
    for side, coin in ((-1, left_coin), (1, right_coin)):
        depth = -side * yaw

        def coin_uv(x, y, side=side, depth=depth):
            u, v = local(x, y)
            u = (u - side * (194 - 12 * mag) + yaw * 5) / (0.83 + 0.24 * depth)
            v = v - 8 * depth + 4
            if side < 0:
                return 441 + 1.47 * u, 522 + 1.56 * v
            return 495 + 0.95 * u, 352 + 0.98 * v

        layer(coin, coin_uv, (-277, -149, 277, 164))

    def jaw_uv(x, y):
        u, v = local(x, y)
        t = ease((v - 64) / 146)
        u = (u - yaw * (76 - 19 * t)) / (1 - 0.125 * mag)
        v += 102 * (1 - p.smile) * (0.99 - 0.23 * t)
        return u + 414, v + 320

    layer(beard, jaw_uv, (-264, -122, 264, 333))

    def face_uv(x, y):
        u, v = local(x, y)
        # The brow rolls around the temple; the muzzle projects beyond the turn.
        high = ease((-v - 108) / 102)
        brow = ease((-v + 115) / 54)
        skew = high * (1 - ease((abs(u) - 60) / 112))
        v += 4 * mag * ease((v - 48) / 43)
        # Inverse silhouette through the two obliques and the centre plate.
        angles = np.array(
            [-275, -218, -170, -115, -57, 0, 55, 113, 166, 218, 275], float
        )
        delta = np.array([25, 32, 39, 52, 61, 67, 65, 55, 42, 29, 25], float)
        if yaw < 0:
            delta = delta[::-1]
        xmap = np.interp(u, angles + yaw * delta, angles).astype("float32")
        xmap += yaw * (12 * high + 11 * (1 - brow))
        xmap -= skew * (28 + 46 * yaw) * ease((-v - 168) / 84)
        return xmap + 414, v.astype("float32") + 320

    layer((eyes(p), upper[1]), face_uv)

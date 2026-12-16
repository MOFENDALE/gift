"""沈阿婆八姿及开门招呼。像素坐标以站姿左上为零，底中 (120,240)。"""

from functools import lru_cache
from pathlib import Path

from ink import Paper
from jacket import collar, far_rest, jacket, near_rest
from robe import apron, far_leg, hem, near_leg
from silver import head
from sleeve import arm, tween

HERE = Path(__file__).resolve().parent
POSES = [
    (0, '自然站立'),
    (16, '扶门'),
    (29, '推门'),
    (56, '微前倾'),
    (48, '看到醒狮'),
    (71, '抬手招呼'),
    (79, '温柔微笑'),
    (95, '弯腰迎接'),
]

# 门棱、腰心、肩探、重心沉、回眸探头、近腕横摆。
CUES = [
    (0, (454, 532, 0, 0, 0, 0)),
    (3, (454, 532, 0, 1, 0, 0)),
    (7, (454, 532, -3, 1, -1, 1)),
    (12, (454, 531, -8, 2, -2, 3)),
    (16, (454, 530, -10, 3, -2, 4)),
    (20, (454, 531, -12, 4, -1, 4)),
    (24, (463, 540, -8, 3, -1, 2)),
    (28, (481, 558, -5, 1, -2, -3)),
    (32, (503, 580, -2, 3, -1, -5)),
    (36, (524, 601, -4, 1, 0, -1)),
    (40, (542, 619, -6, 2, -1, 3)),
    (42, (546, 623, -8, 3, -2, 4)),
    (45, (546, 623, -10, 3, -3, 2)),
    (48, (546, 622, -8, 1, -3, 0)),
    (51, (546, 621, -7, 0, -3, -1)),
    (55, (546, 619, -8, 2, -3, -2)),
    (59, (546, 618, -3, 1, -2, -4)),
    (65, (546, 617, -4, 2, -2, -5)),
    (70, (546, 617, -5, 1, -2, -4)),
    (74, (546, 617, -5, 0, -2, -4)),
    (79, (546, 616, -7, 2, -3, -6)),
    (85, (546, 616, -6, 1, -2, -6)),
    (89, (546, 616, -9, 3, -3, -9)),
    (93, (546, 616, -14, 6, -4, -13)),
    (95, (546, 616, -17, 8, -5, -16)),
]

# 后撤时远近脚轮换接重，纵向值为当格提鞋高度。
FAR = [
    (0, (532, 0)),
    (24, (532, 0)),
    (25, (532, 0)),
    (26, (541, 6)),
    (27, (552, 8)),
    (28, (565, 7)),
    (29, (578, 4)),
    (30, (588, 1)),
    (31, (591, 0)),
    (36, (591, 0)),
    (37, (593, 3)),
    (38, (598, 5)),
    (39, (605, 6)),
    (40, (611, 4)),
    (41, (615, 2)),
    (42, (616, 0)),
]
NEAR = [
    (0, (532, 0)),
    (19, (532, 0)),
    (20, (534, 2)),
    (21, (538, 5)),
    (22, (546, 6)),
    (23, (554, 5)),
    (24, (560, 3)),
    (25, (564, 0)),
    (30, (564, 0)),
    (31, (564, 0)),
    (32, (575, 6)),
    (33, (588, 8)),
    (34, (601, 6)),
    (35, (611, 3)),
    (36, (616, 0)),
]


@lru_cache(None)
def thread(*layers):
    p = Paper()
    for layer in layers:
        layer(p)
    return p.im


def shifts(im, source, rows):
    # 依行谱挪绣线，领、袖和腰结有各自的松量。底层裤脚不跟髋横滑。
    x, y, right, bottom = source.getbbox()
    for j in range(y, bottom):
        dx, dy = tween(rows, j)
        strip = source.crop((x, j, right, j + 1))
        im.paste(strip, (x + dx, j + dy), strip)


def expression(f):
    if f in (10, 11, 60, 61, 90):
        return 'blink', 'smile' if f >= 60 else 'rest'
    if f < 5:
        return 'rest', 'rest'
    if f < 45:
        return 'low', 'rest'
    if f < 55:
        return 'look', 'part' if f >= 48 else 'rest'
    if f < 65 or 74 <= f <= 81 or f >= 93:
        return 'smile', 'smile'
    return 'low', 'call' if f < 74 else 'smile'


@lru_cache(None)
def rocking(leg, roll):
    # 起脚趾端迟离，回落时后跟先松。每道鞋线留给脚背不同的余量。
    if roll < 0:
        p = Paper()
        leg(p, land=True)
        return p.im
    src = thread(leg)
    far = leg is far_leg
    x, y = (79, 219) if far else (112, 220)
    im = src.crop((0, 0, 240, 256))
    im.paste((0, 0, 0, 0), (x, y, x + 34, 245))
    toe = [2] * 8 + [1] * 7 + [0] * 5 + [-1] * 5 + [-2] * 5 + [-3] * 4
    for j, off in enumerate(toe):
        band = src.crop((x + j, y - 4, x + j + 1, 240))
        im.paste(band, (x + j, y - 4 + off), band)
    return im


def actor(f=0):
    edge, root, lean, sink, nod, drag = tween(CUES, f)
    p = Paper()
    for leg, track in ((far_leg, FAR), (near_leg, NEAR)):
        foot, lift = tween(track, f)
        offset = foot - root
        lead = tween(track, f + 1)[1] - tween(track, max(0, f - 1))[1]
        roll = 0 if not lift else (1 if lead > 1 else -1 if lead < -1 else 0)
        shifts(
            p.im,
            thread(leg) if not roll else rocking(leg, roll),
            [
                (148, (0, 0)),
                (181, (round(offset * 0.5) - lift, 0)),
                (213, (offset, -lift)),
                (240, (offset, -lift)),
            ],
        )
    if f < 5:
        far_rest(p)
    else:
        arm(p, f, edge - root + 120)
    shifts(
        p.im,
        thread(hem, jacket, apron, collar),
        [
            (48, (lean, sink)),
            (72, (lean, sink)),
            (112, (lean // 5, sink // 2)),
            (140, (0, sink // 2)),
            (181, (-drag // 4, 0)),
            (200, (-drag // 4, 0)),
        ],
    )
    shifts(
        p.im,
        thread(near_rest),
        [(69, (lean, sink)), (100, (lean // 2 + drag // 3, sink)), (130, (drag, sink)), (163, (drag, sink))],
    )
    head(p, 94 + lean + nod, 27 + sink + max(0, -nod - 1), *expression(f))
    return p.im


if __name__ == '__main__':
    actor().save(HERE / 'stand.png')

"""阿禾 · 脚锚 (120,240)，默认自然站姿。"""

from .coat import coat, loose, shade_hem, shoulder
from .face import turned
from .ink import paper, shade
from .legs import feet, leg
from .sleeves import held, reaching, rising
from .timing import anchors, track


def child(frame=None):
    """frame=0…119 输出待叠牵手组的阿禾本地层；省略则为完整独立站姿。"""
    im = paper()
    if frame is None:
        im.alpha_composite(leg((7, 178), (11, 202), (7, 232), True))
        im.alpha_composite(leg((-8, 178), (-9, 205), (-10, 239)))
        arm = shade(loose(True))
        for j in range(67):
            im.alpha_composite(
                arm.crop((0, j, 40, j + 1)), (128 + round(7 * j / 66), 122 + j)
            )
        body = coat()
        shade_hem(body)
        shoulder(body, 129)
        im.alpha_composite(body)
        im.alpha_composite(loose())
        im.alpha_composite(turned(2, "rest", 0, 0, 0))
        return im
    f = frame
    x, y, wx, wy = anchors(f)
    sway, dy = track(
        f,
        [
            (0, 1, 0),
            (2, 2, 2),
            (6, 2, -2),
            (10, 1, 0),
            (12, 2, 2),
            (16, 2, -2),
            (20, 1, 0),
            (22, 2, 2),
            (26, 2, -2),
            (30, 1, 0),
            (32, 2, 2),
            (36, 2, -2),
            (40, 2, 0),
            (42, 3, 3),
            (45, 3, -1),
            (48, 2, 0),
            (50, 2, 2),
            (54, 0, 0),
            (59, -1, 0),
            (62, -2, 1),
            (68, -3, -2),
            (73, -2, -1),
            (79, 0, 0),
            (87, 2, 1),
            (95, 3, -1),
            (99, 2, 0),
            (109, 2, 0),
            (113, 1, -1),
            (119, 2, 0),
        ],
    )
    (head,) = track(
        f,
        [
            (0, 1),
            (39, 1),
            (43, 3),
            (50, 2),
            (53, 0),
            (59, -3),
            (68, -4),
            (75, -3),
            (83, 2),
            (95, 4),
            (99, 3),
        ],
    )
    near, far = feet(f)
    for sign, (fx, fy, shoe) in [(1, far), (-1, near)]:
        floor = 388 if sign > 0 else 391
        lift = floor - fy
        kx = (
            round((sign * 5 + fx - x) * 0.5)
            + round(lift * 0.85)
            + max(0, dy)
            + int(f < 48) * 3
        )
        ky = 205 + min(0, dy) - round(0.55 * lift)
        im.alpha_composite(
            leg(
                ((5 if f < 48 else 8) * sign, 178 + dy),
                (kx, ky),
                (fx - x, 240 + fy - y),
                sign > 0,
                shoe,
            )
        )
    if f >= 84:
        # F087–093 每格换一次指节，F095 前送一格后回到原定姿。
        stage = (0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 9)[f - 84] if f < 96 else 8
        im.alpha_composite(reaching(stage, early=f in (93, 94)), (sway, dy))
    elif f >= 78:
        im.alpha_composite(rising(f - 78), (sway, dy))
    else:
        (swing,) = track(
            f,
            [
                (0, 2),
                (10, -3),
                (20, 2),
                (30, -3),
                (40, 2),
                (48, -1),
                (52, 0),
                (68, 1),
                (73, 0),
            ],
        )
        arm = shade(loose(True))
        for j in range(67):
            im.alpha_composite(
                arm.crop((0, j, 40, j + 1)),
                (130 + sway + round(j * swing / 60), 118 + dy + j),
            )
    body = coat()
    if f < 78:
        shoulder(body, 126)
    im.alpha_composite(body, (sway, dy))
    wrist = (wx - x - sway, 240 + wy - y - dy)
    im.alpha_composite(held(*wrist, round((146 - wrist[1]) * 0.4)), (sway, dy))
    (yaw,) = track(f, [(0, 2), (52, 2), (56, -2), (78, -2), (83, 2)])
    (up,) = track(f, [(0, 0), (54, 0), (60, 3), (76, 3), (81, 0)])
    blink = {14: 1, 15: 2, 16: 2, 17: 1, 74: 1, 75: 2, 76: 1}.get(f, 0)
    mood = (
        "wow"
        if 42 <= f <= 51 or 59 <= f <= 73 or 86 <= f <= 95
        else "laugh"
        if f >= 112
        else "rest"
    )
    gaze = (
        -1
        if 50 <= f <= 54 or 77 <= f <= 81
        else 1
        if 40 <= f < 50 or 59 <= f <= 74
        else 0
    )
    (tassel,) = track(
        f,
        [
            (0, -1),
            (4, 0),
            (7, -1),
            (10, -2),
            (14, 0),
            (17, -1),
            (20, -2),
            (24, 0),
            (27, -1),
            (30, -2),
            (34, 0),
            (37, -1),
            (40, -2),
            (44, 0),
            (48, 1),
            (52, 0),
            (56, -1),
            (60, 0),
            (66, -1),
            (70, 0),
            (79, 1),
            (85, -1),
            (90, 0),
        ],
    )
    im.alpha_composite(turned(yaw, mood, blink, gaze, tassel, up), (head, dy))
    return im

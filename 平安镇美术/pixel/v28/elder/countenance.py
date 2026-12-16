"""银髻沈氏：看清、认出、叫进、听回音。先收下睑，嘴角再提。"""

from cloth import CROWN, FAR, KNOT, MOUTH, NEAR, PIN, Paper
from motion28 import key

LIPS = {
    **MOUTH,
    'still': '..ZZZYYY./.YjjjjjjYZ/..ZnnnZ/...UWW',
    'set': '.ZYXXXXYY/..YjjjjZZ/...ZZZZ',
    'breath': '..YYYXXY./.ZjjIIIjY/..ZoonnZ/...UWW',
    'round': '..ZYYYZ/..YjjjjY/..YIIIjY/..YIoojY/...ZooZ/....W',
    'ease': '........ZY/.ZYjjXXjY/..ZoonnZ/...UWW',
    'fond': '.........Y/.Z.....YjZ/..YjXXjjZ/...ZoonZ/....WW',
    'laugh': 'Z........Y/.YXXjjjXXZ/..jIWWWIj/..YIooojZ/...ZoonZ/....WW',
    'o': '...YYY/..jIIIj/..jIojY/...Yoo/....W',
}
CLOSE = {
    **NEAR,
    'watch': '..ZZZZZZ/.YXXXXXXXY/XIIIIIILLYZ/XILIIILLZ..Z/.YjjjILLZY/..ZYYYZZ..Z/.....ZZZZ',
    'focus': '.........Z/..ZZYYXXXY/.XIIIIIIIZY/.YLIIILLY..Z/..YjjjYYZ/....ZZZZ..Z',
    'meet': '...YXXXXXX/.XIIIIIIIIY/.XILIIILLLY/XLIIILLVZY..Z/.XjjjILLZ..Z/..YYZZZZ/....ZZZZ..Z',
    'warm': '...ZZZZZZ/..YXXXXXXY/.XIIIIIILXY/.XLIIILLZ..Z/..YjjjYYZ.Z/..ZZZZZZ...Z',
    'glow': '....ZZZZZ/..YXXXXXXY/.XIIIIIILXY/.YLIIILLZZ.Z/..ZZYYYYZZ/.....ZZZ..Z',
}
DISTANT = {
    **FAR,
    'watch': '.ZZZZ/YXXXXY/XIIILZ/XLIIIL/.YjjY/..ZZ',
    'focus': '...../.ZYXY/YIIIX/XLIIY/.YjjZ/..Z',
    'meet': '.YXXX/YIIIL/XLIIL/XIIIL/.jjjZ/..YZZ',
    'warm': '.ZZZZ/.XXXX/YIIIL/XLIIY/.YjY/..Z',
    'glow': '..ZZZ/.XXXY/YIIIX/XLIIY/.ZYZ',
}


def change(f, track):
    return next(v for t, v in reversed(track) if f >= t)


def mood(f):
    eye = change(
        f,
        [
            (0, 'watch'),
            (16, 'focus'),
            (31, 'watch'),
            (38, 'focus'),
            (48, 'watch'),
            (55, 'focus'),
            (61, 'watch'),
            (66, 'meet'),
            (69, 'alert'),
            (76, 'meet'),
            (79, 'warm'),
            (82, 'glow'),
            (84, 'smile'),
            (90, 'glow'),
            (94, 'warm'),
            (101, 'meet'),
            (107, 'warm'),
            (116, 'glow'),
            (118, 'smile'),
            (122, 'glow'),
            (125, 'warm'),
            (135, 'glow'),
            (140, 'warm'),
            (145, 'meet'),
            (158, 'warm'),
            (170, 'glow'),
            (175, 'smile'),
            (189, 'glow'),
            (195, 'warm'),
        ],
    )
    for b in (10, 44, 64, 151, 180):
        if f in (b, b + 1):
            eye = 'shut'
        if f in (b - 1, b + 2):
            eye = 'half'
    mouth = change(
        f,
        [
            (0, 'still'),
            (14, 'breath'),
            (21, 'still'),
            (25, 'set'),
            (35, 'still'),
            (41, 'set'),
            (50, 'still'),
            (54, 'set'),
            (62, 'still'),
            (70, 'breath'),
            (72, 'round'),
            (76, 'part'),
            (79, 'ease'),
            (82, 'fond'),
            (85, 'smile'),
            (89, 'laugh'),
            (93, 'smile'),
            (97, 'fond'),
            (102, 'breath'),
            (105, 'o'),
            (108, 'call'),
            (113, 'laugh'),
            (116, 'smile'),
            (120, 'fond'),
            (124, 'breath'),
            (126, 'call'),
            (130, 'laugh'),
            (133, 'smile'),
            (139, 'fond'),
            (145, 'ease'),
            (156, 'soft'),
            (164, 'fond'),
            (171, 'smile'),
            (177, 'laugh'),
            (183, 'smile'),
            (189, 'fond'),
            (195, 'soft'),
        ],
    )
    return eye, mouth


def portrait(f, r):
    p = Paper()
    eye, mouth = mood(f)
    r.update(eye=eye, mouth=mouth)
    turn = r['turn']
    tilt = r['tilt']
    (swing,) = key(
        f,
        [
            (0, 0),
            (16, 1),
            (27, 0),
            (33, -2),
            (39, 1),
            (46, -1),
            (52, 1),
            (60, -2),
            (67, 1),
            (72, 0),
            (79, 2),
            (88, 0),
            (98, -1),
            (109, 0),
            (117, 1),
            (124, -1),
            (132, 1),
            (145, 0),
            (170, 1),
            (181, 3),
            (187, 2),
            (195, -2),
            (200, 0),
        ],
    )
    p.dots(111 + turn, 18, KNOT)
    p.dots(86, 30, CROWN)
    p.dots(115 + turn, 26, PIN)
    # 耳前鬓发遮挡随转面展开，颊面收窄。鼻尖、唇先转，远眼晚一拍被削窄。
    x = 103 - turn
    y = 56 + min(1, max(-1, round(tilt / 7)))
    (brow,) = key(
        f,
        [
            (0, 0),
            (13, 1),
            (25, 1),
            (31, 0),
            (45, 1),
            (57, 1),
            (65, 0),
            (69, -3),
            (74, -3),
            (79, -1),
            (84, 0),
            (99, 0),
            (105, -2),
            (113, 0),
            (127, -1),
            (136, 0),
            (145, -2),
            (155, -1),
            (170, 0),
            (185, 1),
            (200, 0),
        ],
    )
    p.dots(92, y - 4 + brow, '..7666/.66555/76...7' if turn < 3 else '.7666/.6555/76..7')
    p.dots(
        x + 2,
        y - 5 + brow,
        '...7666777/..655556677/.76....76678/..........78' if f >= 66 else '..77776667/.6665556677/76......767',
    )
    far = DISTANT[eye].strip().replace('\n', '/').split('/')
    if turn > 2:
        far = [s[:-1] for s in far]
    p.dots(92, y, '/'.join(far))
    p.dots(x, y, CLOSE[eye])
    p.dots(x - 5, y + 4, '..W/.WW/.UWZ/..ZZU')
    p.dots(92, y + 8, '.nnn/nonn/.nn')
    p.dots(
        x + 5,
        y + (7 if eye in ('glow', 'smile') else 8),
        '..nnnnn/.nnoonnn/nnnnnnn/...nn' if f >= 79 else '..nnnn/.nnnnn/..nn',
    )
    p.dots(max(93, x - 8), y + 11, LIPS[mouth])
    p.dots(x + 2, y + 10, 'Z/.Z/..Z')
    p.dots(118 - turn, 56, '..78/.76/.67/67/7')
    p.dots(119 - turn, 62, '..56/.56/57/6')
    if turn > 1:
        p.dots(118 - turn, 48, '..76/..76/.76/.67/76/67/6')
    p.dots(121, 67, '.qtuq/qv!vq/.quq/..r/..D')
    p.dots(121 + swing, 71, '..E/.GHG/EGHGE/BGEEB/.BDB/..B')
    p.dots(122 + swing // 2, 70, '.r/ED')
    p.dots(125, 68, '556/5576/5676/556/56')
    p.dots(126 + max(-1, min(1, swing)), 72, '66/7')
    p.silk('E', 123, 70, 123 + swing // 2, 70, 123 + swing // 2, 72, 123 + swing, 72, 123 + swing, 73)
    p.dots(125, 69, '566/566/566/56')
    p.dots(126, 71, '566/76')
    return p.im.rotate(tilt, center=(109, 54))

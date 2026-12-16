"""python -B 平安镇美术/pixel/v28/elder/render.py E:/礼临时工作区/V28/elder"""

import csv
from hashlib import sha256
from math import dist
from pathlib import Path
from sys import argv

from PIL import Image, ImageDraw

from cloth import stage
from dress import actor
from motion28 import HERE


def audit(a, r, last):
    f = r['frame']
    m = a.getchannel('A')
    l, t, b, h = m.getbbox()
    assert 0 < l < b < 240 and 0 < t < h < 256, f
    ImageDraw.floodfill(m, (114, 141), 0)
    assert not m.getbbox(), (f, 'island', m.getbbox())
    if 24 <= f <= 72:
        # 旧式平移也可满足腕点；还要查实扣期间四指区和拇根相对门边没有漂。
        edge = r['edge'] - r['hip'] + 120
        palm = a.crop((edge - 3, 103, edge + 9, 119))
        assert palm.getbbox() == (0, 0, 12, 16), f
    if f < 95:
        assert (r['margin'] <= 0) == (20 <= f <= 75), f
    if 24 <= f <= 72:
        assert r['wristX'] == r['edge'] + 11 and r['wristY'] == 264 and r['margin'] == -3, f
    if 108 <= f <= 147:
        # 门棱竖线不能再从指组中间穿过。只量腕上 6 粒以外的手指，不含滚边。
        left = r['hip'] - 120
        wy = r['wristY'] - 152
        fingers = a.crop((500 - left, wy - 26, 558 - left, wy - 6)).getbbox()
        assert fingers and 500 + fingers[2] <= r['edge'] - 3, ('door tangent', f)
    assert min(r['nearLift'], r['farLift']) == 0
    for n, y in [('near', 391), ('far', 386)]:
        assert r[n + 'Y'] == y - r[n + 'Lift']
        if not r[n + 'Lift']:
            assert a.getpixel((r[n + 'X'] - r['hip'] + 120, y - 152))[3] == 255, (f, n)
            if last and not last[n + 'Lift']:
                assert r[n + 'X'] == last[n + 'X'], (f, n)
    for n in ['', 'near']:

        def point(d, k, n=n):
            tag = 'near' + k.title() if n else k
            return d[tag + 'X'], d[tag + 'Y']

        for k, v, length in [('shoulder', 'elbow', 34 if n else 33), ('elbow', 'wrist', 30)]:
            actual = dist(point(r, k), point(r, v))
            r[(n + 'Upper' if v == 'elbow' else n + 'Forearm') + 'Length'] = round(actual, 2)
            assert abs(actual - length) < 1, (f, k, actual)
            if last:
                assert dist(point(r, v), point(last, v)) <= 8, (f, n, v)


def render(folder):
    (folder / 'actor').mkdir(parents=True, exist_ok=True)
    log = []
    fingers = None
    unique = [set(), set()]
    digests = [sha256(), sha256()]
    prev = [None, None]
    for f in range(210):
        a, r = actor(f)
        audit(a, r, log[-1] if log else None)
        if 25 <= f <= 72:
            e = r['edge'] - r['hip'] + 120
            tip = a.crop((e - 3, 103, e + 7, 119)).tobytes()
            if fingers is None:
                fingers = tip
            assert tip == fingers, ('grip drift', f)
        log.append(r)
        if f == 0:
            assert a.getbbox()[1::2] == (18, 240)
            a.save(HERE / 'stand.png')
        full = Image.new('RGBA', (960, 540))
        full.paste(a, (r['hip'] - 120, 152))
        im = stage(r)
        im.alpha_composite(full)
        assert im.getbbox() == (422, 0, 960, 540)
        if f >= 64:
            assert not im.crop((454, 83, 546, 187)).getbbox()
        for i, (pic, path) in enumerate([(im, folder), (full, folder / 'actor')]):
            assert not any(pic.getchannel('A').histogram()[1:255])
            file = path / f'{f:03}.png'
            pic.save(file, compress_level=3)
            with Image.open(file) as test:
                pixels = test.tobytes()
                assert test.mode == 'RGBA' and test.size == (960, 540) and pixels == pic.tobytes()
                h = sha256(pixels).digest()
                digests[i].update(pixels)
                unique[i].add(h)
                if f > 200:
                    assert prev[i] == h
                prev[i] = h
    with (HERE / 'exposure.csv').open('w', encoding='utf8', newline='') as fp:
        w = csv.DictWriter(fp, log[0], lineterminator='\n')
        w.writeheader()
        w.writerows(log)
    for s, h in zip(unique, digests):
        print(len(s), h.hexdigest())


if __name__ == '__main__':
    render(Path(argv[1]))

"""python -B 平安镇美术/pixel/v27/elder/render.py E:/礼临时工作区/V27/elder"""

import csv
import itertools
from hashlib import sha256
from math import dist
from pathlib import Path
from sys import argv

from PIL import Image, ImageDraw

from acting import actor
from floor27 import stage
from paint27 import HERE, stand


def compose(f):
    patch, d = actor(f)
    full = Image.new('RGBA', (960, 540))
    full.paste(patch, (d['hip'] - 120, 152))
    im = stage(d)
    im.alpha_composite(full)
    return im, full, d


def audit(pure, d, prev):
    f = d['frame']
    x = d['hip'] - 120
    mask = pure.getchannel('A').crop((x, 152, x + 240, 408))
    l, t, r, b = mask.getbbox()
    assert 0 < l < r < 240 and 0 < t < b < 256, ('bounds', f)
    ImageDraw.floodfill(mask, (117, 130), 0)
    assert not mask.getbbox(), ('disjoint', f, mask.getbbox())
    if f < 150:
        assert (d['margin'] <= 0) == (20 <= f <= 75), ('contact', f)
    if 25 <= f <= 72:
        assert d['wristX'] == d['edge'] + 11 and d['wristY'] == 264 and d['margin'] == -3, f
    assert min(d['nearLift'], d['farLift']) == 0, ('unsupported', f)
    for name, y in [('far', 386), ('near', 391)]:
        assert d[name + 'Y'] <= y and (not prev or abs(d[name + 'Y'] - prev[name + 'Y']) <= 3), (
            'shoe lift',
            name,
            f,
        )
        if d[name + 'Lift'] == 0:
            assert d[name + 'Y'] == y and pure.getpixel((d[name + 'X'], y))[3] == 255, ('foot', name, f)
            if prev and not prev[name + 'Lift']:
                assert prev[name + 'X'] == d[name + 'X'], ('slide', name, f)
    for a, b, key in [('shoulder', 'elbow', 'upper'), ('elbow', 'wrist', 'lower')]:
        d[key] = round(dist((d[a + 'X'], d[a + 'Y']), (d[b + 'X'], d[b + 'Y'])), 2)

        assert 29 <= d[key] <= 38 if key == 'upper' else 20 <= d[key] <= 32, ('arm', key, f)
        if prev:
            assert abs(prev[key] - d[key]) <= 3.1, ('arm jump', key, f)
    if prev:
        assert dist([d['wristX'], d['wristY']], [prev['wristX'], prev['wristY']]) <= 5.2, ('wrist', f)


def render(folder):
    (folder / 'actor').mkdir(parents=True, exist_ok=True)
    still = stand()
    assert still.getbbox() == (65, 18, 163, 240) and not any(still.getchannel('A').histogram()[1:255])
    silhouette = still.getchannel('A')
    ImageDraw.floodfill(silhouette, (116, 100), 0)
    assert not silhouette.getbbox()
    still.save(HERE / 'stand.png')
    frames = []
    seen = [set(), set()]
    total = [sha256(), sha256()]
    last = [None, None]
    for f in range(210):
        im, pure, d = compose(f)
        audit(pure, d, frames[-1] if frames else None)
        assert im.getbbox() == (422, 0, 960, 540), ('left edge', f)
        if f >= 64:
            assert not im.crop((454, 83, 546, 187)).getbbox(), ('door', f)
        frames.append(d)
        for i, (directory, img) in enumerate(((folder, im), (folder / 'actor', pure))):
            assert not any(img.getchannel('A').histogram()[1:255]), ('alpha', f)
            path = directory / f'{f:03}.png'
            img.save(path, compress_level=3)
            with Image.open(path) as test:
                raw = test.tobytes()
                assert test.mode == 'RGBA' and test.size == (960, 540) and img.tobytes() == raw, ('readback', f)
                total[i].update(raw)
                digest = sha256(raw).digest()
                seen[i].add(digest)
                if f > 200:
                    assert digest == last[i], ('hold', f)
                last[i] = digest
    for k in ('upper', 'lower'):
        lengths = [d[k] for d in frames]
        print(k, min(lengths), max(lengths), max(abs(a - b) for a, b in itertools.pairwise(lengths)))
    for s, h in zip(seen, total):
        print(len(s), 'distinct', h.hexdigest())
    with (HERE / 'exposure.csv').open('w', newline='', encoding='utf8') as fp:
        writer = csv.DictWriter(fp, frames[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(frames)


if __name__ == '__main__':
    render(Path(argv[1]))

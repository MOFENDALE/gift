"""回灯渡封面与横向审美对照。字体只在本地拼图注记使用。"""

import json
from PIL import ImageFont
from town import (
    Image,
    ImageDraw,
    ImageFilter,
    OUT,
    ROOT,
    np,
    blend,
    ln,
    box,
    ell,
    glow,
    lamp,
    lightpass,
    finish,
)
import town as p
import life


def cover():
    p.start('F', key=116)
    sky = Image.open(OUT / 'F-night.png').convert('RGB')
    distant = np.asarray(sky.filter(ImageFilter.GaussianBlur(0.4)), dtype='f')
    p.setim(Image.fromarray(np.uint8(distant * [0.91, 0.91, 0.97] + [1, 1, 5])))
    # 河街一角，狮子、小女孩和橘猫同框，单独摆拍，并非影片截图。
    life.stone(388, False)
    for x in range(-34, 920, 101):
        box(x, 353, 17, 43, '1b2547')
        box(x + 3, 353, 8, 44, '486587')
        box(x - 1, 348, 19, 10, '23233e')
        box(x - 4, 347, 26, 4, '85acca')
        box(x - 4, 346, 21, 2, 'b7d3e6')
    for z, c in [(365, '1b2042'), (363, '7191ab'), (373, '202642')]:
        box(0, z, 800, 3, c)
    # 一侧前景檐口，窗下两篓果，另一侧让出高楼和半条水面。
    life.wallside(703, 211, 232, 176)
    life.wallside(702, 392, 232, 182, False)
    life.trunk(845, 389, 1.03, 'b7223e')
    life.fruit(727, 421, 1.39)
    life.fruit(792, 431, 1.69, 'ab5528', 'ea8024')
    life.trunk(-39, 378, 1.04, 'a8283b')
    life.sticks(46, 437)
    for j in range(88):
        x = p.r.randrange(800)
        y = p.r.randrange(394, 451)
        ell(x, y, p.r.randrange(2, 17), 1, blend('799bbb', '314160', p.r.random()))
    lightpass()

    def cel(name, n, col, w):
        q = Image.open(ROOT / name).convert('RGBA')
        x = n % col * w
        y = n // col * 192
        return q.crop((x, y, x + w, y + 192))

    def put(pic, x, y):
        a = np.asarray(pic, dtype='f')
        k = np.linspace(1, 0, pic.width)[None, :, None] ** 2
        a[:, :, :3] = np.clip(a[:, :, :3] * [0.97, 0.86, 0.87] + k * [37, 14, 2], 0, 255)
        img = Image.fromarray(np.uint8(a))
        x -= pic.width // 2
        ell(x + pic.width // 2, y - 4, pic.width * 0.36, 7, '18203a')
        p.im.paste(img, (x, y - 192), img)

    put(cel('people/tug.png', 39, 8, 160), 201, 423)
    page, n, _, _ = json.loads(
        (ROOT / 'actor/motion.js').read_text('utf8').split('frames:')[1].split('}')[0]
    )[324]
    put(cel(f'actor/lion{page}.png', n, 10, 192), 622, 425)
    ell(393, 420, 26, 3, '202039')
    life.cat(395, 421)
    for x, y in ((79, 360), (728, 282)):
        ln([(x, y), (x, y + 34)], '481e31', 2)
        lamp(x, y + 42, 9)
        box(x - 4, y - 2, 9, 5, p.ink)
    p.sprinkle(185)
    glow(654, 311, 129, 'ff7432', 0.27)
    pic = finish(0.65)
    pic.save(OUT / 'cover.png')


def board(name, title, panels, cols, w, labels):
    gap = 18
    side = 34
    h = w * 9 // 16
    rows = len(panels) // cols
    assert rows * cols == len(panels) == len(labels)
    im = Image.new('RGB', (cols * w + (cols - 1) * gap + side * 2, rows * (h + 66) + 102), '#101b2a')
    d = ImageDraw.Draw(im)

    def font(size):
        return ImageFont.truetype('msyh.ttc', size)

    d.text((side, 22), title, '#f4d39d', font(34))
    d.text((im.width - side, 49), '平安镇     /     设计提案    02.1', '#a8bdd0', font(17), anchor='rm')
    for j, (src, label) in enumerate(zip(panels, labels)):
        x = side + (j % cols) * (w + gap)
        y = 88 + j // cols * (h + 66)
        with Image.open(OUT / (src + '.png')) as tile:
            assert tile.size == (800, 450)
            im.paste(tile.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        d.text((x, y + h + 9), label, '#f7e8d4', font(21))
    im.save(OUT / (name + '.jpg'), quality=94, subsampling=0)


if __name__ == '__main__':
    cover()
    labels = [
        'A   烟雨江南  ·  燕剪汀',
        'B   山水古城  ·  九折溪',
        'C   盛世灯城  ·  千灯衢',
        'D   岭南狮乡  ·  榕鼓埕',
        'E   神兽之乡  ·  听岁潭',
        'F   融合提案  ·  回灯渡',
    ]
    for k, n in [('night', '春节夜景'), ('aerial', '俯看水路'), ('street', '走进街巷')]:
        board(k + 's', n + '    /    六种平安镇', [c + '-' + k for c in 'ABCDEF'], 2, 704, labels)
    board(
        'seasons',
        '回灯渡    /    同一座桥的四季',
        ['spring-mist', 'summer-day', 'fall-night', 'F-street'],
        2,
        704,
        ['春　雨歇', '夏　荷风', '秋　晚渡', '冬　留灯'],
    )
    board(
        'hours',
        '回灯渡    /    冬日四时',
        ['winter-dawn', 'winter-day', 'winter-dusk', 'F-street'],
        2,
        704,
        ['清晨', '正午', '黄昏', '深夜'],
    )

"""以门景和演员双层的原粒复核上板；所有局部为整数倍最近邻。"""

from functools import lru_cache
from pathlib import Path
from sys import argv

from PIL import Image

from body import anatomy, label, sheet
from dress import actor
from motion28 import HERE

ACT = [
    (0, '门外有响'),
    (20, '掌根搭棱'),
    (25, '屈膝扣紧'),
    (34, '撤开一步'),
    (47, '近脚承重'),
    (64, '腕留门上'),
    (70, '看清是它'),
    (86, '低头笑开'),
    (96, '肘先送出'),
    (110, '招它进屋'),
    (119, '弯指点头'),
    (128, '再招一回'),
    (145, '停着等它'),
    (164, '让出门口'),
    (184, '欠身还礼'),
    (200, '带笑等候'),
]
LOOKS = [
    (0, '静听'),
    (11, '垂眼'),
    (20, '留神'),
    (26, '抿唇使力'),
    (67, '眼先转'),
    (70, '扬眉认出'),
    (73, '轻咦'),
    (79, '嘴角先松'),
    (86, '笑意上颊'),
    (90, '眯眼笑开'),
    (105, '撮口轻唤'),
    (110, '开口相招'),
    (119, '点头催近'),
    (145, '等回音'),
    (184, '低首回礼'),
    (200, '含笑看着'),
]
WRIST = [
    ([16, 20, 22, 25, 41, 65], '搭棱和扣紧', '拇指探出，指腹绕过木棱，脚退时腕随门走。'),
    ([73, 75, 77, 81, 85, 92], '松开与下垂', '从四指到掌根离开，肘先收，指端落向地面。'),
    ([93, 95, 97, 99, 101, 103], '抬肘带腕', '并指下垂转浅斜，腕骨跟上来，外侧指背缩成斜面。'),
    ([104, 106, 108, 110, 115, 119], '竖掌到收指', '先显小指侧，再露拇指。拇指留在外面，四指末节往屋里弯。'),
    ([123, 126, 128, 133, 137, 145], '再迎一次', '颏稍抬，指组重新放长；肩臂不回到起点。'),
    ([152, 155, 157, 160, 164, 184], '侧转托迎', '肘落、指端跟下。欠身时掌打开，近手扶向膝上。'),
]


def build(folder):
    @lru_cache(None)
    def read(f):
        im, r = actor(f)
        x = r['hip'] - 120
        with Image.open(folder / 'actor' / f'{f:03}.png') as pic:
            assert pic.crop((x, 152, x + 240, 408)).tobytes() == im.tobytes(), f
        with Image.open(folder / f'{f:03}.png') as pic:
            room = pic.crop((x, 152, x + 240, 408))
            assert Image.composite(im, room, im).tobytes() == room.tobytes(), f
        return im, r, room

    def tile(f, x, y, rect, z, scene=False):
        src = read(f)[2 if scene else 0].crop(rect)
        copy = src.resize((src.width * z, src.height * z), 0)
        d.rectangle((x, y, x + copy.width - 1, y + copy.height - 1), '#494459')
        board.paste(copy, (x, y), copy)
        recovered = board.crop((x, y, x + copy.width, y + copy.height)).resize(src.size, 0)
        assert Image.composite(recovered, src.convert('RGB'), src).tobytes() == src.convert('RGB').tobytes(), f

    anatomy().save(HERE / 'body.png')
    board, d = sheet(
        3510,
        '应门暖迎',
        '全身表演   /   7 秒选格   ·   演员原稿 3 倍   ·   手先扣门，脚再退；笑从眼底起，招它近前来。',
    )
    for i, (f, name) in enumerate(ACT):
        x, y = 70 + i % 4 * 550, 250 + i // 4 * 808
        tile(f, x, y, (5, 6, 181, 248), 3)
        label(d, x + 22, y + 768, f'F{f:03}', 32, '#f3be83')
        label(d, x + 160, y + 768, name, 33)
    board.save(HERE / 'board.png')
    board, d = sheet(
        2750,
        '看清了，才笑',
        '表情   /   额前到领口   ·   演员原稿 6 倍   ·   眼先移、颏后抬；笑开、等答和还礼的眼口各不同。',
    )
    for i, (f, name) in enumerate(LOOKS):
        x, y = 70 + i % 4 * 550, 250 + i // 4 * 615
        r = read(f)[1]
        u = r['headX'] - r['hip'] + 120
        v = r['headY'] - 152
        tile(f, x, y, (u - 44, v - 42, u + 44, v + 47), 6)
        label(d, x + 22, y + 571, f'F{f:03}', 31, '#f3be83')
        label(d, x + 158, y + 571, name, 33)
    board.save(HERE / 'expressions.png')
    board, d = sheet(
        3030,
        '把它招进来',
        '远手   /   第一行留门，其余看纯人   ·   以手腕为中心逐格取窗 5 倍   ·   比掌形和衣褶，不用此板判断位移。',
    )
    for j, (frames, title, notes) in enumerate(WRIST):
        y = 255 + j * 456
        label(d, 70, y, title, 34, '#f6c389')
        label(d, 426, y, notes, 27, '#d8cbce')
        for i, f in enumerate(frames):
            x = 70 + i * 365
            r = read(f)[1]
            u = r['wristX'] - r['hip'] + 120
            v = r['wristY'] - 152
            tile(f, x, y + 40, (u - 26, v - 29, u + 44, v + 37), 5, j == 0)
            label(d, x + 10, y + 400, f'F{f:03}', 25)
    board.save(HERE / 'wrist.png')


if __name__ == '__main__':
    build(Path(argv[1]))

"""上衣前的荷重习作：同一组世界关节画远近肢、胸廓、支撑与门棱。"""

from PIL import Image, ImageDraw, ImageFont

from motion28 import HERE, pose


def label(d, x, y, s, size=29, c='#f9dfbd', face='msyh.ttc'):
    d.text((x, y), s, fill=c, anchor='lm', font=ImageFont.truetype(face, size))


def sheet(h, title, subtitle):
    im = Image.new('RGB', (2320, h), '#201f30')
    d = ImageDraw.Draw(im)
    label(d, 65, 77, '沈阿婆   /   ' + title, 65, face='simkai.ttf')
    label(d, 1850, 84, '平 安 镇    ·    V2.8    /    30 fps', 27, '#dfa980')
    label(d, 70, 161, subtitle, 29, '#ccbaca')
    d.line((70, 211, 2250, 211), '#ae775e', 2)
    return im, d


MOMENTS = [
    (0, '听门'),
    (20, '搭棱'),
    (25, '坐胯'),
    (29, '近脚退'),
    (34, '近脚承重'),
    (41, '远脚承重'),
    (54, '空手后让'),
    (64, '合步刹停'),
    (70, '认出'),
    (86, '含笑前倾'),
    (98, '肘送出'),
    (110, '竖掌'),
    (119, '指尖招近'),
    (145, '等回应'),
    (184, '让髋欠身'),
    (200, '笑迎'),
]


def anatomy():
    im, d = sheet(
        3070,
        '先落脚，再让门',
        '受力草图    /    青：背向镜头的一侧    ·    朱：近侧    ·    金：支撑鞋底与扣门点    ·    虚线：髋心垂投，非重心测量',
    )
    for i, (f, name) in enumerate(MOMENTS):
        x, y = 70 + i % 4 * 550, 244 + i // 4 * 690
        r = pose(f)
        h = r['hip']
        a = x + 310 - 2 * h
        b = y - 290

        def pt(xx, yy, a=a, b=b):
            return a + xx * 2, b + yy * 2

        def point(t, r=r):
            return pt(r[t + 'X'], r[t + 'Y'])

        def dot(p, w, c):
            u, v = p
            d.ellipse((u - w, v - w, u + w, v + w), c)

        def stroke(*pts, c, w):
            d.line(pts, c, w, joint='curve')

        d.rounded_rectangle((x, y, x + 527, y + 660), 14, '#303044')
        label(d, x + 20, y + 35, f'F{f:03}    {name}', 31)
        gold = '#f6c679'
        back = '#62b8ba'
        front = '#ed896a'
        ink = '#201e2e'
        bone = '#ebd8b2'
        stroke(pt(h - 116, 392), pt(h + 85, 392), c='#726579', w=3)
        for j in range(302, 395, 7):
            stroke(pt(h, j), pt(h, j + 3), c='#bcaac0', w=2)
        if f < 76:
            stroke(pt(r['edge'], 182), pt(r['edge'], 386), c='#ce8f5b', w=6)
        for arm, leg, c in [('', 'far', back), ('near', 'near', front)]:
            ankle = pt(r[leg + 'X'] + 6, r[leg + 'Y'] - 10)
            knee = pt(r[leg + 'KneeX'], 343 - r[leg + 'Lift'] + r['sink'] // 2)
            joint = pt(h + (10 if arm else -15), 298 + r['sink'] + (1 if arm else -1) * r['bank'])
            stroke(joint, knee, c=c, w=29)
            stroke(knee, ankle, c=c, w=21)
            dot(knee, 12, ink)
            dot(knee, 8, c)
            foot = point(leg)
            u, v = foot
            stroke((u - 18, v - 6), (u + 24, v - 8), ankle, c=c, w=14)
            if not r[leg + 'Lift']:
                stroke((u - 20, v), (u + 25, v), c=gold, w=5)
            if not arm:
                pelvis = joint
            else:
                stroke(pelvis, joint, c=bone, w=19)
        neck = pt(h + r['lean'] - 4, 232 + r['bow'] + r['sink'])
        waist = pt(h - 2, 281 + r['sink'])
        stroke(neck, waist, pt(h, 298 + r['sink']), c='#92738a', w=28)
        s, t = point('shoulder'), point('nearShoulder')
        u, v = point('head')
        d.polygon([s, neck, t, (t[0] - 6, t[1] + 40), waist, (s[0], s[1] + 38)], '#b8969a')
        stroke(s, t, c=bone, w=6)
        dot((u, v), 44, bone)
        dot((u + 24, v - 43), 20, '#bbaabb')
        stroke((u - 44, v + 6 + r['tilt']), (u - 1, v + 7), c=ink, w=5)
        for names, c in [
            (('shoulder', 'elbow', 'wrist'), back),
            (('nearShoulder', 'nearElbow', 'nearWrist'), front),
        ]:
            s, e, w = map(point, names)
            stroke(s, e, w, c=ink, w=25)
            stroke(s, e, w, c=c, w=19)
            dot(s, 11, c)
            dot(e, 9, ink)
            dot(e, 5, c)
            dot(w, 8, c)
            if c == back and r['contact'] != '-':
                stroke(w, pt(r['edge'], 264), c=gold, w=9)
                dot(pt(r['edge'], 264), 8, gold)
        support = {'near': '近脚撑', 'far': '远脚撑', 'both': '双脚撑'}[r['support']]
        label(d, x + 25, y + 594, f"{support}　髋 {h}　门 {r['edge']}", 26, gold)
        label(
            d,
            x + 25,
            y + 631,
            f"腕 ({r['wristX']}, {r['wristY']})     肘 ({r['elbowX']}, {r['elbowY']})",
            23,
            '#c2c3db',
        )
    return im


if __name__ == '__main__':
    anatomy().save(HERE / 'body.png')

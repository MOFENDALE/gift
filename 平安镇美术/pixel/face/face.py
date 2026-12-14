"""回灯渡 · 红金小狮，原画坐标沿用小程序 head.png。"""
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[2] / '醒狮拜年小程序/miniprogram/assets'
OUT = Path(os.environ['TEMP']) / 'pingan21/v23/face'
# 墨、朱、绒、金、青。运动格共用同一色表，不逐帧量化。
INK, RIM, UMBER, PEACH, IVORY, SNOW = '#341823','#56212b','#823437','#efa893','#fff4dc','#fffefa'
SWATCH = [INK,RIM,UMBER,PEACH,IVORY,SNOW,'#6a1c24','#972228','#b82c2a','#db4029','#f45b36','#ff8154',
          '#99483f','#b66659','#cd8278','#e09a8e','#f4b9a2','#fbd3b8','#fce4ce','#efd6cd','#c97953','#ec786a','#fc9680',
          '#7c3a24','#b66125','#df8428','#f9ad36','#ffcf59','#ffe796','#2d5044','#458665','#91ac76',
          '#69646a','#a59d99','#bacbcb','#e1ede2','#773822','#ad5742']
RGB = np.array([list(bytes.fromhex(c[1:])) for c in SWATCH], dtype=np.int32)


def source(name):
    # 只取不透明的像素主体，排除旧图边缘混色。
    a = np.array(Image.open(ASSETS/(name+'.png')).convert('RGBA'))
    solid = a[:,:,3] >= 128
    b = np.zeros_like(a)
    dist = ((a[solid,:3,None].astype('i') - RGB.T) ** 2).sum(axis=1)
    b[solid,:3] = RGB[dist.argmin(axis=1)]
    b[solid,3] = 255
    return Image.fromarray(b)


HEAD, DETAILS, JAW, LIDS = map(source, ['head','details','parts','eyes'])
HEAD.paste(0,(51,0,77,16))
HEAD.paste(0,(28,9,36,15))
JAW = JAW.crop((168,186,336,372))


def blank():
    return Image.new('RGBA',(144,160))


def poly(im, points, color):
    ImageDraw.Draw(im).polygon(points, color)


def line(im, points, color, width=1):
    ImageDraw.Draw(im).line(points, color, width, joint='curve')


def crown(ear=0, ball=0):
    # V2.1 actor 的耳底补色。拆开旧图中相邻的耳尖和绒球。
    a = blank()
    poly(a,[(16,47),(30,31),(43,24),(67,21),(75,18),(103,25),(118,38),(123,61),(91,81),(30,73)],'#b82c2a')
    for box, loc, pivot, tilt in [((18,8,53,42),(18,8),(42,35),ear),
            ((97,14,139,62),(96,14),(112,47),-ear),((53,0,82,23),(55,0),(72,21),ball)]:
        layer = blank()
        layer.alpha_composite(DETAILS.crop(box),loc)
        a.alpha_composite(layer.rotate(tilt,center=pivot))
    return a


def mouth(gap, tail=0):
    # gap=0 合口，18 是原版开口。两侧留铰点；中间的舌、牙、颌和须一起回收。
    a = blank()
    lift = 18-gap
    beard = DETAILS.crop((38,112,106,148))
    y = 109-lift
    poly(a,[(33,94),(96,100),(95,111-lift//3),(78,y+16),(54,y+24),(41,y+13)],'#b66659')
    poly(a,[(34,96),(82,99),(79,y+15),(53,y+20),(39,y+13)],'#f4b9a2')
    a.alpha_composite(beard.rotate(tail,center=(30,6)),(38,y))
    poly(a,[(28,85),(93,85),(94,103),(82,108),(58,104),(30,96)],UMBER)
    poly(a,[(32,88),(86,89),(87,102),(65,111-lift),(36,104-lift//2)],RIM)
    for x in range(29,98):
        dy = round(lift * min(1,(x-25)/17,(101-x)/24))
        a.alpha_composite(JAW.crop((x,89,x+1,126)),(x,89-dy))
    return a


def lips(a, gap, pout):
    # 收口时下唇压住舌尖，彻底合拢再将獠牙收进须后。
    if gap > 14:
        return
    if gap >= 3:
        y = min(gap,7)+91
        poly(a,[(45,92),(63,93),(68,96),(68,y),(52,y-1),(45,y-2)],RIM)
        line(a,[(47,y-2),(52,y-1),(64,y),(68,y)],'#972228',2)
        return
    x = [(35,96),(41,93),(47,90),(55,89),(63,90),(71,93),(79,98),(83,100)]
    poly(a,x+[(78,104+gap),(53,104+gap),(35,100+gap)],IVORY)
    line(a,x,PEACH,2)
    line(a,[(35,96),(43,94),(50,92),(56,92),(65,93),(76,98),(83,100)],'#fbd3b8',2)
    line(a,[(42,95),(48,93),(45,95)],IVORY)
    line(a,[(65,93),(69,96),(64,94)],IVORY)
    y = 96 if pout else 101
    curve = [(36,98),(44,98),(52,y-1),(62,y),(70,y),(77,101),(82,100)]
    line(a,[(x,y+2+gap) for x,y in curve],'#f4b9a2',3)
    line(a,[(x,y+1+gap) for x,y in curve],'#b66659',2)
    line(a,curve,RIM,2+gap)
    line(a,[(49,y),(56,y+1),(67,y+1)],'#972228')


def eye(a, far, gaze, size, shine):
    # 左远右近，两只瞳孔分别在各自的眼白内滑动，不能压住鼻侧金珠。
    contour = ([(27,54),(31,49),(36,48),(41,50),(43,55),(43,65),(40,68),(35,70),(30,68),(27,64)] if far else
               [(81,60),(84,54),(89,51),(96,51),(101,54),(104,59),(104,67),(101,71),(97,74),(89,74),(84,72),(81,68)])
    x,y = (36,60) if far else (91,63)
    dx,dy = gaze
    x += round(dx*.75) if far else dx
    y += dy
    w,h = ((7,9) if far else (9,10))
    w += size
    h += size
    white = blank()
    poly(white,contour,SNOW)
    mask = white.getchannel('A')
    line(white,contour[:6],'#bacbcb',5)
    line(white,contour[:4],'#69646a',3)
    d = ImageDraw.Draw(white)
    d.ellipse((x-w,y-h,x+w,y+h),INK)
    d.ellipse((x-w+1,y-h+2,x+w-1,y+h-1),'#773822')
    d.ellipse((x-w+2,y-h+1,x+w-2,y+h-4),INK)
    line(white,[(x-w+3,y+h-4),(x-w+5,y+h-3),(x+1,y+h-3),(x+w-3,y+h-5)],'#c97953',2)
    line(white,[(x-w+3,y+h-4),(x-w+4,y+h-3)],PEACH)
    u,v = x-3,y-4
    d.ellipse((u-1,v-1,u+2+shine,v+2+shine),SNOW)
    d.rectangle((x+2,y,x+3,y+1),'#c97953')
    if shine:
        d.rectangle((x+2,y+2,x+3,y+3),IVORY)
    white.putalpha(mask)
    a.alpha_composite(white)


def eyes(lid=0, gaze=(0,0), size=0, shine=0, slope=0):
    a = blank()
    for far in [True,False]:
        eye(a,far,gaze,size,shine)
        k = lid if isinstance(lid,int) else lid[not far]
        x1,x2 = (0,58) if far else (62,144)
        u = 144*abs(k)
        patch = LIDS.crop((u+x1,0,u+x2,66))
        if slope:
            patch = patch.rotate(slope if far else -slope,center=(31 if far else 25,30))
        a.alpha_composite(patch,(6+x1,18))
    if lid in (-5,-6):
        poly(a,[(80,60),(106,64),(105,72),(100,78),(87,78),(81,72)],IVORY)
        poly(a,[(25,58),(43,60),(43,66),(39,71),(31,72),(26,68)],IVORY)
        for x,y,w in [(35,62,9),(94,66,13)]:
            poly(a,[(x-w-2,y-5),(x+w,y-7),(x+w+1,y+5),(x+4,y+9),(x-4,y+8),(x-w,y+5)],IVORY)
            h = 2 if lid == -6 else -1
            line(a,[(x-w,y+4),(x-w+4,y),(x-3,y-h),(x+2,y-h),(x+w-4,y),(x+w,y+4)],INK,3)
            line(a,[(x-w+2,y+6),(x-2,y+3),(x+w-3,y+6)],'#fbd3b8')
        poly(a,[(104,68),(110,66),(113,63),(111,68),(106,71)],INK)
        line(a,[(108,69),(111,70),(113,69)],INK,2)
        line(a,[(26,66),(22,63),(21,60)],INK,2)
    return a


def face(gap=7, ear=0, ball=0, tail=0, tilt=0, rise=0, special='', **look):
    a = crown(ear,ball)
    a.alpha_composite(mouth(gap,tail))
    a.alpha_composite(HEAD.crop((0,0,144,160)))
    lips(a,gap,special=='tear')
    a.alpha_composite(eyes(**look))
    if special=='tear':
        poly(a,[(100,73),(102,72),(105,75),(106,81),(104,83),(100,82),(99,80)],'#69646a')
        poly(a,[(101,73),(102,73),(105,78),(105,81),(102,82),(100,80)],'#bacbcb')
        for x,y in [(29,68),(100,73)]:
            line(a,[(x-2,y-2),(x,y),(x+3,y)],'#bacbcb',3)
            line(a,[(x-2,y-2),(x,y-1),(x+3,y-1)],SNOW)
        line(a,[(101,80),(104,80)],'#e1ede2')
        line(a,[(101,77),(101,78)],SNOW)
    if special=='flush':
        for x,y in [(25,77),(95,84)]:
            for i in (-4,0,4):
                line(a,[(x+i+1,y-2),(x+i-1,y+1)],'#db4029',2)
    b = Image.new('RGBA',(160,160))
    b.alpha_composite(a,(8,7+rise))
    b = b.rotate(tilt,center=(80,87))
    # 旋转后的冠尖与眉梢偶有游离的单像素；补齐颊下和颌铰处的针孔。
    m = b.getchannel('A')
    ImageDraw.floodfill(m,(80,50),128)
    ImageDraw.floodfill(m,(0,0),64)
    masks = np.array(m)
    assert np.count_nonzero(masks==255) < 10 and np.count_nonzero(masks==0) < 20
    b.paste(0,mask=m.point(lambda v: 255 if v==255 else 0))
    b.paste(UMBER,mask=m.point(lambda v: 255 if v==0 else 0))
    return b


MOODS = [('平静',{}),('好奇',dict(lid=(2,0),gaze=(-2,-3),shine=1,ear=-13,gap=11,tilt=-10)),
         ('开心',dict(lid=-6,ear=10,gap=18,tilt=4,special='flush')),
         ('惊讶',dict(size=-3,ear=-14,gap=22,rise=-2)),
         ('困倦',dict(lid=4,gaze=(0,3),ear=23,gap=5,tilt=-6)),
         ('委屈',dict(slope=17,shine=1,size=1,gaze=(0,-1),ear=26,gap=0,tilt=4,special='tear')),
         ('得意',dict(lid=(2,6),gaze=(-1,-2),ear=-6,tilt=11,gap=14)),
         ('尴尬',dict(lid=(2,1),gaze=(5,2),ear=14,gap=3,tilt=-5,special='flush')),
         ('专注',dict(lid=2,gaze=(-3,3),slope=-12,ear=3,gap=1,tilt=-4)),
         ('亲近',dict(lid=1,slope=10,size=1,shine=1,gaze=(1,1),gap=6,ear=11,tilt=10,special='flush'))]
LOOKS = [('自然',{}),('放松',dict(lid=2)),('轻眯',dict(lid=3)),('眨眼',dict(lid=6)),
         ('笑弯',dict(lid=-6)),('好奇',dict(lid=(2,0),gaze=(-2,-3),shine=1)),('惊讶',dict(size=-3)),
         ('困倦',dict(lid=4,gaze=(0,3))),('看地',dict(gaze=(0,5))),('上',dict(gaze=(0,-6))),
         ('左',dict(gaze=(-6,0))),('右',dict(gaze=(6,0)))]
GAPS = [('自然微开',dict(gap=7)),('放松合口',dict(gap=0)),('轻咬',dict(gap=3)),('开心张',dict(gap=18)),
        ('好奇微张',dict(gap=11)),('惊讶',dict(gap=22)),('看地',dict(gap=5,gaze=(0,5),tilt=-8)),('表演快开合',dict(gap=15))]


# 30 fps。收口的落点是 F018、F025、F045，耳和须跟在颌后面。
# 格、开度、睑格、耳、球、须、整体上下、瞳横、瞳纵
KEYS = [
    ( 0, 7, 0, 0, 0, 0, 0, 0, 0), ( 4, 7, 0, 0, 0, 0, 0, 0, 0),
    ( 7, 7, 1, 3, 0, 0, 1, 0, 1), ( 8, 7, 4, 5, 0, 0, 1, 0, 1),
    ( 9, 7, 6, 7, 1, 1, 2, 0, 1), (10, 7, 6, 7, 1, 1, 2, 0, 1),
    (11, 7, 4, 5, 2, 1, 1,-1, 0), (12, 7, 2, 2, 2, 0, 1,-1, 0),
    (14, 7, 0,-2, 0,-1, 0,-1, 0), (16, 5, 0,-2,-1,-1, 0,-1, 0),
    (18, 0, 1, 3, 0, 3, 1,-1, 0), (20, 0, 1, 4, 2, 0, 1,-1, 0),
    (21, 0, 0, 1, 0, 0, 1,-2,-1), (22, 8, 0,-4, 0,-2,-1,-2,-1),
    (23,15, 0,-8,-4,-4,-2,-2,-1), (24, 9, 0,-4,-4,-2,-1,-2,-1),
    (25, 0, 2, 6, 2, 2, 2,-2,-1), (26, 0, 2,10, 5, 5, 2,-2,-1),
    (28, 0, 1, 3, 2, 2, 1,-2,-1), (30, 0, 0,-1, 0, 0, 0,-1, 0),
    (32, 3, 0,-2, 0,-1, 0,-1, 0), (35,12, 0,-6,-2,-2,-2,-1, 0),
    (38,19, 0,-9,-4,-4,-3,-1, 0), (40,19, 0,-8,-3,-2,-3,-1, 0),
    (42,15, 0,-4, 1,-1,-2,-1, 0), (44, 5, 1, 4, 3, 1, 1,-1, 1),
    (45, 0, 2, 8, 4, 4, 2,-1, 1), (46, 0, 2,11, 5, 4, 2,-1, 1),
    (48, 0, 1, 6, 1, 2, 1, 0, 0), (49, 3, 1, 2, 0, 0, 0, 0, 0),
    (50, 8, 2, 0,-2,-1,-1, 0, 0), (51,13,-5,-1,-3,-2,-2, 0, 0),
    (52,17,-6, 1,-2,-2,-2, 0, 0), (54,17,-6, 5, 0,-1,-1, 0, 0),
    (57,15,-6, 8, 1, 1, 0, 0, 0), (59,15,-6, 8, 1, 1, 0, 0, 0)]


def beat(f):
    for start,end in zip(KEYS,KEYS[1:]):
        if start[0] <= f <= end[0]:
            t = (f-start[0])/(end[0]-start[0])
            gap,lid,ear,ball,tail,rise,x,y = [round(l+(r-l)*t) for l,r in zip(start[1:],end[1:])]
            return dict(gap=gap,lid=lid,ear=ear,ball=ball,tail=tail,rise=rise,gaze=(x,y),special='flush' if f>=51 else '')
    raise ValueError(f)


def sequence():
    assert [beat(f)['gap'] for f in (0,18,21,23,25,38,40,45,52)] == [7,0,0,15,0,19,19,0,17]
    assert [beat(f)['lid'] for f in (9,10,14,52,59)] == [6,6,0,-6,-6]
    OUT.mkdir(parents=True,exist_ok=True)
    for f in range(60):
        pose = beat(f)
        # 整体点头在最终格内平移，避免 1.5 倍最近邻改变相邻帧的行厚。
        rise = round(pose.pop('rise')*1.5)
        a = Image.new('RGBA',(240,240))
        a.alpha_composite(face(**pose).resize(a.size,Image.Resampling.NEAREST),(0,rise))
        x,y,r,b = a.getbbox()
        assert min(x,y,240-r,240-b) > 2, (f,a.getbbox())
        a.save(OUT/f'{f:03}.png')


# 表和原画按同样的行列排。眼神、下颌表保留整头的透明母稿。
SHEETS = [('board','醒狮十相',MOODS,5),('eyes','眉眼十二式',LOOKS,4),('mouth','叩口八式',GAPS,4)]


def atlas(name, items, cols):
    a = Image.new('RGBA',(160*cols,160*(len(items)//cols)))
    for i,(_,args) in enumerate(items):
        tile = face(**args)
        assert {value for _,value in tile.getchannel('A').getcolors()} == {0,255}
        a.paste(tile,(i%cols*160,i//cols*160))
    a.save(HERE/f'{name}-raw.png')


PAPER, GOLD, RULE, VERMILION = '#132439','#f3bf6b','#435363','#bd402e'


def sheet(no,name,title,items,cols):
    master = Image.open(HERE/f'{name}-raw.png').convert('RGBA')
    assert master.size == (160*cols,160*(len(items)//cols))
    step = 410 if name=='eyes' else 560
    lower = 204+step*(len(items)//cols)
    w = 2560
    b = Image.new('RGB',(w,lower+(274 if name=='mouth' else 52)),PAPER)
    d = ImageDraw.Draw(b)

    def text(x,y,s,size,font='msyhbd.ttc',color=IVORY,anchor='mm'):
        f = ImageFont.truetype(font,size)
        d.text((x,y),s,fill=color,font=f,anchor=anchor)

    def stamp(x,y,scale):
        for r,c in [(5,VERMILION),(3,GOLD),(1,PAPER)]:
            r *= scale
            d.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],c)

    def show(im,cx,cy,scale):
        im = im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
        b.paste(im,(cx-im.width//2,cy-im.height//2),im)

    d.rectangle((88,54,140,150),VERMILION)
    for j,char in enumerate('平安镇'):
        text(114,71+30*j,char,28,'simkai.ttf')
    text(174,93,title,83,'NotoSerifSC-VF.ttf',anchor='lm')
    text(2464,79,'红金小狮   /   面部表演',36,anchor='rm')
    text(2464,132,f'V2.3    {no:02} / 03',30,'consolab.ttf',GOLD,'rm')
    for j,c in enumerate(['#972228','#db4029','#ff8154','#ffcf59','#fff4dc','#f4b9a2','#cd8278','#458665']):
        d.rectangle((1960+29*j,121,1983+29*j,142),c)
    line(b,[(92,184),(2468,184)],RULE,2)
    stamp(1280,184,3)
    for i,(label,_) in enumerate(items):
        row,col = divmod(i,cols)
        x = 80+(2*col+1)*1200//cols
        y = 204+step*row
        u,v = col*160,row*160
        a = master.crop((u,v,u+160,v+160))
        if name=='eyes':
            show(a.crop((12,28,148,96)),x,y+176,4)
            line(b,[(x-270,y+313),(x+270,y+313)],RULE,2)
        else:
            show(a,x,y+246,3)
        tx,ty = x-len(label)*21,y+step-46
        text(tx-17,ty+2,f'{i+1:02}',31,'consolab.ttf',GOLD,'rm')
        text(tx+1,ty,label,42,anchor='lm')
    if name=='mouth':
        line(b,[(92,lower+16),(2468,lower+16)],RULE,2)
        stamp(118,lower+141,4)
        text(170,lower+113,'快叩一记',44,anchor='lm')
        text(170,lower+173,'30 FPS',30,'consolab.ttf',GOLD,'lm')
        for i in range(5):
            x = 618+403*i
            a = face(**beat(21+i)).crop((29,81,129,155))
            show(a,x,lower+115,2)
            text(x,lower+213,f'F{21+i:03}',28,'consolab.ttf',GOLD)
    b.save(HERE/f'{name}.png')


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--boards',action='store_true',help='只从现有透明原稿排表，不覆盖原稿和序列')
    mode.add_argument('--frames',action='store_true',help='只导出 60 帧透明序列')
    args = p.parse_args()
    if not args.boards:
        sequence()
    if not args.frames:
        for i,(name,title,items,cols) in enumerate(SHEETS,1):
            if not args.boards:
                atlas(name,items,cols)
            sheet(i,name,title,items,cols)

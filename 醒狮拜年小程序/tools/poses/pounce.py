"""C「没扑到」：先画支撑和披挂的轮廓稿，再挂上可被轻拍的整颗狮头、尾巴和彩带。"""
from pathlib import Path
from math import hypot
from PIL import Image, ImageDraw, ImageChops

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / 'miniprogram/assets'
# 每行一张姿势稿：披挂格/胯偏移，近爪、肘窝、爪型(0踏/1翻/2亮垫)，远前爪及两后脚的步移。
# 采用狮子局部坐标；支撑相复写同一脚印，滑步不能用躯干平移代替。
BODY = [
# 披  胯x  y   掌x   y  肘x  y 型  远x 抬  后远x 抬 后近x 抬
 (0,  0, 0,  21,110, 33, 94,0,   0,0,    0,0,  0,0), # 0 听
 (0,  1, 0,  21,110, 33, 94,0,   0,0,    0,0,  0,0),
 (0,  2, 1,  21,110, 33, 95,0,   0,0,    0,0,  0,0),
 (0,  3, 1,  20,107, 32, 95,0,   0,0,    0,0,  0,0),
 (0,  3, 1,  17,102, 29, 93,0,   0,0,    0,0,  0,0),
 (0,  3, 1,  14, 96, 26, 92,1,   0,0,    0,0,  0,0), # 5 试
 (6,  4, 0,  15, 93, 27, 94,1,   0,0,    0,0,  0,0),
 (6,  4, 0,  18, 95, 30, 96,1,   0,0,    0,0,  0,0),
 (1,  4, 0,  21, 99, 33, 99,1,   0,0,    0,0,  0,0),
 (1,  4, 1,  22,100, 34,101,1,   0,0,    0,0,  0,0), # 9 蓄
 (6,  3,-1,  19, 93, 31, 97,1,   0,0,    0,0,  0,0),
 (0,  2,-2,  11, 81, 24, 92,1,   0,0,    0,0,  0,0),
 (2,  0,-2,   2, 72, 17, 85,2,   0,0,    0,0,  0,0),
 (2, -2,-2,   -2, 66, 13, 79,2,   0,0,    0,0,  0,0), # 13 差一点
 (2, -3,-1,   -1, 69, 13, 82,2,   0,0,    0,0,  0,0),
 (0, -4,-1,   2, 81, 17, 91,1,   0,0,    0,0,  0,0),
 (6, -4, 0,   8, 98, 20, 96,0,   0,0,    0,0,  0,0),
 (6, -4, 1,   9,110, 21,101,0,   0,0,    0,0,  0,0), # 17 先接地
 (1, -4, 0,   9,110, 20,103,0,   0,0,    0,0,  0,0),
 (5, -3, 0,   9,110, 19,105,0,   0,0,    0,0,  0,0), # 19 肩下沉
 (1, -3, 1,   9,110, 20,104,0,   0,0,    0,0,  0,0),
 (1, -2, 0,   9,110, 21,102,0,   0,0,    0,0,  0,0),
 (6, -2, 0,   9,110, 22,101,0,   0,0,    0,0,  0,0),
 (6, -2, 0,   9,110, 22,100,0,   0,0,   -3,4,  0,0),
 (0, -3, 0,   9,110, 22, 99,0,   0,0,   -7,0,  0,0),
 (0, -4, 0,   9,110, 21, 98,0,  -2,4,   -7,0,  0,0),
 (0, -5, 0,   9,110, 20, 97,0,  -7,6,   -7,0, -2,2),
 (0, -7, 0,   9,110, 20, 97,0, -10,2,   -7,0, -5,4),
 (6, -8,-1,   9,110, 20, 99,0, -11,0,   -7,0, -8,0), # 28 探近
 (0, -7, 0,   9,110, 21, 97,0, -11,0,   -7,0, -8,0),
 (0, -5, 0,  11,106, 22, 95,0, -11,0,   -7,0, -4,4),
 (0, -3,-1,  16,103, 28, 93,0, -11,0,   -7,0,  0,0),
 (0, -2, 0,  21,110, 33, 94,0,  -8,4,   -3,3,  0,0),
 (0, -1, 0,  21,110, 33, 94,0,  -3,2,    0,0,  0,0), # 33 后脚先定，远前爪再收
]

# 曝光表：毫秒、身形、脸的偏移、歪头度数、颌/耳(十分位)、视线格、眼睑格（负为弯眼，视线 -1 为垂眼）。
# 快扑三格；扑空刹低后不要急着恢复，抬眼前先把嘴轻轻扣住。
CUES = [
 (620,0,0,0,0,0,0,0,0),(740,0,0,0,0,0,3,0,0),(840,0,0,0,0,0,-2,3,0),
 (960,0,0,0,0,0,2,4,0),(1100,1,-1,-2,4,1,0,4,0),(1220,1,-3,-4,8,2,0,4,0),
 (1360,2,-4,-5,10,2,0,4,0),(1480,3,-4,-5,10,2,1,4,0),(1570,4,-4,-4,8,2,1,4,0),
 (1660,5,-5,-3,6,3,0,4,0),(1790,6,-4,-1,4,2,0,4,0),(1880,7,-2,3,1,0,-1,4,1),
 (1980,8,1,8,-3,-2,-2,4,2),(2090,9,3,11,-6,-3,-2,4,2),(2200,10,3,8,-4,-1,-1,4,1),
 (2250,11,1,2,1,2,0,4,0),(2300,12,-4,-5,4,4,2,4,0),(2350,13,-7,-9,6,5,3,4,0),
 (2430,14,-8,-8,5,5,3,4,0),(2480,15,-8,-3,1,4,2,4,0),(2530,16,-7,4,-4,2,0,4,0),
 (2590,17,-8,10,-7,0,-1,3,1),(2650,18,-9,14,-9,-3,-2,2,4),(2720,19,-10,17,-10,-5,-3,1,6),
 (2810,20,-10,15,-9,-8,-2,0,4),(2910,21,-9,13,-7,-10,-2,-1,2),(3140,21,-9,13,-7,-10,-1,-1,2),
 (3240,21,-9,12,-6,-9,1,4,0),(3350,22,-8,9,-2,-7,2,4,0),(3450,22,-6,5,2,-3,2,1,0),
 (3540,22,-5,4,4,-2,0,0,-3),(3620,22,-5,5,5,-2,-1,0,-6),(3750,22,-6,6,4,-2,0,0,-3),
 (3840,22,-7,6,3,-1,1,3,0),(3970,23,-8,5,4,0,0,4,0),(4100,24,-9,2,6,0,0,4,0),
 (4230,25,-10,1,7,1,0,4,0),(4330,26,-11,-1,8,2,0,4,0),(4430,27,-12,-2,9,2,0,4,0),
 (4550,28,-13,0,10,1,0,4,0),(4680,28,-14,1,11,0,1,4,0),(4870,28,-14,1,11,0,0,4,0),
 (4990,29,-12,-1,9,1,-1,4,0),(5110,30,-9,-3,6,2,1,3,0),(5220,31,-6,-4,4,2,2,2,0),
 (5330,32,-3,-2,2,1,0,1,0),(5440,33,-1,0,1,0,0,0,0),(5500,0,0,0,0,0,0,0,0),(5560,0,0,0,0,0,0,0,0),
]


def embroidered(image, parts, top, elbow, wrist, shadow=False):
    """姿势稿固定肘和腕；沿布面裁同一卷绣纹，与常驻休息、揉脸共用袖口的尺度。"""
    left, width = (374, 17) if shadow else (338, 19)
    for (x, y), (u, v) in [(top, elbow), (elbow, wrist)]:
        length = hypot(u-x, v-y)
        h = round(min(28, length+12)*1.25)
        patch = parts.crop((left, 255, left+32, 255+h))
        # 从目标像素反查原纹样；最近邻，不把金边磨成连续色带。
        c, s = (v-y)/length, (u-x)/length
        a, b = 32*c/width, -32*s/width
        d, e = 1.25*s, 1.25*c
        image.alpha_composite(patch.transform(image.size, Image.Transform.AFFINE, (
            a/1.5, b/1.5, 16-a*(x+12)-b*(y-44), d/1.5, e/1.5, 7.5-d*(x+12)-e*(y-44))))


def paint(row,cloth,parts):
    k,hx,hy,px,py,ex,ey,kind,fx,fy,rx,ry,nx,ny=row
    frame=Image.new('RGBA',(192,123))
    # 足下接触影与掌底共用锚，不在落地前抢先出现。
    for x,y,lift in [(px,110,110-py),(45+fx,108,fy),(72+rx,113,ry),(98+nx,117,ny)]:
        u,v=round(18+x*1.5), round((y+3-44)*1.5)
        if lift<6:
            ImageDraw.Draw(frame).ellipse((u-14+lift,v-3,u+14-lift,v+3),(83,33,19,68-9*lift))
    def put(tile,x,y):
        frame.alpha_composite(tile,(round(18+x*1.5),round((y-44)*1.5)))
    def shoe(crop,x,y):
        tile=parts.crop(crop)
        put(tile,x-tile.width/3,y+5.5-tile.height/1.5)
    for top,knee,x,y,wrist,crop,dark in [
            ((74+hx,88+hy),(70+hx,97+hy),72+rx,113-ry,(72+rx,107-ry),(338,224,367,248),True),
            ((87+hx,91+hy),(89+hx,102+hy),98+nx,117-ny,(96+nx,110-ny),(370,224,404,250),False),
            ((51+hx,83+hy),(57+hx,92+hy),45+fx,108-fy,(50+fx,101-fy),(381,188,421,220),False)]:
        embroidered(frame,parts,top,knee,wrist,dark)
        shoe(crop,x,y)
    u,v=k%3*168,k//3*186
    put(cloth.crop((u,v,u+168,v+186)),hx,hy)
    wrist = [(px+6,py-7),(px+8,py-5),(px+9,py-3)][kind]
    embroidered(frame,parts,(32+hx-(6 if kind==2 else 0),min(83,ey-10)),(ex,ey),wrist)
    if kind == 0: shoe((338,188,378,222),px,py)
    elif kind == 1: put(parts.crop((407,257,447,289)),px-11,py-12.5)
    else: put(parts.crop((424,188,464,219)),px-9,py-10)
    return frame


def main():
    # 母版另存于工程而非客户端；量化只允许改变颜色，不得跨过半透明轮廓。
    for name in ['turns','body']:
        master=Image.open(HERE/'original'/f'{name}.png').convert('RGBA')
        packed=master.quantize(256,method=Image.Quantize.FASTOCTREE)
        def mask(im): return im.convert('RGBA').getchannel('A').point(lambda a:255 if a>127 else 0)
        assert not ImageChops.difference(mask(master),mask(packed)).getbbox()
        packed.save(ART/f'{name}.png',optimize=True)
    # 常驻底图去掉六处十字星。原图保留，楼檐处只替换亮橙笔点。
    room=Image.open(HERE/'original/parlor.png').convert('RGBA')
    for x,y in [(116,73),(310,53),(388,158),(103,208),(336,205),(75,284)]:
        for u in range(x-9,x+10):
            for v in range(y-11,y+12):
                r,g,b,_=room.getpixel((u,v))
                if b<154 and r>220: room.putpixel((u,v),room.getpixel((u-12,v)))
    room.save(ART/'parlor.png',optimize=True)
    cloth=Image.open(HERE/'original/body.png').convert('RGBA')
    parts=Image.open(ART/'parts.png').convert('RGBA')
    assert all(a[0]<b[0] for a,b in zip(CUES,CUES[1:]))
    assert set(r[1] for r in CUES)==set(range(len(BODY)))
    assert BODY[-1][10:] == BODY[0][10:] and CUES[-2][1:] == CUES[0][1:]
    assert all(r[3:5]==(9,110) for r in BODY[17:30])
    sheet=Image.new('RGBA',(192*6,123*6))
    for i,row in enumerate(BODY):
        frame=paint(row,cloth,parts)
        l,t,r,b=frame.getbbox()
        assert 0<l<r<192 and 0<t<b<123,(i,frame.getbbox())
        sheet.paste(frame,(i%6*192,i//6*123))
    # 垂眼不是把整片眼眶往下搬：在原虹膜范围内压低瞳孔，留住下缘。复用第 35 个空格。
    eye=Image.open(ART/'gaze.png').convert('RGBA').crop((0,0,132,48))
    down=Image.new('RGBA',eye.size,'#cbb2a6')
    for x,y,u,v in [(15,14,28,34),(67,19,85,40)]:
        iris=eye.crop((x,y,u,v)).resize((u-x,v-y-5),Image.Resampling.NEAREST)
        down.alpha_composite(iris,(x,y+5))
    down.putalpha(eye.getchannel('A'))
    sheet.paste(down,(4*192,5*123))
    sheet.quantize(256,method=Image.Quantize.FASTOCTREE).save(ART/'pounce.png',optimize=True)


if __name__=='__main__':
    main()

"""Label the actual top-down renders without altering the plates used for paint."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

root = Path(__file__).resolve().parent
ink, light, gold, red, blue = '#18383c','#fbf4e4','#f6cc78','#b53f29','#186c76'


def sheet(name, title, subtitle, origin, ppm, marks, routes):
    base = Image.open(root/(name+'.png')).convert('RGB')
    w,h = base.size
    assert (w,h) == {'plan':(1440,1080),'floor':(1080,780)}[name]
    img = Image.new('RGB',(w+380,h+104),ink)
    img.paste(base,(0,104))
    d = ImageDraw.Draw(img)
    def text(pos,words,size,color=light,anchor='lm',bold=False):
        font=ImageFont.truetype('msyhbd.ttc' if bold else 'msyh.ttc',size)
        d.text(pos,words,font=font,fill=color,anchor=anchor)
    def xy(x,y): return (round(w/2+ppm*(x-origin[0])),round(104+h/2-ppm*(y-origin[1])))
    def dot(x,y,i,color):
        d.ellipse((x-20,y-20,x+20,y+20),color,light,2)
        text((x,y-1),str(i),20,light,'mm',True)
    text((32,50),title,35,gold,bold=True)
    text((w-30,54),subtitle,20,light,'rm')
    text((w+35,54),'F    /    回灯渡      ·      比例试排',21,gold)
    d.line([(w,104),(w+380,104)],'#527276',2)
    for points,c in routes:
        path=[xy(*p) for p in points]
        d.line(path,light,11,joint='curve');d.line(path,c,6,joint='curve')
        a,b=map(np.array,path[-2:]);u=(b-a)/np.linalg.norm(b-a);v=np.array([-u[1],u[0]])
        d.polygon([tuple(b+u*10),tuple(b-u*14-v*11),tuple(b-u*14+v*11)],c)
    for i,(x,y,t,note,c) in enumerate(marks,1):
        row=169+i*int((h-183)/len(marks))-int((h-183)/len(marks))
        dot(*xy(x,y),i,c);dot(w+48,row,i,c)
        text((w+89,row-10),t,22,light,bold=True);text((w+89,row+24),note,18,'#c2d6cf')
    text((w+35,h-5),'红    归家         蓝    水路 / 辅线',18,gold)
    text((w+35,h+47),'北 ↑    东 →            单位：米',19)
    x,y=34,h+58
    length=10 if name=='plan' else 2
    d.rectangle((x-12,y-28,x+length*ppm+89,y+25),ink)
    d.line((x,y,x+length*ppm,y),light,4)
    for i in (0,.5,1):d.line((x+i*length*ppm,y-8,x+i*length*ppm,y+8),light,3)
    text((x+length*ppm+13,y-1),str(length)+' m',18)
    img.save(root/(name+'-guide.jpg'),quality=94,subsampling=0)


sheet('plan','平安镇  /  桥头街区','正投影    ·    72 × 54 m    /    20 px 每米',(2,6),20,[
    (22,0,'醒狮会馆','庭院向西，鼓架分列两侧',red),
    (0,0,'拱桥','两端各十一级，桥心留平台',red),
    (-11.8,0,'西岸院门','下桥后 3.8 m 入院',red),
    (-20.2,1.32,'外婆家','面东，堂屋看得见桥心',red),
    (19,18,'回灯楼','桥后东偏北，高埠 +4.50',blue),
    (-5.9,-6,'埠头','阶向东下，船顺水靠岸',blue),
    (1,26,'北溪','由北往南，过桥向下游',blue),
    ],[([(21.8,0),(-18.6,0)],red), ([(14.5,0),(14.5,3.4),(19,3.4),(19,15)],blue),
        ([(.8,30),(2.4,20),(2.6,17),(1.1,13),(0,8),(0,3.3)],blue), ([(0,-3.5),(0,-8),(-2.7,-17)],blue)])
sheet('floor','外婆家  /  入户动线','揭顶俯视    ·    18 × 13 m    /    60 px 每米',(-17.5,0),60,[
    (-11.8,0,'院门','门柱间净宽约 2.47',red),
    (-13.8,0,'踏步','四级，各高 0.15、深 0.30',red),
    (-16.6,0,'堂屋双扇门','门洞 2.00 × 2.43，向内开',red),
    (-20.2,1.32,'饭桌与空椅','直径 1.75，留出东侧座位',red),
    (-22.4,-4.1,'厨灶','隔墙留 0.84 m 通口',blue),
    (-14.03,3.43,'院树','留堂屋东向的视线',blue),
    ],[([(-9.8,0),(-18.15,0),(-18.15,1.32)],red),([(-21.91,-3.14),(-21.91,-.4),(-20.2,-.4)],blue)])

# Image-space samples from the two controlled shots; encoded RGB, not irradiance.
for a,b,boxes in [('closed','open',[(294,530,391,590),(691,165,772,229)]),('cheek0','cheek1',[(210,181,238,212)])]:
    pair=[np.asarray(Image.open(root/(n+'.png')).convert('RGB')) for n in (a,b)]
    assert pair[0].shape==pair[1].shape
    for x,y,u,v in boxes:
        rgb=[im[y:v,x:u].mean(axis=(0,1)).round(1) for im in pair]
        print(a,(x,y,u,v),*rgb)
        if x==294:assert rgb[1][0]>rgb[0][0]+80

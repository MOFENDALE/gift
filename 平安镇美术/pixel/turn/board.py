"""读取两张交付图，原生 2 倍整数格排版。"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paint import HERE, PENS, NEAR, face, heads, inks
from lid import EYES, blink
from poses import titles

NIGHT='#142537'
MILK='#fff2d5'
GOLD='#ffcc79'
JADE='#6fd4bf'
MIST='#b9ced4'
LINE='#345261'
board=Image.new('RGB',(2048,3664),NIGHT)
d=ImageDraw.Draw(board)
d.fontmode='1'


def text(x,y,label,size,color=MILK,anchor='lm',font='msyh.ttc'):
    d.text((x,y),label,font=ImageFont.truetype('C:/Windows/Fonts/'+font,size),anchor=anchor,fill=color)


def diamond(x,y,r,color):
    d.polygon([(x-r,y),(x,y+r),(x+r,y),(x,y-r)],color)


def roll(name,labels,y):
    im=Image.open(HERE/name)
    n=im.width//240
    for i,title in enumerate(labels):
        left,top=i%n*240,i//n*240
        x,t=64+480*(i%4),y+536*(i//4)
        cell=im.crop((left,top,left+240,top+240)).resize((480,480),NEAR)
        board.paste(cell,(x,t),cell)
        d.line((x,t+474,x+479,t+474),LINE,2)
        for dx in [0,240,480]:
            d.line((x+dx,t+474,x+dx,t+483),JADE if dx==240 else LINE,2)
        text(x+240,t+507,title,31,MILK,'mm')
        text(x+18,t+507,f'{i+1:02}',21,JADE)


# 菱心沿用狮被青结。金、红、松石均从角色随身物取色。
diamond(119,101,62,'#b52b1b')
diamond(119,101,49,GOLD)
diamond(119,101,43,'#b52b1b')
text(119,102,'狮',48,MILK,'mm','simkai.ttf')
text(214,93,'平安镇  ·  醒狮',80,MILK,'lm','simkai.ttf')
text(1984,77,'角色原画     /     V2.3.1',36,GOLD,'rm')
text(1984,133,'240 × 240     ·     51 色     ·     原寸两倍',25,MIST,'rm')

for y,key,section,note in [(195,'壹','八向转面','左右以画面为准    /    足底线下为留空'),(1357,'贰','体姿十六式','视线与身段    /    接地与换重')]:
    d.rectangle((64,y,1984,y+70),'#213b4b')
    d.rectangle((64,y,134,y+70),'#0b665c')
    text(99,y+35,key,36,GOLD,'mm','simkai.ttf')
    text(162,y+34,section,34,MILK,'lm','msyhbd.ttc')
    text(1950,y+35,note,26,MIST,'rm')
roll('turns.png',['正面','左前 45°','左侧 90°','左后 135°','背面','右后 135°','右侧 90°','右前 45°'],265)
roll('poses.png',titles,1427)
for i,c in enumerate(PENS):
    x=64+i*26
    d.rectangle((x,3607,x+24,3631),'#'+c)
text(1984,3618,'朱砂    /    杏金    /    霜白    /    松石',26,GOLD,'rm')
board.save(HERE/'board.png')

# 同一排保持转轴与眼下缘，展示睫梢跟随的四个曝光。直接调正片分件，不另作板上修饰。
for idx,eyes in EYES.items():
    base=heads[{'low':11,'high':4}.get(idx,idx)]
    stages=[blink(base,idx,phase) for phase in range(5)]
    for a,b,y,_,_ in eyes:
        cheek=(min(a,b),y-2,max(a,b)+1,base.height)
        assert len({p.crop(cheek).tobytes() for p in stages})==1,(idx,a,b)

views=[('正面',8,0,False),('左前',11,0,False),('右前',10,0,True),('侧面',9,0,False),
       ('低头','low',26,False),('仰头','high',-24,False)]
board=Image.new('RGB',(2160,3240),NIGHT)
d=ImageDraw.Draw(board)
d.fontmode='1'
text(74,95,'平安镇  ·  六向眨眼',78,MILK,font='simkai.ttf')
text(2090,74,'上眼缘     /     V2.3.1',36,GOLD,'rm')
text(2090,134,'160 × 160     ·     原寸三倍',28,MIST,'rm')
d.rectangle((64,194,2095,269),'#213b4b')
for col,label in enumerate(['睁','半','闭','回']):
    text(414+480*col,230,label,40,MILK,'mm','msyhbd.ttc')
raw=Image.new('RGBA',(640,960))
for row,(label,idx,deg,flip) in enumerate(views):
    top=285+row*480
    text(97,top+240,label,34,JADE,'mm')
    if row:
        d.line((64,top,2095,top),LINE,2)
    cells=[]
    for phase in range(4):
        cell=Image.new('RGBA',(160,160))
        face(cell,idx,80,80,deg,flip,phase)
        cell=inks(cell)
        l,t,r,b=cell.getbbox()
        assert 0<l<r<160 and 0<t<b<160,(idx,l,t,r,b)
        cells.append(cell.tobytes())
        raw.paste(cell,(160*phase,160*row))
        large=cell.resize((480,480),NEAR)
        board.paste(large,(174+480*phase,top),large)
    assert len(set(cells))==4
board.save(HERE/'blink.png')
raw.save(HERE/'blink-raw.png')

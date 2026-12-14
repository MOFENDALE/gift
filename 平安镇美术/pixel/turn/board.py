"""读取两张交付图，原生 2 倍整数格排版。"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paint import HERE, PENS, NEAR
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
text(1984,77,'角色原画     /     V2.3',36,GOLD,'rm')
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

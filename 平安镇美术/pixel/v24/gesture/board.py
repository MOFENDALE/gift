"""先运行 granny/render.py 和 family/action.py 导出本轮原格，再运行本文件。"""
from pathlib import Path
from tempfile import gettempdir
from PIL import Image,ImageDraw,ImageFont
from paint import ROOT,NAMES,atlas

TEMP=Path(gettempdir())/'pingan21'/'v24'
PAPER='#f9e9c9';INK='#332037';TEAL='#174347';RED='#a73531';GOLD='#ffd279'
ROLES='林禾林沈林沈沈沈沈林林双双双禾禾林林林禾'
NOTES='指尖错落 拇指轻搭 虎口打开 叠指露侧 指根起伏 掌纹收短 腕向外送 四指回勾 拇压门棱 掌跟抵实 指搭横档 大掌托底 小指扣入 两腕拉开 食指先行 末节先弯 掌下伏毛 空掌相迎 托底送出 两拇护角'.split()
# 文件夹、帧号、原幅 80×68 取窗左上角、动作。握门留门板，其余只看演员。
STUDIES=[
    ('granny',20,413,271,'扣门'),('granny',56,522,270,'门停'),
    ('granny/actor',85,458,213,'侧掌'),('granny/actor',91,471,202,'展掌'),('granny/actor',102,481,207,'回勾'),
    ('family',96,370,315,'牵起'),('family',101,381,306,'提紧'),('family',106,378,311,'受力'),
    ('family',114,372,317,'松握'),('family',253,464,293,'挥手'),
    ('family',98,482,372,'松拳'),('family',106,539,338,'露指'),('family',108,546,319,'半伸'),
    ('family',114,549,294,'指向'),('family',190,514,330,'收回')]


def label(x,y,s,size,color=INK,bold=False,anchor='lm'):
    font=ImageFont.truetype('msyhbd.ttc' if bold else 'msyh.ttc',size)
    box=d.textbbox((x,y),s,font=font,anchor=anchor)
    assert box[0]>=0 and box[2]<page.width and box[3]<page.height,s
    d.text((x,y),s,fill=color,font=font,anchor=anchor)


def blow(im,x,y,z):
    a=im.resize((im.width*z,im.height*z),Image.Resampling.NEAREST)
    page.paste(a,(x,y),a)


def board():
    sheet=atlas()
    d.rectangle((0,0,2259,158),INK)
    label(64,68,'掌上春   /   人物手势二十式',62,PAPER,True)
    label(66,127,'平安镇    ·    角色近景习作     /     独立重画，含未入戏的礼物与触摸动作',27,GOLD)
    label(2192,62,'沈   沈阿婆       林   林晚娘       禾   阿禾       双   母女',30,PAPER,True,'rm')
    label(2192,119,'原格  96 × 96     /     每格四倍展示     /     不替换下方演员层',27,GOLD,False,'rm')
    for i,(name,note,role) in enumerate(zip(NAMES,NOTES,ROLES,strict=True)):
        row,col=divmod(i,5);x=60+432*col;y=190+480*row
        d.rectangle((x,y,x+411,y+385),['#e6d3b4','#c9d4bd','#e8c7aa','#ced9c9'][row])
        label(x+3,y+427,f'{i+1:02}',25,TEAL,True)
        label(x+393,y+24,role,25,TEAL,True,'rm')
        a,b=col*96,row*96
        blow(sheet.crop((a,b,a+96,b+96)),x+14,y+2,4)
        label(x+56,y+426,name,37,RED,True);label(x+402,y+427,note,28,INK,False,'rm')
    d.rectangle((0,2114,2259,page.height),TEAL)
    label(62,2185,'演出取样   /   从接触到放手',49,PAPER,True)
    label(2192,2187,'V2.4    /    960 × 540 原格截取    ·    每窗 80 × 68    ·    五倍展示',30,GOLD,False,'rm')
    for i,(folder,f,x,y,name) in enumerate(STUDIES):
        with Image.open(TEMP/folder/f'{f:03d}.png') as src:
            assert src.size==(960,540) and src.mode=='RGBA'
            cut=src.crop((x,y,x+80,y+68));assert cut.getbbox()
        row,col=divmod(i,5);u=66+432*col;v=2260+428*row
        d.rectangle((u,v,u+399,v+339),'#3a384b');blow(cut,u,v,5)
        label(u,v+378,('沈阿婆' if not row else '母女' if row==1 and col<4 else '阿禾')+'  ·  '+name,32,PAPER,True)
        label(u+395,v+378,f'F{f:03d}',29,GOLD,True,'rm')
    label(65,3570,'扣门、门停取含门图层；其余为透明演员层。各窗跟随手腕选区，不按窗内位置推断位移。',27,PAPER)
    page.save(ROOT/'board.png')


if __name__=='__main__':
    page=Image.new('RGB',(2260,3620),PAPER);d=ImageDraw.Draw(page)
    board()

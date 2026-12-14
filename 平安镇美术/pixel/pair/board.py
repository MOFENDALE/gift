from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pixels import page, SWATCH, Pen, face
from pair import person,pair

HERE=Path(__file__).parent
PAPER='#f7e3bb'
GOLD='#ffc875'
SLATE='#8db3c7'


def panel(h,title,sub):
    im=Image.new('RGB',(2160,h),'#243448')
    line=ImageDraw.Draw(im)
    line.rectangle((0,0,2160,127),'#192739')
    label(im,77,65,title,56,PAPER)
    label(im,2085,67,sub,29,SLATE,'rm')
    return im


def label(im,x,y,text,size=32,color=PAPER,anchor='lm'):
    font='simkai.ttf' if size>=48 else 'msyh.ttc'
    ImageDraw.Draw(im).text((x,y),text,fill=color,font=ImageFont.truetype(font,size),anchor=anchor)


def show(im,src,x,y,k):
    large=src.convert('RGBA').resize((src.width*k,src.height*k),Image.Resampling.NEAREST)
    im.paste(large,(x,y),large)


def board():
    im=panel(1970,'平安镇   /   娘，快看','林晚娘  ×  阿禾      ·      人物设定     02     /     试稿')
    d=ImageDraw.Draw(im)
    for i,style in enumerate('ABC'):
        x=82+694*i
        label(im,x,195,style+'    '+['3 头身','3.5 头身   ·   主稿','4 头身'][i],36,GOLD if i==1 else PAPER)
        q=pair(style)
        raw=q.crop(q.getbbox()).convert('RGBA')
        assert raw.height==158
        if style=='B': raw.save(HERE/'stand.png')
        d.line((x-8,872,x+604,872),'#536377',2)
        show(im,raw,x-26,240,4)
        label(im,x,920,['阿禾  2.5','阿禾  3.0','阿禾  3.4'][i]+'  头身',27,SLATE)
    d.rectangle((0,990,2160,1970),'#1c2b3d')
    label(im,78,1060,'正   /   侧   /   背',34,GOLD)
    label(im,777,1060,'母 158 px     女 98 px',26,SLATE,'rm')
    label(im,912,1060,'眉眼与口形',34,GOLD)
    for i,view in enumerate(('front','side','back')):
        for kid in (False,True):
            q=page(80,170)
            person(Pen(q,0,-64),kid,40,view=view)
            show(im,q,55+i*248,1102+316*kid,3)
    for i,(m,g,v) in enumerate([('soft','soft','turn'),('blink','blink','turn'),('down','oh','turn'),('call','up','left'),('laugh','laugh','turn')]):
        x=897+i*242
        for k in range(2):
            q=page(60,58)
            face(Pen(q,30,36),bool(k),'B',v if k else 'turn',g if k else m)
            show(im,q,x,1125+194*k,4)
        label(im,x+119,1586,['寻常','眨眼','垂眸 / 咦','应声 / 娘','笑开'][i],28,PAPER,'mm')
    for i,c in enumerate(SWATCH.values()):
        x=915+33*i
        d.rectangle((x,1670,x+32,1712),'#'+c)
    label(im,916,1778,'35 色     /     原生色簇    ·    身高含髻，头身按发顶至下巴计',26,SLATE)
    im.save(HERE/'board.png')


if __name__=='__main__': board()

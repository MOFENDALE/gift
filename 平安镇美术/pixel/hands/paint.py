"""V2.3.1 原格，整粒勾稿、分区填色。坐标为格内实像素。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE=Path(__file__).resolve().parent
PAL='''#301e32 b883948 rc25748 se58a61 tffac70 pffca85 hfff0c9
D471e36 R73203a C9f273e Ec93941 Feb5742 Zff8949
A743937 Gbe6938 Yf3aa47 yffd27d
n193241 T205052 V34827a W73c6a3 Xb0dfbb
I292035 J44344f K645172 L85728d Mafa1aa Hd8c9bc Qf9e4bf
U315473 B63859a w9fc7cb qf1e5cc m855144 oaa643d ef7984b'''.split()
C={s[0]:tuple(bytes.fromhex(s[1:]))+(255,) for s in PAL}
SKIN='brstph'
NAMES='下垂 松半握 拳 手背 侧 掌外 掌上 掌下 微曲 指向 招手 勾手 成人牵孩子 孩子握成人指 扶门 抓门棱 推门 拉门 端碗 提篮 筷子 摸头 摸醒狮 拥抱 露拇 折指'.split()
WHO='沈林禾沈沈沈沈林林禾沈沈林禾沈沈沈沈沈林林林禾林沈沈'
UP={4,5,6,11,12,25,26}
DOWN={1,2,3,20}
CLUSTERS={}
for block in (HERE/'clusters.txt').read_text(encoding='utf8').strip().split('\n\n'):
    n,*rows=block.splitlines(); CLUSTERS[int(n)]=rows


def blank(size=(96,96)):
    return Image.new('RGBA',size)


def over(*images):
    a=blank(images[0].size)
    for im in images:a.alpha_composite(im)
    return a


def outline(a,k='#'):
    mask=a.getchannel('A').filter(ImageFilter.MaxFilter(3))
    b=blank(a.size);b.paste(C[k],mask=mask);b.alpha_composite(a)
    return b


class Brush:
    def __init__(self,image,x=0,y=0):
        self.im=image;self.x=x;self.y=y;self.d=ImageDraw.Draw(image)
    def pts(self,xy):
        return [(self.x+x,self.y+y) for x,y in zip(xy[::2],xy[1::2],strict=True)]
    def fill(self,k,*xy):self.d.polygon(self.pts(xy),C[k])
    def line(self,k,*xy):self.d.line(self.pts(xy),C[k])
    def box(self,k,x,y,w,h): self.im.paste(C[k],(x+self.x,y+self.y,x+self.x+w,y+self.y+h))
    def dots(self,x,y,rows):
        for v,row in enumerate(rows.split() if isinstance(rows,str) else rows):
            for u,k in enumerate(row):
                if k!='.': self.im.putpixel((self.x+x+u,self.y+y+v),C[k])


def plum(g,x,y):g.dots(x,y,'..CC. .CEFEC CEyFyCC FEyhyFE .CFyCC .ECCF')


def cuff(back,front,who,x,y,way='right'):
    # 从袖口往肘的方向看：先后缘和里布，腕在中间，前缘最后盖。
    child=who=='禾';r=11 if child else 16
    dark,lo,mid,light,edge,band,trim={'沈':'DRCEFJY','林':'nTVWXTG','禾':'RCEFZyE'}[who]
    a=blank();b=blank();g=Brush(a,44,44);p=g.fill
    p(lo,-26,-r+2,-9,-r+1,-4,-r-1,1,-r,4,-r+3,5,-r+8,5,r-8,3,r-3,0,r,-16,r,-26,r-1)
    p(mid,-26,-r+3,-12,-r+1,-14,r-1,-26,r-3)
    p(light,-26,-r+4,-17,-r+3,-22,-r+7,-16,-r+7,-26,2)
    p(dark,-26,r-1,-20,r-7,-19,r-4,-12,2,-10,r-1)
    g.line(edge,-26,-r+3,-15,-r+2,-7,-r+1)
    p(trim,-3,-r+1,0,-r+1,3,-r+3,4,-r+7,4,r-7,2,r-3,-1,r-1,-4,r-1)
    p('#',-2,-r+2,1,-r+3,3,-r+7,3,r-7,1,r-3,-3,r-2)
    g.line('y',-4,-r,0,-r,3,-r+3,4,-r+6)
    g=Brush(b,44,44);p=g.fill
    w=12 if child else 17
    p(band,-w,-r+2,-5,-r,-2,-r+2,-1,-r+6,-1,r-6,-3,r-1,-6,r,-w,r,-w+1,r-7)
    p(dark,-w,r-4,-7,r-6,-1,r-9,-3,r-1,-5,r,-w,r)
    p('Q' if child else 'K' if who=='沈' else 'V',-w+1,-r+3,-6,-r+1,-4,-r+3,-4,-r+7,-w+2,-r+6)
    for u in [-w+1,-4]:
        g.line(trim,u-1,-r+2,u,-r+9,u,r-6,u-1,r-1)
        g.line('h' if child else 'y',u,-r+3,u+1,-r+9,u+1,1)
    if child:
        p('E',-9,-r+1,-7,-r+1,-6,7,-8,r-1)
        g.line('h',-5,-r+1,-3,-r+5,-3,r-5)
    else:
        g.line('G',-14,r-5,-12,5,-8,1,-10,-7,-8,-12)
        g.dots(-13,-9,'V..Y VW.Y .VVY ...Y.VW ...YVW ...V')
        if who=='沈':plum(g,-13,-2)
        else:g.dots(-12,-2,'...X ..XW .WWV .WV VVV ..VWWX ...VVW')
        g.dots(-12,7,'...Y W.Yy VW.Y .VY')
    for im,layer in [(a,back),(b,front)]:
        im=outline(im)
        if way=='up':im=im.transpose(Image.Transpose.ROTATE_90)
        if way=='down':im=im.transpose(Image.Transpose.ROTATE_270)
        if way=='left':im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        layer.alpha_composite(im,(x-(51 if way in ['left','down'] else 44),y-(51 if way=='up' else 44)))


def hanging(g,n):
    p=g.fill;l=g.line
    if n==3:
        p('r',-6,-4,5,-4,6,3,10,10,10,16,7,20,-3,21,-9,16,-9,8,-6,3)
        p('t',-5,1,5,1,7,7,9,10,9,15,5,18,-1,19,-8,15,-8,9)
        p('p',-4,2,4,2,7,9,7,11,-1,10,-5,13,-8,11)
        p('s',-8,10,-4,9,2,12,3,14,1,16,-5,14,-8,13)
        l('b',-8,14,-3,15,1,16,3,14,3,12)
        g.dots(-7,9,'ppp hppppp ppppppp .ttppph .ssttpp ...rss')
        g.dots(-3,16,'ptbptbpt ptbptbpt ssrssrss')
        l('h',2,5,4,6,5,8);return
    if n==1:
        p('s',-7,-4,7,-4,7,3,10,10,11,15,9,21,8,29,6,30,4,35,2,36,0,35,-3,34,-4,31,-7,31,-8,28,-8,20,-11,20,-12,18,-12,14,-9,8,-7,4)
        p('t',-6,1,5,1,8,10,9,15,7,24,6,28,3,31,0,32,-4,28,-7,16,-11,18,-11,14)
        p('p',-6,3,3,3,6,9,6,16,3,20,-3,17,-7,14,-10,15)
        p('r',-10,19,-7,15,-5,19,-7,19,-7,26,-8,24,-8,20)
        for j,(x,h) in enumerate([(-6,30),(-2,34),(2,35),(6,29)]):
            l('p',x,17,x,h-3,x-1,h-1);l('r',x+2,18+j%2,x+1,h-1)
            l('s',x-1,23,x,23);l('t',x-1,h-4,x,h-4)
        l('h',-7,10,-4,7,-3,7);l('h',-4,15,-2,14,0,14);l('s',3,8,4,12)
        l('r',-5,4,1,4);l('t',-5,3,3,3)
    else:
        p('r',-7,-4,7,-4,8,4,12,11,12,18,9,24,5,28,0,30,-4,29,-6,25,-4,22,-1,20,-3,15,-8,19,-10,22,-13,21,-13,17,-10,11,-10,8,-7,4)
        p('t',-6,0,6,0,9,7,11,12,10,18,7,22,5,24,2,23,-2,13,-8,15,-12,20,-11,15,-8,10)
        p('p',-6,3,4,3,8,9,9,14,6,17,1,14,-3,12,-9,14,-7,8)
        l('h',-6,8,-3,6,1,6);l('s',-9,13,-4,10,0,11,3,14)
        for x,h in [(-2,24),(1,27),(4,26),(7,23)]:
            l('b',x+1,17,x+2,h-3,x,h);l('t',x,18,x+1,h-3,x-1,h-1)
            l('p',x,16,x,19)
        g.dots(-5,23,'..stp .ttps pppsr tpsr')


def flat(g,n):
    p=g.fill;l=g.line
    if n==10:
        p('r',-3,-5,4,-6,10,-10,16,-10,26,-15,29,-15,30,-13,29,-11,17,-4,18,0,16,5,10,7,3,5,-3,5)
        p('t',0,-4,10,-9,17,-9,26,-14,29,-14,29,-12,15,-4,17,0,13,4,8,5,1,3)
        p('p',2,-4,10,-9,17,-9,26,-14,29,-14,28,-12,13,-5,8,0,2,1)
        l('h',9,-8,12,-8,16,-8,25,-13,28,-13);l('s',21,-10,22,-8)
        g.dots(8,-6,'..tttttt ...pppppt ..pphhppsr .pttpppsrr psttsrrppp ptrrrrpppt .tppppssrr .ttsrrrpp .rrppppst ...ttssr')
        return
    if n==7:
        p('r',-4,-7,8,-6,14,-9,17,-16,20,-17,22,-15,22,-9,21,-6,28,-7,37,-11,41,-10,41,-7,35,-2,31,2,23,6,15,9,6,8,-3,8)
        p('t',0,-5,10,-5,16,-9,18,-15,21,-15,20,-6,24,-4,38,-10,40,-9,32,0,20,6,12,7,0,5)
        p('p',0,-4,12,-4,18,-10,20,-11,19,-5,24,-3,38,-9,33,-4,23,1,12,1,0,4)
        l('h',5,-4,13,-5,16,-7);l('h',25,-5,33,-7,37,-9)
        l('s',10,-3,16,-2,19,1);l('r',24,1,31,-1,38,-6);l('s',23,-3,28,-4,33,-6)
        l('t',8,3,14,4,20,2);return
    if n==8:
        p('s',-4,-8,6,-7,15,-10,24,-9,36,-6,40,-3,39,0,35,1,36,3,34,5,26,3,20,2,15,6,19,10,18,13,14,13,8,8,-4,7)
        p('t',0,-7,9,-7,15,-9,23,-8,36,-5,39,-3,38,-1,24,-2,18,0,12,4,1,6)
        p('p',2,-6,17,-9,23,-8,35,-5,37,-3,24,-5,17,0,3,2)
        l('h',11,-7,16,-8,22,-7);l('s',12,-3,19,-5,33,-2);l('r',22,-2,29,0,35,1)
        l('r',5,7,12,4,20,2,31,3);l('t',10,7,14,10,18,11);return
    p('r',-3,-7,5,-7,11,-12,17,-13,28,-11,33,-7,35,0,33,6,30,6,27,2,25,10,22,11,19,8,18,3,15,6,14,12,10,13,6,8,-4,7)
    p('t',0,-5,11,-11,17,-12,27,-10,32,-7,34,-1,32,4,29,-2,26,0,24,8,21,9,18,1,10,5,1,6)
    p('p',2,-5,10,-10,16,-11,25,-9,31,-6,30,-3,22,-6,16,-3,11,1,3,2)
    p('s',7,5,14,1,19,-4,23,-3,24,0,20,3,14,6,13,11,10,11)
    l('h',10,-9,15,-10,22,-9);l('r',18,-4,23,-4,26,-1,26,3);l('b',26,-7,29,-4,30,1)
    l('p',10,6,14,4,17,1,21,0);l('s',24,-8,26,-7)


def clasp(g,o,f,n):
    if n==13:
        g.fill('r',-4,-7,9,-9,20,-7,28,1,30,10,26,15,17,14,7,9,-3,7)
        g.fill('t',1,-6,10,-8,18,-6,24,-2,27,7,26,11,20,10,10,4,1,5)
        g.fill('p',2,-5,12,-7,18,-5,23,2,15,3,9,1,0,2)
        g.line('h',6,-5,12,-6,16,-5)
        o.fill('s',37,0,30,0,21,-3,16,1,11,4,11,9,16,14,24,16,30,13,38,12)
        o.fill('t',37,1,26,1,16,4,13,8,19,13,27,13,33,10,37,10)
        for x,y in [(14,-1),(11,3),(10,7),(11,11)]:
            o.fill('r',x,y+2,x+1,y,x+4,y,x+10,y+4,x+13,y+5,x+10,y+6,x+3,y+4)
            o.fill('p',x+1,y+2,x+2,y,x+4,y,x+9,y+3,x+9,y+4,x+6,y+4)
            o.line('h',x+1,y+1,x+4,y+1)
        f.dots(11,-7,'..ssssrrr .tppppttsrr tpppppppptss pppppppppptts ppppppppppptts .pttpppppppptss ..ssttppppppptts ....rssttppppptts ......rrstppQhQps ........rstpQQQps .........rstpppts ..........rssssr ...........rrr')
    else:
        g.fill('s',-4,-6,5,-6,10,-10,18,-10,24,-5,24,4,22,9,16,12,11,10,5,6,-4,6)
        g.fill('p',0,-4,6,-5,12,-9,19,-8,22,-5,19,0,12,4,0,2)
        o.fill('r',12,-26,15,-28,29,-28,34,-24,30,-15,23,-10,21,5,19,13,16,15,12,14,10,12,12,1,13,-14)
        o.fill('t',14,-26,28,-26,32,-23,26,-16,20,-12,19,11,16,14,12,12,14,-12)
        o.fill('p',15,-25,28,-25,27,-19,18,-13,17,11,13,12,14,-6)
        o.line('s',13,-10,16,-9,20,-10);o.line('h',15,-19,15,-14)
        for j in range(4):
            x=10+[1,0,0,2][j];y=-6+4*j
            f.dots(x,y,'..stttttss .tppppppppt stphpppppppt rstpptttttss .rrrssssrrr')
        f.dots(5,-10,'......ttt ....tppppt ..tppphpppt .tppppptts ttpppttsr tppptsrr tppss tpss ssr')


def door(g,o,f,n):
    # 门棱的两面和门环都可在合成时单独抽换。
    x={15:22,16:19,17:25,18:38}[n]
    o.box('R',x,-35,19,70);o.box('C',x+2,-35,16,70);o.box('G',x,-35,2,70)
    o.box('Y',x,-35,1,70);o.box('D',x+16,-35,3,70)
    for u in [4,8,13]:o.line('R',x+u,-32,x+u,-12+u,x+u-2,8,x+u-1,29)
    if n!=18:o.dots(x+5,-28,'..AAAA .AGYYGA AGyhhyGA AYhhyyGA AGyyYGGA AGYYGGAA .AGGAAA ..AAAA')
    if n in (15,16,17):
        g.fill('s',-3,-7,10,-10,14,-17,17,-19,20,-17,21,-9,26,-5,25,5,17,10,3,8,-3,7)
        g.fill('p',0,-5,10,-8,15,-16,19,-17,18,-9,15,0,7,4,0,3)
        g.line('h',13,-11,16,-16,18,-16);g.line('r',15,-9,17,-6,19,-6)
        if n==17:
            # 掌根先抵平面，四指并合，上方保留错列指端。
            f.fill('r',-4,-7,10,-8,16,-14,20,-26,22,-28,25,-28,26,-30,29,-30,30,-27,33,-27,34,-24,34,-18,37,-18,38,-16,36,-3,32,9,26,14,17,14,8,9,-4,8)
            f.fill('t',0,-6,11,-7,17,-15,22,-27,25,-26,24,-19,27,-29,29,-28,29,-21,31,-26,33,-25,33,-14,36,-17,37,-15,33,1,30,8,25,12,17,12,10,8,0,6)
            f.fill('p',2,-5,12,-6,17,-12,24,-18,30,-15,32,-6,29,4,23,9,16,9,9,5,2,4)
            f.line('h',11,-4,17,-9,22,-11);f.line('s',19,-6,20,-1,18,3)
            for k,y in [(21,-25),(26,-27),(30,-24),(34,-16)]:
                f.line('p',k,y,k-3,y+10);f.line('r',k+3,y+1,k+1,y+11);f.line('h',k+1,y,k+1,y+2)
            f.line('r',14,7,20,10,25,8);f.line('s',23,-9,28,-7,32,-6)
            return
        if n==16:
            o.box('D',x,-17,5,34);o.box('G',x+4,-17,1,34)
            g.fill('t',4,-7,12,-11,19,-13,23,-8,23,9,19,11,10,10,3,6)
            g.fill('p',2,-4,14,-9,19,-7,18,0,13,3,3,3)
            g.line('s',7,4,12,2,17,2);g.line('h',8,-6,15,-8)
            for j in range(4):
                u=[14,13,14,16][j];y=-13+7*j
                f.dots(u,y,'...sttttt ..tppppppt .tppphhppps sttppppttss rssstttssr .brrrrrb')
                f.line('b',u+8,y+2,u+8,y+4);f.line('s',u+7,y+1,u+7,y+3)
            return
        f.fill('s',-3,-7,6,-8,11,-12,19,-12,22,-9,23,6,19,11,11,11,6,8,-3,7)
        f.fill('t',0,-5,10,-9,19,-10,20,7,15,9,6,6,0,5)
        f.fill('p',1,-4,10,-9,18,-10,18,1,12,4,3,2)
        for j in range(4):
            y=[-11,-5,1,7][j];u=[36,39,37,31][j];dy=[-3,-1,0,1][j]
            f.fill('r',15,y,u-2,y+dy,u,y+dy+1,u,y+dy+4,u-2,y+dy+5,16,y+5)
            f.fill('t',16,y,u-2,y+dy,u-1,y+dy+1,u-1,y+dy+3,u-3,y+dy+4,15,y+4)
            f.fill('p',15,y+1,u-4,y+dy,u-2,y+dy+2,u-5,y+dy+3,16,y+2)
            f.line('h',18,y+1,21,y+1);f.line('s',23,y+1,24,y+3)
            f.line('Q',u-6,y+dy+1,u-3,y+dy+1)
        f.line('h',5,-6,10,-8,13,-8);f.line('s',7,0,12,0,16,-1)
        f.line('r',2,6,5,4,8,4)
    else:
        g.fill('s',-2,-7,7,-9,13,-13,22,-13,29,-9,29,8,19,12,4,7,-2,7)
        g.fill('p',0,-6,11,-9,21,-10,25,-5,16,4,4,5)
        o.dots(40,-13,'..AAAAA. .AGYYYGA AGYyyyYGA AYyhhhYYA AYYyyyYGA AGYYYYGGA .AGGGGAA ..AAAAA')
        loop=(43,-10,37,-6,31,-7,22,-7,18,-3,18,10,22,15,31,15,36,11,36,0,33,-5)
        for k,w in [('#',8),('A',6),('Y',4),('y',2)]:o.d.line(o.pts(loop),C[k],width=w)
        for j in range(4):
            y=-9+j*5;x=11-abs(2-j)
            f.dots(x,y,'..tppppppppptt .tppppppphhppptt tpppppttpppppppt ttttttsssstttttsr sssssrrrrrrrrrrr')
        f.dots(6,-12,'.....tppppp ...tppppphhpps ..pppppppppppps .tpppptsstpppps tpppptsrrsttssr tppptsrr..rrr tpppst tppss')


def bowl(g,o,f):
    flat(g,7)
    o.fill('U',-2,-26,3,-29,21,-31,43,-30,52,-28,55,-26,53,-19,49,-13,44,-9,37,-6,36,-2,14,-2,13,-6,6,-10,2,-16)
    o.fill('w',0,-24,54,-25,51,-16,44,-11,36,-8,32,-6,15,-6,8,-10,3,-16)
    o.fill('q',1,-23,45,-22,39,-14,29,-10,12,-10,6,-14)
    o.line('U',0,-22,13,-20,35,-20,54,-23);o.line('B',14,-7,34,-7,44,-11)
    o.fill('h',0,-26,8,-29,38,-30,49,-28,53,-26,46,-24,16,-23,5,-24)
    o.fill('G',2,-26,16,-28,38,-29,48,-27,52,-26,36,-24,12,-24)
    for x in (10,20,30,40):o.dots(x,-28,'.yyhh yyhhhhy ppQQyyy yyyyyy')
    for x in (7,20,33,44):o.dots(x,-18,'...B. ..BUB BBUUUBB ..BUB ...B')
    o.line('w',16,-5,34,-5);o.line('U',16,-3,34,-3)
    f.fill('s',-3,-6,2,-8,4,-17,6,-20,9,-20,11,-17,10,-10,8,-6,20,-5,33,-4,40,-7,46,-7,47,-4,39,0,26,4,16,8,5,8,-3,7)
    f.fill('t',0,-4,5,-12,6,-18,9,-18,7,-4,19,-3,32,-3,43,-6,45,-5,36,-1,19,5,9,5,0,4)
    f.fill('p',0,-4,5,-9,8,-7,7,-2,28,-2,21,1,9,2,0,3)
    f.dots(5,-19,'.pppp phhhp phhhp ppppt pptts pptss')
    f.line('r',9,-4,9,-10,10,-14);f.line('r',24,2,34,0,42,-3);f.line('h',12,-2,22,-2)


def basket(g,o,f):
    g.fill('r',-8,-4,7,-4,9,5,11,12,9,20,-9,20,-12,13,-9,3)
    handle=(-28,37,-26,25,-22,17,-16,13,-8,12,8,12,16,14,23,20,27,29,28,37)
    for k,w in [('#',8),('m',6),('Y',4),('y',1)]:o.d.line(o.pts(handle),C[k],width=w)
    o.fill('m',-34,34,34,34,30,51,25,56,-25,56,-30,52)
    o.fill('G',-31,38,28,38,25,52,-27,52)
    for j in range(3):
        for i in range(-26,23,6):
            x=i+j%2*3; y=40+j*4
            o.line('Y',x,y+1,x+4,y-1);o.line('m',x+2,y+2,x+4,y+1)
    o.box('Y',-34,34,69,4);o.line('y',-33,34,32,34);o.line('A',-32,38,32,38);o.line('Y',-24,54,25,54)
    f.fill('t',-8,-4,7,-4,8,3,11,8,10,14,-12,13,-11,6,-8,3)
    f.fill('p',-6,-1,5,-1,8,8,5,11,-9,10,-10,6)
    for j in range(4):
        x=-10+j*5; y=[10,11,10,9][j]
        f.dots(x,y,'tpppt tphhp tpppp stppp sttpp rstpp rsstt rssst .rrr')
    f.dots(-14,6,'...ttppp ..tpppppp .tppphhppp tpppttppppt tpppssstttr stppsr.rrr stppsrr sstpsr .rssr ..rr')
    f.line('s',-6,1,-1,2,3,1);f.line('h',-5,6,-2,6)


def sticks(g,o,f):
    g.fill('s',-4,-8,6,-8,14,-14,21,-15,27,-13,33,-7,33,0,28,4,24,9,16,11,6,7,-3,7)
    g.fill('p',-2,-6,6,-7,16,-13,22,-13,29,-8,25,2,16,6,6,4,0,5)
    for x,y,X,Y in [(1,-31,47,29),(-8,-22,41,30)]:
        for u,c in enumerate(('#','G','y','m','#')):o.line(c,x+u,y,X+(u*3//4),Y)
    f.dots(8,-15,'.....stpppppppp ....tppppphhppppt ...tpppppttttpppppt ..tppptssrrrstppppt .tppptrr....rstpppts tpppt........rstppt tpps..........rrss')
    f.dots(14,-5,'.......ppppp .....tpppppppt ...tpppttstpppts ..ttsstssrstpppt ..rrr....rttpppt .........rstppt .......tppptss ....tpppptpppt ...ttttsstpppt ...rssrrrttpps .........sssr')
    f.fill('s',-1,-5,6,-7,13,-5,19,-10,23,-10,25,-8,24,-5,15,2,6,6,0,5)
    f.fill('p',1,-4,10,-4,14,-5,20,-9,24,-8,22,-6,13,0,4,3)
    f.line('h',16,-6,21,-8,22,-8);f.line('t',4,-5,8,-3,14,-4)


def comfort(g,o,f,n):
    if n==22:
        o.fill('I',-5,25,1,13,9,6,22,1,36,2,48,9,54,22,54,30,-5,30)
        o.fill('J',0,21,5,12,12,7,26,2,45,7,51,17,39,10,32,9,17,14,9,22)
        for x,y in [(1,24),(10,21),(22,19),(34,17)]:
            o.line('K',x,y,x+6,y-7,x+14,y-10);o.line('L',x+4,y-6,x+9,y-9)
        plum(o,42,12);plum(o,48,16)
        f.fill('s',-3,-7,5,-9,15,-14,28,-13,40,-9,44,-5,44,-2,40,-1,42,3,39,5,32,2,20,0,16,6,14,11,10,11,4,6,-2,6)
        f.fill('t',0,-5,12,-12,24,-12,37,-9,42,-5,39,-3,23,-3,35,-2,40,3,19,-2,14,5,12,9,2,4)
        f.fill('p',1,-5,13,-11,26,-11,39,-7,40,-5,23,-6,16,-3,11,1,1,3)
        f.line('h',9,-9,15,-11,24,-11);f.line('r',24,-4,31,-3,39,0)
        f.line('s',18,-7,24,-8,32,-6);f.line('r',10,6,14,2,17,0)
    elif n==23:
        o.fill('C',1,26,8,3,19,-8,31,-9,43,-17,55,-15,58,24,44,30,19,30)
        o.fill('F',10,17,10,6,23,-6,32,-7,45,-14,56,-14,58,17,45,14,25,15)
        o.dots(31,-14,'......YYYYY ....YYyyyyyYY ...YYGGGGGGGY ..YyGYwwwwwwGYY .YyGYwhhwwwBwGY .YyGwhhwwwBBwGY .YYGwhwwwBBwwGY .GGGwwwwBBwwBGG .GGYwwwwwwwBBGG ..GYYwwwwwBBGG ...GGYYYGGGGG .....GGGGGG')
        o.fill('D',25,17,27,10,36,5,48,6,58,12,58,28,45,30,30,27)
        o.fill('q',28,18,31,11,37,8,48,8,55,13,55,25,50,28,36,26)
        o.fill('I',30,18,35,11,43,11,47,16,47,23,41,27,34,25)
        o.dots(34,13,'..hhh .hhhhh .hhhhh ..hhh')
        o.fill('Q',0,17,5,6,12,2,22,1,31,4,40,2,50,-1,56,-6,54,2,50,7,55,6,50,11,41,13,32,9,25,9,16,16,7,12)
        o.fill('h',3,9,13,1,20,3,32,5,43,5,53,0,47,7,35,9,29,6,17,9)
        o.line('A',31,13,42,10,50,12,57,8);o.line('D',47,14,53,13,56,10)
        f.fill('s',-3,-6,6,-7,14,-10,23,-8,28,-4,27,-1,24,0,22,2,15,2,12,7,10,8,4,6,-2,5)
        f.fill('t',0,-5,15,-9,24,-7,27,-4,22,-3,24,0,16,0,11,5,5,4)
        f.fill('p',1,-4,11,-8,18,-8,26,-5,18,-4,23,-1,12,-1,7,2,1,3)
        f.line('r',17,-4,22,-3,25,-1);f.line('h',8,-6,13,-7,18,-7)
        f.line('r',9,6,13,2,17,2);o.line('Y',10,10,15,6,20,5)
    else:
        o.fill('R',5,26,8,1,19,-14,27,-21,41,-26,51,-26,55,-19,57,29,5,29)
        o.fill('E',9,25,11,7,25,-13,35,-20,47,-22,52,-17,43,1,36,5,26,25)
        o.fill('F',15,4,26,-12,42,-21,52,-20,35,-13,18,4)
        o.fill('h',28,-20,39,-26,52,-28,56,-23,46,-22,37,-21,30,-16)
        o.line('D',16,14,20,20,35,23);o.line('C',28,18,40,15,49,5)
        f.fill('s',-3,-7,6,-10,13,-16,16,-21,20,-22,22,-19,19,-12,28,-13,30,8,16,14,6,9,-2,8)
        f.fill('p',0,-5,9,-10,16,-17,19,-21,20,-18,17,-10,23,-8,20,6,10,6,0,4)
        for j,(x,y) in enumerate([(39,-15),(43,-7),(41,3),(35,13)]):
            v=j*5-10
            f.fill('r',16,v,x-3,y,x,y+2,x,y+4,x-3,y+6,16,v+5)
            f.fill('t',16,v,x-3,y,x-1,y+2,x-2,y+4,16,v+4)
            f.fill('p',16,v,x-5,y,x-2,y+2,16,v+2)
            f.line('Q',x-6,y+2,x-3,y+2)
        f.line('h',11,-7,17,-9,21,-9);f.line('s',10,3,14,1,19,1)


def layers(n):
    back,skin,obj,near,rim=[blank() for _ in range(5)]
    who=WHO[n-1]
    if n in UP:x,y=46,56
    elif n in DOWN:x,y=47,32
    elif n==13:x,y=30,46
    elif n==14:x,y=34,52
    elif n==19:x,y=31,59
    else:x,y=31,48
    cuff(back,rim,who,x,y,'up' if n in UP else 'down' if n in DOWN else 'right')
    g,o,f=[Brush(t,x,y) for t in (skin,obj,near)]
    if n in UP:
        rows=CLUSTERS[n];g.dots(-{4:15,5:8,25:9}.get(n,12),1-len(rows),rows)
    elif n<=3:hanging(g,n)
    elif n<=10:flat(g,n)
    elif n<=14:
        clasp(g,o,f,n)
        if n==13:cuff(back,rim,'禾',x+35,y+6,'left')
        else:cuff(back,rim,'林',x+22,y-23,'down')
    elif n<=18:door(g,o,f,n)
    elif n==19:bowl(g,o,f)
    elif n==20:basket(g,o,f)
    elif n==21:sticks(g,o,f)
    else:comfort(g,o,f,n)
    if n in UP:g.line('b',-5,-2,-3,-2,0,-2)
    elif n==1:g.line('b',-9,20,-7,20,-7,22)
    elif n in (7,8,10):g.line('b',1,5 if n==10 else 7,4,5 if n==10 else 7)
    return back,outline(skin),outline(obj),outline(near,'b'),rim


def render():
    pages=[blank((576,480)) for _ in range(5)]
    for n in range(1,27):
        cell=layers(n);im=over(*cell);box=im.getbbox()
        assert {C[k] for k in SKIN} <= {v for _,v in im.getcolors()},n
        if 13<=n<=24:
            # 在物件与手指之间必须形成遮挡，不能只隔空相望。
            grip=over(cell[1],cell[3]).getchannel('A')
            assert any(a and b for a,b in zip(grip.tobytes(),cell[2].getchannel('A').tobytes())),n
        assert min(box[:2])>0 and max(box[2:])<96,(n,box)
        for page,layer in zip(pages,cell):page.paste(layer,((n-1)%6*96,(n-1)//6*96))
    atlas=over(*pages)
    for name,a in zip(['lining','skin','props','fingers','sleeves','atlas'],[*pages,atlas]):
        assert all(k[-1] in (0,255) for _,k in a.getcolors());a.save(HERE/(name+'.png'))
        assert Image.open(HERE/(name+'.png')).tobytes()==a.tobytes()
    return atlas

if __name__=='__main__':render()

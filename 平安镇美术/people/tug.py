"""《雪夜归狮》桥边 · 娘，快看！  Python 3.10+ / Pillow。无外部画布依赖。

python -B tug.py             导出透明图集和逐帧曝光表，检查抓握、鞋底及裁边。
python -B tug.py --review    附加原速再半速的检查动图、关键格和抓握局部。
"""
from math import cos, sin, radians, hypot, degrees, atan2
from pathlib import Path
from sys import argv
from PIL import Image, ImageDraw, ImageChops

HERE = Path(__file__).resolve().parent
SIZE = (160, 192)
# 格起点，30 fps；第 0 帧为影片 3.00 s。转面短曝，握紧和对视要停得住。
TIMES = [0,4,7,9,11,14,17,18,19,20,21,22,23,24,26,28,30,32,34,36,38,40,42,44,
         46,48,50,52,53,54,55,56,57,58,59,60,62,64,66,68,70,72,74,77,80,83,86,88]
COLORS = bytes.fromhex('''
000000 191528 271d31 41283d 674058 965555 d78954
792e37 b25145 d97254 ed996e ffbe84 ffd39a ffe3b0 fff0c3 fff7dd f38367
162639 153d47 18565a 217069 318d78 55ad88 8dcda1 c0e4ad
542039 832036 b22335 d3372a f3522a ff7938 ff9c59
2e203a 40324c 604660 825870 b07c7f ddaa8c f4ce9d
9b4e35 c47538 eea33c ffcc59 ffe68a 53648c 7895ac 9cc7ca
''')
(CLEAR,INK,HAIR,BRUN,MAUVE,BARK,HAZEL,
 LIP,RUST,SHADE,CORAL,HONEY,SKIN,PEACH,CREAM,PEARL,ROSE,
 NIGHT,DEEP,PINE,JADE,TEAL,LEAF,MINT,FOAM,
 MULBERRY,WINE,MADDER,RED,SCARLET,ORANGE,MELON,
 BLUEBERRY,PLUM,SLATE,HEATHER,FELT,ROSEWOOD,OAT,
 BRONZE,COPPER,GOLD,SUN,LIGHT,COOL,SKY,ICE) = range(len(COLORS)//3)


def at(t, keys):
    """原画之间只补定位点，坐标始终落在像素上。"""
    a = keys[0]
    for b in keys[1:]:
        if t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return tuple(round(x + f*(y-x)) for x,y in zip(a[1:],b[1:],strict=True))
        a = b
    return a[1:]


class Pen:
    def __init__(self,img,x=0,y=0,angle=0,size=1,flip=False):
        self.d = ImageDraw.Draw(img)
        self.x,self.y,self.size = x,y,size
        self.a,self.b = cos(radians(angle))*size,sin(radians(angle))*size
        self.s = -1 if flip else 1

    def xy(self,x,y):
        return round(self.x+self.s*self.a*x-self.b*y),round(self.y+self.s*self.b*x+self.a*y)

    def p(self,c,*coords,edge=None):
        pts = [self.xy(x,y) for x,y in zip(coords[::2],coords[1::2],strict=True)]
        if edge is not None:
            self.d.line(pts+[pts[0]],edge,3,joint='curve')
        self.d.polygon(pts,c)

    def l(self,c,w,*coords):
        self.d.line([self.xy(x,y) for x,y in zip(coords[::2],coords[1::2],strict=True)],c,w,joint='curve')

    def e(self,c,x,y,r,h=None):
        u,v = self.xy(x,y)
        w,h = round(r*self.size),round((h if h is not None else r)*self.size)
        if not w and not h:
            self.d.point((u,v),c)
        else:
            self.d.ellipse((u-w,v-h,u+w,v+h),c)


def plum(p,x,y,large=False):
    for dx,dy in ((-3,0),(-2,3),(2,3),(3,0),(0,-3)):
        p.e(WINE,x+dx,y+dy,3 if large else 2)
        p.e(ORANGE if dy<=0 else SCARLET,x+dx,y+dy-.5,2 if large else 1)
    p.e(SUN,x,y,2);p.e(PEARL,x-1,y-1,.8)


def head(img,x,y,angle,yaw,glance,lids,smile,child,drift):
    # 发髻和花钿跟着头骨过中线，眼眉随面宽挤压；眼神先于鼻尖到达目标。
    size = .83 if child else 1
    q = Pen(img,x,y,angle,size)
    n = abs(yaw)
    if child:
        for side in (-1,1):
            u = side*(17-n*.85)-1.5*yaw
            q.e(INK,u,-18,10);q.e(BRUN,u,-18,8.3);q.e(HAIR,u+1,-17,7)
            q.l(BARK,2,u-7,-17,u-5,-22,u-1,-24,u+3,-23)
            q.l(HAZEL,1,u-6,-20,u-4,-22,u-1,-23)
            q.l(WINE,4,u-6,-13,u,-16,u+6,-14);q.l(SUN,1,u-6,-14,u,-17,u+5,-15)
    else:
        u = -2*yaw-4
        q.e(INK,u,-23,11,10);q.e(BRUN,u,-23,10,9);q.e(HAIR,u+1,-23,8,7)
        q.l(BARK,2,u-8,-25,u-5,-29,u,-30,u+3,-29)
        q.l(HAZEL,1,u-6,-28,u-3,-30,u,-31)
        q.l(INK,5,u-12,-20,u+10,-23);q.l(COPPER,3,u-12,-20,u+10,-23)
        q.l(LIGHT,1,u-12,-21,u+9,-24);q.e(BRONZE,u-12,-20,3);q.e(SUN,u-13,-21,2)
    P,L,E = q.p,q.l,q.e
    P(HAIR,-23,-8,-19,-15,-13,-20,-6,-22,4,-22,12,-20,19,-15,22,-9,23,-3,
      22,7,18,13,11,17,0,19,-12,17,-18,13,-23,6,edge=INK)
    P(BRUN,-23,3,-22,-8,-17,-15,-11,-19,-3,-21,7,-20,-3,-18,-12,-13,-18,-5,-19,2,-16,11,-21,7)
    L(MAUVE,2,-20,-9,-17,-14,-11,-18,-4,-20,1,-20)
    L(HAZEL,1,-21,-10,-17,-15,-11,-19,-6,-20)
    L(BARK,1,-19,-6,-14,-13,-10,-15)
    L(SLATE,1,9,-20,16,-16,20,-11,22,-5)
    # 脸在局部坐标朝右画，转面仅翻五官，不翻发饰或光源。
    f = Pen(img,x,y,angle,size,yaw<0)
    P,L,E = f.p,f.l,f.e
    ear = (-19,-17,-14,-10,-5)[n]
    center = (0,4,8,12,16)[n]
    side = (18,20,21,22,22)[n]
    tip = side+(2 if n==4 else 0)
    chin = (0,3,6,9,11)[n]
    if n<2:
        E(BRUN,side,5,4,5);E(HONEY,side,5,3,4)
    P(SHADE,ear+1,0,ear+7,-9,center,-14,side-4,-10,side,-4,side,3,tip,6,side,8,
      side-1,12,side-3,15,chin+5,18,chin+1,19,chin-3,19,ear+7,15,ear+2,11,edge=INK)
    P(HONEY,ear+2,0,ear+7,-9,center,-14,side-5,-10,side-1,-4,side-1,3,tip-1,6,
      side-1,8,side-2,12,side-5,15,chin+4,17,chin+1,18,chin-3,18,ear+7,14,ear+2,9)
    P(PEACH,ear+2,1,ear+8,-8,center,-13,side-5,-9,side-2,-3,side-1,4,side-2,11,
      side-6,15,chin+3,17,chin-2,17,ear+8,14,ear+3,10)
    P(CREAM,ear+4,0,ear+9,-9,center,-12,side-4,-8,side-3,-2,side-5,2,center-4,3,ear+3,2)
    # 额发、鬓角与耳廓。
    if child:
        P(HAIR,ear-3,-4,ear+8,-14,center,-16,side-4,-12,side,-5,side,-2,side-4,-5,
          side-6,-4,center-2,-9,center-4,-5,center-6,-6,ear+5,-3,ear+3,4,ear,8)
    else:
        P(HAIR,ear-4,-3,ear+6,-14,center-1,-17,side-4,-12,side,-6,side,-3,side-5,-7,
          center-2,-11,center-6,-7,ear+6,-4,ear+3,3,ear,8)
        L(BARK,1,ear+1,-5,ear+5,-9,center-4,-13)
    if n>=2:
        L(BRUN,2,-21,4,-18,9,-12,12,ear-1,12)
        L(MAUVE,1,-21,1,-19,6,-14,9,ear-2,9)
    E(BRUN,ear,6,5,5);E(CORAL,ear,6,4,4);E(SKIN,ear-1,5,3,3)
    L(SHADE,1,ear-2,6,ear-1,4,ear+1,5,ear+1,7,ear,7)
    if not child:
        a,b = f.xy(ear,10)
        pin = Pen(img,a,b)
        pin.l(INK,2,0,0,drift,5);pin.l(SUN,1,0,0,drift,4)
        pin.e(DEEP,drift,6,2,3);pin.e(MINT,drift,6,1,2);pin.e(PEARL,0,0,1)
    # 睫线、瞳仁、颊红均为原像素簇，不插值旋转贴图。
    for far,u in enumerate([(-8,-4,0,5,11)[n],(8,12,15,18,None)[n]]):
        if u is None: continue
        short = far and n>=2
        w = 1.6 if short else 2.45
        v = 3 if child else 4
        if n<4 or not far:
            E(CORAL,u+(-3 if not far else 0),v+6,2.4 if short else 4.1,1.9)
            L(ROSE,1,u-3,v+6,u-1,v+6)
            if not far: L(CREAM,1,u-5,v+5,u-3,v+5)
        lift = 1 if smile>=2 else 0
        L(BRUN,1,u-w-1,v-5-lift,u-1,v-7-lift,u+w,v-6-lift)
        if lids==2:
            L(INK,2,u-w-1,v+1,u-1,v-1,u+1,v-1,u+w+1,v+1)
        else:
            a = u+(0 if short or (far and n>1) else glance)
            b = v+lids
            E(INK,a,b,w,3.0-1.8*lids)
            L(INK,2,a-w-1,b-2+lids,a-1,b-3+2*lids,a+w,b-2+lids)
            if not lids:
                L(BARK,1,a-1,b+2,a+1,b+2)
                E(PEARL,a-.5,b-1,0)
                if not short: E(HAZEL,a+.6,b+1.8,0)
    if n<3: L(CORAL,1,center+1,7,center+2,8,center,8)
    elif n==4: L(HONEY,1,side-1,5,tip-1,6)
    r = min(center+4,side-2)
    if smile>=2:
        P(LIP,center-5,11,center-2,12,r-2,12,r,11,r-1,14,center,16,center-3,15)
        L(ROSE,1,center-3,14,center,15,center+2,14)
    elif smile==1:
        L(LIP,1,center-5,12,center-2,14,center+1,14,r,12)
        L(HONEY,1,center-2,15,center,15)
    else:
        L(LIP,1,center-3,13,center,14,center+3,13)
    if child:
        for i in (-1,1):
            u = i*18-yaw*1.4
            if abs(u) < 16: continue
            a,b = q.xy(u,-11)
            tie = Pen(img,a,b)
            tie.l(WINE,3,0,0,2*i,8,drift+3*i,17)
            tie.l(GOLD,1,0,1,2*i,8,drift+3*i,16)
            tie.e(SUN,drift+3*i,17,1)
            plum(q,u,-11,abs(u)>17)
    else:
        L(BRUN,2,-22,-5,-19,-10,-14,-14,-9,-16)
        plum(q,-20,-11,True);q.e(SUN,-16,-15,2);q.e(PEARL,-16,-16,1)

def shoe(img,x,y,child=False,lift=0):
    # 鞋尖相对地面恒定，垫脚只提后跟。
    p = Pen(img,x,y,0,.82 if child else 1)
    P,L = p.p,p.l
    P(HAIR,-10,-11-lift,4,-12,6,-7,11,-6,13,-4,13,-2,10,0,0,0,-10,-lift,-11,-2-lift,edge=INK)
    P(WINE if child else DEEP,-9,-9-lift,3,-10,5,-7,10,-6,12,-4,7,-3,-2,-3,-9,-4-lift)
    L(RED if child else JADE,2,-9,-9-lift,3,-10,5,-7,9,-6)
    L(SUN if child else OAT,1,-9,-8-lift,-3,-8-lift,4,-9)
    L(CREAM,1,-10,-2-lift,-1,-1,9,-2,12,-3)
    L(GOLD,1,3,-6,6,-4,8,-6)


def mother(img,t,hem):
    # 髋后让出空间、肩先低、下巴最后到。孩子松手后先有眼神，身体才回正。
    hip,lean,dip = at(t,[(0,0,0,0),(14,0,0,1),(32,0,0,0),(39,0,1,0),(44,-1,4,2),
                         (50,-2,7,5),(54,-2,7,5),(60,-2,6,4),(66,-1,4,2),
                         (74,1,2,-1),(80,2,2,0),(89,2,2,0)])
    x,y,angle,yaw,look,lids,smile = at(t,[
        (0,43,51,5,2,0,0,0),(7,43,51,5,2,0,0,0),(9,43,51,5,2,0,1,0),(11,43,51,5,2,0,2,0),
        (14,43,52,6,2,0,0,0),(28,43,51,6,2,0,0,0),(36,43,51,6,2,0,0,0),
        (38,43,51,6,2,1,0,0),(40,44,52,10,2,1,0,0),(44,48,55,20,3,1,0,0),
        (46,51,56,27,4,1,0,1),(50,54,58,34,4,1,0,1),(52,54,59,34,4,1,1,1),
        (53,54,59,34,4,1,2,1),(54,54,59,34,4,1,2,1),(55,54,59,34,4,1,1,1),
        (56,54,59,34,4,1,0,1),(58,54,59,33,4,1,0,1),(60,54,59,30,4,1,0,1),
        (62,53,58,27,4,1,0,1),(66,52,55,17,4,1,0,1),(72,50,51,5,4,1,0,1),
        (77,49,50,3,4,1,0,2),(83,49,51,5,4,1,0,2),(89,49,51,5,4,1,0,2)])
    p = Pen(img);P,L,E = p.p,p.l,p.e
    for foot,floor in ((56,186),(31,189)):
        P(PLUM,foot-9,152,foot+8,152,foot+6,floor-9,foot-8,floor-8,edge=INK)
        L(SLATE,3,foot-5,160,foot-3,floor-12)
        shoe(img,foot,floor)
    # 裙裥分前后面；下缘珠灰滚边受雪地反光。
    a = 42+hip
    P(NIGHT,a-19,116,a+20,116,68,155,72,170,66,173,55,175,48,174,35,177,
      24,176,12,173,9,170,16,149,edge=INK)
    P(DEEP,a-14,126,a+4,129,46,168,40,173,22,173,11,170,18,150)
    for u,v,c in [(14,23,PINE),(24,32,JADE),(33,40,PINE),(44,51,DEEP),(56,61,PINE),(65,70,DEEP)]:
        P(c,(u+a)//2,124,v-1,158,v,171,u,171,u+2,160)
        L(COOL if c==DEEP else TEAL,1,(u+a)//2,137,u+1,159,u,169)
    L(SKY,1,11,170,24,173,35,174,48,171,55,172,65,170,70,168)
    L(COPPER,1,12,167,23,170,35,171,48,169,55,169,69,166)
    # 棉袄右角。褶峰、滚边和阴影都由同一个捏点收束；松手后下缘再多落两像素。
    hx,hy = hem
    crest = hx-71
    edge = 146-crest//3
    back = 59 + lean
    P(DEEP,25+lean,79,42+lean,72,back,77+dip,back+5,87+dip,a+18,108,
      65,119,hx-2,hy-8,hx+1,hy-3,hx,hy+1,62+crest//2,edge,49+hip,149,
      26+hip,147,10,142,17,122,22+hip,110,edge=INK)
    P(PINE,27+lean,80,46+lean,76+dip,58+lean,79+dip,61+lean,90+dip,
      a+16,107,64,122,hx-2,hy,61+crest//2,edge-2,a+4,147,27,145,12,141,22,112)
    P(JADE,26+lean,82,46+lean,77+dip,52+lean,82+dip,54+lean,94+dip,49+hip,109,
      55+hip,129,48+hip,146,33+hip,145,37+hip,137,28+hip,141,18,140,30,118)
    P(TEAL,17,132,25+hip,110,37+hip,114,32+hip,130,28,133,30,128,22,140,15,140)
    P(JADE,48+hip,110,58+hip,108,63,121,hx-2,hy-1,53,edge-2,57,136,54,131)
    fold = 60-crest//2
    P(DEEP,fold-3,118,62,124,hx-2,hy,60,130,fold,125)
    P(PINE,fold-4,119,60,127,hx,hy,58,132,fold-3,129)
    P(TEAL,fold,125,62,129,hx,hy,58,134,fold-4,132)
    L(LEAF,1,fold+2,129,hx-2,hy-1)
    L(DEEP,2,fold-1,132,61,134,hx,hy)
    L(LEAF,1,fold,136,62,137-crest//3,hx-1,hy+1)
    L(LEAF,1,13,140,16,131,21,121)
    L(LEAF,1,34,141,38+hip,133,40+hip,123)
    # 金线包边和盘枝梅纹，靠近抓点只留两根张力线。
    L(BRONZE,3,12,139,26+hip,144,47+hip,146,61+crest//2,edge-3,hx,hy-2)
    L(SUN,1,12,138,27+hip,143,47+hip,145,61+crest//2,edge-4,hx,hy-3)
    L(GOLD,1,12,141,26+hip,146,47+hip,148,61+crest//2,edge-1,hx,hy)
    L(GOLD,1,18,137,22,133,27,132,31,126,34,124)
    L(MINT,1,21,136,26,136,29,134);L(FOAM,1,25,132,24,128)
    for u,v in [(24,129),(34,124),(30,136)]:
        E(PINE,u,v,3);E(LEAF,u,v,2);E(LIGHT,u-1,v-1,1)
    # 斜襟和腰间朱绳挂件。
    L(DEEP,3,55+lean,85+dip,a+6,111,a+5,134,a+3,146)
    L(GOLD,1,54+lean,85+dip,a+5,111,a+4,134,a+2,145)
    L(CREAM,1,a+7,112,a+6,127)
    for v in (118,125):
        L(BRONZE,2,a+2,v,a+9,v);L(SUN,1,a+2,v-1,a+7,v-1);E(GOLD,a+8,v,1)
    L(DEEP,6,22+hip,110,38+hip,113,59+hip,110)
    L(GOLD,1,22+hip,110,38+hip,113,59+hip,110)
    L(MADDER,2,37+hip,111,37+hip,120,34+hip,125)
    E(BRONZE,36+hip,122,4);E(LIGHT,36+hip,121,3);E(TEAL,36+hip,121,2);E(CREAM,35+hip,120,1)
    L(MULBERRY,4,35+hip,125,34+hip,132);L(SCARLET,2,34+hip,125,33+hip,131)
    # 手揣在对襟袖口里取暖。
    q = Pen(img,42+lean,79+dip,round(lean*.65))
    P,L,E = q.p,q.l,q.e
    P(DEEP,12,-2,18,-1,23,4,26,13,28,25,24,31,13,32,6,28,7,19,15,15,edge=INK)
    P(PINE,18,1,22,5,25,15,25,24,22,27,14,29,10,26,15,20,21,16)
    P(JADE,22,14,20,20,12,25,18,18,16,18)
    L(SKY,1,24,12,26,23,23,28)
    P(ROSEWOOD,11,15,19,17,21,24,16,30,8,29,5,21,edge=BRUN)
    L(CREAM,3,14,17,18,19,19,23,16,28)
    P(PINE,-18,0,-12,-3,1,3,2,11,10,14,14,21,11,29,7,34,-2,35,-16,32,-22,28,-24,22,-23,9,edge=INK)
    P(JADE,-18,2,-13,0,-5,5,-4,13,6,17,8,24,4,30,-7,32,-18,29,-22,25,-21,14)
    P(TEAL,-17,2,-12,0,-6,4,-7,11,-13,14,-9,14,-16,20,-17,24,-22,22,-21,11)
    P(LEAF,-17,3,-14,2,-11,3,-16,7,-18,11,-17,16,-21,17,-20,9)
    P(TEAL,-15,23,-5,17,3,17,6,21,-5,23,-10,27,-9,24)
    L(MINT,1,-21,15,-20,8,-16,3,-12,2);L(FOAM,1,-21,19,-20,23)
    L(DEEP,1,-7,10,-8,14,-14,18);L(DEEP,1,-16,28,-4,30,2,28)
    L(MINT,1,-11,22,-6,19,0,18)
    P(NIGHT,4,13,10,13,14,16,14,25,11,31,6,34,1,32,5,26,7,20,edge=DEEP)
    L(GOLD,1,5,14,7,19,6,25,2,31)
    P(FELT,9,13,13,14,17,19,16,26,11,32,6,33,9,26,11,20,edge=BRUN)
    L(OAT,3,11,14,14,18,14,23,11,29,8,31);L(PEARL,2,11,14,14,18,14,21)
    # 短绒披领及喉间一粒扣子。
    P(CORAL,-7,-15,9,-14,12,-3,4,4,-5,-4,edge=BRUN)
    P(FELT,-18,-6,-15,-11,-7,-13,6,-7,14,-11,20,-5,19,3,14,9,9,10,2,9,
      -9,5,-17,-1,edge=BRUN)
    P(OAT,-17,-6,-14,-10,-9,-11,6,-6,15,-9,18,-5,17,1,12,6,5,6,0,7,-10,2,-15,0)
    P(CREAM,-16,-7,-12,-10,-5,-8,-3,-6,6,-3,15,-7,15,-2,10,3,6,3,4,5,-5,2,-9,-2,-10,0,-15,-3)
    L(PEARL,2,-16,-6,-12,-9,-9,-9);L(PEARL,2,-10,-4,-3,0,2,1)
    E(BRONZE,10,7,4);E(SUN,10,6,3);E(MADDER,10,6,2);E(CREAM,9,5,1)
    (drift,) = at(t,[(0,0),(38,0),(46,-2),(52,1),(57,0),(65,2),(72,0),(89,0)])
    head(img,x,y,angle,yaw,look,lids,smile,False,drift)

# 第一行接到衣角；提起一小撮布，等妈妈看过来，再慢慢放手。
HEM = [(0,71,140),(32,71,140),(34,73,139),(36,77,136),(38,81,132),(40,82,131),
       (42,82,131),(46,79,134),(48,78,135),(50,80,133),(52,81,132),(53,81,132),(55,77,136),(57,73,139),
       (59,71,141),(60,71,142),(64,71,140)]
TOUCH, RELEASE = 30,55


def sleeve(img,start,elbow,wrist,far=False):
    # 一条连贯的棉袖；用同一侧外轮廓穿过肘窝，袖口随手腕转。
    x,y = start
    u,v = elbow
    a,b = wrist
    m,n = hypot(x-u,y-v),hypot(a-u,b-v)
    assert 8<=m<=21 and 6<=n<=18 and hypot(a-x,b-y)<=32,(start,elbow,wrist,m,n)
    side = -1 if far else 1
    def upper(t,w):
        return x+(u-x)*t + side*w*(y-v)/m, y+(v-y)*t + side*w*(u-x)/m
    def lower(t,w):
        return u+(a-u)*t + side*w*(v-b)/n, v+(b-v)*t + side*w*(a-u)/n
    p=Pen(img)
    def shape(c,*pts,edge=None):
        p.p(c,*(v for pt in pts for v in pt),edge=edge)
    outside = (upper(.84,6.5),upper(1,6.3),lower(0,6),lower(.32,6))
    inside = (lower(.40,-6),upper(.71,-6),upper(.26,-7))
    shape(MULBERRY,upper(-.28,3),upper(.07,7),*outside,lower(.88,6.5),
          lower(1,5.7),lower(1,-6),*inside,upper(-.24,-4),edge=INK)
    shape(WINE,upper(-.25,2),upper(.12,6),upper(.85,6),lower(.10,5),
          lower(.95,5),lower(.95,-5),lower(.40,-5),upper(.61,-5),upper(-.16,-4))
    shape(MADDER if far else RED,upper(-.15,3),upper(.08,5.5),upper(.62,4.5),
          upper(.74,1),upper(.93,2),upper(.82,-2),upper(.25,-4),upper(-.13,-3))
    shape(RED if far else SCARLET,upper(-.18,2),upper(.02,4),upper(.48,3),
          upper(.62,1),upper(.37,1),upper(.21,-2),upper(-.16,-2))
    shape(MADDER if far else RED,lower(.08,2),lower(.19,4),lower(.56,3),lower(.85,3),
          lower(.87,-4),lower(.42,-5),lower(.07,-2),lower(.36,-1))
    p.l(ORANGE,1,*upper(.02,4.5),*upper(.22,5),*upper(.57,4))
    p.l(SCARLET if far else ORANGE,1,*lower(.28,-3),*lower(.57,-4),*lower(.68,-4))
    for depth,width,c in [(6.5,6.4,INK),(5.5,6,GOLD),(4.3,6,WINE),(3,6,ROSEWOOD),(2,5.5,CREAM)]:
        t = 1-depth/n
        shape(c,lower(t,width),lower(t-.05,1),lower(t,-width),lower(1,-width),
              lower(1.04,-2),lower(1,width))
    p.l(PEARL,1,*lower(1-2/n,-5),*lower(1-2/n,0))


def grasp(img,t,hand,elbow):
    x,y = hand
    # 拇指与其余四指分居折角两侧；松开后掌心朝下，离开衣料。
    angle = degrees(atan2(elbow[1]-y,elbow[0]-x))
    g = Pen(img,x,y,angle)
    wrist = g.xy(5,0)
    P,L = g.p,g.l
    if TOUCH+2<=t<=RELEASE:
        P(SHADE,6,-3,3,-4,0,-5,-2,-4,-2,-2,-4,-1,-4,1,-3,3,0,4,6,3,edge=BRUN)
        P(SKIN,5,-3,1,-4,-1,-3,0,-1,-3,0,-3,2,0,3,5,2)
        L(CREAM,2,-1,-3,1,-4,3,-3)
        L(RUST,1,-3,1,0,1);L(SHADE,1,-2,3,1,3)
        p = Pen(img,x,y)
        p.l(BRONZE,2,-5,1,-2,0,1,-1);p.l(LIGHT,1,-5,0,-2,-1,0,-1)
        L(CREAM,1,-3,0,0,0)
    else:
        dist = 6 if 24<=t<60 else 4
        P(SHADE,6,-3,3,-3,-1,-5,-3,-4,0,-2,-dist,-2,-dist,0,-dist+2,3,3,4,6,2,edge=BRUN)
        P(SKIN,5,-2,3,-3,0,-4,-2,-4,1,-1,-dist+1,-2,-dist+1,0,-dist+3,2,3,3,5,1)
        L(PEACH,1,-dist,-2,-2,-2,1,-1);L(CORAL,1,-dist+1,0,-dist+4,0)
    return wrist


def point(img,t,hand):
    (angle,) = at(t,[(0,82),(16,80),(24,105),(32,92),(42,68),(52,74),(56,47),
                    (60,13),(64,-9),(68,-14),(74,-10),(89,-8)])
    p = Pen(img,*hand,angle)
    P,L=p.p,p.l
    tip = 3 if t<58 else 6 if t<60 else 9
    P(SHADE,-6,-3,-3,-3,-1,-4,tip-1,-4,tip,-3,tip-1,-2,4,-1,
      3,3,1,4,-2,4,-6,2,edge=BRUN)
    P(SKIN,-5,-2,-2,-3,tip-1,-4,tip-1,-3,3,-1,2,2,1,3,-2,3,-5,1)
    L(PEARL,1,-3,-3,tip-1,-4)
    L(CORAL,1,1,0,3,-1);L(CORAL,1,1,2,3,1);L(HONEY,1,-3,-1,-1,0,1,-1)
    return p.xy(-5,0)


def coat(img,x,y,turn,swing):
    p=Pen(img,x,y)
    P,L,E=p.p,p.l,p.e
    seam = turn*2
    # 石榴红小袄。一对绕枝花与母亲的绣边呼应。
    P(WINE,-12,-13,-8,-18,6,-18,12,-13,13,-6,12,1,17+swing,12,12,16,2,18,
      -7,17,-18+swing,14,-16+swing,9,-12,2,-14,-8,edge=INK)
    P(MADDER,-11,-12,-6,-17,6,-16,11,-12,11,-5,10,1,15+swing,12,10,15,2,16,
      -7,16,-16+swing,13,-12,5,-9,0,-12,-7)
    P(RED,-9,-10,0,-15,8,-12,7,-4,9,1,7,5,10,11,4,15,-6,15,-13+swing,12,-8,5,-7,0,-9,-5)
    P(SCARLET,-8,-7,-5,-11,4,-9,5,-6,1,-4,6,-3,4,0,-3,1,-5,-3)
    P(SCARLET,-8,4,-5,0,3,1,0,4,4,13,-3,15,-4,7,-8,10,-7,6,-11,9)
    L(ORANGE,1,-9,7,-5,3,-2,3);L(MULBERRY,2,11,12,8,6,9,2)
    L(MULBERRY,2,seam,-9,seam,-1,seam+1,15);L(GOLD,1,seam-1,-9,seam-1,0,seam,15)
    L(LIGHT,1,-16+swing,12,-7,15,1,16,9,15,15+swing,12)
    for v in (-3,2):
        L(BRONZE,2,seam-3,v,seam+3,v);L(SUN,1,seam-3,v-1,seam+2,v-1);E(SUN,seam+2,v,1)
    u = -8 if seam>=0 else 8
    L(GOLD,1,u-4,11,u+1,10,u+4,6);L(CREAM,1,u,10,u+3,11)
    E(WINE,u,8,3);E(ORANGE,u-1,8,2);E(LIGHT,u-1,7,1)
    # 绒围领。
    P(FELT,-12,-17,-8,-21,0,-18,8,-20,12,-17,11,-12,6,-9,-2,-8,-10,-10,-13,-13,edge=BRUN)
    P(OAT,-11,-18,-7,-20,-1,-17,8,-19,11,-16,9,-13,6,-11,-1,-10,-9,-12,-12,-14)
    P(CREAM,-10,-17,-7,-19,0,-16,9,-18,9,-15,3,-13,0,-14,-3,-12,-10,-14)
    L(PEARL,2,-11,-17,-8,-17,-5,-15);E(BRONZE,seam,-10,3);E(SUN,seam,-11,2);E(CREAM,seam-1,-12,1)


def girl(img,t,hem):
    # 脚印之间转髋，头往衣角走时手还没到；扯紧时先蹬右脚，松手后落下。
    x,y,turn,swing,heel = at(t,[
        (0,105,148,2,0,0),(7,106,148,2,0,0),(11,107,147,3,-1,0),(17,108,148,3,-1,0),
        (20,107,149,2,-1,0),(23,105,151,0,1,0),(26,103,151,-1,2,1),(30,101,150,-2,2,2),
        (34,102,149,-2,0,2),(38,105,147,-2,-1,3),(42,106,146,-2,-2,3),(46,105,147,-2,0,2),
        (52,105,148,-2,0,1),(56,104,149,-1,0,0),(60,106,151,1,-2,0),(64,108,149,2,-2,0),
        (68,109,146,3,-1,0),(72,109,147,3,0,0),(80,108,148,3,0,0),(89,108,148,3,0,0)])
    a,b,tilt,yaw,look,lids,smile = at(t,[
        (0,107,108,4,3,0,0,1),(4,107,108,4,3,1,0,1),(7,108,107,0,4,1,0,1),
        (11,111,105,-5,4,1,0,2),(14,112,105,-6,4,1,0,2),(17,112,106,-5,4,1,0,2),
        (18,112,106,-4,4,-1,0,1),(19,111,107,-2,3,-1,1,1),(20,109,108,3,2,-1,2,1),
        (21,106,109,6,1,-1,2,1),(22,104,110,5,-1,1,1,1),(23,101,111,-2,-2,1,0,1),
        (24,99,112,-8,-3,1,0,1),(26,98,112,-12,-4,1,0,1),(28,97,111,-13,-4,1,0,1),
        (30,97,110,-10,-4,1,0,1),(32,97,109,-3,-4,1,0,1),(34,98,108,9,-4,1,0,1),
        (36,99,107,21,-4,1,0,2),(38,100,105,32,-4,1,0,2),(40,102,104,39,-4,1,0,2),
        (42,103,104,40,-4,1,0,2),(46,103,105,37,-4,1,0,2),(50,103,106,36,-4,1,0,2),
        (52,103,106,36,-4,1,0,1),(53,103,106,34,-4,-1,0,1),(54,103,107,29,-3,-1,1,1),
        (55,104,108,23,-2,-1,2,1),(56,105,109,17,-1,-1,2,1),(57,106,110,11,0,1,1,1),
        (58,107,111,6,1,1,0,1),(59,108,111,3,2,1,0,1),(60,109,111,1,3,1,0,1),
        (62,111,110,-2,4,1,0,1),(66,113,106,-6,4,1,0,2),(68,114,104,-8,4,1,0,2),
        (72,114,105,-7,4,1,0,2),(77,113,106,-4,4,1,0,2),(83,113,106,-4,4,1,0,2),(89,112,107,-4,4,1,0,2)])
    p=Pen(img)
    P,L=p.p,p.l
    for u,v,h in ((118,187,heel),(96,189,0)):
        k = x+(8 if u==118 else -8)
        P(PLUM,k-9,y+1,k+8,y+4,u+8,170-h,u+6,v-7,u-7,v-7-h,u-9,175-h,edge=INK)
        P(SLATE,k-7,y+4,k,y+8,u+2,167-h,u-2,174-h,u+2,173-h,u,177-h,u-6,v-9-h,u-7,171-h)
        L(FELT,1,u-7,171-h,u-4,169-h,u,169-h)
        L(HEATHER,1,u-6,178-h,u-1,176-h,u+4,177-h)
        shoe(img,u,v,True,h)
    # 远臂在上身之前落笔。先收肘后抬腕，再伸出指尖。
    u,v,r,s = at(t,[
        (0,124,146,127,161),(14,125,145,129,159),(19,125,146,129,158),
        (26,123,149,120,164),(32,121,148,119,163),(40,125,145,131,160),
        (50,124,146,129,161),(55,125,146,132,157),(58,126,146,137,155),
        (60,128,144,141,150),(62,130,140,145,140),(64,132,135,147,131),
        (66,133,130,148,125),(68,133,128,148,123),(72,133,129,148,125),
        (77,132,131,147,127),(89,132,131,147,127)])
    shoulder = (x+10,y-13)
    wrist = point(img,t,(r,s))
    sleeve(img,shoulder,(u,v),wrist,True)
    P(SHADE,a-7,b+7,a+7,b+7,x+6,y-16,x-6,y-16,edge=BRUN)
    P(HONEY,a-4,b+9,a+6,b+9,x+5,y-16,x-4,y-16)
    coat(img,x,y,turn,swing)
    # 近臂绕到母亲右手边的袄角，捏住后不再独立给手画路径。
    u,v,r,s = at(t,[
        (0,88,149,91,164),(7,88,149,91,164),(14,89,148,94,162),(18,89,148,93,161),
        (21,90,148,88,162),(24,90,148,82,161),(26,90,150,80,156),(28,90,150,78,148),
        (30,84,149,71,140),(34,84,148,0,0),(38,90,146,0,0),(42,91,145,0,0),
        (48,89,146,0,0),(54,88,147,0,0),(55,87,148,77,136),(56,89,149,78,137),
        (57,92,149,82,139),(58,93,149,81,142),(60,95,151,81,149),
        (62,94,149,82,158),(64,91,149,87,164),(68,91,147,94,162),
        (72,91,148,95,163),(77,90,149,93,164),(89,90,149,92,164)])
    hand = hem if TOUCH<=t<=RELEASE else (r,s)
    wrist = grasp(img,t,hand,(u,v))
    sleeve(img,(x-10,y-13),(u,v),wrist)
    (drift,) = at(t,[(0,0),(8,0),(14,-1),(17,0),(24,4),(28,1),(32,-1),(40,0),(50,0),
                    (58,-4),(62,-2),(68,-1),(74,1),(80,0)])
    head(img,a,b+3,tilt,yaw,look,lids,smile,True,drift)

SOLES = ((31,190),(56,187),(96,190),(118,188))


def frame(t):
    hem = at(t,HEM)
    layer = Image.new('P',SIZE)
    layer.putpalette(COLORS)
    child = layer.copy()
    mother(layer,t,hem)
    girl(child,t,hem)
    # 分开检查实际墨迹：不能碰到裙摆、不能脱颈、不能让手只在抓点附近擦过。
    silhouettes = [a.point([0]+[255]*255,mode='L') for a in (layer,child)]
    touch = ImageChops.darker(*silhouettes)
    box = touch.getbbox()
    if TOUCH<=t<=RELEASE+1:  # 放开拇指后一帧指肚仍在布面上。
        assert box and touch.getpixel(hem)==255, (t,box,hem)
        assert layer.getpixel(hem)==GOLD and child.getpixel(hem) in (SKIN,CREAM,SHADE), t
        x,y = hem
        assert x-7<=box[0]<box[2]<=x+5 and y-8<=box[1]<box[3]<=y+7, (t,box,hem)
    else:
        assert not box, (t,box)
    layer.paste(child,mask=silhouettes[1])
    for i,mask in enumerate(silhouettes):
        for x,y in SOLES[i*2:i*2+2]:
            assert mask.getpixel((x,y)) and not mask.getpixel((x,y+1)), (t,x,y)
        ImageDraw.floodfill(mask,SOLES[2*i],0)
        assert not mask.getbbox(), (t,i,mask.getbbox())
    x,y,r,b = layer.getbbox()
    assert min(x,y)>0 and r<SIZE[0] and b<SIZE[1], (t,layer.getbbox())
    return layer


def review(frames):
    # 只在检查副本上铺冷底，帧时按绝对时间取整，避免 GIF 的厘秒累积误差。
    for img in frames:
        img.putpalette(bytes.fromhex('243959')+COLORS[3:])
    durations = []
    for scale in (1,2):
        stamp = [round(t*100*scale/30) for t in TIMES+[90]]
        durations.extend(10*(b-a) for a,b in zip(stamp,stamp[1:]))
    frames[0].save(HERE/'tug-review.gif',save_all=True,append_images=frames[1:]+frames,
                   loop=0,duration=durations,optimize=False)
    keys = [0,5,12,15,16,18,21,26,31,35,39,47]
    board = Image.new('RGB',(1280,3*418),'#152439')
    draw = ImageDraw.Draw(board)
    for j,i in enumerate(keys):
        x,y = j%4*320,j//4*418
        board.paste(frames[i].resize((320,384),Image.Resampling.NEAREST),(x,y))
        draw.text((x+12,y+393), f'#{i:02d}    {3+TIMES[i]/30:.2f}s',fill='#ffe4aa',font_size=16)
    board.save(HERE/'tug-key.png',optimize=True)
    grasp = Image.new('RGB',(1280,780))
    draw = ImageDraw.Draw(grasp)
    for j,i in enumerate([14,15,16,17,21,24,26,28,30,31,32,33]):
        x,y = j%4*320,j//4*260
        grasp.paste(frames[i].crop((46,114,110,166)).resize((320,260),Image.Resampling.NEAREST),(x,y))
        draw.rectangle((x,y,x+110,y+20),fill='#152439')
        draw.text((x+6,y+1),f'#{i}   {3+TIMES[i]/30:.2f}s',fill='#ffe4aa',font_size=14)
    grasp.save(HERE/'tug-grip.png',optimize=True)


def main():
    assert TIMES[0]==0 and TIMES[-1]<90 and len(TIMES)<=48
    assert all(a<b for a,b in zip(TIMES,TIMES[1:]))
    frames = [frame(t) for t in TIMES]
    atlas = Image.new('P',(SIZE[0]*8,SIZE[1]*((len(frames)+7)//8)))
    atlas.putpalette(COLORS)
    exposure = []
    for i,(img,end) in enumerate(zip(frames,TIMES[1:]+[90],strict=True)):
        atlas.paste(img,((i%8)*SIZE[0],(i//8)*SIZE[1]))
        exposure.extend([i]*(end-TIMES[i]))
    assert len(exposure)==90 and set(exposure)==set(range(len(frames)))
    atlas.save(HERE/'tug.png',transparency=0,optimize=True)
    (HERE/'tug.js').write_text('module.exports = ['+','.join(map(str,exposure))+']\n',encoding='utf-8',newline='\n')
    print(f'{len(frames)} cells, {atlas.size}, {len(exposure)} frames; grip, outline and soles OK')
    if '--review' in argv:
        review(frames)


if __name__=='__main__':
    main()

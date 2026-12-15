from ink import Pen,blank,head,flower
from math import hypot


class Sole(Pen):
    # 只给提起的鞋画斜底。脚尖、外跟各留一小段平沿，裤口不动。
    def __init__(self,g,roll):
        super().__init__(g.im,g.x,g.y);self.roll=roll

    def pt(self,x,y):
        arm=x+22 if self.roll>0 else 11-x
        return super().pt(x,y-round(abs(self.roll)*max(0,min(33,arm))/33))


def foot(g,x,y,root,bend,near=True,v=1,roll=0):
    # Knee folds stay at the knee, not the midpoint of an airborne shoe.
    k=g.at(x,y);p,l=k.p,k.l
    hip=root-x;b=round(hip*.45)-bend
    p('#',hip-16,-107,hip+16,-107,b+19,-57,17,-31,14,-12,-14,-12,-18,-25,b-20,-55)
    p('J' if near else 'I',hip-15,-105,hip+14,-104,b+17,-58,14,-31,13,-16,-13,-16,-16,-28,b-18,-56)
    p('K' if near else 'J',hip-13,-100,hip+9,-94,b+13,-65,b+7,-54,b+12,-56,6,-32,-4,-38,0,-29,-13,-34,b-15,-54)
    p('L' if near else 'K',b-13,-62,b+1,-66,b-5,-60,b+4,-56,b-6,-57,-7,-42,b-13,-52)
    p('I',b-15,-47,-5,-39,10,-35,6,-29,-7,-30,-12,-33,-2,-32)
    l('L' if near else 'K',-13,-29,-7,-27,3,-27,9,-30);l('K',-13,-24,-8,-22,6,-22,12,-26)
    l('I',-15,-22,4,-20,14,-23,w=2)
    # 锁口、月白千层底、绣头。鞋头在侧面延长，背面收跟。
    j=k.at(0,0,1 if v else (1 if not near else -1));p,l=j.p,j.l
    if roll:j=Sole(k,roll);p,l=j.p,j.l
    toe=[-18,-26,-30,-15][v];heel=15
    p('#',-14,-20,13,-20,heel,-10,heel,-3,heel-3,-1,toe+3,-1,toe,-4,toe,-10,toe+5,-14,-15,-16)
    p('T',-13,-19,11,-19,13,-8,toe+2,-7,toe+4,-12,-12,-15)
    p('V' if near else 'T',-12,-17,7,-18,3,-13,9,-10,toe+3,-9,toe+7,-13,-11,-14)
    l('U',-13,-19,-6,-17,3,-17,11,-19);l('n',-11,-15,-5,-13,6,-13,11,-15)
    l('G',toe+2,-5,0,-6,13,-6,w=3);l('Q' if near else 'M',toe+2,-6,-5,-7,12,-7,w=2)
    l('W' if near else 'H',toe+3,-6,toe+10,-6);l('X',toe+3,-10,toe+8,-13,-13,-13)
    if near:
        k.l('B',b-16,-57,b-14,-50,-12,-40);k.l('L',b-9,-45,-2,-40,4,-39)
        k.l('K',b+7,-50,b+10,-47,b+7,-41);k.l('M',b-12,-62,b-7,-64)
        l('X',toe+9,-10,toe+17,-11,toe+24,-10);l('U',toe+4,-10,toe+7,-12)
    if v!=3:flower(j,toe+11,-12,True)


def jacket(g,style,v,lean=0,hem=0):
    a=style=='A';detail=style=='C';back=v==3;side=v==2
    j=g.at(0,0,[1,.96,.8,1][v]*(1.07 if a else 1))
    p,l=j.p,j.l;cx=lean;h=10 if a else 0
    p('#',cx-19,67+h,cx+18,67+h,cx+19,77+h,cx+37,86+h,cx+42,102+h,40,138,41,158,48+hem,218,35,222,-40,222,-49+hem,218,-42,164,cx-43,121,cx-41,94+h,cx-34,87+h,cx-19,79+h)
    p('R',cx-18,72+h,cx+17,72+h,cx+18,79+h,cx+36,88+h,cx+40,105,37,148,46+hem,217,20,220,-40,220,-47+hem,216,-40,155,cx-41,110,cx-38,93+h,cx-19,81+h)
    p('C',cx-29,86+h,cx+23,84+h,cx+36,93+h,26,143,34+hem,214,-45+hem,216,-39,159,cx-40,114,cx-36,96+h)
    p('E',cx-30,87+h,cx+8,85+h,cx+18,106,cx-3,124,-9,140,-32,141,cx-37,115,cx-36,94+h)
    p('F',cx-32,92+h,cx-22,87+h,cx-17,94+h,cx-20,119,cx-25,110,cx-30,106)
    p('D',cx+35,118,29,144,34,156,25,165,34,178,41,201,40,168,36,145)
    for y,c in [(213,'G'),(216,'Y')]:l(c,-44+hem,y,-22,y+2,18,y+2,42+hem,y)
    if back:
        p('R',cx-23,88,-25,118,-16,143,-26,131,-31,110)
        p('D',-21,170,-16,208,-19,199,-24,185,-29,176)
        l('F',cx,92,-1,126,0,149);l('R',cx+1,92,0,126,1,149)
    else:
        m=[0,-13,-36][v]
        for i in range(3):
            y=96+h+17*i;x=cx*(1-i*.3)+m-2*i
            if i==0:l('R',x,86+h,m-5,142,w=3);l('G',x-1,87+h,m-7,141)
            if not side:
                l('b',x-8,y+1,x+10,y+1,w=3);l('Y',x-8,y,x+8,y,w=2)
                j.e('y',x-6,y,2,2);j.e('Y',x+6,y,2,2);l('w',x-8,y-1,x-5,y-1);j.dot('w',x+5,y-1)
        # 交襟罩裙，单侧梅枝口袋。
        left=cx-30;right=cx+19
        if side:right-=20
        p('A',left-4,88+h,left+1,86+h,left+9,125,m-1,138,right-2,121,right,86+h,right+6,88+h,28 if not side else 8,162,38+hem if not side else 10+hem,214,0,217,-47+hem,215,-40,156)
        j2=j.at(-9 if side else 0,0,.79 if side else 1);p2,l2=j2.p,j2.l
        p2('m',-36,119,-17,139,-8,143,17,122,24,158,33+hem,212,2,215,-44+hem,213,-39,151)
        p2('o',-37,132,-22,139,0,146,9,189,20,208,-43+hem,212,-38,162)
        p2('e',-35,163,-28,164,-30,190,-36,206,-42+hem,209)
        p2('A',-5,166,-9,190,-3,205,-4,188,0,172,5,186,12,197,8,182,3,167)
        l('Y',left,88+h,left+7,126,m,141,right+2,123,right+3,90+h,w=2)
        l('y',left-2,92+h,left+3,120,left+5,127,m-3,141)
        for y in [207,212]:l2('Y',-44+hem,y,-11,y+2,30+hem,y)
        p2('A',-35,171,-10,171,-11,197,-16,201,-34,200)
        p2('m',-34,172,-11,172,-12,196,-16,199,-33,199)
        l2('Y',-34,175,-12,175);l2('y',-34,171,-11,171);l2('G',-34,175,-33,199,-16,199,-12,196)
        l2('n',-30,198,-24,189,-24,184,-18,177);l2('V',-24,189,-15,184,w=2);l2('U',-24,188,-30,184,w=2)
        flower(j2,-23,184);flower(j2,-17,184,True);flower(j2,-28,192,True)
        if detail:
            for i in range(5):
                x=-37+i*15+hem
                l2('G',x-4,208,x,204,x+5,208);l2('y',x,205,x+4,208)
            l2('G',12,167,20,179,20,188,26,206);l2('T',17,175,12,172);l2('U',20,182,25,178)
            flower(j2,17,179);flower(j2,23,193,True)
    if detail:
        if not back:
            j.l('F',cx-22,95,cx-15,113,cx-18,126)
            j.l('G',cx-27,93,cx-23,118,cx-20,127);j.l('o',cx-26,95,cx-21,116)
            j.p('e',-39,153,-34,135,-28,139,-32,140,-30,142,-36,142,-37,151)
            l2('Y',-39,169,-38,184,-40,197);l2('G',-36,202,-22,203,-12,201)
            l2('G',-11,193,-8,184,-8,172);l2('A',-30,166,-18,166,-10,168)
            l2('A',16,167,24,186,23,193);l2('e',6,185,9,198,17,204)
            l2('G',-1,169,2,182,6,189);l2('Y',-25,144,-8,148)
        else:
            l('F',cx-16,92,-15,105,-18,114);l('R',cx-18,86,-24,107,-20,139,w=2)
            p('R',13,139,28,126,30,104,25,111,24,125,13,129,24,129)
            p('R',-17,164,-5,195,-12,189,-9,202,-22,181);p('D',22,166,21,183,14,204,26,195,29,212,30,177)
            for i in range(5):
                x=-30+i*15+hem
                l('G',x-4,212,x,208,x+5,212);l('y',x,209,x+4,212)
            l('A',-10,105,-6,111,0,115,6,111,10,105);flower(j,0,110,True)
    # 玉绿丝绦，两端走不同延迟。
    p('n',-40,149,-19,151,17,151,40,148,42,162,19,164,-16,164,-41,162)
    l('V',-38,154,-14,156,15,156,39,153,w=7);l('U',-39,151,-20,153,15,153,39,150)
    l('X',-36,159,-8,160,9,159,37,156);l('u',-36,151,-24,152)
    x=[26,17,-3,-30][v];k=j.at(x,155);p,l=k.p,k.l
    p('n',-4,2,2,0,10+hem,23,15+hem,28,5+hem,27,0,14,-4,25,-14+hem,23,-8,13)
    p('V',0,4,3,8,8+hem,23,4+hem,20,0,11,-7,21,-11+hem,22)
    l('U',-2,5,-6,15,-11+hem,21);l('X',3,6,8+hem,22)
    for d in (-1,1):
        f=k.at(0,0,d);f.p('n',0,-1,8,-7,14,-6,15,-2,10,3,3,5,0,3)
        f.l('X',3,0,9,-5,12,-5,11,-1,7,1,w=2);f.l('U',7,-4,11,-5)
    k.e('T',0,0,4,5);k.e('X',0,-1,3,3);k.l('u',-1,-3,1,-3)
    k=j.at(cx,75+h);k.p('D',-21,-6,19,-7,20,6,8,14,-9,14,-22,7)
    k.p('R',-18,-4,15,-4,17,5,5,11,-10,10,-18,6);k.l('Y',-20,6,-8,12,6,12,19,5,w=2)
    k.l('Z',-17,2,-8,7,6,7,15,3)
    if not back:k.e('G',-10,8,3,3);k.e('y',-10,7,2,2)


def hanging(g):
    p,l=g.p,g.l
    p('b',-8,-6,7,-7,9,13,7,24,5,26,3,25,2,28,-2,28,-3,26,-6,26,-8,23,-9,18,-12,16,-10,6)
    p('t',-7,-3,6,-3,7,12,6,22,4,24,2,25,0,27,-6,24,-8,14,-10,15,-8,7)
    p('p',-7,1,1,3,4,16,2,24,-2,26,-6,23,-6,10,-8,12)
    l('r',-8,16,-5,10,-5,15,-4,24);l('s',0,14,-1,23,0,26);l('r',4,16,3,24)
    l('h',-6,7,-5,10);l('h',-3,14,-3,18);l('h',1,15,1,20);l('s',-4,11,3,12,6,11)


def segment(g,start,end,outer,inner,near,upper):
    x,y=start;dx=end[0]-x;dy=end[1]-y;length=hypot(dx,dy);c=dy/length;s=-dx/length
    def mark(k,*pts):
        xy=[]
        for a,b in zip(pts[::2],pts[1::2]):xy.extend((x+a*c-b*s,y+a*s+b*c))
        g.p(k,*xy)
    lo,mid,hi=('R','C','E') if near else ('D','R','C')
    r=outer;t=inner;h=length
    mark('#',-r,0,r,0,t,h,-t,h);g.e('#' if upper else lo,x,y,r,r)
    mark(lo,1-r,0,r-1,0,t-1,h,1-t,h);g.e(lo,x,y,r-1,r-1)
    mark(mid,2-r,0,6,0,t-6,h,2-t,h);g.e(mid,x-2,y-2,r-4,r-4)
    mark(hi,3-r,0,0,0,-6,h*.35,0,h*.24,-7,h*.58,1,h*.73,3-t,h*.8)
    mark(lo,7,h*.24,12,h*.15,10,h*.39,1,h*.54)
    mark('D',t-3,h*.68,2,h*.82,9,h*.86,t-2,h*.76)
    if not upper:
        g.e(mid,x-2,y-4,r-4,r-5)
        mark(lo,-12,-4,-4,1,7,-2,0,2,6,5,-5,4)
        mark('F' if near else 'C',-12,-1,-8,3,-2,5,-7,6,-12,4)
        mark('k' if near else 'j',-8,7,1,9,-6,13,1,12,-7,17,-10,15)
        mark('F' if near else 'C',-14,8,-12,11,-11,h*.58,-15,h*.71)
    if upper:
        mark('F' if near else 'C',-14,0,-9,7,-11,19,-12,15,-15,22)
        mark('j' if near else 'D',6,6,10,14,4,26,10,21,9,27,1,30)
        g.l('Z' if near else 'F',x-r+3,y-2,x-r+5,y-7,x-6,y-r+4,x,y-r+3,w=2)
        if near:
            g.l('Y',x-9,y+18,x-3,y+9,x-3,y+2,x+8,y-7);g.l('U',x-2,y+9,x+6,y+6,w=2)
            flower(g,x-3,y+4);flower(g,x+5,y-4,True)


def cuff(g,elbow,wrist,angle=None):
    x,y=wrist;u,v=elbow;h=hypot(x-u,y-v);c=(y-v)/h;s=(u-x)/h
    if angle:c,s=angle
    def pt(a,b):return (x+a*c-b*s,y+a*s+b*c)
    def mark(k,*xy):g.p(k,*(z for a,b in zip(xy[::2],xy[1::2]) for z in pt(a,b)))
    mark('#',-18,-19,16,-19,19,0,14,4,-13,4,-19,1)
    mark('J',-17,-18,15,-18,17,0,13,2,-13,2,-17,0)
    mark('I',5,-17,15,-18,17,0,9,1)
    mark('K',-16,-16,-7,-15,1,-14,-7,-12,-14,-4)
    for b in [-17,-2]:
        mark('G',-17,b-1,16,b-1,17,b+1,-17,b+2);g.l('y',*pt(-16,b),*pt(7,b));g.l('w',*pt(-14,b),*pt(-6,b))
    g.l('X',*pt(-11,-7),*pt(-2,-11),*pt(11,-10),w=2);g.l('U',*pt(1,-10),*pt(6,-6),*pt(9,-7))
    flower(g,*pt(-3,-9));flower(g,*pt(8,-11),True)


def sleeve(g,shoulder,elbow,wrist,near,pose=None):
    segment(g,shoulder,elbow,17,15,near,True)
    segment(g,elbow,wrist,15,17,near,False)
    dx=wrist[0]-elbow[0];dy=wrist[1]-elbow[1];h=hypot(dx,dy);c=dy/h;s=-dx/h
    for color,a,b in [('#',17,6),('J',16,5),('I',13,4)]:
        g.l(color,wrist[0]-(a-b)*c,wrist[1]-(a-b)*s,wrist[0]+(a-b)*c,wrist[1]+(a-b)*s,w=b*2)
    if pose:pose(g.at(*wrist))
    elif near:hanging(g.at(*wrist))
    else:
        f=g.at(*wrist);p,l=f.p,f.l
        p('b',-7,-5,6,-4,10,11,6,18,-4,22,-9,19,-11,11)
        p('s',-6,0,5,0,8,11,4,17,-4,20,-8,17,-9,11)
        p('t',-6,3,3,3,3,9,-2,13,-3,18,-8,16,-8,10)
        l('r',-6,18,-6,14,-1,10,4,10);l('r',-1,19,-2,15,3,12,7,12)
        l('h',-7,9,-7,12,-5,13);l('p',-4,8,-4,11);l('s',-2,6,4,9)

    cuff(g,elbow,(wrist[0]+s*3,wrist[1]-c*3))


def still(style='B',view=1,mood='微笑',tilt=0,width=960):
    im=blank(width);v=abs(view);side=v==2;a=style=='A';off=10*a
    g=Pen(im,620,160,-1 if view<0 else 1)
    x=[0,-10,-14,0][v];shoulder=32 if not side else 12
    foot(g,-19 if not side else -11,298,-17,1,False,v);foot(g,21 if not side else 8,304,16,3,True,v)
    def rest(d):sleeve(g,(d*shoulder,101+off),(d*(45 if not side else 15),149+off),(d*(48 if not side else 19)-5,196+off-3*(d<0)),d==1)
    if v==1:rest(-1)
    jacket(g,style,v,x//3)
    if v in (0,3):rest(-1)
    rest(1)
    head(g.at(x,0),style,view,mood,tilt)
    return im

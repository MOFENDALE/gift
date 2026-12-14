"""沈阿婆 · 单位是原画像素。每行跨度含末端，. 留底。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
C = dict(zip('DHijklmWpsrabx', '301e32 292035 524360 756782 a196a1 d8c9bc f9e4bf fff0c9 ffca85 e58a61 c25748 873943 ef7558 ffac70'.split()))
C.update(zip('1234567890ABC', '471e36 73203a 9f273e c93941 eb5742 ff8949 5b303e 8e483c b6653b df9047 f3b554 ffd27d 702338'.split()))
C.update(zip('tuvwqnoz', '193241 205052 34827a 73c6a3 343049 494365 656182 9c867d'.split()))
C = {k:bytes.fromhex(v)+(b'\xff') for k,v in C.items()}
C = {k:tuple(v) for k,v in C.items()}


class Grid:
    def __init__(self, im, x=0, y=0):
        self.im,self.x,self.y = im,x,y

    def at(self,x,y):
        return Grid(self.im,self.x+x,self.y+y)

    def row(self,y,*runs):
        for a,b,k in runs:
            self.im.paste(C[k], (self.x+a,self.y+y,self.x+b+1,self.y+y+1))

    def box(self,x,y,w,h,k):
        self.im.paste(C[k], (self.x+x,self.y+y,self.x+x+w,self.y+y+h))

    def stamp(self,x,y,art):
        for i,line in enumerate(art.split('/')):
            for j,k in enumerate(line):
                if k!='.': self.im.putpixel((self.x+x+j,self.y+y+i),C[k])

    def bands(self,y,rows):
        for h,l,r,k in rows:
            self.box(l,y,r-l+1,h,k)
            y+=h


def plum(g,x,y):
    g.stamp(x,y,'..22./.2562./2255242/45WAB62/.35252/.22.2')


# Three-quarter portraits: look first; only after the blink does the cheek press on the eyelid.
def welcome(g,mood,dip):
    g.stamp(-18,10,'...jjjikkkkkijji/..kjjiiissssssiiij/..iijssxxxxxxxxssaa/..issxxppppppppxxxss/.asxxpppppppppppppxxx')
    g.stamp(-14,15,'xxxxxxx.....x/.......xxxxx')
    g.stamp(-9,3,'..mmmllllllkk/....lmmmmlllkklk/......kllmmllllkkkk/...ij...kkkllllkkkkl/....jjkk....kkkkllllk/.....ijjkkk....jjkkkll/.......ijjjkkkk.....kkk/.........iijjjkkkk/............iijjjkkkk')
    g.stamp(8,15,'iijjjkkkii/.ijiiijjjj/.iijjiiiii/..Hijjii/.sHiijji/.sHiHijj/.srHHHi/..sHHH')
    g.stamp(5,23,'..xxs/..pxs/..xxs/..xxs/.pxxs/.pxxs/.xxss/..xsr')
    b=g.at(0,21+dip)
    tender=mood in ('call','glad','soft','joy')
    if tender:
        b.stamp(-18,-4,'..jkkk/.jllljj/jji..ki')
        b.stamp(-6,-4,'...kkllkj/..kllkkjji/.iji....ji')
    elif mood=='low':
        b.stamp(-18,-4,'..kkkj/.klkkji/ji...i')
        b.stamp(-6,-4,'....kkkjj/..jkllkkij/.jj.....i')
    else:
        y=-5-int(mood=='hear')
        b.stamp(-18,y,'..jkkj/.klllkj/jii..ji')
        b.stamp(-6,y,'...jkkkj/..klllkki/.ji....ij')
    if mood=='blink':
        lids=('......s/.arsssra/..iDDDai/...xxx','......s/.asssssr..s/..iDDDDiia/..xxxxxx')
    elif mood=='joy':
        lids=('..arra/.aDDDDa/ii...ii/..xxxs','...arra/..iDDDDi/.Di....iaa/.xxxxxxx..s')
    elif mood in ('glad','soft'):
        lids=('..ssssa/.iDDDDia/aHWHWla/.sDHsxx/..sxx','...rsssa/..iDDDDiaa/.iHWHWmsa/.xDDqsxx/...xxxx')
    elif mood in ('low','call'):
        lids=('..xssx/.iaarra/.iDDDDia/aHWHWmx/.iHHaxx/..ssx','...xssxs/..arrraaa/.iDDDDDiaa/aDWHHWmssr/.xDHHaxx/..ssxx')
    else:
        lids=('..sssr/.iDDDDi/aDWHWma/.DHqWmx/.xiasxs/..ssx','...sssxa/..iDDDDia/.iDWHHWmar/.sDHqqWlsr/..xiasxs/...ssx')
    for x,eye in zip((-18,-7),lids):b.stamp(x,0,eye)
    b.stamp(2,2,'...s/.sr/..xs/.s..s')
    y=4 if tender else 5
    b.stamp(-17,y,'..xxx/.xbbxx/..xxx' if not tender else '.xxxx/xbbbx/..xx')
    b.stamp(-4,y,'..xxxxxx/.xxbbbxxx/..xxxxxx' if not tender else '.xxxxxxx/xxbbbbbxx/.xbbbbxx/..xxxx')
    b.stamp(-13,4,'..x/.Wpx/WWpxs/.sxra/..sx')
    b.stamp(-6,8,'s/.s/..x/..s');b.stamp(3,8,'.a')
    lips={'rest':'.........a/.raaaaraa/...xxxs','hear':'...aaa/..a11a/..axxs/...xs',
          'low':'........a/..raaaaa/...xxs','blink':'.......aa/.raaaaa/...xxxs',
          'glad':'a.......aa/.a11111aa/..rxbbr/...xxs',
          'call':'a.......aa/.aWWWWWWa/..11111a/..rbbbr/...xxs',
          'joy':'a.......aa/.aWWWWWWa/..11111a/..rbbbr/...xxs',
          'soft':'a.......aa/.a1111aa/..rxxxs/...xs'}
    b.stamp(-14,10,lips[mood]);b.stamp(-11,15,'Wpxx')


def head(g,view='left',extra=0,mood='rest',dip=0):
    front,back,side = view=='front',view=='back',view=='side'
    e=extra
    # Chignon. The pin passes behind the flower, not through the temple.
    b = g.at(0 if back else (7 if front else 16)+e,0)
    b.bands(0,[(1,-4,4,'H'),(1,-6,6,'H'),(2,-8,8,'H'),(7,-9,9,'H'),(2,-8,8,'H'),(1,-6,6,'H')])
    b.stamp(-8,1,'....kklllkkji/..klmWWllkkjjji/.klmlkkjjjkkjjii/klmkjjiijjjkkjji/klljjiHHiiijjjii/lkjiiHHiijijjiiH/kjiiHHijjjijiiHH/jiHHiijjjijiiHHH/iiHiijjijiiiHHHH')
    g = g.at(0,3)
    # Crown, silver forelock and cheek. Extra rows and columns on the model sheet only.
    widths = [6,10,13,15,16,17,18,19,20,20,21,21,21]+[22]*(10+e)+[21,21,21,20,20,19,18,17,16,14,12,10,8,6]
    for y,w in enumerate(widths):
        w+=e
        g.row(y,(-w,w,'H'))
        if y:
            g.row(y,(-w+2,w-2,'i'),(-w+2,w//2,'j'))
        if 1<y<21+e:
            g.row(y,(-w+1,-w+2,'l'),(-w+3,w-4,'k'))
    if not back:
        f = g.at(0 if front else (-6 if side else -4),0)
        for y in range(11,41+2*e):
            d=40+2*e-y
            w=([4,7,9,11,13,14,15,16,16,17,17,17][d] if d<12 else 17)+e
            l=-w
            if not front: l+=2 if side else 1
            if y<20+e: w-=max(0,19+e-y)//2
            f.row(y,(l,w,'D'),(l+1,w-1,'r'),(l+1,w-3,'s'))
            if d>1: f.row(y,(l+1,w-5,'p'))
            if d>5: f.row(y,(l+1,l+1,'W'))
        if side:f.stamp(-17,24,'..Dpp/.DWpp/DWWpps/DWppps/.raass')
    for flip in (1,-1):
        if not front and not back and flip<0: continue
        for y in range(2,22+e):
            w=widths[y]+e
            c=0 if front or back else (-12 if side else -8)
            t=max(0,y-8)*2+y//4
            a=min(w-2,c*flip+t)
            z=w-1
            if back: a=0
            if a>=z: continue
            def strand(i,j,k):
                if i<j: g.row(y,(i if flip>0 else 1-j,j-1 if flip>0 else -i,k))
            strand(a,z,'i'); strand(a+1,z-1,'j')
            if y<17: strand(a+2,z-2,'k')
            if y<10: strand(a+2,z-3,'l')
            if not back and 7<y<17: strand(a+1,min(z,a+3),'k')
            if 2<=y<=5: strand(a+2,min(a+8,z-2),'m')
    if back:
        g.stamp(-14,9,'..kkk.......jjjj......kkll/...jjkk.....jjjj....kklll/....jjjk.....ii....kkll/......jjjk...ii...kkl/........jjj..ii..kk')
        g.stamp(-10,18,'kk.....jj.......kkjj/jkkk....jj....kkkji/.jjkkk...jj..kkjji/...jjjkk...kkkji/.....ijjkkkjii/.......iiiii')
        g.stamp(-8,26,'jii...........jji/.jii..........iji/..ijjii......iji/....iijjjjjjjii/......iiiiiii');g.box(-6,35,13,5,'r');g.box(-6,36,13,2,'s')
    elif not front:
        g.stamp(-17-e,4,'..lmWWWmlk/.lWWmllkj/lmllkkjj/.kkjjii/..jiij/..ii')
        for y in range(9,22+e):
            a = max(-20-e,(-12 if side else -8)-(y-8)*2)
            if a<=-20-e: break
            g.row(y,(-19-e,a,'j'),(a-1,a,'i'))
        g.stamp(-21-e,11,'..lmmllj/.mmlkj/.mljj/.lji/ljj/ki/i')
        g.stamp(-5,5,'mmmlllkkkkk/.llllkkkjjj/...kkjjji/....jji/.....ii')
        g.stamp(4,10,'...kkklkkk/....jjjjkk/kk....iiij/jjkk......ii/jjjkkkjj....ii/.iijjjkkkj....i/...iijjjjkkk/......iiijjjkk')
        if side:
            g.bands(14,[(3,-4,16,'j'),(3,-2,17,'i'),(10,1,15,'i'),(4,2,11,'H')]);g.stamp(-3,14,'kkkkkkjjiii/..jjjjkkkkkkjj/....ijjjjjjkkkj/.......iiijjjjj')
        else:
            g.bands(16+e,[(2,9+e,15+e,'j'),(2,10+e,17+e,'i'),(4,11+e,17+e,'H'),(4,12+e,16+e,'H')])
    else:
        g.stamp(-6,7,'kkjjjjjjjjj/.jiiijjiiij/..iiaaaiii/....sss')
    # Pinned blossom, earring, laugh lines.
    if not back:
        for s in ((-1,1) if front else (1,)):
            ex = (16+e)*s-(12 if side else (3 if not front else (5 if s<0 else 0)))
            g.stamp(ex,21+e,'..HDDH/.DxxpsD/.spWWpsD/.psrasrD/.pspxrrD/.spssrD/..ssrD/...AD/...WD/..tvt/..vwv/..vvu/...u')
    h=g.at(16+e if not front else -15-e,8)
    if back: h=g.at(14,8)
    if front:h.stamp(-9,-5,'DtvD/vwvt/uvAD/.DBD/..DBD/...DBD/....DBD/.....DBD/......DBD')
    else:h.stamp(-3,-6,'........DtvD/........vwvt/.......DAvuD/......DBD.D/.....DBD/....DBD/...DBD/..DBD/.DBD/DBD')
    plum(h,-6,0);plum(h,-1,2);h.stamp(4,5,'..A/.BWA/..A')
    if back:return
    if not side and not front:
        g.stamp(-9,5,'jii..kkkll/.ijji..kkk/..iijj..kk')
        g.stamp(9,18,'jji/.ji/.Hji/..Hi/..Hi/..Hi/..H/..H/.i')
        welcome(g,mood,dip)
        return
    if front:
        f=g.at(0,0)
    y=22+e+dip
    smile=mood in ('glad','call','joy','soft')
    for s in ((1,) if side else (-1,1)):
        x = (-12 if side else (-8-e//2 if s<0 else 7+e//2) if front else (-15-e//2 if s<0 else -3+e//2))
        b=g.at(x-4,y)
        if s<0 and not front:b=g.at(x-3,y)
        b.stamp(0,-5-(mood in ('hear','call')),'..iijii/.ijlllji/..kkkk' if s>0 else '.iijji/iilllji/.kkkki')
        if mood in ('blink','joy'): b.stamp(0,1,'..aaaar/.aDDDDDa/Di....i' if smile else 'a.....aa/.DDDDDD/.rsrrrs')
        elif smile and mood!='call': b.stamp(0,0,'..aaaaa/.iDDDDDa/DHWDDmrai/.abbbba')
        else:
            b.stamp(0,0,'..aaa..a/.iDDDDai/aWmWWmsDa/aWmmWpsr/.srrrss')
            b.stamp(2 if front else 1,1+(mood in ('low','call')),'DHD/WHH/HHH')
        if s>0:b.stamp(7,1,'.aa/as/.rs/..r/rs')
        b.stamp(1,5,'rssssrr/.xbbbbx/..xbxx')
    nose = 0 if front else (-16 if side else -10)
    if not side:g.stamp(nose-2,y+4,'..s/.Wps/.psrr/..ra')
    if not side: g.stamp(nose+9,y+8,'r...a')
    g.stamp(nose+5,y+8,'r/.r/.ss/..r')
    mouth={'rest':'a.....aa/.aaaaaa/..sxxs','hear':'..aaa/.a11a/.axxra/..ss','blink':'a......a/.aaaaaa','low':'......aa/..aaaa','glad':'a......aa/.a11111a/..rbbba/...ss','call':'a.......aa/.aWWWWWWa/..111111/..abbbbr/...rrrs','joy':'a.......aa/.aWWWWWWa/..111111/..abbbbr/...rrrs','soft':'a......aa/.a1111aa/..sbbbs'}[mood]
    g.stamp(nose-(1 if side else 4),y+10,mouth)
    g.stamp(nose-(0 if side else 2),y+15,'sWpps')


def sprig(g,x,y):
    g.stamp(x,y,'...B/..BWA./...A..uv/...0.vv/Av.00/BWA0/.A0..A/..0.BWA/..00.A/.0.uv/.0')


def leg(g,x,y,hip,view,near=True,bend=0):
    # Each stance changes the widths of the cloth, not the shoe's size.
    height=y-100
    for k in range(height-5):
        a=hip+(x-hip)*(k+2)//(height-4)
        a-=max(0,bend*(16-abs(18-k))//16)
        w=9 if k<14 else 8 if k<height-10 else 7
        if k in (18,19,20,25): w+=1
        if bend and k in (14,15,16,17): a-=1
        b=g.at(a,100+k)
        b.row(0,(-w,w,'H'),(1-w,w-2,'q'),(2-w,1,'n'),(1-w,2-w,'o' if near else 'i'))
        if k in (15,16,17,18): b.row(0,(12-k,15-k,'q'))
        if k in (20,21,22): b.row(0,(k-25,k-22,'o'))
        if k in (23,24): b.row(0,(k-25,k-21,'H'))
        if not near and k<30:b.row(0,(0,6,'q'))
        if k<13:b.row(0,(k//3-3,k//3-2,'q'))
        if height-17<=k<height-11:b.row(0,(k-height+10,k-height+14,'q'))
        if height-21<k<height-16 and near:b.row(0,(-4,-3,'o'))
        if k==height-12:b.row(0,(-7,5,'H'),(-5,-1,'i'))
        if k==height-11:b.row(0,(-7,5,'q'))
        if k==height-9:b.row(0,(-7,6,'i'))
    if view=='back':
        g.stamp(x-8,y-8,'.HHHHHHHHHHHHHH/.DuuuuuuuuuuutD/DvuuuuttuuuuuttD/DuuuutttttuuttuD/DttuuvvvvvuuttD/DAAAAAAAAAAAAAD/D7777777777777D/.DDDDDDDDDDDDD')
    elif view=='front':
        g.stamp(x-8,y-10,'..HHHHHHHHHHHH/..DuuuuuuuuutD/.DvvuuuuAuuuttD/.DvuuttBWBuuttD/DvvuuuuvAuvvuttD/DvuuuuuuvuuutttD/DwwvvuuttttttttD/DAAAABBBBBBAAA0D/D77788888888777D/.DDDDDDDDDDDDDD')
    elif near:
        g.stamp(x-14,y-10,'......HHHHHHHHHHHHHHH/......DuvuuuuuuuttutD/.....DvuuvvvvvvuutttD/....DuuuuuuuuuuuttttD/..DDvvAuuuuttuuuuvvtD/.DvwwBWBttttvvvvuuutD/DvvuvvAvvvvuuuutttttD/DAABBBBAAAAAAAAAA008D/D7888888888877777777D/.DDDDDDDDDDDDDDDDDDD')
    else:
        g.stamp(x-14,y-10,'......HHHHHHHHHHHHHH/......DutttttuuttutD/.....DuuvuuuuuuutttD/....DuuuuuuuuuuttttD/..DDuvAuuuttuuuututD/.DvvvBWBttttuuuutttD/DvuuvvAvvvvuuutttttD/D0AABAAAAA000008888D/D788888887777777777D/.DDDDDDDDDDDDDDDDDD')


def apron(g,view,e=0):
    side,front,back = view=='side',view=='front',view=='back'
    c=-13 if side else 0 if front or back else -6
    for k in range(36+2*e,110):
        w= (12 if k<42+2*e else 16 if k<46+2*e else 19 if k<57 else 20 if k<85 else 21 if k<94 else 22 if k<101 else 23)
        if side:w-=3
        l=-w-int(not front and not back and 60<k<97)*2
        r=w
        g.row(k,(l,r,'D'),(l+1,r-1,'1'),(l+1,r-4,'3'),(l+2,1,'4'),(l+1,l+2,'6'))
        if 37+2*e<=k<47+2*e:g.row(k,(-11,11,'1'),(-10,8,'2'))
        if k>=102:g.row(k,(l+1,r-1,'2'),(l+3,2,'3'))
        if k==108:g.row(k,(l+2,r-2,'0'))
        if 45+2*e<=k<78:
            if back:
                t=13-(k-45-2*e)*26//(33-2*e)
                for a in (t,-t):g.row(k,(a-2,a+2,'7'),(a-1,a+1,'9'),(a-1,a-1,'0'))
            else:
                j=k-45-2*e
                d=32-2*e
                a=max(l+1,c-13-j//5);b=c+14+j//5
                inset=[11,10,9,8,6,4,2,0][min(7,max(0,j-d+20)//2)]
                if inset:
                    g.row(k,(c-1,c,'2'),(c+1,c+1,'0'))
                if 4<=j<=10 and not side:g.row(k,(c-8,c-7+(j-4)//2,'5'))
                for i in range(a,b+1):
                    if -inset<=i-c<inset:continue
                    p=abs(i-c)
                    color='7' if i==b or i==a or p==inset else 'A' if (inset and p==inset+1) or i==a+1 else '8' if i>b-4 else '0' if i<c-2 else '9'
                    g.row(k,(i,i,color))
        if k>=82 and not back:
            a=max(l,c-18-(k-82)//5);b=c+18+(k-82)//6
            g.row(k,(a,b,'7'),(a+1,b-2,'8'),(a+2,b-5,'9'),(a+1,a+2,'A'),(a+3,c-2,'0'))
            if k>85: g.row(k,(c+3,c+4+(k-85)//6,'8'),(c-5,c-3,'9'))
            if k>103:g.row(k,(a,b,{104:'0',105:'9',106:'A',107:'8',108:'7',109:'D'}[k]))
    if not side and not back:
        g.stamp(c-4,85,'...88/...88...0/..998...0/..998...00/..998....0/..998....0/.0998/..998/..998/..998/..998/.0998/.09988/.09988/.09988/.09988/.09988/.09988')
        g.box(c-14,87,12,14,'8');g.box(c-13,88,10,12,'9');g.box(c-14,88,12,1,'A');sprig(g,c-12,89)
    if not back:
        g.stamp(c-9,40+2*e,'11111111111111111111/12222222222222222221/.111222222222222211/.0A1111111111111A1/..11AAA22222AAA11/...1111AAAAA1111/......111111')
        if not side:
            # The collar catches the jaw shadow before the shoulder seam.
            g.stamp(c-10,39+2*e,'..11111rrrrrrr11111/...111rrssssrr1111/....1rrssxxssr111/.....1rrrrrr1111/......11222111/........1111')
            g.stamp(c+1,38+2*e,'.......21/......221/.....211/....211A/...211A1/..211A1/.211A1/111A11/AA111/1111')
        g.stamp(c-7,67,'..8899/....8899.....8/......8899..88/.......899988/..000...998/....00...8/.....00')
        if not side:
            for k in (50+2*e,58+2*e):g.stamp(c-3,k,'...A/B0AWAA0B/..008')
    g.box(-19 if not side else -17,77,39 if not side else 35,6,'H')
    g.box(-19 if not side else -17,78,39 if not side else 35,4,'u');g.box(-18 if not side else -16,78,35 if not side else 32,1,'w')
    if not back:
        g.stamp(c+1,77,'...ttt/..tvwwt...ttt/.tuwvuvtttwwt/tuuvutwvvvuut/..tuutuvuut/.tvut.tvt/.vutt.tvu/tvt...tvu/tt....tvu/......tuvt/......tuvt/.......tvt/.......tuut/.......tttt')
    else:g.stamp(-8,82,'..233.......223/.233...5....1223/.23....5....1223/123...5.....1223/13....5......1223/3....5.......1223/3....5.......1223/....5.........122/....5.........122/...............12')


# Thumb and finger grouping painted for each palm position; wrist is (0,0).
HANDS={
 'down':(-6,-1,'..arrssssa/.asxxpppxsa/.axppWpppxa/axppppppxxa/aspxsxxxpsa/asrxpxppxsa/.aaspxspxsa/...rspsxsa/...assssa/....rara/.....aa'),
 'loose':(-7,-1,'..arssxxxa/.asxppppxxa/.axpppppsxa/apWpxpxpssa/axpxpsxssa/asrspxsaa/.aaxsxsa/...asra/...aaa'),
}


def hand(g,x,y,name):
    a,b,art=HANDS[name];g.stamp(x+a,y+b,art)


def sleeve(g,x,y,sign,near=True,back=False):
    for k in range(0,45):
        a=x+sign*(min(k,15)//4+max(0,k-26)//6)
        w=[3,5,6,7,7,8][min(k,5)]
        if k in (18,19,26,27):w=9
        if k>=31:w=9
        b=g.at(a,k+y)
        b.row(0,(-w,w,'D'),(1-w,w-1,'2'),(1-w,w-4,'3'))
        if k<31:
            b.row(0,(1-w,-1,'4'),(2-w,3-w,'5'))
            if k in (1,2,3,4,5):b.row(0,(1-w,0,'6'))
            if 16<k<21:b.row(0,(k-22,k-20,'5'))
            if 21<k<25:b.row(0,(20-k,25-k,'2'))
        else:
            b.row(0,(1-w,w-1,'i'),(3,w-1,'q'),(1-w,2-w,'j'))
            if k in (32,42):b.row(0,(1-w,w-1,'A'))
            if k in (31,43,44):b.row(0,(1-w,w-1,'1'))
    sprig(g,x-4+sign*2,y+5)
    g.stamp(x+sign*5-5,y+34,'.A.....v..A/BWB...v..BW/..A..B.A/..v.AWA.v/...v.A.v/....0')
    hand(g,x+sign*6,y+45,'down' if near else 'loose')
    g.stamp(x+sign*6-7,y+43,'11qqq1111qqq111/.HH111111111HH/..H........H')


def stand(view='left',e=0,mood='rest'):
    im=Image.new('RGBA',(112,162));g=Grid(im,56,4)
    flat=view in ('front','back'); side=view=='side'
    leg(g,-10 if flat else -5,152 if flat else 149,-9,view,False)
    leg(g,10 if flat else (5 if side else 12),152,9,view)
    if not flat and not side:sleeve(g,-15,46+e,-1,False)
    apron(g,view,e)
    if flat:sleeve(g,-19,45+e,-1)
    sleeve(g,19 if flat else (-1 if side else 14),45+e,0 if side else 1)
    head(g.at(0 if flat else (-6 if side else -4),0),view,e,mood)
    return im.crop(im.getbbox())


def text(im,x,y,s,size,color='#492039',bold=False):
    d=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size)
    d.text((x,y),s,fill=color,font=font,anchor='mm')


def paste(im,src,x,y,scale):
    img=src.resize((src.width*scale,src.height*scale),Image.Resampling.NEAREST)
    im.paste(img,(x-img.width//2,y-img.height),img)


def board():
    im=Image.new('RGB',(1728,1152),'#f9eed5')
    im.paste('#462036',(0,0,1728,122));im.paste('#edaa58',(0,118,1728,122))
    text(im,252,58,'沈阿婆    /    等你回家',40,'#fff0c9',True)
    text(im,1450,61,'平安镇   ·   人物原画     02   /   冬',25,'#ffca85')
    im.paste('#ede1c4',(304,146,580,720));im.paste('#b3927c',(862,160,864,720))
    for i,name in enumerate(('A     3.0','B     3.5   ·   采用','C     4.0','正面','左侧','背面')):
        x=160+i*282
        v=stand(('front','front','front','left','side','back')[i],(3,0,-2,0,0,0)[i]); assert v.height==152
        if i==3:name='左前   ·   入镜'
        text(im,x,189,name,25,'#9f273e' if i==1 else '#492039',i==1)
        im.paste('#c5a287',(x-116,688,x+116,690));paste(im,v,x,688,3)
    im.paste('#ead8b8',(0,745,1728,1152))
    for i,(m,s) in enumerate(zip(('rest','hear','blink','low','glad','call','joy'),('等候','闻声','瞬目','看低','认出','进来呀','笑弯眼'))):
        a=Image.new('RGBA',(80,60));head(Grid(a,36,0),mood=m,dip=1 if i>=3 else 0)
        x=144+i*240;paste(im,a.crop(a.getbbox()),x,984,4);text(im,x,1026,s,23)
    text(im,864,1105,'同高 152 px     /     梅簪银髻    ·    碧玉坠    ·    榴红绣袄    ·    赭布围裙    ·    青结    ·    如意鞋',23)
    im.save(HERE/'board.png');stand().save(HERE/'stand.png')


if __name__=='__main__':board()

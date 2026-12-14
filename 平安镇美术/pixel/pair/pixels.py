"""Indexed pixel runs. Each stop in a row is the first column of the next ink."""
from PIL import Image

SWATCH = {
    '#':'301e32', 'h':'292035', 'v':'42304b', 'l':'684560', 'm':'aa666c',
    'u':'506092', 'i':'82adcc', 'D':'933f48', 'a':'c75b4b', 's':'e58a61',
    'p':'ffca85', 'b':'ffac70', 'o':'ffe0a1', 'w':'fff0c9', 'z':'ff9777',
    'd':'721e3b', 'r':'af2435', 'R':'df3932', 'f':'ff6332', 't':'ff9542',
    'g':'e39741', 'y':'ffcb58', 'Y':'ffed94', 'B':'103242', 'n':'144859',
    'e':'106564', 'j':'21897a', 'k':'50b593', 'c':'a1dfb2', 'P':'27314a',
    'E':'31536d', 'q':'62405a', 'Q':'915063', 'N':'be7c67', 'F':'e9aa76'
}
INK = {c:i for i,c in enumerate(SWATCH, 1)}


def page(w=480,h=270):
    im = Image.new('P',(w,h))
    im.putpalette(bytes.fromhex('000000'+''.join(SWATCH.values())))
    im.info['transparency'] = 0
    return im


def rows(keys):
    for a,b in zip(keys,keys[1:]):
        span = b[0]-a[0]
        assert len(a)==len(b) and span>0, (a,b)
        for t in range(span):
            yield a[0]+t, [x+((y-x)*t+span//2)//span for x,y in zip(a[1:],b[1:])]
    yield keys[-1][0], keys[-1][1:]


class Pen:
    def __init__(self, im, x, y, towards=1):
        self.im,self.x,self.y,self.d = im,x,y,towards

    def at(self,x,y,d=1):
        return Pen(self.im,self.x+x*self.d,self.y+y,self.d*d)

    def stamp(self,x,y,*pattern):
        for dy,line in enumerate(pattern):
            for dx,ink in enumerate(line):
                if ink!='.':
                    self.im.putpixel((self.x+(x+dx)*self.d,self.y+y+dy),INK[ink])

    def run(self,c,y,left,end):
        if left>=end: return
        x = self.x+(left if self.d==1 else 1-end)
        y += self.y
        self.im.paste(INK[c],(x,y,x+end-left,y+1))

    def fill(self,colors,*keys,edge=None):
        lines = list(rows(keys))
        if edge:
            for y,x in lines:
                self.run(edge,y,x[0]-1,x[-1]+1)
                self.run(edge,y-1,x[0],x[-1])
                self.run(edge,y+1,x[0],x[-1])
        for y,x in lines:
            assert len(colors)==len(x)-1
            for c,l,r in zip(colors,x,x[1:]):
                if c!='.': self.run(c,y,l,r)


plum = ('.Rf.y.', 'tYfRRf', '.RywR.', 'RfYRft', '.r.Rr.')
bead = ('.y.', 'wcj', '.j.')


def coil(p,r):
    p.fill('vhvl',(-r,-2,1,2,3,4),(2-r,2-r,3-r,0,3,r-1),
           (0,-r,1-r,-1,3,r+1),(r-3,1-r,3-r,2,4,r),(r-1,4-r,5-r,3,4,5),edge='#')
    p.stamp(1-r,-3,'..iui','.uu','u','u')
    p.stamp(1,1-r,'.lmml','ll..lm','.....lg')
    p.stamp(-3,1,'....vll','..vll','.vv','v')


def eye(p,x,y,kid,mood,far=False):
    e=p.at(x,y)
    if mood=='blink':
        e.stamp(-3,0,'v....v','.####.','..bb..')
    elif mood=='laugh':
        e.stamp(-3,-1,'..###.','v#...#','h....v')
    elif mood in ('down','answer'):
        if far: e.stamp(-2,0,'h##v','ww##','owaq','..b.')
        else: e.stamp(-4,0,'vlhhhhh','..ww#w##','..ww###h','...oQag')
    elif far:
        e.stamp(-2,-2,'.hhv','h###','w#w#','w###','wQag','.ob.')
    elif kid:
        e.stamp(-4,-3,'...vhhh.','..#####v','hhww#w##','.hww####','.oww#h##','.oowvQag','..obpyb.')
    else:
        e.stamp(-4,-2,'..vhhhh.','hh######','.hww#w##','.oww####','..owvQag','...sbo..')
    if mood in ('up','wait'):
        if far: e.stamp(-2,-2,'h###','w#w#','w###','wQag','obbo')
        else: e.stamp(-3,-3,'..vhhh.','vhw#w##','wwh####','wwvQag.','owoooo.','obpppo.')
    if mood=='follow' and not far: e.stamp(0,0,'#w##','####','vQag')
    by = -7 if kid else -6
    if mood in ('up','oh'): by -= 1
    if mood in ('down','answer'): by += 1
    e.stamp(-3,by,'..vvv.','.v...l' if kid else 'vh...v')
    e.stamp(-5,5 if kid else 4,'.bbzzbb','bzzzzb.','bsbbb..')


def face(p,kid=False,style='B',view='turn',mood='soft'):
    """Origin: ears at eye line. 'left' and 'away' are reverse glances."""
    left=view in ('left','away','halfL')
    half=view in ('half','halfL')
    dip=view=='incline'
    turn={'narrow':1,'nose':2}.get(view,0)
    if left: p=p.at(0,0,-1)
    front=view=='front'
    profile=view in ('side','away')
    back=view=='back'
    delta = ({'A':3,'B':0,'C':-2} if kid else {'A':4,'B':0,'C':-3})[style]
    w=(17 if kid else 21)+delta
    top=-(20 if kid else 28)-delta
    chin=(12 if kid else 16)+delta
    if kid:
        for sign in (-1,1):
            if profile and sign>0: continue
            ex=sign*(w-5)-(4 if profile else 0)
            coil(p.at(ex,top+3),6)
            if sign<0 or front or back or half:
                p.at(ex,top+5,-sign).stamp(-12,1,'..#rrRffrr#','.#RRffrrd#','##ddrr#rd#','...##rRf#','..#rRfr#','.#Rrrd#','.#dd#')
    else:
        coil(p.at(0 if front or back else -w+5-(2 if profile else turn),top+5-2*int(dip)),9)
    p.fill('uvhvl', (top, -4,-4,-2,1,4,5), (top+1,-8,-7,-5,2,8,9),
        (top+4,5-w,6-w,9-w,2,w-8,w-4), (top+8,2-w,3-w,6-w,3,w-5,w-1),
        (top+13,-w,1-w,3-w,6,w-3,w+1),(-3,-w,1-w,4-w,7,w-3,w+1),
        (4,2-w,3-w,7-w,6,w-3,w-1),(chin-3,7-w,8-w,10-w,2,w-7,w-6),
        (chin-1,10-w,11-w,12-w,1,w-10,w-9),edge='#')
    p.stamp(4-w,top+3,'....iiu','..iuvv','.u','u','u')
    p.stamp(1,top+1,'..llllm','.....llmmm','..l.....llmg','lll.....l..lm')
    p.stamp(5-w,top+7,'.....lll.ll','..llvv..l','.lv...ll','lv..vl','.vvl')
    shine=p.at(1-w,top+7)
    shine.stamp(1,2,'..uuv','..uv','.uv','.uv','.uv','.u','.u','u')
    p.stamp(w-8,top+4,'..mgg','....lg','.....lm','.......g','.......l','........m')
    if not kid:
        p.stamp(-11,top+6,'.........vl....v','.......vv.....vv','.....vvv.....vl','...vvl.....vvl','..v......vvv','......vvvl','..vvvvl','vvll')
        p.stamp(-3,top+7,'...vvvvl','.vvvvvl...vll','..vll...vvvl','...v..vvvl','....vvlv','..vvl')
        p.stamp(-10,top+3,'......l..lm','.....lv.ll','...vlv.ll','..vl..l','....vl','...vv')
        p.stamp(w-10,top+9,'.lvm','.lvml','..l..l','.....lm','......ll','.......l')
        p.stamp(3-w,-6,'u','uv','.v','.v','.u','.u','..u','..uv','...vv')
    if back:
        for s in (-1,1):
            q=p.at(0,1,s)
            q.stamp(3,-3,'..........vl','.........vl','.......vvl','.....vvl','..vvvl')
            q.stamp(0,5,'.....vlv','..vvvl','vvl')
        p.stamp(-8,top+5,'..uvv....vl...ll','vvv..u..vl...ll','....u.vvl..ll','...vvvl....l','...vl....vl','..vv....vl')
        if not kid: coil(p.at(0,-6),10)
    else:
        # Face and separate fringe locks. Cheek side changes before the bridge of the nose.
        leftcheek = (3-w if front else 1 if profile else 5-w if half else 9-w)
        rightcheek = w-3 if front else w-2 if half else w
        middle = 0 if front else 3 if half else w-7 if profile else w//2-1-int(dip)
        rise = -2 if mood in ('up','wait') else 2 if dip or mood in ('down','answer') else 0
        L,R,C=leftcheek,rightcheek,middle
        if turn: L,C=((-8,11),(-4,13))[turn-1]
        p.fill('asbpo',(-12+min(0,delta),L+3,L+5,L+7,C-1,R-6,R-6),
            (-8,L+1,L+2,L+4,L+7,R-2,R-2),(-2,L,L+1,L+3,L+5,R-2,R),
            (4,L,L+1,L+2,L+4,R-2,R),(chin-4,L+4,L+5,L+7,L+9,R-4,R-2),
            (chin-1,C-7,C-6,C-4,C-2,C+3,C+5),(chin,C-4,C-3,C-2,C,C+2,C+4),edge='#')
        if kid:
            p.stamp(-7,top+3,'.lll..l..ll','lv..ll..vvl','...lv...vl','..lv...vl','.vv...vl')
            p.fill('hv' ,(-13,L-1,L+1,R),(-10,L-1,R-4,R),(-8,L,R-2,R),edge='#')
            p.stamp(L, -10,'vh..h', 'vh..h','v...h','h...b','h')
            p.stamp(L+4,-13,'..vl..lv','..l..ll','.ll..v','.v')
            p.stamp(C-4,-11,'.lv...l.','.v...lv.','h..hhv..','h.hh#..h','hp##b..h','pbb....#')
        else:
            part=C-1
            p.fill('hvl',(-15,L-1,L+4,part,part+2),(-12,L-2,part-3,part,part+1),
                    (-8,L-3,part-8,part-6,part-4),(-5,L-3,L,L+3,L+5),edge='h')
            p.fill('hvl',(-14,part,part+2,part+4,R-2),(-10,part+2,R-4,R-3,R),(-6,R-3,R-1,R,R+1),edge='h')
            p.stamp(L+1,-9,'...vvvl','vvvl','vl')
            p.stamp(L,-4,'hh','hv','hv','hv','h','h','h','.v','..v')
        if not front:
            p.stamp(L-5,-1,'.##ahh','#sppoh','#pbssb','#sDpsb','#saasb','.aspsa','..aag.')
            if not kid:
                p.stamp(L-3,4,'y','g','#','y')
                p.stamp(L-4,8,*bead)
        near = C-(6 if kid else 8)
        if front: near = -(w//3+1)
        if profile: near = w-7
        if turn: near = 5 if turn==1 else 10
        eye(p,near,rise,kid,mood)
        if front:
            eye(p.at(0,0,-1),near,rise,kid,mood)
            if mood=='glance':
                for x in (near,-near):
                    p.stamp(x-3,-1,'hwwh#w#','www####','www####','wooQaa.')
        elif turn==1:
            p.stamp(R-4,-5,'lvv','...v','...h','..hh','.vwh','.w##','.wag','..b','bzz')
        elif turn==2:
            p.stamp(R-2,-3,'vh','.h','.v')
            p.stamp(R-2,2,'oo#','ooo#','ooow#','os#')
        elif not profile:
            eye(p,R-4 if half else R-3,rise+(2 if dip else 0 if half else 1),kid,mood,not half)
        if profile:
            p.stamp(R-1,rise+2,'po#','ooow#','oo#','s#')
        elif turn==1: p.stamp(R-6,3,'.o','..o','.s')
        elif not turn: p.stamp(C,rise+3,'.o','s' if front else '.s')
        mouth=p.at(C+(3 if profile else turn),min(chin-2,(7 if kid else 9)+rise))
        if mood=='oh': mouth.stamp(-1,-1,'.a.','DrD','Dzd','.b.')
        elif mood=='answer': mouth.stamp(-3,-1,'D....D','.dwwd.','..rr..')
        elif mood in ('laugh','up','call'): mouth.stamp(-4,-1,'D.....D','.dwwwd.','.dRfrd.','..att..')
        elif profile or turn==2: mouth.stamp(-2,0,'D...', '.dDD')
        else: mouth.stamp(-3,0,'a.....D','.DDDad.','..bb..')
    if kid:
        for sign in (-1,1):
            if profile and sign>0: continue
            flower=p.at(sign*(w-3)-(2 if profile else 0),top+8,-sign)
            flower.stamp(-3,-2,*plum)
            flower.stamp(-3,2,'g.y','.gy','.R','.r','.d')
    elif left:
        p.stamp(w-6,top+9,'..ygg','gwk')
    else:
        q=p.at(w-4 if back else 4-w+(3 if profile else 1 if dip else turn),top+12-int(dip),-1 if back else 1)
        q.stamp(-6,-5,'kc','cjgy','....yg','......y...kj','.......y.jj')
        q.stamp(-3,-2,*plum)
        q.stamp(2,-3,'.yt','tyY','gg')
        q.stamp(-3,2,'y','g','w','R','r','d')

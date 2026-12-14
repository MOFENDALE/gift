"""《外婆开门》原生 480×270，硬像素闭区间曝光。"""
import csv
import tempfile
from paint import C, Grid, HANDS, HERE, Image, Path, apron, hand, head, leg, paste, sleeve, sprig, text

from palm import CONTACT, POSES

OUT=Path(tempfile.gettempdir())/'pingan21/v231/door'
HANDS.update(POSES)
HANDS.update({name:(-16,-6,art) for name,art in CONTACT.items()})
# Shoulder → elbow, wrist and hand. Discrete cloth widths, never a transformed sprite.
REACH={
 'a':(16,69,14,89,'down'),'b':(15,69,6,88,'loose'),
 'c':(13,69,-5,84,'reach'),'d':(10,69,-14,79,'reach'),
 'e':(7,69,-19,74,'palm'),'f':(4,68,-22,69,'palm'),
 'leave':(6,79,-17,75,'unhook'),'sweep':(7,77,-13,78,'skim'),
 'waist':(9,75,-7,82,'slope'),'pocket':(11,73,0,85,'arc'),
 'tuck':(13,71,7,88,'tuck'),'trail':(15,70,13,89,'trail'),
 'lower':(17,70,18,90,'down')}
GREET={
 'a':(-20,69,-26,89,'loose'),'b':(-21,69,-33,87,'passing'),
 'c':(-22,69,-40,81,'reach'),'d':(-23,68,-44,73,'skim'),
 'halfway':(-23,68,-45,69,'palm'),
 'e':(-23,68,-46,64,'palm'),'turn':(-24,68,-46,60,'turn'),'f':(-25,68,-46,56,'edge'),
 'g':(-28,68,-47,50,'slant'),'side':(-29,68,-48,48,'side'),
 'rim':(-30,68,-49,47,'rim'),'under':(-30,68,-49,46,'under'),
 'thumb':(-30,67,-49,45,'thumb'),'half':(-30,67,-49,45,'half'),
 'spread':(-30,67,-49,45,'spread'),'together':(-30,67,-49,45,'together'),
 'lead':(-30,67,-49,45,'lead'),'fold':(-30,67,-49,45,'fold'),
 'curl':(-29,67,-48,45,'curl'),'in':(-28,67,-48,45,'in'),
 'draw':(-28,67,-47,45,'cup'),'pause':(-27,67,-46,45,'cup'),
 'lag':(-27,68,-46,46,'cup'),'resting':(-27,69,-46,48,'resting'),
 'ease':(-27,69,-46,49,'ease'),'soft':(-27,69,-45,50,'soft'),
 'settle':(-27,69,-45,51,'settle'),'drop':(-27,69,-45,52,'drop'),
 'end':(-27,69,-45,53,'end')}


RETURN=[REACH[k] for k in ('sweep','waist','pocket','tuck','trail','lower')]
RISE=[GREET[k] for k in ('d','halfway','e')]

# Wrist relative to the elbow. Three hand-pixelled folds; the roll overlaps the wrist.
LIFT = (
    '.......DDD/'
    '......DABjDD/'
    '.....DABjjiiD/'
    '.....DBjiqiqiD/'
    '....DAjiAqqqqAD/'
    '...DBjiBWAqqqAD/'
    '...DliiiAvqqqAD/'
    '..D0jiAivqqqAD/'
    '..DiiBWAqqqAD/'
    '.D0iiivqqqAD/'
    '.DiqiqqqqAD/'
    '.DiiqqqqAD/'
    '..DiqqqAD/'
    '...DqqAD/'
    '....DAD/'
    '.....D')


def raised(g,dx,dy,name):
    # Draw into the elbow from its crease, leaving the wrist independent of the hand.
    b=g.at(dx,dy)
    if dy==8:
        hand(g,0,0,name)
        g.stamp(1,-3,
            '.......DDDDD/'
            '.....DD55444DD/'
            '....D655544443DD/'
            '...D655444444433DD/'
            '..D655444444443332DD/'
            '..D55444444444433332D/'
            '.D5544444444333333322D/'
            '.D54444444443333332222D/'
            '.D544444444444333322222D/'
            '..D54444433333333322222D/'
            '...D5444333333333332222D/'
            '....D554444433333333222D/'
            '......D5544444433333322D/'
            '........DD5444444433332D/'
            '..........DD55444443322D/'
            '.............DD55444332D/'
            '................DD54432D/'
            '..................D5443D')
        g.stamp(-4,-7,
            '.......DDD/'
            '......D0BjDD/'
            '......DBjiqiDD/'
            '.....D0jiiiqqqD/'
            '.....DBiiAiiqqAD/'
            '....D0iiBWAqqqAD/'
            '....DBiiivqqqAD/'
            '...D0jiiivqqqAD/'
            '...DBiiivqqqAD/'
            '..D0jiiAiiqqAD/'
            '..DBiiBWAqqAD/'
            '.D0iiiqAvqqAD/'
            '.DBiiqqqqqAD/'
            '.DiiqqqqqqAD/'
            '..DDqqqqqAD/'
            '....DDqqqAD/'
            '......DDD')
    elif dy==12:
        b.stamp(-18,-15,
            '....DDDD/'
            '...D5444DD/'
            '..D6544433DD/'
            '.D6544444333DD/'
            'D6554444443332DD/'
            'D554444444433322D/'
            'D5544444444433322D/'
            'D54444444443333222D/'
            '.D5444444433332222D/'
            '..D5444333333222222D/'
            '..D5544333333222222D/'
            '...D5544443333332222D/'
            '.....D55544443333322D/'
            '.......D554444443322D/'
            '........DD5444444332D/'
            '..........DD44433332D/'
            '............55443322D/'
            '..............54332D/'
            '.................33')
        g.stamp(-5,-6,'.....DDDD/...DDiqqD/..DHHHHHD/..DHHHHHD/.DHHHHHHD/.DHHHHHD/.DHHHHHD')
        hand(g,0,0,name)
        g.stamp(-6,-6,LIFT)
    else:
        b.stamp(-18,-16,
            '.......DD/'
            '......D54DD/'
            '.....D55443DD/'
            '....D65444433DD/'
            '...D65544444332D/'
            '...D554444444332D/'
            '...D5544444443322D/'
            '...D5444444433322D/'
            '...D55444444333222D/'
            '....D5444444433322D/'
            '....D55444443333322D/'
            '.....D5444433333322D/'
            '......D5444444333322D/'
            '.......D554444433322D/'
            '........D55444443332D/'
            '.........D5544444332D/'
            '..........D554444432D/'
            '...........554443332D/'
            '............55444332/'
            '.............554433/'
            '...............543')
        if dy>=21:
            g.stamp(0,2,'...DDDD/..D5444D/.D544433DD/D554443333D/D5544443332D/.D5444443332D/.D54444443322D/..D54444433322D/..D544444433322D/...D544444333322D/...D544444433322D')
        else:
            g.stamp(-1,1,'.....DDDDD/....D5444DDD/...D544433DDDD/..D5544433332DD/..D544444333332DD/...D544444333332D/...D554444443332D/....D554444443332D')
        # Dark rear welt → wrist → embroidered front welt. The edge slips down at release.
        sag=int(dy<=19)
        g.stamp(-7,-3+sag,'......DDDDDDD/...DDDiiqqqqqD/..DiiHHHHHHHHiD/.DiqHHHHHHHHqqD/.DqqHHHHHHiijjD/.DiqqHHHijjjiD/..DiiijjjiiD')
        g.stamp(-4,-2,'rsxxxxsa/rsxppxsa/asxppxxsa/.asxppxsa/.assxxssra/..arrssra')
        hand(g,0,0,name)
        g.stamp(-3,-1,'sxxps/.sxps/.sxps')
        g.stamp(-7,-1+sag,'..........DDD/........DD0AjD/......DDABjiiD/....DD0BjiAqqD/..DDABiii0BAqqD/.D0jiiiiii0vqqD/.DjiAiiivvqqqAD/..D0B0ivqqqA0D/..DiAvvqqA0DD/...DiqqA00D/....DA0DD/.....DD')


# The wrist moves first through the rim, which turns more slowly than the hand.
ROLL={
 'skim':(-4,-10,
    '...DDDDD/..D0BjjjDDD/..DBjiiiijj0DD/..DAjiiiiiiqAD/..DAiiAiiiiqAD/...DBiBWAiiiqAD/...DBiiAvviiqAD/...DAiiiviiiqAD/....DAiiAiiiqAD/....DAiBWAiiqAD/....DBiiAviiqAD/.....DAiiiviiqAD/.....DAiiiiqqqAD/.....DAiqqqqqqAD/......DAqqqqqqAD/......D0qqqqqqAD/.......D0qqqqqAD/........DDqqqAD/..........DDDD'),
 'swing':(-6,-11,
    '...DDDDD/..D0BjjjDDD/..DBjiiiijj0DD/..DAjiiiiiiqAD/...DAiiAiiiiqAD/...DBiBWAiiiqAD/....DBiiAvviiqAD/....DAiiiviiiqAD/.....DAiiAiiiqAD/.....DAiBWAiiqAD/......DBiiAviiqAD/......DAiiiviiqAD/.......DAiiiiqqAD/.......DAiqqqqqAD/........DAqqqqqAD/........D0qqqqqAD/.........D0qqqAD/..........DDqAD/............DD'),
 'slope':(-5,-11,
    '....DDDD/...D0BjjDD/...DBjiii0DD/...DAjiiiiqADD/...DAiiAiiiq0AD/....DBiBWAiiiqAD/....DBiiAvviiqAD/....DAiiiviiiqAD/.....DAiiiAiiqAD/.....DBiiBWAiqAD/......DBiiAvqqAD/......DAiiivqqAD/.......DAiiqqqAD/.......DAqqqqqAD/........DAqqqqAD/........D0qqqAD/.........D0qqAD/..........DDD'),
 'arc':(-7,-12,
    '.......DDD/......DB0jDD/.....D0jjii0DD/....D0jiiiii0DD/...D0jiAiiiii0DD/..D0iiBWAviiii0DD/..DAiiiAviiAiiqqD/...DBiiiivBWAiqqD/....DBiiiiivqqqqD/.....DAiiqqvqqqD/......DAiqqqqqqD/.......DAqqqqqD/........DAqqqqD/.........D0qqD/..........DAD/...........D'),
 'tuck':(-9,-13,
    '.......DDDD/......DA0jjDD/.....DjiqBAiDD/....DAiiiiqBAjDD/...D0jiiAiiiqBAjDD/...DBiiBWAviiiqBAjD/..D0iiiiviiiviiiqAD/..DiiiqiviiAiiqqqqD/.DjiqqqqiiBWAiqqqD/.D0BAiqqiiivqqqqqD/..D0BAiqqqqvqqqqD/....D0BAiqqqqqqqD/......D0BAiqqqqD/........D0BAiqqD/..........D0BAD/............DD'),
 'trail':(-9,-13,
    '...DDDDDD/..D0AAAAADDDD/..DjiijiiAAAADDDD/..DjiiiiiiiiqAAADDD/.DjiAiiiiiiiiqqqqqD/.DjiBWAviiiviiiiqqD/.DiiiAviiAiiiAiiqqD/.DiiqiiivBWAivqqqqD/DiiqqqqqqiAvqqqqqD/DiiqqqqqqqqqqqqqqD/D0AAAqqqqqqqqqqqqD/.DDD0AAAAqqqqqqqD/....DDDD0AAAAqqqD/........DDDD0AAAD/............DDDD'),
 'down':(-9,-12,
    '.DDDDDDDDDDDD/DAAAAAAAAAAAADDDDDD/DjjiiiiiiiiiqAAAAAD/DjiiiiiiiiiiiiqqqqD/DjiAiiiiiiiiAiqqqqD/DiiBWAiviiivBWAiqqD/DiiqAiiiiviiAqqqqqD/DiqqqqiiBWAiqqqqqqD/DiqqqqqqqAvqqqqqqqD/DqqqqqqqqqqqqqqqqqD/DAAAAAAAAAAqqqqqqqD/DD11111111AAAAAAAAD/..........DD111111D'),
 'palm':(-3,-9,
    '..DDDDDDDDDD/.D0BjjjjjjjADD/.DBiiiiiiiiqAD/.DBiiAiiiiiqqAD/.DAiBWAiiiiqqAD/.DAiiAviiiiqqAD/..DAiiiviiiqqAD/..DAiiiiAiiqqAD/..DAiiiBWAiqqAD/..DAiiiiAviqqAD/...DAiiiiviiqAD/...DAiiiiiqqqAD/...DAiiiiqqqqAD/...D0iiiqqqqqAD/....D0iiqqqqqAD/....D0qqqqqqqAD/.....DDqqqqqAD/.......DDDDDD'),
 'tilt':(-3,-8,
    '.....DDDDDDD/....D0BjjjjADD/....DBjiiiiiAD/....DAjiAiiqqAD/....DAiBWAiqqAD/...DBiiiAviiqAD/...DBiiiiviiqAD/...DAiiiiAiiqAD/..D0iiiBWAiqqAD/..D0iiiiAvqqqAD/..DAiiiiivqqAD/.D0iiiiiqqqqAD/.DBiiiqqqqqqAD/.DAiiqqqqqqAD/.D0qqqqqqqqAD/..DDqqqqqqAD/....DDDDDDD'),
}


def rolling(g,dx,dy,name):
    if dx>abs(dy):
        for j in range(6,dx+5):
            w=8-max(0,j-dx);k=min(dx,j)*dy//dx
            b=g.at(j,k);b.box(0,-w,1,2*w+1,'D');b.box(0,1-w,1,2*w-1,'2')
            b.box(0,1-w,1,w+1,'4');b.box(0,1-w,1,2,'5')
    else:
        for k in range(dy-4,-5):
            x=dx*min(k,0)//dy if k>=dy else dx
            w=8-max(0,dy-k)
            g.row(k,(x-w,x+w,'D'),(x-w+1,x+w-1,'2'),(x-w+1,x+w-3,'3'),(x-w+1,x,'4'),(x-w+1,x-w+2,'5'))
    g.stamp(-4,-5,'...DDDDD/..DqqqqqDD/.DqqHHHHqqDD/DqiHHHHHHqqD/DqiHHHHHHHqD/.DqqHHHHHHqD/..DDqqHHHHqD/....DDqqqqD/......DDDD')
    hand(g,0,0,name)
    if name=='palm' and dy>0:name='tilt'
    if name=='skim' and dy<-1:name='swing'
    x,y,art=ROLL[name];g.stamp(x,y,art)


def falling(g,dx,dy,name):
    # Downstroke: the low corner of the wool cuff trails the elbow.
    for k in range(dy-4,1):
        x=dx*max(0,-k)//(-dy) if k>=dy else dx
        w=8 if k>=dy else 8-(dy-k)
        g.row(k,(x-w,x+w,'D'),(x-w+1,x+w-1,'2'),(x-w+1,x+w-3,'3'),(x-w+1,x,'4'),(x-w+1,x-w+2,'5'))
    g.stamp(-9,-6,'...DDDDD/..DqqqqqDD/.DqqHHHHqqDD/DqiHHHHHHqqD/DqiHHHHHHHqD/.DqqHHHHHHqD/..DDqqHHHHqD/....DDqqqqD/......DDDD')
    hand(g,0,0,name)
    g.stamp(-9,-13,
        '........DDD/'
        '.......DA0jDD/'
        '......DjiqBAiDD/'
        '.....DAiiiiqBAjDD/'
        '....D0jiiAiiiqBAjDD/'
        '....DBiiBWAviiiqBAjD/'
        '...D0iiiiviiiviiiqAD/'
        '...DiiiqiviiAiiqqqqD/'
        '..DjiqqqqiiBWAiqqqD/'
        '..D0BAiqqiiivqqqqqD/'
        '...D0BAiqqqqvqqqqD/'
        '.....D0BAiqqqqqqqD/'
        '.......D0BAiqqqqD/'
        '.........D0BAiqqD/'
        '...........D0BAD/'
        '.............DD')


def arm(g,near,pose):
    ex,ey,wx,wy,name=pose
    sx=14 if near else -15-(ey<=68)-(ex<=-26)
    shoulder=43 if near and wx<-20 else 45 if near else 44
    if not near:shoulder-=int(ex<=-26)
    for y in range(shoulder,ey+8):
        d=y-shoulder
        x=sx+(ex-sx)*max(0,min(d-5,ey-50))//(ey-50)
        w=[3,5,6,7,8][min(d,4)]
        if y>ey+3:w-=y-ey-3
        g.row(y,(x-w,x+w,'D'),(x-w+1,x+w-1,'2'),(x-w+2,x+w-3,'3'),(x-w+1,x,'4'),(x-w+1,x-w+2,'5'))
        if d<6:g.row(y,(x-w+1,x+1,'6'))
        if d in (16,17,18):g.row(y,(x+1,x+d-13,'2'))
    sprig(g,sx-5,shoulder+5)
    # The deep edge of the cuff is the final row on the wrist.
    dx,dy=ex-wx,ey-wy
    if (near and pose in RETURN) or (not near and pose in RISE):
        rolling(g.at(wx,wy),dx,dy,name)
        return
    if name in ('passing','loose','reach') and dx>=9:
        falling(g.at(wx,wy),dx,dy,name)
        return
    if not near and dy>=8:
        raised(g.at(wx,wy),dx,dy,name)
        return
    hand(g,wx,wy,name)
    if dx>abs(dy):
        for j in range(dx+6):
            x=wx+j; y=wy+min(dx,j)*dy//dx
            w=9 if j<13 else (8 if j<dx else [8,7,7,6,5,4][j-dx])
            b=g.at(x,y)
            b.box(0,-w,1,2*w+1,'D')
            if j<13:
                b.box(0,1-w,1,2*w-1,'i' if j>0 else '1')
                if j in (2,11):b.box(0,1-w,1,2*w-1,'A')
                elif j:b.box(0,2,1,6,'q');b.box(0,-8,1,3,'j')
            else:
                b.box(0,1-w,1,2*w-1,'2');b.box(0,1-w,1,w+2,'4');b.box(0,1-w,1,2,'5')
                if j>dx-3:b.box(0,-5,1,4,'3')
        g.stamp(wx-2,wy-7,'..DD/.Dqj/.Di/.qH/..H/..H/..H/..H/..H/.qH/.Di/.Dqj/..DD')
        g.stamp(wx+4,wy+6*dy//dx-5,'..A/.BWA/..A.v/...0v/...A/..BWA/...A..v/....0')
    else:
        for j in range(abs(dy)+5):
            x=wx+dx*min(j,abs(dy))//abs(dy); y=wy-j
            w=9 if j<13 else (8 if j<abs(dy) else [8,7,6,5,4][j-abs(dy)])
            b=g.at(x,y);b.row(0,(-w,w,'D'))
            if j<13:
                b.row(0,(-8,8,'q'),(-8,2,'i'),(-8,-7,'j'))
                if j in (0,2,11):b.row(0,(-8,8,'A' if j else '1'))
            else:b.row(0,(1-w,w-1,'2'),(1-w,1,'4'),(1-w,2-w,'5'))
        g.stamp(wx+6*dx//abs(dy)-4,wy-8,'.A.....v/BWB...v/..A..B.A/..v.AWA/....0A')


def actor(r):
    im=Image.new('RGBA',(480,270));g=Grid(im,r['hip'],80+r['bob'])
    for near in (False,True):
        x=r['near' if near else 'far']-r['hip']
        y=(152 if near else 149)-r['bob']-r['liftN' if near else 'liftF']
        bend=1+max(0,r['bob'])+r['liftN' if near else 'liftF']
        leg(g,x,y,9 if near else -9,'left',near,bend)
    a=g.at(r['lean']*2//3,0)
    if r['greet']=='rest':sleeve(a,-15,47,-1,False)
    else:arm(a,False,GREET[r['greet']])
    apron(a,'left')
    head(g.at(-4+r['lean'],r['nod']),mood=r['mood'],dip=1 if r['nod']>0 else 0)
    p=r['grip']
    if p=='rest':sleeve(a,14,45,1)
    elif p in REACH:arm(a,True,REACH[p])
    else:
        x=r['edge']-a.x+12+(3 if p=='free' else 0)
        y=148+(r['edge']-221)//10-a.y
        arm(a,True,(x+25,y+(3 if p=='pull' else 6),x,y,p))
    return im


def room():
    im=Image.new('RGBA',(480,270));g=Grid(im)
    g.box(348,0,132,227,'7');g.box(366,22,114,176,'8');g.box(371,23,109,147,'9')
    for y,w,h,k in ((38,92,111,'0'),(46,88,98,'A'),(56,84,80,'B')):g.box(480-w,y,w,h,k)
    g.box(380,22,100,112,'7');g.box(384,28,96,100,'A');g.box(387,29,93,98,'B')
    for x in range(391,480,24):
        g.box(x,29,5,98,'8');g.box(x,29,1,98,'9')
        g.box(x+9,30,2,96,'9');g.box(x+17,30,2,96,'9')
    for y in (42,91,115):g.box(385,y,95,4,'8');g.box(385,y+4,95,1,'0')
    for y,h,k in ((0,27,'D'),(5,18,'7'),(11,9,'8'),(14,1,'9'),(25,2,'9'),(128,4,'8'),(132,2,'0'),(134,5,'7'),(201,26,'D'),(204,16,'7'),(205,2,'8')):g.box(348,y,132,h,k)
    for y,h,k in ((218,52,'7'),(221,3,'8'),(233,2,'D'),(235,1,'8'),(253,2,'D'),(255,1,'8')):g.box(217,y,263,h,k)
    for x,y,w in ((232,226,30),(251,228,5),(241,245,63),(291,242,26),(330,240,26),(384,242,49),(455,225,19),(440,249,21),(381,261,53),(298,259,4),(269,247,3),(459,239,18)):g.box(x,y,w,1,'8')
    # One place still set by the lamp.
    for x in (396,461):
        g.box(x,172,13,56,'H');g.box(x+1,180,8,45,'D');g.box(x+1,184,2,41,'8');g.box(x-2,219,17,9,'D')
    for y,h,k in ((164,9,'D'),(164,2,'A'),(166,3,'8'),(173,9,'D'),(174,2,'7'),(180,1,'8')):g.box(385 if y<173 else 397,y,95 if y<173 else 83,h,k)
    g.box(398,160,34,3,'D');g.box(410,157,11,6,'t')
    for y,w in enumerate((12,13,12,11,10,9,8,6,4)):
        g.row(152+y,(415-w,415+w,'D'),(416-w,414+w,'v'),(417-w,411+w,'l'))
    g.box(403,152,25,2,'W');g.box(404,154,23,1,'t');g.stamp(408,155,'..u..u/.vwwv/...u');g.box(396,151,32,1,'7');g.box(399,149,32,1,'8')
    g.box(440,157,40,7,'D');g.box(455,127,7,31,'7');g.box(448,129,21,6,'8')
    for y,w in enumerate((7,10,13,15,16,16,17,17,17,17,17,17,17,17,17,17,17,17,17,17,16,16,15,13,10,7)):
        g.row(y+104,(458-w,458+w,'r'),(460-w,455+w,'A'),(462-w,452+w,'B'))
    g.box(453,106,6,20,'W');g.box(465,107,2,19,'6');g.box(451,101,14,4,'7');g.box(454,99,8,3,'D');g.box(448,154,22,3,'8')
    for x,w in ((217,7),(346,21)):
        g.box(x,0,w,225,'D');g.box(x+2,0,w-3,224,'7');g.box(x+2,0,2,216,'8')
        g.box(x,208,w,17,'q');g.box(x+1,209,w-2,3,'n')
    im.paste((0,0,0,0),(224,218,347,229))
    g.box(217,225,7,5,'q');g.box(224,229,123,1,'9')
    g.box(218,230,129,3,'0');g.box(217,233,130,7,'7');g.box(217,235,130,3,'8')
    return im


def frame(base,r,figure):
    im=base.copy();g=Grid(im)
    edge=r['edge'];d=edge-221;w=348-edge
    # The hinge and far edge are fixed. The stile approaches the camera as the panel turns inward.
    g.box(edge,218,w,11,'7')
    for k in range(w):
        t=k*126//w
        slope=(w-k)*d//(w*5)
        h=220+slope
        x=edge+k
        bar='7' if t%19 in (0,1) else '2' if t%19 in (2,3) else '8'
        if t<14 or t>112:bar='7'
        if 18<t<108:bar='2' if t%21==0 else '3'
        g.box(x,0,1,h,bar)
        for y,l,b in ((19,1,'0'),(20,6,'7'),(26,1,'9'),(28,5,'D'),(112,1,'9'),(113,5,'7'),(118,1,'D'),(184,2,'9'),(186,8,'7'),(194,2,'D'),(210,1,'9'),(211,6,'7'),(217,3,'D')):
            off=slope*(y-110)//110 if y<210 else slope
            g.box(x,y+off,1,l,b)
        if 18<t<108:
            g.box(x,38-slope*2//3,1,67+slope*2//3,'7' if t%16<4 else '9')
            g.box(x,41-slope*2//3,1,60+slope*2//3,'8' if t%16<4 else '0')
            for y in (52,91):g.box(x,y-slope*(110-y)//110,1,4,'7')
            for y in (126,177):g.box(x,y+slope*(y-110)//110,1,2,'2')
        if t in (14,15,110,111):g.box(x,35-slope*2//3,1,150+slope,'9')
        if k<5+d//12:
            g.box(x,0,1,h,'D' if not k else '0' if k==1 else '7' if k>3 else '9')
            if d>=14 and k==2:g.box(x,0,1,h,'A')
        if k==5+d//12:g.box(x,0,1,h,'D')
    for x in range(337,349):
        for y in (44,182):g.box(x,y,1,9,'D');g.box(x,y+1,1,2,'i')
    for y in (47,185):g.box(341,y,2,2,'A')
    for y in (36,102,173):g.stamp(edge+9,y,'.7D./7BAD/70AD/.DD')
    for near in (True,False):
        x=r['near' if near else 'far'];y=232 if near else 229
        if not r['liftN' if near else 'liftF']:g.box(x-15,y,24,1,'D')
    im.paste(figure,(0,0),figure)
    return im


def keys(frames):
    im=Image.new('RGB',(1830,1450),'#f9eed5')
    im.paste('#462036',(0,0,1830,105));text(im,255,50,'外婆开门    /    沈阿婆',37,'#fff0c9',True)
    text(im,1480,53,'480 × 270     /     30 fps     /     F000 — 119',24,'#ffca85')
    for i,(f,title) in enumerate(((5,'闻声'),(16,'送腕'),(22,'扣住门棱'),(32,'近脚落地'),(40,'远脚跟进'),(56,'再让一步 · 门停'),(61,'搭门 · 看低'),(69,'笑起'),(77,'另一臂抬肘'),(85,'立侧掌'),(91,'让出掌根'),(101,'招进屋里'))):
        x=18+i%4*454;y=124+i//4*432
        im.paste('#344261',(x,y,x+432,y+364));paste(im,frames[f].crop((180,60,396,242)),x+216,y+364,2)
        text(im,x+216,y+395,f'F{f:03}     {title}',22)
    im.save(HERE/'keys.png')


def render():
    (OUT/'actor').mkdir(exist_ok=True,parents=True)
    base=room();frames={}
    with (HERE/'exposure.csv').open(encoding='utf8') as fp:
        rows=[{k:int(v) if k not in ('mood','grip','greet') else v for k,v in row.items()} for row in csv.DictReader(fp)]
    assert rows[0]['f']==0 and rows[-1]['f']<120
    assert [r['greet'] for r in rows].count('spread')==1
    assert all(r['edge']==221 for r in rows if r['f']<25)
    assert all(r['grip']=='brace' for r in rows if 56<=r['f']<=62)
    skin={C[k] for k in 'Wpxsra'}
    for i,r in enumerate(rows):
        assert not (r['liftF'] and r['liftN'])
        assert r['grip']=='rest' or r['greet']=='rest'
        if r['f'] in (32,48):
            support=rows[i:i+3]
            assert all(not (p['liftF'] or p['liftN']) for p in support)
            assert support[-1]['f']==r['f']+2 and 4<=support[-1]['hip']-r['hip']<=6
        layer=actor(r);merged=frame(base,r,layer)
        assert layer.getbbox()[3]==max(232-r['liftN'],229-r['liftF'])
        assert r['near']-r['far']<=42
        if r['grip'] in ('hold','pull','brace'):
            x,y=r['edge'],148+(r['edge']-221)//10
            assert layer.getpixel((x-2,y)) in skin and layer.getpixel((x+2,y)) in skin
            assert layer.getpixel((x+1,y))[3]==0 and merged.getpixel((x+1,y))==C['0']
        if r['edge']==276:assert merged.crop((224,0,250,229)).getbbox() is None
        if r['greet']!='rest':
            _,_,wx,wy,_=GREET[r['greet']]
            x=r['hip']+r['lean']*2//3+wx; y=80+r['bob']+wy
            assert sum(n for n,k in layer.crop((x-11,y-9,x+2,y+10)).getcolors() if k in skin)>12
        if 85<=r['f']<=107:
            assert not layer.crop((274,103,277,121)).getbbox()
        if i:
            for leg,lift in (('near','liftN'),('far','liftF')):
                if not r[lift] and not rows[i-1][lift]:assert r[leg]==rows[i-1][leg]
        until=rows[i+1]['f'] if i+1<len(rows) else 120
        assert until>r['f']
        for f in range(r['f'],until):
            frames[f]=merged
            for path,img in ((OUT,merged),(OUT/'actor',layer)):
                file=path/f'{f:03}.png';img.save(file)
                with Image.open(file) as check:
                    assert check.mode=='RGBA' and check.size==(480,270) and check.tobytes()==img.tobytes()
    keys(frames);print(len(frames),'frames x 2,',len(rows),'exposures')


if __name__=='__main__':render()

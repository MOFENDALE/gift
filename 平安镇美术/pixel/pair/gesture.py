from pixels import rows
from coat import sprig,bloom


def across(p,colors,*keys,edge='#'):
    # Vertical runs: one column of a sleeve, not a transformed arm bitmap.
    columns=list(rows(keys))
    if edge:
        for x,stops in columns:
            for y in range(stops[0],stops[-1]): p.run(edge,y,x-1,x+2)
            p.run(edge,stops[0]-1,x,x+1)
            p.run(edge,stops[-1],x,x+1)
    for x,stops in columns:
        for c,t,b in zip(colors,stops,stops[1:]):
            for y in range(t,b): p.run(c,y,x,x+1)


def grip(p,tight):
    # Mother enters from upper left. Child's fist curls behind her thumb.
    p.stamp(-9,-8,'..#####','.#opppo##','#pppppppo##','#sppppppppo##...###','#ssppppppppoo##oop#','.#asppppbspppoowpp#',
            '..#aspbpsDspppsppp#','...#asppspsssssppp#','....#apspspsppppps#','.....#asaspspppssa#','......#ssasssssa##','.......#aaaaaaa#','........#######')
    if tight:
        p.stamp(-4,-1,'..Dssas..D','..aspppppa','.aoppssspa','#apssspssa','#ssapspsa#','.#asasaa#','..######')
    else:
        p.stamp(-3,0,'...asss.D','..apppppa','.aoppspsa','#aspaspa#','.#asasa#','..#####')
    p.stamp(-6,-5,'.oppp','..ppop','.sbsppow','.asbspppa','..aDssssa','....aDDa')
    p.stamp(1,-4,'.....sp','....sop','...sppo','..aspo','.aspp','..ss')
    if tight:
        p.stamp(-4,-1,'...D..D','..opapsps','..pspspsa','.aspspsaa','.#ssasa#','..#aa##')
    else:
        p.stamp(-3,0,'..D..D','..opapsps','.aspspsa','.#asasa#','..#aaa#')


def mum_arm(p,dx,dy):
    # p at shoulder, flex is taken up by the elbow before the cuff follows.
    ex,ey=dx-30,dy-15
    p.fill('Bnejk',(-8,-3,-1,2,4,6,7),(-5,-8,-6,-2,4,7,9),
           (1,-11,-9,-4,4,9,11),(8,-11,-8,-4,4,9,10),(12,-10,-7,-4,5,9,11),
           (ey-6,ex-12,ex-10,ex-4,ex+3,ex+6,ex+8),
           (ey,ex-9,ex-7,ex-4,ex+2,ex+5,ex+8),(ey+5,ex-6,ex-4,ex,ex+3,ex+4,ex+5),edge='#')
    p.stamp(-10,-6,'.....ik','...ik','..u','..u','.u','.u','u','u','u')
    sprig(p.at(-6,-1),True)
    q=p.at(ex,ey)
    p.stamp(-10,9,'u..nnnn','u....nnne','u.....nnneee','u......nnneej','.u.....Bnneej','..u.....Bnneej','...u.....Bnnee')
    q.stamp(-9,-10,'....ee','....njje','....nnnek','.....nneek','......nnnk')
    across(q,'kjenB',(-7,-1,0,1,2,3,4),(-2,-9,-8,-4,0,4,8),(6,-8,-6,-3,2,7,10),
           (18,-2,0,4,8,12,15),(23,2,3,8,11,14,15),edge='B')
    q.stamp(-7,-3,'..eejjkk','.neejk','.nej','.nn','.B')
    sprig(q.at(1,0),True)
    q.fill('Bgnegy',(0,21,22,23,24,25,26,27),(2,19,20,21,24,26,27,29),
           (5,17,18,19,22,24,25,29),(14,12,13,14,17,19,20,24),
           (16,13,14,15,16,18,19,21),(17,15,16,17,17,18,19,20),edge='#')
    q.fill('Fow',(5,26,27,28,29),(7,25,26,28,30),(13,21,22,24,26),(16,20,21,22,23))


def girl_arm(p,dx,dy):
    # from clasp to shoulder
    across(p,'ftRrd',(9,dy-6,dy-5,dy-3,dy,dy+3,dy+6),
        ((dx+9)//2,dy-5,dy-4,dy-1,dy+3,dy+6,dy+8),
        (dx-4,-6,-5,-4,3,6,8),(dx+3,-5,-4,-3,1,4,5))
    q=p.at(0,dy)
    q.stamp(7,-9,'..###','.#woo###','.#wowggy###','.#wowdrgRry#','.#wowdggRry#','..#woFdgRry#',
        '..#woFagRry#','..#ooFagRry#','..#ooFagRrg#','...#oFagRrg#','...#oFagRrg#','...#oFagrrg#','...#oFagrrg#','...#oFagrrg#','....#Fagrrg#','....#Fagr##','.....####')
    p.stamp(dx-8,-5,'.fttf','Rftff','Rfff','RRr','Rr','r')
    bloom(p,dx-4,-4)
    q.stamp(17,-4,'ft','ft','ft','fR','rr','r')


# Cuff and fist each use their own exposures. Coordinates relative to the wrist.
CUFF = {
    'bend': ((-6,-7,-7,8,8,8,8,8),(-5,-8,-8,5,6,7,8,8),(-4,-8,-6,0,8,8,8,8),
             (-3,-8,-8,6,7,8,8,8),(-2,-8,-4,1,8,8,8,8),(-1,-8,-8,-8,-7,-5,4,8),
             (1,-8,-8,-8,-7,-4,4,8),(2,-6,-6,-6,-6,-4,4,7)),
    'slant': ((-8,3,3,4,5,5,5,5),(-7,0,0,2,5,6,6,6),(-5,-6,-5,0,4,6,7,7),
              (-4,-8,-7,-2,1,4,6,7),(-2,-8,-7,-5,-2,0,4,7),(0,-7,-7,-7,-6,-4,-1,3),
              (2,-7,-7,-7,-7,-6,-5,-2)),
    'roll': ((-10,0,1,2,2,2,2,2),(-9,-1,0,1,3,3,3,3),(-7,-3,-2,-1,2,4,5,5),
             (-5,-5,-4,-3,0,2,4,6),(-3,-7,-6,-5,-2,0,2,4),(-1,-9,-8,-7,-4,-2,0,2),
             (1,-8,-8,-8,-6,-4,-2,0),(3,-6,-6,-6,-6,-6,-5,-2)),
    'tip': ((-9,-4,-3,-2,0,1,1,1),(-8,-5,-4,-3,-1,0,2,3),(-6,-6,-5,-4,-2,-1,1,3),
            (1,-10,-9,-8,-6,-5,-3,-1),(4,-10,-9,-8,-7,-6,-5,-3),(5,-8,-8,-8,-7,-6,-5,-4)),
    'side': ((-8,-7,-6,-5,-3,-1,0,1),(-7,-8,-7,-6,-4,-2,0,2),
             (6,-8,-7,-6,-4,-2,0,2),(7,-7,-6,-5,-4,-2,0,1)),
    'point': ((-8,-11,-10,-9,-7,-5,-4,-3),(-7,-12,-11,-10,-8,-6,-4,-2),
              (3,-9,-8,-7,-5,-3,-1,1),(6,-8,-7,-6,-4,-2,0,2),
              (7,-6,-5,-5,-4,-2,-1,0))
}
FINGERS = {
    'bend':(-4,2,('..#######','.#opopps#','#sbppapa#','#saapspa#','#sDpsap#','.#asasa#','..#####')),
    'knuckle':(-3,-1,('....###','...#opo##','..#oppppo#','.#pssaaps#','#pspppDps#','#saapsDas#','.#sDasaa#','..#assa#','...####')),
    'thumb':(-2,-4,('......###','.....#opo#','....#opppo#','...#pssaap#','..#pppppDs#','.#ppsbsaDs#','#psspDasa#','#sssasasa#','.#aassaa#','..######')),
    'pad':(-1,-4,('.....####','....#oppo#','...#opppps#','..#ppsaaps#','.#ppppppDa#','#ppsbbsaD#','#sssspsas#','#assasaa#','.##aaa##','...###')),
    'half':(0,-5,('.......###','.....##opo#','...##opppps#','..#ppsaapp#','.#ppppppDa#','#oppsssaD#','#sspspsas#','.asasasa#','..##aaa#','....###')),
    'reach':(0,-6,('..........###','.......###oop#','....###ppppss#','..##pppsaa###','.#ppppppDa#','#pppspsaDa#','#sspspasaa#','.##asaaa##','...####')),
    'set':(0,-6,('............###','.........###ooo#','......###ppppps#','...###opppps###','..#poopppaa#','.#pppbssssa#','#ppppapspsa#','#sspsaasaa#','.##aaa###','...###'))
}


def point(p,ex,ey,x,y,hand,cuff='point'):
    if cuff in ('bend','slant','roll'):
        p.fill('drRft',(-5,-4,-2,0,3,5,6),(-1,-6,-4,-2,4,6,7),
            (ey,-6+ex,-4+ex,-2+ex,4+ex,6+ex,7+ex),
            (y-3,-6+x,-4+x,-2+x,2+x,4+x,5+x),edge='#')
    else:
        across(p,'tfRrd',(-4,-4,-3,-1,1,3,4),(2,-7,-6,-4,2,5,7),
            (ex,ey-6,ey-5,ey-4,ey+1,ey+5,ey+7),(x-4,y-6,y-5,y-4,y+1,y+4,y+5))
        p.stamp(ex-4,ey-3,'fffR','..ffRR','....fR','....Rr','...RRr','..RRr','...rr')
    q=p.at(x,y)
    q.fill('ygRFow',*CUFF[cuff],edge='#')
    if cuff in ('side','point'): q.stamp(-2,-4,'###','oppo#','oppppp#','ppsspp#','pssssp#','sssaa#','#aaa#','.###')
    fx,fy,strokes=FINGERS[hand]
    q.stamp(fx,fy,*strokes)
    if cuff=='bend':
        q.stamp(-6,-5,'ggyyyyyyyyyyy','rrRRRRRRRffff','ggyyyyyyyyyyy')
        q.stamp(-2,1,'ppppp','spppo')
    if cuff=='slant': q.stamp(-2,0,'...poo','..ppoo','.sppps','..ssp')
    if cuff=='roll': q.stamp(-3,-1,'.....op','....opo','...ppo','..spp','.asss')
    if cuff=='tip': q.stamp(-4,-2,'....#pp','...#pop','..#pppp','..sppps','.asspa','..asa')
    if cuff=='side': q.stamp(0,-3,'..#po','.pppo','.pppp','.sppp','..ssa')
    if hand in ('pad','half','thumb'):
        q.stamp(fx+2,fy+3,'...asssa','..pppopD','.sssaaDD','..aDasa')
    bloom(p,3,-2)

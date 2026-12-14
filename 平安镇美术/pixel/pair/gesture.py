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


# Six skin inks, from contact shadow D to o on the nail. Both wrists share this origin.
def grip(p,phase='rest',drop=0,raised=False):
    # Deep cuff recess, skin from both sides, then the near edges of the bindings.
    p.stamp(-16,-12,'....ggyyyo#','...ggFowoo#','..geFooQQD#','.geFowQDDa#','gjFowQDDas#',
        'jFowQDaaa#','FoowQDDs#','FowQDDa#','owQDDa#','wQDDa#','wQDD#','oQD#','FQ#')
    q=p.at(0 if raised else -(drop//3),drop)
    if raised:
        q.stamp(9,-6,'....###','...#Qoo#','...#DFow','..#DQow','..#DQow','..#DQow',
                '.#DQow','.#DQow','.#DQow','#DDQow','#DDQow','#DDQow','.#QFo#','..###')
    else: q.stamp(8,-7,'..###','.#Qoow#','#DQFow#','#DDQFow#','#DDQFow#','#DDQFow#','#DDQFow#',
        '#DDQFow#','#DDQFow#','#DDQFow#','#DDQFo#','.##QFo#','...###')
    # Mother's broad heel of palm. The little hand hooks back against it from the right.
    p.stamp(-13,-10,'.....##','....#oo##','...#ppppo###','..#sppppppoo###','.#asbppppppppoo#',
        '#aassbpppppppppp#','.#sassbbppbsssspp#','..#basssssaaaDDaa#','...#bssssaaaDDDDD#',
        '....#bsaaaaDDDDDD#','.....#saaaDDDDDD#','......#aaDDDDDD#','.......###DDDD#')
    # A shortening wrist dives into the lower, inner lip as the child lifts her hand.
    reach=13 if raised else 12-drop//3
    across(p,'opbsa',(3,-2,-1,1,3,4,5),(6,-3,-2,1,2,3,4),
           (reach,drop-4,drop-3,drop-1,drop,drop+1,drop+2))
    if phase in ('curl','pull'):
        p.stamp(-8,-4,'.......Dppppo','....Dooopppbp','..DppppaDssbb','.DpsaDppppppb',
            'DsDDpoppbbbbb','DaDppaaDsssss','#DpsDoppppaDa','.#aaDpsaaaDaa','..DDppssDDD#','...#aaDD##','....###')
    else:
        p.stamp(-8,-3,'.......Dppppo','....Doooppppp','...DppaaDssbb','.DppDpopppppb',
            'DpaDpppaassss','DaDpsDDppbbss','#DaaDpppssaaa','.##DpsaaDDD#','...#aaDD##','....###')
    # Three fingertips returned underneath, with an offset pinky in the deepest shade.
    dy={'rest':1,'curl':0,'pull':-1,'yield':0,'settle':1}[phase]
    p.stamp(-3,dy,'.....DooD','..DopDppDpoD','.DppsDpbDpba','DasbsDssDsaa',
        'DsssaDsaDaa#','#asDaDaD###','.#aD###','..##')
    # Thumb bends over the back of the child's hand and occludes her index root.
    if phase=='pull':
        p.stamp(-5,-8,'..####','ppoooopp#','bppppppop#','sbppppppp#','assaaDspp#',
                '.aDDDDsop#','.....Dspo#','.....Dssb#','......DaD')
    elif phase in ('curl','yield'):
        p.stamp(-5,-7,'..ppooo##','bpppppppo#','sbpppbpppp#','asaaaDsppp#',
                '.aDDDDasoo#','......Dspo#','......DssD','.......DD')
    else:
        p.stamp(-5,-7,'..ppooo##','bpppppppo##','sbpppbppppo#','asaaaDspppp#',
                '.aDDDDaspoo#','......DassD','.......DDD')
    if raised:
        p.stamp(6,-2,'ppo','bppp','opbpp','bpppp','ssbbp','asass','Daaa')
    elif drop>=3:
        p.stamp(6,0,'opb','bpp','ssb','asa','DaD')
        if drop>=5: p.stamp(7,2,'spb','ssp','asa','Daa')
    if phase=='settle': p.stamp(-5,0,'..oppb','.psaaD','saDppp','aDppsD','DsaDaD')
    p.stamp(-16,-9,'.....oQ','....owQ','...owQ','..owQ','..oF','.oF','oF','o')
    if raised:
        q.stamp(10,-5,'....oow','...Qow','...Qow','...Qow','..Qow','..Qow','..Qow','.Qow','.Qow','.Qow','QFo','QFooF')
    else: q.stamp(10,-5,'Qoow','.Fow','.Qow','.Qow','..Qo','..Qo','..Qo','.QFo','.Fo')


def mum_arm(p,dx,dy,lag):
    # The elbow follows the wrist; the binding stays fixed to the wrist.
    ex,ey=dx-30-lag,dy-15+lag
    p.fill('Bnejk',(-8,-3,-1,2,4,6,7),(-5,-8,-6,-2,4,7,9),
           (1,-11,-9,-4,4,9,11),(8,-11,-8,-4,4,9,10),(12,-10,-7,-4,5,9,11),
           (ey-6,ex-12,ex-10,ex-4,ex+3,ex+6,ex+8),
           (ey,ex-9,ex-7,ex-4,ex+2,ex+5,ex+8),(ey+5,ex-6,ex-4,ex,ex+3,ex+4,ex+5),edge='#')
    p.stamp(-10,-6,'.....ik','...ik','..u','..u','.u','.u','u','u','u')
    sprig(p.at(-6,-1),True)
    q=p.at(ex,ey)
    p.stamp(-8,3,'ik..k','u..jk','u..je','...ek','..ek','..j')
    p.stamp(-10,9,'u..nnnn','u....nnne','u.....nnneee','u......nnneej','.u.....Bnneej','..u.....Bnneej','...u.....Bnnee')
    q.stamp(-9,-10,'....ee','....njje','....nnnek','.....nneek','......nnnk')
    across(q,'kjenB',(-7,-1,0,1,2,3,4),(-2,-9,-8,-4,0,4,8),(6,-8,-6,-3,2,7,10),
           (18+lag,-2-lag,-lag,4-lag,8-lag,12-lag,15-lag),(23+lag,2-lag,3-lag,8-lag,11-lag,14-lag,15-lag),edge='B')
    q.stamp(-7,-3,'..eejjkk','.neejk','.nej','.nn','.B')
    sprig(q.at(1,0),True)
    q=p.at(dx-34,dy-16)
    q.fill('Bgnegy',(0,21,22,23,24,25,26,27),(2,19,20,21,24,26,27,29),
           (5,17,18,19,22,24,25,29),(14,12,13,14,17,19,20,24),
           (16,13,14,15,16,18,19,21),(17,15,16,17,17,18,19,20),edge='#')
    q.fill('Fow',(5,26,27,28,29),(7,25,26,28,30),(13,21,22,24,26),(16,20,21,22,23))


def girl_arm(p,dx,dy,drop,raised):
    # from clasp to shoulder
    dy+=drop
    if raised:
        # Keep the lower fold visible beneath the collar. The binding leans into the wrist.
        q=p.at(0,dy)
        across(q,'ftRrd',(14,-3,-2,-1,2,4,6),(18,-3,-2,0,5,7,8),
               (dx,-4,-3,-1,4,7,9),(dx+3,-5,-4,-3,1,4,5))
        q.stamp(11,-6,'...###','..#woog#','..#wowgy#','..#wowgRy#','.#wowgRRg#',
                '.#wowgRrg#','.#wowgRrg#','#wowgRRg#','#wowgRrg#','#wowgRrg#',
                'wowFgRrg#','wowFgrg#','FoFagrg#','#Fagrg#','.#####')
        return
    across(p,'ftRrd',(11,dy-5,dy-4,dy-2,dy,dy+2,dy+5),
        (max(12,(dx+9)//2),dy-4,dy-3,dy-1,dy+2,dy+5,dy+7),
        (dx-4,-6,-5,-4,3,6,8),(dx+3,-5,-4,-3,1,4,5))
    q=p.at(-(drop//3),dy)
    q.stamp(11,-7,'..###','.#woo##','.#wowggy#','.#wowdrgRy#','.#wowdggRry#','..#woFdgRry#',
        '..#woFagRry#','..#ooFagRry#','..#ooFagRrg#','...#oFagRrg#','...#oFagRrg#','...#oFagrrg#','...#oFagrrg#','....#Fagrrg#','....#Fagr##','.....####')
    if dx>=25:
        p.stamp(dx-6,-4,'.fttf','Rftff','Rfff','RRr','Rr','r')
        bloom(p,dx-4,-3)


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

# Fingertips turn out of the palm; thumb crosses the curved middle/ring/little fingers.
FINGERS={
 'bend':(-5,0,('..assbppba','..asbpppba','.#sbpppppo#','.#sbppsbpo#',
                '#sbbppsDpp#','#sDsbbpDss#','#aDsbsDsap#','.DaDaDaba#','..#DaDaD#','....###')),
 'knuckle':(-4,-1,('....asbpb#','...asbpppo#','..aspppppoo#','.#sbppppbpo#',
              '#ssbppsDspo#','#aDsbbpbDa#','#sDasaaDsp#','#aasDpsssa#','.#aaDaDaa#','..##DD###')),
 'thumb':(-3,-3,('......##','.....#poo#','....aspppo#','...aspppppo#',
              '..aspppbsbp#','.#sspppppDs#','#sssbbssaDs#','#asaDaaDsp#','.#aaDpspas#','..#ssaDaa#','...#aaD##','....###')),
 'pad':(-3,-4,('......####','.....#ppoo#','....#ppppbo#','...asppppss#',
              '..asbppsbop#','.asbpppppaa#','.assbssaaDs#','.#asaDDspps#','..#sasbsaD#','...#aasbs#','....#aaD#','.....###')),
 'half':(-2,-5,('........###','.....###opp##','....#pppppboo#','...#pppbbsaDp#',
               '..asbpppsappD#','.asbppppooDs#','.assbspsaasb#','.asaDaaaDppb#',
               '..#asaDppbs#','...#asssaDa#','....#aaDaa#','.....#####')),
 'reach':(-2,-6,('..........####','........##oppo#','......##ppppbp#','....##pppbaaD#',
              '...#ppppsa###','..asbppppbpo#','.asbppppopbD#','.assbsssaDbp#',
              '.assaDaDopps#','..#asssDssD#','...#aasDpp#','....#aasaa#','.....#####')),
 'set':(-2,-7,('...........#####','.........##opppo#','.......##ppppbsp#','.....##pppbaaD##',
             '....#ppppsa###','...#pppppspo#','..asbppppppb#','.asbppppooDa#','.assbsssaDpp#',
             '.assaDaDppps#','..#asasDssD#','...#aasDpp#','....#aassa#','.....#####')),
 'ease':(-2,-6,('...........####','........###opppo#','......##ppppbbss#','....##pppbaaD###',
             '...#ppppss###','..asbppppppo#','.asbppppooDa#','.assbsssaDpp#',
             '.assaDaDppps#','..#asasDssD#','...#aasDpp#','....#aassa#','.....#####'))
}

# Inner half of cuff is in shadow. Foreground piping hides part of the wrist.
MOUTH={
 'bend':(-8,-6,('..ggyyyyyyyyyy','ggRRRRffffftty','yrrrrRRRRRfffg','gyyyyyyyyyyygg','Fooooowwwwwooo','FooFNNQQQNNFow','#oNQvDDDDvQNo#','.##QvDDDDvQ##')),
 'slant':(-6,-5,('..........gg','........gyyR','......gyyRRg','....gyyRrggo','..gyyRrggFow','gyyRrggFowQv','RrrggFowQvD','rggFowQvDD','gFowNQvD','owNQvD')),
 'roll':(-7,-7,('.........gy','........gyR','.......gyRo','......gyRow','.....gyRowQv','....gyRowQv','...gyRowQv','..gyRowQv','.gyRowQv','gyRowQv','yRowQv','RowQv')),
 'tip':(-7,-8,('....RRFooo','...RRFoowQ','...RRFowNQ','..RRFowNQv','..RRFowQv','.RRFowQv','.RRFowQv','RRFowQv','RRFowQv','RFowQv','RFowQv','FowQv','owQv')),
 'side':(-5,-7,('..Fooo','..FoowQ','..owwNQ','..owFQv','..owQvD','..owQvD','..owQvD','..owQvD','..owQvD','..owFQv','..owwNQ','..FoowQ','..Fow')),
 'point':(-8,-7,('..Foo#','..Foow#','..owwNQ#','..FowQvD','...owQvD','...owQvD','...FowQvD','....owQvD','....FowQvD','.....owQvD','.....FowQv','......owFQ','......FowN','.......Fo'))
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
    q.fill('gyRNow',*CUFF[cuff],edge='#')
    cx,cy,lip=MOUTH[cuff]
    q.stamp(cx,cy,*lip)
    if cuff in ('side','tip','point'):
        q.stamp(-4,-2,'..Dsbppp','.Dsppppb','Dassppbs','.Dasspss','..Daasa','...DaD')
    fx,fy,strokes=FINGERS[hand]
    q.stamp(fx,fy,*strokes)
    if cuff=='bend': q.stamp(-7,0,'FoNQ','FFQv','.oNQ','..##')
    if cuff=='slant': q.stamp(-6,1,'....owQ','...owQ','..owQ','.owQ','owQ')
    if cuff=='roll': q.stamp(-6,-1,'....owQ','...owQ','..owQ','.owQ','owQ')
    if cuff=='tip': q.stamp(-6,-5,'...owN','...owQ','..owQ','..owQ','.owQ','.owQ','owQ','owQ')
    if cuff=='side': q.stamp(-4,-4,'owQ','owQ','owQ','owQ','owQ','owQ','owQ','owQ')
    if cuff=='point': q.stamp(-6,-3,'owQ','owQ','.owQ','.owQ','..owQ','..owQ','...owQ','...owQ','....owQ')
    if cuff in ('tip','side','point'):
        q.stamp(-3,-2,'..asbp','.asbpp','.asbpp','.asbpp','..assb','...aa')
        if hand in ('half','reach','set','ease'):
            q.stamp(2,-1,'..bppp','.spppo','psssaD','.aDD')
    if ex>=8:
        p.stamp(ex-6,ey-5,'..ftt','..Rffft','...RrRf','...rr','.Rr','..r')
    bloom(p,3,-2)

def bloom(p,x,y):
    p.stamp(x,y,'..y','gywg','.Fy')


def sprig(p,kid=False):
    p.stamp(0,0,'........gc','......g.g','...ck.gy','....kg','....g..ck','...g.ck','..ggg','..g','.g')
    bloom(p,1,0)
    bloom(p,7,-3)
    if not kid:
        bloom(p,11,2)
        p.stamp(1,-5,'..k','..kc','...k','..k.g','...gg')


def shoe(p,kid,stance='flat',far=False):
    # Anchor on floor, at heel lift the toe stays at x + 10 (child +8).
    r='d' if kid else 'B'
    if stance=='toe' and kid:
        p.stamp(-7,-13,'....####','...#oFFy##','..#oowooFy#','.#dRFywooF##','.#rrRFyywyo#','.#drRftgoyg#','.#drrRffygR#','..#drrRffffR#','...#drrRgYgfR#','....#ddrrYffR#','.....#gdrrRffR#','......##gdrRRR#','........##gggg#','..........#####')
        return
    if stance=='toe':
        p.fill('Bnej',(-13,-7,-6,-3,1,2),(-9,-7,-5,-2,2,4),(-5,-3,0,4,7,9),
                   (-4,-1,1,4,9,11),(-2,2,4,7,10,12),(-1,4,6,8,10,12),edge='#')
        p.stamp(-3,-8,'g..j','.gk','..gg','....g','.....yf','......ygg','........gyg')
        return
    if stance=='heel':
        if kid:
            p.stamp(-6,-10,'..........####','......####fyyo#','..####Rpoyyffo#','.#rRfffffRYfyg#','#rRffgYffggg##','#rdrRyggg###','#rrrrg###','#ddgg#','#gg##','####')
        else:
            p.stamp(-8,-11,'..............######','.........#####jjjcc#','...######eeeejjjjkkk#','..#Bneeeeejykjyggggg#','.#BnneeeeyRyeegg####','#nBnnnnneeyggg##','#nBnnnBgggg###','#BBnggg####','#ggg###','####')
        return
    if stance in ('front','back'):
        p.fill('NrRf' if kid else 'Bnek',(-8,-5,-3,0,4,5),(-5,-6,-5,0,4,6),(-3,-7,-6,1,5,7),(-1,-6,-5,0,5,6),edge='#')
        p.stamp(-5,-2,'g........g','.gggggggg')
        if stance=='front': bloom(p,-2,-6)
        return
    if kid:
        p.fill('drRf',(-8,-6,-5,-1,3,5),(-5,-6,-5,-1,5,7),(-4,-6,-4,0,5,9),(-3,-6,-4,0,6,10),(-1,-6,-3,6,9,10),edge='#')
        p.stamp(-5,-7,'FoooooFFg','...gFFggg','r....Rgygfftt','d.....ywy..ftt','d.....fgf....t','gggggggggyyyyyg')
    else:
        p.fill('Bnej',(-10,-7,-6,-2,4,5),(-6,-8,-7,0,5,8),(-5,-8,-7,2,7,11),(-4,-8,-6,3,8,13),(-2,-8,-6,3,10,14),(-1,-8,-6,4,9,13),edge='#')
        p.stamp(-7,-7,'kcccjjkjggg','...jjjg....gygg','.....gRyg......cyy','......rr..........k','i..................j','gggggggggggggggggggg')
    if far: p.run(r,-3,-5,5)


def leg(p,kid,foot,side,far=False):
    x,y,pose=foot
    toe=pose=='toe'
    a=max(-6,min(6,x)) if kid else side*8
    k=(x+a)//2+(6 if toe else 4 if y<(33 if kid else 62) else 1)
    end=y-(11 if toe else 6)
    if kid:
        p.fill('vvqQ' if far else 'vqqQ',(-3,a-8,a-4,a,a+7,a+8),
               (5,a-8,a-4,a,a+7,a+9),(10,k-7,k-4,k+3,k+7,k+8),
               (13,k-6,k-3,k+2,k+5,k+8),(16,k-7,k-3,k+3,k+6,k+7),
               (end,x-6,x-3,x+2,x+4,x+5),edge='#')
        p.stamp(k-4,10,'.....vvv','...vvv','..vv....Q','..v....N','...v..Q')
        if end>19:
            p.stamp(k-4,14,'.......qQ','....vvv','..vqQQ','...q')
            p.stamp(x-5,end-3,'..q.vvvq','..vvvvv','..qqqqqq')
        if far: p.fill('v',(2,a-7,a+3),(10,k-6,k+1),(end,x-5,x))
    else:
        p.fill('PBn',(25,a-8,a-2,a+4,a+7),(end,x-7,x-2,x+3,x+5),edge='#')
    shoe(p.at(x,y),kid,pose,far)


def skirt(p,sway):
    q=p.at(sway,0)
    p.fill('PBnBenBenBej',(-6,-19,-16,-11,-8,-8,-4,-2,1,4,7,12,16,18),
        (21,sway//2-23,-20,-17,-14,-11,-6,-2,2,7,9,13,18,21),
        (47,sway-30,sway-26,sway-21,sway-18,sway-15,sway-9,sway-5,sway+1,sway+7,sway+10,sway+15,sway+23,sway+26),
        (51,sway-23,sway-22,sway-19,sway-18,sway-14,sway-8,sway-5,sway+1,sway+7,sway+10,sway+15,sway+19,sway+20),
        (53,sway-12,sway-12,sway-12,sway-12,sway-12,sway-8,sway-5,sway+1,sway+7,sway+10,sway+13,sway+13,sway+13),edge='#')
    q.fill('E',(21,-20,-19),(37,-25,-23),(47,-29,-27))
    q.fill('k',(27,18,19),(45,23,25),(47,24,25))
    q.fill('n',(23,-14,-13),(36,-16,-14),(47,-18,-16))
    q.fill('j',(28,8,9),(38,8,10),(46,10,11))
    q.fill('e',(33,15,16),(48,17,19))
    q.fill('n',(25,-3,-2),(47,-4,-2),(50,-5,-2))
    q.fill('E',(34,13,14),(47,14,16),(49,15,16))
    for side in (-1,1):
        a=q.at(0,0,side)
        a.stamp(0,45,'......................gggg','.................ggggg','.............gggg','ggggggggggggg')
        a.stamp(0,48,'......................gg','.................ggggg','.............gggg','ggggggggggggg')
        a.stamp(4,47,'..B...n...k','..B...n...k','..B...n...k','..B...n...k')


def jacket(p,kid,seam,lean):
    s=lean
    if kid:
        p.fill('drRft',(-26,s-9,s-4,s,s+5,s+8,s+10),(-23,s-14,s-10,s+2,s+9,s+13,s+14),
               (-14,s-14,s-11,s-5,s+5,s+13,s+15),(-8,-13,-10,-5,6,13,14),
               (2,-17,-14,-5,4,14,16),(6,-18,-14,-4,6,16,18),(9,-13,-10,-4,4,11,13),edge='#')
        p.stamp(-17,3,'ggg............................yyy','rrrggggggggggggggggggggggggggggRRR','ddrrrRRRRRRRRRRRRRRRRRRRRRRRrrrrrr','gggg..........................gggg','...gggggggggggggggggggggggggggg')
        p.stamp(-11,-9,'rrRrf','drr','dr','drrR','.rRRf')
        p.stamp(7,-6,'...t','.fft','..ffft','...ftt')
        sprig(p.at(-12,-5),True)
        if seam is not None:
            p.fill('dy',(-23,s+seam-1,s+seam,s+seam+1),(0,seam-1,seam,seam+1),(8,seam,seam+1,seam+2))
            for y in (-18,-9,0):
                p.stamp(min(10,seam)-4+round(y*s/-23),y,'.gg.y..g','gYYyYyyYg','.ga.g..g')
        else:
            p.fill('R',(-22,-1,0),(3,0,1))
            sprig(p.at(-6,-15),True)
    else:
        p.fill('Bnejk',(-44,s-11,s-8,s-3,s+5,s+10,s+11),(-40,s-17,s-11,s-3,s+7,s+14,s+16),
            (-31,s-19,s-13,s-4,s+7,s+17,s+19),(-22,s-18,s-14,s-5,s+9,s+17,s+18),
            (-13,-17,-14,-5,9,16,17),(-4,-19,-14,-5,9,17,18),
            (11,-24,-21,-5,9,21,23),(17,-27,-23,-7,11,23,26),
            (20,-21,-19,-7,10,21,22),(22,-13,-13,-7,10,13,13),edge='#')
        p.stamp(-15,-5,'.njjk','..eejk','..ejj','..ej','..e')
        p.stamp(9,2,'.ej....jk','.ejj....jk','..jj.....jk','.........kk')
        p.fill('j',(-15,-11,-9),(-11,-13,-3),(-10,-9,-7))
        p.fill('n',(-10,5,6),(-5,11,14),(-3,14,16))
        for side in (-1,1):
            a=p.at(0,0,side)
            a.stamp(0,14,'......................ggy','..................gggg','..............gggg','gggggggggggggg')
            a.stamp(0,17,'......................gy','..................gggg','..............gggg','gggggggggggggg')
        if seam is not None:
            p.fill('Bgk',(-38,s+seam-1,s+seam,s+seam+1,s+seam+2),(-12,seam-1,seam,seam+1,seam+2),(21,seam,seam+1,seam+2,seam+3))
            for y in (-32,-19,-6):
                p.stamp(min(11,seam)-6+round(y*s/-38),y,'..gg..y..gg','ggYYgyYygYYgg','..gn..g..gn')
            sprig(p.at(-16,5))
            sprig(p.at(12,6),True)
        else:
            p.fill('n',(-38,0,1),(16,-1,0))
            sprig(p.at(-7,-30))
            sprig(p.at(19,5,-1))
            sprig(p.at(-19,5))


def collar(p,kid,back):
    p.fill('QNFow',(-6,-10,-8,-5,2,8,11),(-4,-14,-11,-9,-1,8,14),
           (0,-14,-12,-8,-3,4,14),(4,-11,-9,-6,-2,5,12),
           (6,-6,-4,-2,1,4,7),edge='#')
    p.stamp(-10,1,'F..F..ow','..oF.o','..F...w','.....o')
    if not back: p.stamp(2,4,'..g','.Ryg','gyRr','.gg')


def rest_arm(p,kid):
    if kid:
        p.fill('drRft',(-5,-4,-2,0,3,5,6),(-1,-6,-4,-2,4,6,7),
            (11,-4,-3,0,6,9,10),(19,-4,-1,2,8,10,11),edge='#')
        p.stamp(-2,11,'...gggggggyyy','ggg','....rRRRf','...gggggggyy','ggg')
        p.fill('Fow',(17,-4,2,8,11),(21,-3,2,9,11),edge='#')
        p.stamp(-1,22,'.#########','.aspppop#','#ssppppp#','#sappsbp#','.aapaps#','..#asa#','...###')
        bloom(p,-1,1)
    else:
        p.fill('Bnejk',(-7,-4,-2,1,4,5,7),(-3,-8,-6,-2,4,7,9),
            (7,-9,-7,-1,5,9,10),(21,-6,-4,1,8,11,12),(26,-7,-6,0,7,11,12),
            (41,-6,-4,1,9,13,14),edge='#')
        p.stamp(-6,19,'Bnnnnneejjkk','..BBnnnnee','.....BBBB','...nnnee','..neejjj','..jj')
        sprig(p.at(-6,1),True)
        p.stamp(-6,33,'.......gggggggggggyy','ggggggg','......BBnneejjj','......gggggggggyyyy','gggggg')
        p.fill('Fow',(39,-6,-1,8,14),(43,-5,-2,9,14),edge='#')
        p.stamp(-2,44,'###########','#appppppow#','#spppspppo#','#ssppspspp#','#aapspspsp#','.#aspspsps#','..#asspap#','...#aas##','....###')

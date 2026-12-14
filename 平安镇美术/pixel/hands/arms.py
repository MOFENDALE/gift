"""斜袖与肘部近景，坐标均为原像素。"""
from board import HD, event, place, sheet, text, red, blue, tea
from paint import HERE, Image, sprite, stamp


def arm(n):
    a=Image.new('RGBA',(80,64))
    if n in (5,10,19):
        stamp(a,34,23,'''
...............................gtttRr
..............................gttttRr
............................gttRRRrrr
..........................gttRRRRRrrr
........................ttRRRRrrRrrdd
......................ttRRRRrrrRrrrdd
....................ttRRRRrrrRRrrrddd
...................tRRRRrrrRRRrrrdddm
.................ttRRRrrrrRRrrrrdddm
...............ttRRRrrrrRRRrrrrdddm
..............tRRRrrrRRRRRrrrddddm
............tRRRrrrRRRRRrrrrddddm
...........tRRRrrRRRRRrrrrrddddm
.........ttRRrrRRRRRrrrrrrddddm
........ttRRrRRRrrrrrrrrrddddm
......ttRRrRRrrrrrrrrrrdddddm
.....ttRRRrrrrddrrrrrrdddddm
....ttRRrrrrddrrrrrrrdddddm
...tRRrrrrddrrrrrrrrdddddm
..tRRrrrdddrrrddrrddddddm
.rrrddddddrrdddrdddddddm
.rrdddmdddddddddddddddm
.rddmmdddddddddddddddm
.ddmddddddddddddddddm
.mddddddddddddddddmm
.mmddddddddddddddmm
.mmmddddddddddddmm
..mmmmdddddddddmm
...mmmmmmmmmmmmm
....mmmmmmmmmm
......mmmmmm''')
        stamp(a,55,25,'''.............RRrr
.............Rrrr
.............rrrd
.............rrdd
.............rddd
............rdddm
...........rddddm
..........rdddddm
.........rdddddm
........rdddddm
.......rdddddm
......rdddddm
.....rdddddm
....rdddddm
...rdddddm
..rdddddm
.rdddddm''',False)
        a.alpha_composite(sprite(n,0)[1],(2,0))
        stamp(a,16,24,'''
............mmmmm
.........mmmyyggmm
......mmmyyfffgdmmm
...mmmyyfffgggmmggmm
.mmyfffgmmmmdgggmmmd
myffgmmmgmmmmmymmmmd
mgmmmmmmyygmgymmmmdmr
mmmmmgyyhyggmmmmmmdmr
.mmmymgmyggmygmmmmdmrr
.mmgmmmggmmmmmmmddmmrrr
..mgmmgmmygmmmddgggrrdr
..mmmggmygmmggggddrrrddr
...mmymmmggggdddrrrRrddr
...mmmyyyddrrRRRrrRrddddr
....yygtrRRRRrrrrRrrrdddr
....gttRRRrrrddRRRRrrddddr
.....tyRRrrrdRRRRRrrddrdddr
.....gtRrrdRRRRRrrrrdrrrdddr
......gtrrRRRrrrrrdrrrrddddd
.......tRRRrrrrrdrrrrrdddddd
.......gtRRrrrrdrrrddddddmdd
........gtrrrdrrrrdddmmmrddm
.........gtrdrrrddmmmrrrddmm
.........gtrrrddddrrrddddmm
..........gtrrddrrrdddddmmm
...........gtrrrdddddddmmm
............gtrdddddddmmm
.............gtrdddddmmm
..............gtrddmmmm
...............ggddmmm
.................mmm''')
    elif n==11:
        stamp(a,2,9,'''
.jjjkkj
.jTjjjjjjk
.jTTjjjjjjjjkk
.jjTjjjjjjjjjjjj
.jjTTjjjjjjjjjjjjjk
.TjTjjjTTTjjjjjjjjjjjk
.TjTjjjjTTTTjjjjjjjjjjjk
.TjjjTTjjTTTTTTjjjjjjjjjj
.TTjjjTTjjjjTTTTTTjjjjjjjj
.TTTjjjTTTTjjjTTTTTTTTjjjjj
.TTTTjjjjTTTTTjjTTTTTTTTTTT
.TTTTjjjjjjTTTTTTTTTTnnnnnn
.TnTTjjjjjjjjTTTTTnnnnnnnnn
.nnTTTTTTTTTTTnnnnnTTTTTTTn
.nnTTTTTTTnnnnnTTTTTTTTTTnn
.nnnTTTTTTTTTTTTTTTTTTnnnnn
..nnnnTTTTTTTTTTTTnnnnnnnnn
....nnnnnnnnnnnnnnnnnnnnnnn
.......nnnnnnnnnnnnnnnnnnnn
..........nnnnnnnnnnnnnnnnn
..............nnnnnnnnnnnnn
.................nnnnnnnnnn
....................nnnnnnn''')
        stamp(a,52,20,'''
......................yy
....................yttt
..................yttRRR
...............yyttRRRRR
.............yttRRRRRrrR
...........yttRRRRrrrRRR
.........yttRRRrrrrRRRRR
.......yttRRrrrrRRRRRrrr
.....yttRRrrrRRRRRRrrrrd
...yttRRRRRRRRRRrrrrrddd
..yttRRRRRRRrrrrrrrddddd
.tRRRRRRRRrrrrrrrddddddd
.RRRRRrrrrrrrrdddddddddm
.rrrrrrrrrrddddddddddmmm
.rrrrrrrrddddddddddmmm
.rrrrddddddddddddmmm
.rddddddddddddmmm
.dddddddddddmmm
.dddddddmmmm
.ddddmmmm
.dmmm''')
        for t in sprite(n,0): a.alpha_composite(t,(15,6))
        stamp(a,52,38,'g.yg .ggg gyhyg .ggg .g .g yg yg yg yg')
    else:
        a.alpha_composite(sprite(n,0)[1],(33,2))
        stamp(a,5,18,'''
....................................yt
...................................yttt
..................................yttttt
................................ytttRRRRt
...............................yttRRRRrrtt
.............................yttRRRRrrrRRRr
............................yttRRRrrrRRRRRr
...........................yttRRrrrRRRRRrrr
.........................yttRRrrrRRRRRrrrdd
.......................yttRRrrRRRRRrrrrddd
.....................yttRRrrRRRRRrrrrddddd
.ttt...............yttRRrrRRRRRrrrrddddd
.ttRtt...........yttRRrrRRRRRrrrrdddddd
.tRRRRttt......gttRRrrRRRRRrrrrdddddd
.RRRRRRRRtt..gttRRrrRRRRRrrrrdddddd
.RRRRrrrRRRtttRRrrRRRRRrrrrdddddd
.RRRRRrrrrRRRRrrRRRRRrrrddddddd
.rRRRRRrrrrrRRrrRRRrrrddddddd
.rrRRRRRRrrrrrRRRrrrddddddd
.rrrRRRRRRRrrRRrrrddddddd
.rrrrRRRRRRRRrrrrddddddd
.ddrrrRRRRRRrrrrdddddd
...ddrrrRRRRrrdddddd
.....ddrrRRrrddddd
.......ddrrrddddd
.........ddddddd
...........ddd''')
        stamp(a,36,17,'''.........yhf
.......yyhff
.....yyhhffff
...yyhhrrgfff
.yyhhrgrrrgfff
.yfrggrggrrgff
.tyrrrggrgrrgff
..tyrrrgggrrgff
..gtyrrrggrrrgff
...gtyrrrgggrgff
...gtyrrrgggrrgff
....gtyrrrgggrgff
....gtyrrrgggrrgf
.....gtyrrrggggr
.....gtyrrrggr
......gtyrrr
......gtyr
.......g''')
    return a


def compare():
    im=sheet('肘、袖、掌   ·   近景对照','左为 V2.2 裁片     /     右为 V2.3 斜袖重画 · 原粒 ×8',1776)
    before=[Image.open(HD/'family/granny.png').crop((815,200,1598,1460)),event(28).crop((287,895,1047,1505)),event(79).crop((950,629,1617,1167))]
    captions=[('沈阿婆    /    收指招呼','掌侧先过，拇指从右侧绕出。','滚边顺着前臂斜切，压住掌根。','肘内侧加深，袖纹只留一枝梅。'),('林晚娘    /    母女牵手','大手盖住虎口，小手反扣。','两袖一高一低，各自收向腕口。','手组共用位移，灯绳从小袖垂下。'),('阿禾    /    伸指','肘先提，拳心仍收着三指。','袖口随小臂倾斜，指根露暗面。','末节最后伸直，留出指尖的去路。')]
    for i,n in enumerate([10,11,9]):
        y=194+518*i
        im.paste('#c6a387',(72,y,1974,y+2))
        b=before[i];b.thumbnail((570,456));im.paste('#344356',(76,y+30,646,y+486));im.paste(b,(361-b.width//2,y+258-b.height//2),b)
        place(im,arm(n),1008,y+248,8)
        c=[red,blue,'#b03424'][i]
        text(im,1372,y+118,captions[i][0],40,c,style='serif')
        for j,l in enumerate(captions[i][1:]):text(im,1372,y+212+j*61,l,30)
        text(im,1372,y+421,['granny.png     /     招手侧','event.cjs     /     F028','event.cjs     /     F079'][i],24,tea)
    im.save(HERE/'compare.png')

if __name__=='__main__':
    compare()

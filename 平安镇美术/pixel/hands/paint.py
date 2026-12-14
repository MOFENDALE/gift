"""手部原色稿。每个字符是一粒像素；不描曲线，不对手做缩放。"""
from pathlib import Path
from PIL import Image, ImageColor

HERE = Path(__file__).resolve().parent
P = dict(zip('#asfhgydmrRtnTjkuBVwlp', '''301e32 c75b4b e58a61 ffca85 fff0c9 e39741 ffcb58
721e3b 48223f af2435 df3932 ff6332 103242 144859 21897a 50b593 506092 27314a 31536d a1dfb2 684560 915063'''.split()))
INK = {k:ImageColor.getrgb('#'+v)+(255,) for k,v in P.items()}
POSE = {}
for block in (HERE/'clusters.txt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
    header,*rows = block.splitlines()
    num,name,who,way,*offsets = header.split()
    assert len(offsets)==3 and int(num)==len(POSE)+1
    cols = [[],[],[]]
    for row in rows:
        assert len(row.split())<=3
        for col, s in zip(cols,row.split()):
            assert set(s)<=set('.asfh')
            col.append(s)
    POSE[int(num)] = name,who,way,list(map(int,offsets)),cols


def stamp(im, x, y, rows, border=True):
    if isinstance(rows,str):
        rows=rows.split()
    pts={(x+i,y+j):INK[c] for j,row in enumerate(rows) for i,c in enumerate(row) if c!='.'}
    if border:
        for u,v in pts:
            for a,b in ((u,v-1),(u-1,v),(u+1,v),(u,v+1)):
                assert 0<=a<im.width and 0<=b<im.height,(a,b,rows)
                im.putpixel((a,b),INK['#'])
    for p,c in pts.items():
        im.putpixel(p,c)


# 衣袖沿腕横切；绛袖绣梅，青袖织叶，童袖双滚边。
CUFF = {
'沈':('''...mmmm######mmmm
.gyhffffgggggggggm
yygggddmmmmmmddggy
ddmmmmmmmmgmmmmmmmd
dmmmmygmyhyymgmmmdm
mmmgyhyymygmgdmmmmmm
mmggmyggggggmmmmmmdm
dmmmgmmmmdmgymmmmddm
ddmmmmmmmmmggmmmdddm
yygggggggggggggggggm
rtyyygggggggggddddmm
rttRRrrrddrrddddddmm
rRRrrrddddddrddddmm
drrrddrrddddddddmmm
ddddrRrddrrddddmmm
ddrRrrrdddddmmmmm''','''.mmmm####mm
.yhffgggggm
ygggmmmmggm
dmmmygmmmmdm
mmgyhymgmmmd
mggmgmgmmmmd
mmmmmgymmmdm
yggggggggggm
rtyyygddddmm
rRRrrrdddmm
drrddrrddmm
dddrrdddmm''','''.mm##m
yffggg
dmgymm
mygmmd
gggggm
trrddm
rrddm'''),
'林':('''...TTT######TTTT
.yhffffffgggggggT
ygggnnnnnnnnnngggg
jTTnnnnnnnknnnnnTTn
jTnnnkkTnkwTnngnnnTn
Tnnnkwknjknngknnnnnn
TnnnnjggggggTnnnnnTn
TnnnggnnTnkkjnngnnTn
jTngnnnnnnjknnnnTTTn
yggggggggggggggggggn
kkjyyyygggggggTTTTnn
kjjjjjjTTTjjTTTTTTnn
jjjTjjjTTTTTTTTTnnn
jjTTjjTTTjjTnnnnnnn
TTTjjTTTTTnnTTnnnn
TjjjjTTTnnnnnnnnn''','''.TTn####TT
.yhfffggggT
ygggnnnnggg
jTnknnknnnTn
Tnkwnggnknnn
TnnggTjknnnn
TngnnnTnnnTn
yggggggggggn
kjyyyggTTTTn
jjjTTjjTTnn
jjTjjTTTnnn
TTjjTTTnnn''','''.Tn##n
yffggg
TnkjnT
njgnnn
gggggn
kjjTTn
jjTTn'''),
'禾':('''.ddm#####ddm
.yhfffffffggg
yfffffffffgfgd
gggrrrrrrrrggd
yffggrrrrrgggd
yffffffffffffd
ttggggggggggrd
tttRRRRrrrddrd
tRRRrrrRrrrdd
RRrrrRRrrddd
rrrRRrrrddd''','''.dm###md
yhfffggg
ffffgfgg
grrrrrrd
yffffffd
tggggggd
ttRRrrrd
RRrrrdd''','''.d##d
yffgg
grrrd
ygggd
tRrr''')}


def sleeve(im,x,y,who,way,d):
    tile=Image.new('RGBA',(48,48))
    art=CUFF[who][d].split()
    stamp(tile,24-max(map(len,art))//2,23,art)
    if way=='↓':
        tile=tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM); y+=1
    elif way in '→←':
        tile=tile.transpose(Image.Transpose.TRANSPOSE)
        if way=='→':
            tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT); x+=1
    im.alpha_composite(tile,(x-24,y-24))


def sprite(n,d):
    name,who,way,offs,cols=POSE[n]
    hand=Image.new('RGBA',(48,48)); obj=hand.copy(); cloth=hand.copy()
    x,y={'↓':(24,19),'↑':(24,28),'→':(19,24)}[way]
    if n==14: y=18
    if n==11: x=(16,18,20)[d]
    if n==13: y=29
    if n==15: y=21
    if way=='→': stamp(hand,x,y-offs[d],cols[d])
    else: stamp(hand,x-offs[d],y if way=='↓' else y+1-len(cols[d]),cols[d])
    sleeve(cloth,x,y,who,way,d)
    if n==11:
        # 小手反扣，母指在前压住虎口。
        z=x+(18,13,8)[d]
        stamp(hand,z-(11,9,5)[d],y-(2,1,1)[d],('''.ff.....fff fhff...ffff sffffffffff .ssffsssfff sfhssffffff .sfffffffss sfhsssssffa .sffffsssaa ..assssaa ....aaaa''',
            '..ff..fff .sffffffs .ffssfffs .ssfffsaa .fssssa ..aaaa','ff..f sffff .sssa')[d])
        stamp(hand,x+(7,4,2)[d],y-(4,3,2)[d],('ffhff .fffff ..sffhf ...sfff ....aa','ffff .ffhf ..ssa','ff .sf')[d])
        sleeve(cloth,z,y+(3,2,1)[d],'禾','←',d)
    if n==12:
        edge=x+(12,7,4)[d]
        stamp(obj,edge,y-(17,11,6)[d],(['garrdrdmdmm']*34,['grrddmm']*22,['grdm']*12)[d])
        stamp(obj,edge+(3,2,1)[d],y-(14,9,5)[d],('.ggy. gyhyg gyyyg .ggg','gfy yyg gg','y')[d])
        stamp(hand,edge-(5,3,2)[d],y-(11,7,4)[d],('..fhf .fhhh fffff ffffs sffsa','ffh fff ssa','ff ss')[d])
        stamp(hand,edge-(5,3,2)[d],y-(7,5,3)[d],('sffsa sssa ffs','sfa sf','sf')[d],False)
    if n==13:
        stamp(obj,x-(4,2,1)[d],y-(17,11,6)[d],('''.....yyyyyyyyyyyyyyyyyyy
..yygfffffftytttttyfffffgggg
yyffgtyfffyytyfftyfftttgyyygyy
wyyyyyyyyyyfffffffffyyyyyyyggw
wwhhhhhhhhhhhhhhhhhhhhhhwwwwww
.wwwwwwwwwwwwwwwwwwwwwwwwwwu
.wwuuhhhhuuhhhhhuhhhhhhuuuwu
..whhuuhuhhhhhuuVuuhhhuhhuw
...whhhuhhhuuVuuVuVuuwhhwu
....wwhhhhwwwhhVhhuwwwuuu
.....uwwwwwwwwwwwwwuuuuu
.......uuuuuuuuuuuuuuu
.........VwwwwwwwVVV
.........VuuuuuuuVVV''','''...yyfyfffytttfyy
.yyfffffffftyfffggy
yyygggyyyyyyyggggggg
wwhhhhhhhhhhhwwwwww
.wwhhuuhhuhhhhuuww
..whhuuhuuuwhhwwu
...wwwhhuhhwwwuu
....uuwwwwuuuuu
......VwwwwwV''','..yfffyy. fyfffffggg whhhwwwww .wwuwwuu ..uuuuu ...Vww')[d])
        stamp(hand,x+(1,0,0)[d],y-(11,7,4)[d],('..#aa# .#fhff# .sfhff# affffs# sfffs# sfffa# asff# asff# asfff assf','..#aa .sfhf# .fffa# sffs# sff# sff','ff# ff# sf sf')[d],False)
    if n==14:
        stamp(obj,x-(15,10,6)[d],y+(6,4,2)[d],('''..........yyyyyyyyyyy
........yygggggggggggyyg
......yygaaaaaaaaaaaagggg
....yyga...............agg
...yga..................agg
..yga....................agg
.yga......................agg
.yga......................agg
yga........................agg
yga........................agg
yga........................agg
yga........................agg
ffffyyyyyyyyyyyyyyyyyyyygggggg
gggggggggggggggggggggggggggggg
.agyyaggayyyagggayyyagggaygga
.aggayyyaggayyyaggayyyaggayga
.ayyaaggayyyaggayyyaggayyyaga
..gagggayyyagggayyyaggayyyag
..aaaggggagggggaggggaggggaaa''',
        '......yyyyyyyy ....yyggggggggy ...yg.........ag ..yg...........ag .yg.............ag yg...............ag yg...............ag yg...............ag fyyyyyyyyyyyyyyyyyy ggggggggggggggggggg .ayggyyagyyagyyagg .gagyaggyaggyagyag ..ggagggagggagggg',
        '...yyyyyy ..g......g .y........g y..........g fyyyyyyyyyyg gggggggggggg .agyagyagyg')[d])
    if n==15:
        stamp(obj,x+(1,1,0)[d],y+(4,2,1)[d],('''.......llllllBBllllll
.....llBBBllBBBlluBBBl
...BlBBuullBBBlluuBBBBB
..BBBuullBBBllluBBBBlBBB
.BBBullBBBBlluBBBBllBBBB
BBBlluBBBBlluBBBBlllBBBBB
BBllBBBBBBllBBBllllBBBBBB
BBBBBBBBBBBBBBllBBBBBBBBB
BBBBBBBBBBBBBBBBBBBBBBBBB
BBBBBBBBBBBBBBBBBBBBBBBBB''','....llBBlll ...lBBluBBBB ..BlluBBBBlBB .BBluBBBlBBBB BBBBlBBllBBBBB BBBBBBBBBBBBBB BBBBBBBBBBBBBB','..lBB ..BBll .BlBBBB BBBBBBB')[d])
    if n==16:
        stamp(obj,x+(4,2,1)[d],y-(11,7,4)[d],('''.............tttygg
..........tttRRRrggg
........ttRRRRRRrrggd
.......tRRRRRRRRRRggd
......tRRRRRRRrrrRRrd
.....tRRRRrrrRRRrrRrd
....tRRRRrrRRRRRrrRrd
....RRRrrrRRRRRRRrrrd
...tRRrrrRRRRRRRRRrrd
...RRrrrRRRRRRRRRRrrd
..tRrrrRRRRRRRRRRRrrd
..RRrrrRRRRRRRRRRRrrd
..RRrrRRRRRRRRRRRrrrd
..RrrrRRRRRRRRRRRrrrd
..RrrrRRrRRRRRRRRrrrd
.RRrrRRrrRRRRRRRRrrrd
.RRrrRrrRRRRRRrrRrrrd
.RRrrrrRRRRRRrrrRrrrd
.RRrrrrRRRRRrrrRrrrdd
.RrrrrRRRRRrrrRrrrddd
.rrrrrRRRrrrrRrrrdddd
.rrrdrrRrrrrrrrrddddd''',
            '........tttg ......ttRRrgg .....tRRRRRgg ....tRRRRRRrg ...tRRRRrrRrd ..tRRRRrRRRrd ..RRRRrRRRRrd .tRRRrRRRRRrd .RRRrRRRRRrrd .RRrrRRRRRrrd .RrrRRRRRrrrd .rrRRRRRrrrrd .rrRRRRrrrrdd .rrrRRrrrrddd',
            '.....tg ...tRRg ..tRRRr .RRRRRr .RrRRrd .rrRRrd .rRRrrd .rrrddd')[d])
    return obj,hand,cloth


def render():
    atlas=Image.new('RGBA',(384,432)); layers=[atlas.copy() for _ in range(3)]
    assert len(POSE)==22
    for d in range(3):
        for i,n in enumerate(POSE):
            pt=(i%8*48,(d*3+i//8)*48)
            obj,hand,cloth=sprite(n,d)
            assert all(c[-1] in (0,255) for _,c in hand.getcolors())
            assert Image.composite(hand,Image.new('RGBA',hand.size),cloth).getbbox(), (n,d,'wrist')
            if 12<=n<=16:
                assert Image.composite(hand,Image.new('RGBA',hand.size),obj).getbbox(), (n,d,'contact')
            for layer,frame in zip(layers,(obj,hand,cloth)):
                layer.paste(frame,pt);atlas.alpha_composite(frame,pt)
    for name,im in zip(['props','skin','sleeves','atlas'],[*layers,atlas]):
        im.save(HERE/(name+'.png'))
        assert Image.open(HERE/(name+'.png')).tobytes()==im.tobytes()
    return atlas

if __name__=='__main__':
    render()

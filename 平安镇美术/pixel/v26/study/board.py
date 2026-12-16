"""V2.6 原理板。仅用人工记录和原创图形，不读参考图。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

paper, ink, tea, red, gold, gray = '#fcf4df','#203838','#146a63','#af392c','#e8ad4a','#526963'
im = Image.new('RGB', (1920, 2470), paper)
d = ImageDraw.Draw(im)


def text(x, y, s, size=33, color=ink, bold=False, anchor='lt'):
    f = ImageFont.truetype('msyhbd.ttc' if bold else 'msyh.ttc', size)
    assert d.textbbox((x,y),s,font=f,anchor=anchor)[2] <= im.width - 40, s
    d.text((x,y),s,font=f,fill=color,anchor=anchor)


def line(y):
    d.line((76,y,1844,y), '#b8b39e', 2)


def title(y, num, heading, source):
    line(y)
    text(78,y+34,num,41,red,True)
    text(162,y+30,heading,45,ink,True)
    text(1840,y+41,source,29,gray,anchor='rt')


d.rectangle((0,0,1919,229),ink)
text(78,42,'人物原画观察    /    平安镇   2.6',33,gold,True)
text(78,111,'先量人，再看衣角什么时候停',76,paper,True)
text(1840,156,'DNF    /    官方样本实测  ·  自绘原理示意',32,paper,anchor='rt')
# 标记线为源图行号，胸胯宽度和侧身用意向块表示，不临摹轮廓。
title(262,'01','同高看分段，别把装饰算作头骨','01  女圣职者修改稿     /     02  西海岸     /     03  育儿活动')
for x, head, total, tag, label in [(88,15,115,'素体研究','颅顶至颏'),(448,21,129,'街边人物','帽顶至颏'),(808,21,39,'活动小孩','去髻至颏')]:
    h=round(420*head/total)
    for i in range(0,420,h):
        d.rectangle((x,380+i,x+56,min(798,378+i+h)),red if i==0 else [tea,'#76a597'][(i//h)%2])
    text(x+78,393,tag,35,ink,True)
    text(x+78,455,label,28,gray)
    text(x+78,504,f'{head} / {total} px',31,ink)
    text(x+78,621,f'≈ {total/head:.1f}',52,red,True)
    text(x+78,701,'个头高',30,red)
for y, section, value in [(388,'颅顶 · 颏','312 → 326'),(453,'肩峰 · 腰','332 → 348'),(518,'胯下 · 膝','363 → 389'),(583,'踝 · 鞋底','417 → 426'),(648,'肘 · 腕','351 → 367'),(713,'指端','376')]:
    text(1200,y,section,32,gray)
    text(1790,y,value,34,tea,True,'rt')
text(1200,778,'01   画右臂  /  源图 y 近读，±1–2 px',28,gray)
text(84,855,'采用：给肩留斜度，肘靠腰，腕到胯旁。先看颈肩与膝位，再加髻、围领、长袄。',35,tea,True)
title(950,'02','把轮廓让给动作，把颜色留给转折','自绘局部试验    /    不是官方角色或调色板')
# 每个面片都是自画原格，边缘仅在暗侧断续加深。
palette={'k':'#302338','s':'#50344a','v':'#83536a','d':'#be6150','t':'#ed9568','a':'#ffca89','w':'#ffedc0','g':'#2c6865','m':'#42948a','l':'#8bb69b','r':'#bb3739','o':'#e77b36','b':'#254246'}

def detail(x, rows, name, note):
    for j,row in enumerate(rows):
        for i,key in enumerate(row):
            if key!='.':
                u=x+16*i; v=1093+16*j
                d.rectangle((u,v,u+15,v+15),palette[key])
    text(x,1420,name,37,red,True)
    text(x,1484,note,29,ink)


detail(90, [
'.....kkkkkkkkk','...kksskkkssssk','..ksvvsssssksvsk','.ksvvsskskkksssks','.kvsskkkskdtakssk','kskkkskkdtaaatkkk','kksskkdtaaaaaatk','kskktdaaaasssaatk','kkkadtaaadaaaaatk','kskttaaaakkkkaatk','ksdattaasawkkwats','ksdtddtatatkktaat','kkkddtttaaaaattttd','kskrodtataaaaatad','kskwoddttaaasstd','.ksg..sdttttadd','.k.m....sdddss','...b'], '脸  /  暗处接线','鬓角吃边，眼白留一粒。')
detail(537,[
'..bbbb........ggg','..bgmml......gmlm','..bgmmlg.....gmlm','..bgmmlg....bgmlg','.bggmmlg....bggmg','.bgmgmlg....bgrrr','.bgmmmlg...bgrooo','bggmmlmg...bggrgg','bgrrooog...ggmmmg','bsroaork...gmmmgg','bgggmmmb..gmlmmgm','.bbbbttd..gmlmgmm','....satddgmlmgmml','....sattdgmmggmlm','.....stdsggggmlmm','......sggggggmmmgg','.....bgggggmgmmggg','....bbgggbggggggbb'], '袖  /  肘腰分家','留穿景缝，掌根压袖。')
detail(986,[
'....bgrroorrrb','....bgggmmgggb','....bmgmlmmgggb','...bgmgmlmmgggb','...bmgmllmgmmggb','..bgmgmllmgmmggb','..bggmmllmgmmggb','.bggmmlmmggmmmggb','.bgmmlmmggmmmlmgb','.bgmlmmgggmmmlmgb','bgmllmgggmmmlmgggb','bgmlmgggmmmlmmgggb','bgmmgggmmllmmggggb','bggggmmmllmmggmggb','bggmmgmlmmgggmmggb','.bggggggggggggggb','..bbggoorrggrrobb','....bbbbbbbbbb'], '布  /  折线错开','亮折由窄转宽，暗折并面。')
detail(1434,[
'...sssssssssss','..ksvvvvsssssks','.ksvvsssskkssvss','ksvvsskkssvssssk','kvsskkksvvsskkks','ksskkssvsskkksss','kkkskssskskssssk','kkkkskkkskksskk','..kkkkskkkkkkk','.....krooowok','......sowark','.......rrrk','........o','.......wmg','.......lgb','.......mgb','........b'], '金玉  /  亮点有主次','金短玉长，发亮不穿颅。')
title(1585,'03','步子先过，发梢后回','01   分层走步   /   F24–31   ·   每格 150 ms')
tops = (100,102,100,96,97,99,100,99)
labels=('打开','下压','交腿','提膝','换边','回摆','再交','再提')
prev = None
for i,(top,label) in enumerate(zip(tops,labels)):
    x=190+218*i
    y=1736+(top-96)*17
    d.line((x,1723,x,1867),'#ccc6ad',2)
    if prev is not None: d.line((x-218,prev,x,y),tea,6)
    d.rectangle((x-10,y-10,x+10,y+10),red)
    text(x,y-48,str(top),29,red,True,'mt')
    text(x,1880,f'F{24+i}   {label}',29,ink,True,'mt')
    prev=y
text(84,1954,'纵轴为有色顶缘 y（向下增大），不是髋高。F27 头顶高，F28 发梢仍内卷，下一拍才往外。',31,gray)
title(2041,'04','手与衣角不在同一拍到顶','04   塞丽亚右图   /   12 格   ·   3.40 秒')
ms=[1500]+[200]*5+[150]*6
assert sum(ms)==3400
for i,t in enumerate(ms):
    x=86+round(sum(ms[:i])*0.51)
    d.rectangle((x,2161,x+round(t*0.51)-3,2223),red if i==4 else tea if i==9 else '#c9dac5')
    text(x+11,2176,'F00     先停 1.50 s' if not i else f'{i:02}',26,paper if i in (4,9) else ink,True)
text(86,2268,'2.10 s   指缘抬高',35,red,True)
text(650,2268,'2.65 s   侧发松开',35,ink,True)
text(1235,2268,'2.95 s   外摆最宽',35,tea,True)
line(2360)
text(80,2400,'来源编号与量法见《DNF人物原画观察》    /    原图左上为零，含重复曝光。时值为演示文件，不是客户端参数。',28,gray)
im.save(Path(__file__).with_name('board.png'))

"""沈阿婆 · 角色板与表演板。只在落板时以整数倍展示。"""
from PIL import Image, ImageDraw, ImageFont
from ink import HERE, MOOD, C, Pen, head, blank
from figure import still

INK='#34263b';RICE='#fff1cf';GOLD='#fcc679';TEAL='#1e4447'

def text(a,x,y,caption,size=38,color=INK,bold=False,anchor='lm'):
    font=ImageFont.truetype('msyhbd.ttc' if bold else 'msyh.ttc',size)
    ImageDraw.Draw(a).text((x,y),caption,font=font,anchor=anchor,fill=color)

def plate(w,h,title,note):
    a=Image.new('RGB',(w,h),RICE);a.paste(INK,(0,0,w,124))
    text(a,50,60,title,57,RICE,True);text(a,w-55,62,note,32,GOLD,False,'rm')
    return a

def put(a,im,x,y,z):
    tile=im.resize((im.width*z,im.height*z),Image.Resampling.NEAREST)
    a.paste(tile,(x,y),tile)

def actors():
    a=plate(2480,2410,'沈阿婆   /   绣娘 · 门前','原格 304 高   ／   同精度三案 · 二倍展示')
    for j,n in enumerate(['左前','正面','左侧','背面','右前']):text(a,550+410*j,176,n,34,TEAL,True,'mm')
    for i,s in enumerate('ABC'):
        y=212+720*i
        a.paste(['#f2d6b0','#e2d2b6','#d0dfd1'][i],(0,y,2480,y+700))
        text(a,64,y+117,s,87,TEAL,True);text(a,64,y+227,['圆身','舒展','灯下'][i],55,TEAL,True)
        text(a,64,y+330,['约 3.45 头身','约 4 头身','约 4 头身'][i],34)
        text(a,64,y+393,['沿用旧比例','收颊 · 放肩','细绣 · 明暗'][i],34)
        text(a,64,y+569,['比例对照','骨架候选','试演稿'][i],32,TEAL)
        a.paste('#ad927c',(373,y+653,2390,y+655))
        for j,v in enumerate([1,0,2,3,-1]):
            im=still(s,v);assert im.getbbox()[1::2]==(160,464)
            if v==1:im.crop(im.getbbox()).save(HERE/('stand.png' if s=='C' else f'stand-{s}.png'))
            put(a,im.crop((520,146,720,470)),350+410*j,y+17,2)
    a.save(HERE/'board.png')
    a=plate(2400,2000,'沈阿婆   /   一声应答','表情十式与眨眼拆分   ／   原格四倍')
    for i,m in enumerate(list(MOOD)[:10]):
        x=40+(i%5)*468;y=166+(i//5)*508
        im=blank();head(Pen(im,620,160),'C',1,m,[0,0,-1,-2,0,4,2,2,1,0][i]);put(a,im.crop((563,150,677,250)),x,y,4)
        text(a,x+218,y+438,m,38,TEAL,True,'mm')
    a.paste(TEAL,(0,1167,2400,2000));text(a,58,1230,'看门时眨眼   /   开 → 压 → 闭 → 回 → 定',40,RICE,True)
    for i,m in enumerate(['自然','关注','轻合','自然眨','自然']):
        im=blank();head(Pen(im,620,160),'C',1,m)
        put(a,im.crop((565,153,675,243)),25+i*470,1310,4)
    text(a,60,1796,'梅簪压银发    ·    玉坠随颈    ·    眼尾有细褶    ·    颊高时让出下眼睑',34,GOLD)
    for j,k in enumerate('WQHMLKJIwhptsrbZF ECRDYyGomnuUXVT'.replace(' ','')):
        x=58+70*j;a.paste(C[k],(x,1866,x+63,1929))
    a.save(HERE/'expressions.png')




def caption(a,x,y,f,txt):
    text(a,x,y,f'F{f:03}   {txt}',31,TEAL,True,'mm')


def scene():
    from act import timing,actor
    from room import frame,room
    base=room()
    a=plate(2272,2180,'一声招呼   /   门内','960 × 540 取窗   ／   门洞透空 · 不含醒狮')
    steps=[(4,'闻声'),(19,'初扶'),(20,'扣棱'),(29,'退一步'),(40,'远脚跟进'),(56,'开定 · 探看'),(64,'松指'),(69,'认出'),(78,'肩带肘'),(91,'展掌'),(102,'往里招'),(118,'腕落'),(132,'看近'),(150,'先笑'),(169,'弯眼点头'),(179,'抬起回应')]
    for i,(f,txt) in enumerate(steps):
        r=timing(f);im=frame(base,r,actor(r)).crop((429,54,960,492))
        x=34+558*(i%4);y=156+503*(i//4)
        a.paste('#3c435a',(x,y,x+531,y+438));put(a,im,x,y,1);caption(a,x+265,y+467,f,txt)
    a.save(HERE/'keys.png')


def postures():
    from act import timing,actor
    a=plate(2352,2490,'沈阿婆   /   让门 · 回礼','四头身试演   ／   足底和袖口 · 二倍展示')
    for i,(n,im) in enumerate([
        ('正面',still('C',0)),('转向门口',still('C',1,'好奇')),('侧看',still('C',2)),
        ('仰头',still('C',1,'好奇',-4)),('低头',still('C',1,'微笑',5))]):
        x=25+460*i
        put(a,im.crop((510,146,730,475)),x,168,2);text(a,x+220,864,n,36,TEAL,True,'mm')
    for j,(idx,txt) in enumerate([([24,29,32,38,40],['拉门','近脚抬起','接重','远脚收进','站实']),([69,91,118,169,179],['收手','展掌','垂手','回礼','看回来'])]):
        top=923+762*j
        a.paste('#d0dfd1' if not j else '#f2d6b0',(0,top,2352,top+753))
        for i,(f,n) in enumerate(zip(idx,txt)):
            r=timing(f);im=actor(r);x=20+i*464;u=r['hip']-136 if f!=91 else 474
            assert u<=im.getbbox()[0] and im.getbbox()[2]<=u+225
            for t in (458,464):a.paste('#b59977',(x,top+2*(t-141),x+450,top+2*(t-141)+1))
            put(a,im.crop((u,141,u+225,476)),x,top,2);caption(a,x+225,top+704,f,n)
    a.save(HERE/'poses.png')


def hands():
    from act import timing,actor
    from figure import sleeve
    from palm import grip
    from room import frame,room
    base=room();a=plate(2390,2320,'沈阿婆   /   手掌与金边斜袖','门边练习 · 原格四倍    ／   下三排取自实演')
    steps=['门框 · 贴住','推门 · 压掌','扶边 · 让位','扣棱 · 拉回','搭稳 · 松力']
    for i,kind in enumerate(['门框','推','扶','拉','搭']):
        x=48+i*464;y=163
        im=blank();g=Pen(im,300,195)
        for k,u,w in [('I',-27,21),('A',-26,16),('G',-25,4),('y',-25,1)]:g.l(k,u,-60,u,60,w=w)
        def palm(k):
            if kind=='门框':
                k.p('b',-7,-4,-18,-11,-20,-24,-12,-26,-2,-17,6,-7,7,1,1,4)
                k.p('p',-6,-4,-16,-12,-19,-22,-13,-24,-2,-15,5,-5,5,0,0,2)
                from palm import finger
                for j in range(4):
                    finger(k,(-14+j*3,-18),(-20+j*4,-25),(-22+j*4,-32-(j%3)*2),3,j>0)
                finger(k,(-11,-9),(-19,-11),(-23,-15),4);k.l('s',-9,-17,-5,-13,-7,-9);k.l('h',-6,-8,-1,-3)
            else:grip(k,kind)
        sleeve(g,(77,12),(41,31 if not i else 11),(0,0),True,palm)
        put(a,im.crop((245,143,356,238)),x,y,4);text(a,x+220,y+420,steps[i],33,TEAL,True,'mm')
    for j,(idx,tx) in enumerate([([18,20,32,64,69],['触木','指根扣','随棱退','松指','收肘']),([78,81,85,88,91],['斜抬','贴拇叠指','侧掌','出拇','掌心向外']),([96,102,108,112,118],['起勾','指腹向里','舒指','斜落','收势'])]):
        top=654+547*j
        for i,(f,txt) in enumerate(zip(idx,tx)):
            r=timing(f);im=actor(r);x=46+464*i;y=top+12
            if not j:
                im=frame(base,r,im);u=r['nx']-43;v=r['ny']-61
            else:u=r['fx']-45;v=r['fy']-54
            a.paste('#3c435a',(x,y,x+444,y+456));put(a,im.crop((u,v,u+111,v+114)),x,y,4)
            caption(a,x+222,y+496,f,txt)
    a.save(HERE/'hands.png')


def details():
    from act import timing,actor
    a=plate(2304,1920,'沈阿婆   /   近看针脚','左前站姿 · 六倍    ／    三次应答 · 四倍')
    im=still('C')
    for i,(u,v,n) in enumerate([(565,150,'银发 · 梅簪 · 坠玉'),(598,238,'盘扣 · 肩上金枝'),(565,303,'绣袋 · 缎带'),(570,370,'叠褶 · 千层底')]):
        x=38+565*i;put(a,im.crop((u,v,u+90,v+98)),x,160,6);text(a,x+270,797,n,32,TEAL,True,'mm')
    a.paste(TEAL,(0,855,2304,1900))
    for j,(fs,ts) in enumerate([([56,60,67,69,91],['开定','认出','眨眼','嘴角先起','招呼']),([143,150,161,169,179],['跟看','微笑','笑开','弯眼点头','抬眼应答'])]):
        for i,(f,txt) in enumerate(zip(fs,ts)):
            im=actor(timing(f));x=24+453*i;y=880+j*501
            put(a,im.crop((542,151,654,256)),x,y,4);text(a,x+220,y+445,f'F{f:03}   {txt}',31,GOLD,False,'mm')
    a.save(HERE/'details.png')



def followup():
    from act import timing,actor
    rows=[('贴拇抬掌',[79,80,81,82,83]),('侧掌回落',[112,113,114,115,116]),('扣门斜压',[18,19,20,21,24]),
          ('低看认人',[56,58,60,62,65]),('近脚提跟',[25,26,27,29,31]),('远脚落沿',[35,36,37,38,39])]
    a=plate(2384,2380,'沈阿婆   /   过渡再画','招呼与开门   ／   独审返修 · 四倍')
    for j,(name,frames) in enumerate(rows):
        y=162+365*j;text(a,39,y+138,name,36,TEAL,True)
        for i,f in enumerate(frames):
            r=timing(f);im=actor(r);x=245+i*423
            if j<2:u=r['fx']-46;v=r['fy']-36
            elif j==2:u=r['nx']-46;v=r['ny']-36
            elif j==3:u=554;v=185
            else:u=r['near' if j==4 else 'far']-48;v=407
            a.paste('#3c435a',(x,y,x+400,y+288));put(a,im.crop((u,v,u+100,v+72)),x,y,4)
            caption(a,x+200,y+322,f,'')
    a.save(HERE/'revision.png')


if __name__=='__main__':
    actors();postures();scene();hands();details();followup()

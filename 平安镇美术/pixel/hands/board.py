"""出校样。图内像素画只做整数倍最近邻；抗锯齿仅限文字与旧片。"""
from pathlib import Path
from sys import argv
from arms import actor
from os import environ
from subprocess import PIPE, Popen
from PIL import Image, ImageDraw, ImageFont
from paint import HERE, WHO, NAMES, SKIN, C, render, layers, over, blank

ink='#301e32'; paper='#f7ecd4'; tea='#8d6553'; gilt='#ffca85'; red='#9f293c'; blue='#155756'

def text(im,x,y,s,size,color=ink,anchor='lm',style='reg'):
    font={'serif':'NotoSerifSC-VF.ttf','bold':'msyhbd.ttc','reg':'msyh.ttc'}[style]
    f=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
    if style=='serif': f.set_variation_by_axes([720])
    ImageDraw.Draw(im).text((x,y),s,font=f,fill=color,anchor=anchor)


def place(im,a,x,y,z):
    t=a.resize((a.width*z,a.height*z),Image.Resampling.NEAREST)
    im.paste(t,(x-t.width//2,y-t.height//2),t)


def sheet(title,tag,h):
    im=Image.new('RGB',(2048,h),paper)
    im.paste(ink,(0,0,2048,164));im.paste('#d49051',(0,160,2048,164))
    text(im,76,78,title,66,'#fff0c9',style='serif')
    text(im,1974,57,'平 安 镇    /    回 灯 渡      ·      人 物 原 画    2.3.1',26,gilt,'rm')
    text(im,1974,110,tag,29,paper,'rm')
    return im

cream='#fff6e2'; navy='#37304a'; rule='#d4b98c'
labels=('A   旧稿','B   原格重绘','C   整人细格')
frames=range(85,108)


def hand(n):
    im=over(*layers(n));return im.crop(im.getbbox())


def board():
    im=sheet('掌中有戏  ·  二十四式','近景手势库     /     每粒放大四倍',3144)
    notes=('指长错落','虎口留空','拇指扣外','骨节见光','指组重叠','拇指外展','掌根承重','指尖在前','末节先弯','食指领路','掌心迎人','回勾留缝',
           '大拇指覆小手','四指绕单指','指腹搭面','指尖反扣','掌根抵门','掌内收环','圈足落掌','梁压指窝','下稳上动','指腹顺发','轻压鬃毛','手覆肩背')
    text(im,75,219,'沈阿婆   /   绛红绣梅                        林晚娘   /   青绿金线                        阿禾   /   朱红双边',31,tea)
    for i,note in enumerate(notes):
        x=64+i%4*484;y=272+i//4*472
        im.paste(cream,(x,y,x+468,y+456));text(im,x+25,y+41,'%02d'% (i+1),31,red,style='bold')
        text(im,x+87,y+41,NAMES[i],34,ink,style='bold')
        text(im,x+441,y+41,{'沈':'沈阿婆','林':'林晚娘','禾':'阿禾'}[WHO[i]],24,tea,'rm')
        place(im,hand(i+1),x+234,y+234,4)
        text(im,x+234,y+426,note,26,blue,'mm')
    im.save(HERE/'board.png')


def anatomy():
    im=sheet('掌根、虎口与袖缘','沈阿婆    /    06 掌外   ·   16 抓门棱',1750)
    im.paste(cream,(64,220,956,1150));im.paste(navy,(996,220,1982,1150))
    place(im,over(*layers(6)),496,666,9)
    d=ImageDraw.Draw(im)
    for s,x,y,tx,ty in [('指组',43,25,165,350),('虎口',55,39,831,498),('大鱼际',52,45,831,645),('腕根',41,54,165,705),('内暗',57,56,831,768),('袖前缘',37,59,165,846)]:
        u=496+(x-48)*9+4;v=666+(y-48)*9+4
        d.line([(u,v),(tx,ty)],red,2);d.rectangle((u-4,v-4,u+4,v+4),fill=red)
        text(im,tx+(12 if tx>500 else -12),ty,s,25,red,'lm' if tx>500 else 'rm')
    text(im,510,1080,'腕锚  (46, 56)    /    含轮廓   33 × 39 粒',30,blue,'mm')
    text(im,1056,290,'先立厚度，后分指缝',44,cream,style='serif')
    for j,k in enumerate(SKIN):
        x=1056+j*147;im.paste(C[k][:3],(x,360,x+135,452));text(im,x,493,'#'+bytes(C[k][:3]).hex(),24,cream)
    for j,(h,t) in enumerate([('腕至中指','37 粒   /   指尖至掌指折线约 19 粒'),('袖口与腕','开口宽于手腕，前缘压一层，后缘留内暗。'),('年龄差','阿婆留掌褶，晚娘收长指腹，阿禾短指圆拳。')]):
        y=590+j*164;text(im,1056,y,h,31,gilt,style='bold');text(im,1056,y+59,t,30,cream)
    text(im,78,1232,'门棱从指间露出，袖口从腕前盖下',40,ink,style='serif')
    for i,(n,s) in enumerate([(1,'后缘与里布'),(2,'腕掌'),(3,'门棱遮掌'),(4,'前指反扣'),(5,'前缘合拢')]):
        x=252+i*386;place(im,over(*layers(16)[:n]),x,1450,4)
        text(im,x,1654,'%02d   %s'%(i+1,s),29,blue,'mm')
    im.save(HERE/'anatomy.png')


def references():
    # 锁存两版同场裁片；默认不依赖临时目录。
    path=HERE/'AB.png'
    if '--capture' in argv:
        root=Path(environ['TEMP'])/'pingan21';ab=blank((112*len(frames),320))
        for i,v in enumerate(('v23','v231')):
            for j,f in enumerate(frames):
                with Image.open(root/v/'door/actor'/('%03d.png'%f)) as src:
                    assert src.size==(480,270) and src.mode=='RGBA'
                    ab.paste(src.crop((240,76,352,236)),(112*j,160*i))
        ab.save(path)
    ab=Image.open(path);rows={}
    for j,f in enumerate(frames):
        a,b=[ab.crop((j*112,y,j*112+112,y+160)).resize((224,320),0) for y in (0,160)]
        c=actor(f);rows[f]=a,b,c
        assert b.getbbox()[1::2]==c.getbbox()[1::2]
        # 抬起的手与脸不交叠，可直接比较外轮廓的指尖高度。
        palm=(0,0,76,113)
        assert abs(b.crop(palm).getbbox()[1]-c.crop(palm).getbbox()[1])<=1
        for img in rows[f]:
            assert img.crop((0,306,224,312)).getbbox()==(142,0,184,6)
            assert img.crop((0,304,138,306)).getbbox()==(108,0,138,2)
    assert all(img.getbbox()[1::2]==(10,312) for img in rows[91])
    for img in rows[91][1:]:
        assert img.getpixel((119,97)) in {C[k] for k in SKIN}
        assert img.getpixel((119,98)) not in {C[k] for k in SKIN}
        for pos in ((108,94),(82,142),(44,98)):assert img.getpixel(pos)[3]==255
    rows[91][2].save(HERE/'C.png');return rows


def density(row):
    im=sheet('同一声招呼  ·  三种画法','门前    /    沈阿婆    F091',2016)
    for i,img in enumerate(row):
        x=384+i*640;text(im,x,253,labels[i],43,red if i==2 else ink,'mm',style='bold')
        text(im,x,320,('112 × 160    /    原粒 × 6' if i<2 else '224 × 320    /    原粒 × 3'),28,tea,'mm')
        for y in (10,94,142,306,312):im.paste(rule,(x-310,379+y*3,x+310,381+y*3))
        place(im,img,x,860,3)
        im.paste(navy,(x-310,1390,x+310,1810));place(im,img.crop((16,52,116,122)),x,1600,6)
    text(im,78,1880,'F091   /   发顶至近脚底 906 显示像素，保留 A 原有的收臂幅度。下排为同一位置的局部。',32,ink)
    text(im,78,1945,'B 与 C 共用双倍坐标    肩 (108, 94)    肘 (82, 142)    腕 (44, 98)    远 / 近脚线 306 / 312',30,blue)
    im.save(HERE/'density.png')
    phone=Image.new('RGB',(390,486),paper)
    text(phone,18,30,'沈阿婆   /   F091',20,ink,style='bold');text(phone,372,30,'390 px 模拟',14,tea,'rm')
    for i,img in enumerate(row):
        x=71+i*124;place(phone,img.resize((112,160),0),x,147,1)
        text(phone,x,249,labels[i],14,red,'mm')
        phone.paste(navy,(x-59,280,x+59,411));place(phone,img.crop((10,42,86,126)),x,346,1)
    text(phone,195,447,'上   同高 151 px      /      下   腕掌局部 × 2',15,ink,'mm')
    phone.save(HERE/'phone.png')


def motion(rows):
    im=sheet('从侧掌到回勾','逐格对看    /    F085 — 107',1520)
    for i,(f,name) in enumerate([(85,'侧掌'),(88,'露拇'),(91,'展开'),(93,'并指'),(96,'折指'),(102,'回勾')]):
        x=204+i*328;text(im,x,244,'F%03d   %s'%(f,name),31,blue,'mm',style='bold')
        for j,img in enumerate(rows[f]):
            y=465+j*355;im.paste(cream,(x-156,y-162,x+156,y+177))
            text(im,x-130,y-126,labels[j],25,red)
            place(im,img.crop((12,44,160,176)),x,y+29,2)
    text(im,76,1430,'A、B 为实片角色层；C 独立绘制整人。动作时点取自 B，A 不改曝光。',30,tea)
    im.save(HERE/'motion.png')
    def video():
        for repeat in (1,3):
            for f,row in rows.items():
                a=Image.new('RGB',(1536,864),paper);a.paste(ink,(0,0,a.width,90))
                text(a,50,45,'沈阿婆    /    门前招呼      F%03d'%f,36,cream,style='bold')
                text(a,1486,45,'原速    30 fps' if repeat==1 else '慢看    1/3 速',29,gilt,'rm')
                for j,img in enumerate(row):
                    x=256+512*j;place(a,img,x,435,2);text(a,x,800,labels[j],35,ink,'mm',style='bold')
                yield from [a.tobytes()]*repeat
    ff=environ.get('FFMPEG','ffmpeg');path=HERE/'motion.mp4'
    with Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1536x864','-r','30','-i','-',
         '-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=PIPE) as proc:
        for data in video():proc.stdin.write(data)
    if proc.returncode:raise RuntimeError('FFmpeg 编码失败')


if __name__=='__main__':
    render();board();anatomy();rows=references();density(rows[91]);motion(rows)

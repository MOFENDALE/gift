"""出校样。图内像素画只做整数倍最近邻；抗锯齿仅限文字与旧片。"""
from io import BytesIO
from os import environ
from subprocess import check_output
from PIL import Image, ImageDraw, ImageFont
from paint import HERE, POSE, render

HD=HERE.parents[1]/'hd'
ink='#301e32'; paper='#f7ecd4'; tea='#8d6553'; gilt='#ffca85'; red='#9f293c'; blue='#155756'

def text(im,x,y,s,size,color=ink,anchor='lm',style='reg'):
    font={'serif':'NotoSerifSC-VF.ttf','bold':'msyhbd.ttc','reg':'msyh.ttc'}[style]
    f=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
    if style=='serif': f.set_variation_by_axes([720])
    ImageDraw.Draw(im).text((x,y),s,font=f,fill=color,anchor=anchor)


def place(im,a,x,y,z):
    t=a.resize((a.width*z,a.height*z),Image.Resampling.NEAREST)
    im.paste(t,(x-t.width//2,y-t.height//2),t)


def swatch(atlas,n,d=0):
    x=(n-1)%8*48; y=(3*d+(n-1)//8)*48
    return atlas.crop((x,y,x+48,y+48))


def sheet(title,tag,h):
    im=Image.new('RGB',(2048,h),paper)
    im.paste(ink,(0,0,2048,164));im.paste('#d49051',(0,160,2048,164))
    text(im,76,78,title,66,'#fff0c9',style='serif')
    text(im,1974,57,'平 安 镇    /    回 灯 渡      ·      人 物 原 画    2.3',26,gilt,'rm')
    text(im,1974,110,tag,29,paper,'rm')
    return im


def board(atlas):
    im=sheet('掌中人情   ·   十六式','近 / 中 / 远     三档重画     ·     近 ×5    中远 ×4',2112)
    for i,(name,note,c) in enumerate([('沈阿婆','72 岁    152 px    绛红绣梅',red),('林晚娘','32 岁    158 px    青绿织叶',blue),('阿禾','7 岁    98 px    朱红双边','#d74229')]):
        x=76+i*560
        im.paste(c,(x,201,x+16,231));text(im,x+33,215,name,30,c,style='bold');text(im,x+155,216,note,25,tea)
    for j,c in enumerate((ink,'#e58a61',gilt,'#fff0c9')):
        im.paste(c,(1736+j*60,194,1796+j*60,238))
    for n in range(1,17):
        x=64+(n-1)%4*480; y=266+(n-1)//4*346
        im.paste('#c4a283',(x+14,y,x+459,y+2))
        c={'沈':red,'林':blue,'禾':'#c13d25'}[POSE[n][1]]
        text(im,x+16,y+41,'%02d'%n,27,c,style='bold')
        text(im,x+78,y+40,POSE[n][0],34,ink,style='serif')
        text(im,x+449,y+42,'近   /   中   /   远',20,tea,'rm')
        for d,u in enumerate((125,314,430)):
            place(im,swatch(atlas,n,d),x+u,y+197,5 if d==0 else 4)
    im.paste('#e8d4b3',(0,1656,2048,2112));im.paste(ink,(0,1656,2048,1660))
    for i,(x,title,seq) in enumerate([(76,'沈阿婆   /   翻掌轻招',[4,17,5,18,6,10,19]),(1340,'阿禾   /   举手指路',[20,21,22,9])]):
        text(im,x,1720,title,36,red,style='serif')
        for j,n in enumerate(seq):
            u=x+84+j*168
            place(im,swatch(atlas,n),u,1870,5)
            text(im,u,2014,'%02d  %s'%(n,POSE[n][0]),22,ink,'mm')
    im.paste('#b89173',(1288,1702,1290,2030))
    text(im,76,2077,'每格 48 × 48  ·  腕位固定，手背转薄再露掌纹；食指分节展开，不拉长整只手。',23,tea)
    text(im,1974,2077,'手部簇稿      /      01',22,tea,'rm')
    im.save(HERE/'board.png')


def event(f):
    js="""const {createCanvas}=require('@napi-rs/canvas');
    const g=createCanvas(1617,1897), stage=createCanvas(1809,2089), c=stage.getContext('2d');
    c.translate(96,96);require('./event.cjs').drawPair(c,Number(process.argv[1]));
    g.getContext('2d').drawImage(stage,-96,-96);
    process.stdout.write(g.toBuffer('image/png'))"""
    return Image.open(BytesIO(check_output(['node','-e',js,str(f)],cwd=HD/'family')))


def evidence():
    im=sheet('旧稿回读   ·   腕与袖','V2.2     /     骨架帧与母女镜内帧分别编号',1760)
    text(im,74,225,'一    沈阿婆   /   answer.mp4     30 fps，首格为骨架 F306',33,red,style='bold')
    raw=check_output([environ['FFMPEG'],'-v','error','-i',HD/'grandmother/answer.mp4','-vf','crop=348:1320:0:520','-pix_fmt','rgb24','-f','rawvideo','-'])
    assert len(raw)==26*348*1320*3
    frames=[316,320,322,324,326,331]
    top=[1310,1170,925,721,610,547]
    for i,(f,t) in enumerate(zip(frames,top)):
        x=74+i*320
        start=((f-306)*1320+t-520)*348*3
        clip=raw[start:start+348*510*3]
        im.paste(Image.frombytes('RGB',(348,510),clip).resize((300,440)),(x,278))
        text(im,x+150,748,'F%d   %s'%(f,['垂手见纹','袖缘压掌','前臂转短','拇指在上','掌心仍露','五指张开'][i]),24,ink,'mm')
    text(im,74,813,'手一直摊开。衣袖转得很快，但从头到尾都能认出掌纹，缺少侧掌与拇指绕出的瞬间。',28,tea)
    im.paste('#bc9972',(74,868,1974,870))
    text(im,74,931,'二    阿禾   /   event.cjs     F000 对应原试剪 F120',33,blue,style='bold')
    for i,(f,t) in enumerate([(64,998),(69,801),(71,763),(73,716),(76,656),(79,620)]):
        x=74+i*320
        a=event(f).crop((1137,t,1617,t+440)).resize((300,275))
        im.paste('#2f4152',(x,978,x+300,1253)); im.paste(a,(x,978),a)
        text(im,x+150,1289,'F%03d    %s'%(f,['肘先提','指尖垂','末节弯','细杆横出','上指','换定稿'][i]),24,ink,'mm')
    for i,(path,box,note) in enumerate([('family/granny.png',(865,202,1590,898),'granny.png   /   扶柱半身 · 招手侧'),('grandmother/answer.jpg',(1204,1538,1740,2002),'answer.jpg   /   F320 · 腕口'),('family/event.jpg',(80,1930,725,2326),'event.jpg   /   F028 · 牵手'),('family/event.jpg',(2180,1930,2825,2326),'event.jpg   /   F079 · 指向')]):
        x=74+i*480;a=Image.open(HD/path).crop(box);a.thumbnail((458,291))
        im.paste('#2f4152',(x,1350,x+458,1641));im.paste(a,(x+(458-a.width)//2,1350+(291-a.height)//2),a if a.mode=='RGBA' else None)
        text(im,x+229,1685,note,23,tea,'mm')
    im.save(HERE/'evidence.jpg',quality=95,subsampling=0)

if __name__=='__main__':
    board(render())
    evidence()

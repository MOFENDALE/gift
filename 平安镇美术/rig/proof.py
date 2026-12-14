"""雪夜归狮 · 支点稿。单独的 bpy 4.5 Python，不要在工作中的 Blender 窗口运行。"""
from ast import literal_eval
from pathlib import Path
import json
from math import sin, cos, pi, radians, asin, sqrt
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V, Euler
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
ACT = OUT.parent / 'actor'
FIRST, LAST = 180, 282
KEYS = {180:'立稳', 212:'试掌', 225:'后坐', 233:'离地', 238:'近掌触雪', 243:'沉肩', 245:'后脚齐', 249:'回看前停', 282:'闻门抬头'}
ACTOR = (ACT / 'bake.cjs').read_text('utf8')
# 只读演员脚本中的数字表，不执行 JS，也不写回原画。
def table(name):
    return literal_eval(ACTOR.split('const '+name+' = ', 1)[1].split('\n]', 1)[0]+']')

cues, feet = table('cues'), table('launch')
frames = json.loads((ACT / 'motion.js').read_text('utf8').split('frames:')[1].split('}')[0])
assert [frames[f][2] for f in KEYS] == [0, 0, 6, -35, -60, -67, -66, -65, -65]
S = .25  # 图集投影：远近前掌的地线差 9 px 对应深度差 36
C = sqrt(1-S*S)


def sample(rows, f):
    """actor.sample 同向相邻割线的调和均值，位置极值处停住。"""
    if f <= rows[0][0]: return tuple(rows[0][1:])
    if f >= rows[-1][0]: return tuple(rows[-1][1:])
    n = next(i for i,r in enumerate(rows) if r[0] > f)
    a, b = rows[n-1:n+1]
    dt = b[0]-a[0]
    t = (f-a[0])/dt
    def tangent(i,j):
        if i == 0 or i == len(rows)-1: return 0
        x, y, z = rows[i-1:i+2]
        u = (y[j]-x[j])/(y[0]-x[0])
        v = (z[j]-y[j])/(z[0]-y[0])
        return 2*u*v/(u+v) if u*v > 0 else 0
    return tuple(a[j]+(b[j]-a[j])*t*t*(3-2*t)+dt*t*(1-t)*((1-t)*tangent(n-1,j)-t*tangent(n,j))
             for j in range(1,len(a)))


def supports(f):
    x, hx, hy, angle, sx, sy, bx, by, *_ = sample(cues, f)
    root = frames[f][2]
    assert abs(root-x) <= .501 and frames[f][3] == 0, ('旅程偏移',f,x,root)
    # X 与正片共用，Y 只定近远和让重，不从正面画猜真实体积。
    shift = sample([(180,0),(199,0),(208,7),(214,7),(222,0)],f)[0]
    lead = V((root+(sx-17)*4/3,26+shift,45-sy*4/3/C))
    rear = V((root+(bx+22.5)*4/3,24+.55*shift,35-by*4/3/C))
    head = V((root+(hx-16)*4/3,22+shift,(102-hy*4/3-22*S)/C))
    feet3 = []
    for i, row in enumerate(feet):
        x, lift, tilt = sample(row,f)
        # 掌根贴雪的测量点在近掌绘图枢轴右 5 px；雪面 Z=0。
        feet3.append(V((x+(5 if i==0 else 0), (8,44,8,40)[i], lift/C)))
    roots = [lead+V((-10,-14,0)),lead+V((10,14,0)),rear+V((8,-12,0)),rear+V((-8,12,0))]
    return head,lead,rear,roots,feet3


# 两段定长折线，弯曲平面由 pole 指定。超出活动球直接报错，不把脚悄悄拉回。
Z = V((0,0,1))
errors = []
def hinge(a,b,u,v,pole):
    axis = (b-a).normalized()
    dist = (b-a).length
    assert abs(u-v)<dist<u+v, (a,b,u,v,dist)
    along = (u*u-v*v+dist*dist)/(2*dist)
    side = (V(pole)-axis*axis.dot(V(pole))).normalized()
    joint = a + along*axis + sqrt(u*u-along*along)*side
    errors.extend([abs((joint-a).length-u),abs((joint-b).length-v)])
    assert joint.z>3, joint
    return joint


def lion(f):
    while f>FIRST and frames[f] == frames[f-1]: f-=1  # 与演员曝光表共帧
    head,lead,rear,roots,pads = supports(f)
    legs=[]
    for i,(root,pad) in enumerate(zip(roots,pads)):
        wrist = pad+5*Z
        pole = (1 if i<2 else -1, -.55 if i%2==0 else .55, 0)
        legs.append([root,hinge(root,wrist,23,21,pole),wrist,pad])
    # 狮被背缝两段等长。把多余的长度往上收成一道拱折，不横向拉伸纹样。
    a, b = lead+24*Z,rear+24*Z
    crease = hinge(a,b,34,34,Z)
    yaw = sample([(180,43),(212,36),(225,38),(233,31),(243,34),(249,36),(254,40),(262,90),(279,90),(288,40)],f)[0]
    pitch = sample(cues,f)[3]
    face = Euler((0,radians(pitch),radians(yaw))).to_matrix()
    return dict(head=head,lead=lead,rear=rear,legs=legs,ridge=[a,crease,b],face=face)


# 与狮子分台，在同一个场景共享坐标单位。人形从持篮到离手，不模拟行走。
SHIFT = V((325,0,0))
def human(f):
    dx,h,lean,x,lift,release = sample([(180,0,91,6,-13,46,0),(189,6,74,18,-20,27,0),
        (198,14,55,39,-24,0,0),(203,14,55,39,-24,0,0),(211,11,61,30,-24,0,1)],f)
    hip = SHIFT+V((dx,26,h))
    chest = hip + V((-sin(radians(lean)),0,cos(radians(lean))))*51
    basket = SHIFT+V((x,-13,lift))
    grip = basket+42*Z
    legs,arms = [],[]
    for side in (-1,1):
        root = hip+V((0,10*side,0))
        pad = SHIFT+V((10*side,26+13*side,0))
        ankle = pad+6*Z
        legs.append([root,hinge(root,ankle,45,44,(-1,.22*side,0)),ankle,pad])
        shoulder = chest+V((0,18*side,0))
        hand = grip+release*V((11,-3,14)) if side<0 else shoulder+V((24-lean,6,-52+lean*.27))
        arms.append([shoulder,hinge(shoulder,hand,31,30,(1,.28*side,0)),hand])
    assert abs((chest-hip).length-51) < 1e-4
    assert (arms[0][-1]-grip).length < 1e-4 if f<=203 else (arms[0][-1]-grip).length>0
    return dict(head=chest+V((-5,0,20)),lead=chest,rear=hip,legs=legs,arms=arms,basket=basket)


def mask(p): return ''.join('1' if leg[-1].z==0 else '0' for leg in p['legs'])
poses = {f:lion(f) for f in range(FIRST,LAST+1)}
people = {f:human(f) for f in range(FIRST,212)}
print('LENGTH max error:',max(errors))
assert max(errors)<.0001
for sequence in [poses,people]:
    for f,p in sequence.items():
        if f == FIRST: continue
        for leg,old in zip(p['legs'],sequence[f-1]['legs']):
            assert leg[-1].z>=0
            if leg[-1].z == old[-1].z == 0: assert (leg[-1]-old[-1]).length<1e-5
assert [mask(poses[f]) for f in (*KEYS,240)] == ['1111','0111','1111','0000','1000','1101','1111','1111','1111','1100']
assert all(poses[f]['legs'][0][-1] == V((-120,8,0)) for f in range(238,LAST+1))
assert poses[238]['lead'].z > poses[243]['lead'].z and poses[243]['rear'].z > poses[245]['rear'].z
assert all(people[f]['basket'] == SHIFT+V((-24,-13,0)) for f in range(198,212))


# 固定机位，X 右 Y 远 Z 上。所有动帧在两个独立试台以绝对坐标烘焙。
assert bpy.app.background, '仅在独立 Python 进程重建，不清空工作窗口'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.frame_start,scene.frame_end,scene.render.fps = FIRST,LAST,30
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.cycles.max_bounces=1
scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
scene.world=bpy.data.worlds.new('漫反射')
scene.world.color=(.46,.54,.75)
scene.render.resolution_percentage=100
W,H=300,204
scene.render.resolution_x,scene.render.resolution_y = W*2,H*2
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.009


def obj(name,data,loc):
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    o.location=loc
    return o


def cam(name,az,elev,at):
    c=obj(name,bpy.data.cameras.new(name),at)
    c.rotation_euler=Euler((pi/2-elev,0,radians(az)))
    c.location += c.rotation_euler.to_matrix() @ (500*Z)
    c.data.type='ORTHO'
    c.data.ortho_scale=W
    c.data.clip_end=1000
    return c


centre=V((-35,24,78/C))
side=cam('01 · 真侧',0,0,centre)
top=cam('02 · 俯瞰',0,pi/2,centre)
angle=cam('03 · 斜看',18,radians(19),centre)
plate=cam('04 · 图集校准',0,asin(S),centre)
worker=cam('05 · 篮侧',16,radians(13),SHIFT+V((0,16,84)))
for az,power in [(-38,3.5),(150,2)]:
    light=obj('柔光',bpy.data.lights.new('窗','SUN'),(0,0,320))
    light.rotation_euler=Euler((.97,0,radians(az)))
    light.data.energy=power
    light.data.angle=.3
scene.camera=angle
bpy.context.view_layer.update()


def uv(cam,p):
    v=world_to_camera_view(scene,cam,p)
    assert cam.data.clip_start<v.z<cam.data.clip_end
    return V((v.x*W,(1-v.y)*H))


for c in (side,top,angle,plate,worker):
    assert c.data.type=='ORTHO' and c.data.ortho_scale == W
    for f,p in (people if c==worker else poses).items():
        for pt in [p['head'],p['lead'],p['rear'],*(s for leg in p['legs'] for s in leg)]:
            u,v=uv(c,pt)
            assert 0<u<W and 0<v<H, (c.name,f,pt,u,v)
            if c==plate:
                errors.append(max(abs(u-(185+pt.x)),abs(v-(186-S*pt.y-C*pt.z))))
            elif c==side:
                errors.append(max(abs(u-(185+pt.x)),abs(v-(H/2+centre.z-pt.z))))
            elif c==top:
                errors.append(max(abs(u-(185+pt.x)),abs(v-(H/2+centre.y-pt.y))))
print('LENGTH + CAMERA max error',max(errors))
assert max(errors)<.001

# Blender 原生几何；每个支点对应可单独选择的物件。体块不是成品角色。
import bmesh
pal={'red':(.68,.073,.044),'dark':(.025,.038,.073),'white':(.97,.83,.58),'jade':(.034,.58,.47),
     'blue':(.074,.19,.36),'amber':(1,.46,.08),'gold':(1,.79,.29),'clay':(.48,.24,.084)}
meshes={}
for shape in ('rod','ball','slab'):
    bm=bmesh.new()
    if shape=='ball': bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1)
    if shape=='rod': bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=1,radius2=1,depth=2)
    if shape=='slab': bmesh.ops.create_cube(bm,size=2)
    for name,col in pal.items():
        mesh=bpy.data.meshes.new(shape+' '+name)
        bm.to_mesh(mesh)
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*col,1)
        mesh.materials.append(mat)
        meshes[shape,name]=mesh
    bm.free()


def block(name,at,size,color,rot=None,kind='ball'):
    key=stage+name
    o=bpy.data.objects.get(key)
    if not o:
        o=obj(key,meshes[kind,color],at)
        o.rotation_mode='QUATERNION'
        o.color=(*pal[color],1)
    o.location=at
    o.scale=size
    if rot is not None: o.rotation_quaternion=rot.to_quaternion()
    for attr in ('location','scale','rotation_quaternion'):
        o.keyframe_insert(data_path=attr,frame=f)


def beam(name,a,b,r,color,width=0):
    rot=(b-a).to_track_quat('Z','Y').to_matrix()
    block(name,(a+b)/2,(r,width or r,(a-b).length/2),color,rot,'slab' if width else 'rod')


def body(p):
    head,lead,rear=p['head'],p['lead'],p['rear']
    for i,limb in enumerate(p['legs']+p.get('arms',[])):
        upper='red' if stage=='狮/' and i<2 else 'blue'
        for j,(a,b) in enumerate(zip(limb[:2],limb[1:])):
            beam(f'{i}段{j}',a,b,5,upper)
            block(f'{i}轴{j}',a,(6,6,6),'gold' if j else 'clay')
        if len(limb)==4:
            root,knee,ankle,pad=limb
            block(f'{i}足',ankle,(12,8,ankle.z-pad.z),'white')
            block(f'{i}触地',pad+.55*Z,(13,8,.55 if pad.z==0 else 0),'jade')
        else: block(f'{i}手',limb[-1],(5.5,5.5,5.5),'white')
    if 'basket' in p:
        beam('躯干',rear,lead,14,'jade')
        for zone,joints in [('肩',p['arms']),('胯',p['legs'])]:
            beam(zone,joints[0][0],joints[1][0],7,'blue')
        beam('颈',lead,head,6,'clay')
        block('头',head,(12,12,15),'white')
        block('鼻',head+V((-11,0,-2)),(3,3,3),'clay')
        base=p['basket']
        block('篮',base+11*Z,(17,11,11),'amber',kind='rod')
        block('篮口',base+22*Z,(18,12,1.4),'clay',kind='rod')
        for i in range(8):
            def arc(j): return base+V((16*cos(pi*j/8),0,22+20*sin(pi*j/8)))
            beam('提梁'+str(i),arc(i),arc(i+1),1.5,'gold')
        return
    for i,pt in enumerate((lead,rear)):
        block('后胯' if i else '领头',pt,(17,21,15),'blue' if i else 'red')
        beam('撑架'+str(i),pt,pt+24*Z,4,'clay')
    for j,(a,b) in enumerate(zip(p['ridge'],p['ridge'][1:])):
        # 只验证中心折线；横向铺开为扇面，未解布料。
        for k in range(-3,4):
            v=V((0,k*7,-k*k*1.7))
            beam(f'被{j}.{k}',a+v,b+v,4.1,'gold' if abs(k) in (0,3) else 'red')
    beam('提头',lead,head,6,'amber')
    turn=p['face']
    def shell(name,xyz,size,c):block(name,head+turn@V(xyz),size,c,turn)
    shell('头',(0,0,0),(35,43,40),'red')
    shell('颌',(-19,0,-26),(20,33,10),'white')
    shell('额镜',(-32,0,21),(5,10,10),'gold')
    shell('绒球',(0,0,45),(9,9,9),'amber')
    shell('鼻',(-36,0,-9),(7,13,7),'dark')
    for i in (-1,1):
        shell('耳'+str(i),(0,i*40,21),(13,9,14),'amber')
        shell('眼'+str(i),(-28,i*21,7),(10,12,12),'white')
        shell('瞳'+str(i),(-37,i*21,7),(3,6,7),'dark')


for stage,sequence in [('狮/',poses),('人/',people)]:
    for f,p in sequence.items():body(p)
for action in bpy.data.actions:
    for curve in action.fcurves:
        for point in curve.keyframe_points: point.interpolation='LINEAR'
for f,name in KEYS.items(): scene.timeline_markers.new(name,frame=f)
scene.frame_set(238)
scene.camera=angle
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'blocking.blend'),compress=True)



# 镜头 03、05 真渲染；01、02、04 只投控制线，透过壳体查遮挡。
BG, TILE, LINE, TEXT, SUB = '#0b1826','#15283a','#2a4356','#fff1d6','#a6bdc9'
A,B,INK,SKY = '#ffaf60','#52dfbf','#081623','#95caff'
font=Path('C:/Windows/Fonts/msyh.ttc')
def label(d,x,y,txt,color=TEXT,n=22):
    d.text((x,y),txt,fill=color,font=ImageFont.truetype(str(font),n),anchor='lm')


def dot(d,q,r,color):
    x,y=q
    d.ellipse((x-r,y-r,x+r,y+r),color)


def render(c,f):
    scene.camera=c
    scene.frame_set(f)
    p=(poses if c==angle else people)[f]
    marker=('狮/' if c==angle else '人/')+'0足'
    assert (bpy.data.objects[marker].matrix_world.translation-p['legs'][0][2]).length<.001
    file=OUT/'_proof.png'
    scene.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    with Image.open(file) as im: pic=im.convert('RGBA')
    file.unlink()
    x,y,r,b=pic.getbbox()
    print('CROP',f,pic.getbbox(),flush=True)
    assert 0<x<r<2*W and 0<y<b<2*H, ('裁切',f)
    return pic


def render_tile(canvas,c,f,x,y,w,p):
    d=ImageDraw.Draw(canvas)
    h=round(w*H/W)
    def pt(q):return tuple(V((x,y))+w/W*uv(c,q))
    centre=SHIFT.x if c==worker else -35
    depth = 14 if c==worker else 24
    for k in range(-4,5):
        a,b=pt(V((centre+k*depth,-12,0))),pt(V((centre+k*depth,64,0)))
        d.line((a,b),LINE,1)
    for k in (-12,12,36,60):
        d.line((pt(V((centre-4*depth,k,0))),pt(V((centre+4*depth,k,0)))),LINE,1)
    for leg in p['legs']:
        q=leg[-1]
        u,v=pt(V((q.x,q.y,0)))
        d.ellipse((u-20,v-5,u+20,v+5),B if q.z==0 else INK)
    im=render(c,f).resize((w,h),Image.Resampling.LANCZOS)
    canvas.paste(im,(x,y),im)


def board(w,h,title,subtitle):
    im=Image.new('RGB',(w,h),BG)
    d=ImageDraw.Draw(im)
    label(d,40,55,title,TEXT,36)
    label(d,42,105,subtitle,SUB,20)
    return im,d


img,d=board(1624,1648,'雪夜归狮   /   低扑的两次卸力',
    'C  ·  03   斜角固定机位      橙红  领头侧      藏蓝  后胯侧      金线  狮被中折      碧色  已触地      /      30 fps')
for j,(f,name) in enumerate(KEYS.items()):
    x,y=32+j%3*524,148+j//3*361
    d.rounded_rectangle((x,y,x+512,y+346),12,TILE)
    render_tile(img,angle,f,x,y+8,480,poses[f])
    label(d,x+20,y+31,'F'+str(f),A,23)
    label(d,x+20,y+65,name,TEXT,20)
    label(d,x+398,y+31,'X  %+d'%frames[f][2],SUB,17)

y0=1250
label(d,38,y0,'触地与高度   /   逐帧',TEXT,26)
label(d,420,y0,'领头支架  Z',A,19)
label(d,620,y0,'后胯支架  Z',B,19)
label(d,815,y0,'前掌定住后肩再落，远后脚先收，近后脚最后踏稳。',SUB,19)
def tick(f):return 162+(f-225)*58
for z in (20,35,50):
    y=1485-z*3.8
    d.line((tick(225),y,tick(249),y),LINE,2)
    label(d,88,y,str(z),SUB,17)
for f in (225,230,233,238,240,243,245,249):
    d.line((tick(f),1290,tick(f),1590),LINE,2)
    label(d,tick(f)-22,1610,'F'+str(f),TEXT,18)
for name,col in [('lead',A),('rear',B)]:
    pts=[(tick(f),1485-poses[f][name].z*3.8) for f in range(225,250)]
    d.line(pts,col,4)
    for q in pts:dot(d,q,5,col)
for i,name in enumerate(['近前','远前','近后','远后']):
    y=1465+33*i
    label(d,68,y,name,SUB,19)
    for f in range(225,250):
        d.rounded_rectangle((tick(f)-26,y-10,tick(f)+26,y+10),4,(A if i<2 else B) if mask(poses[f])[i]=='1' else TILE)
img.save(OUT/'load.png')

img,d=board(1552,687,'归人   /   提篮放稳才松手',
    'C  ·  05   固定侧后机位      篮置于近腿外侧，手心和柄顶共点。先沉髋，篮底与双脚保持不动，再向外撤手。')
for j,(f,name) in enumerate([(180,'持重'),(189,'屈膝'),(198,'篮底贴地'),(211,'松开后回身')]):
    p=people[f]
    x=25+j*377
    d.rounded_rectangle((x,145,x+362,635),12,TILE)
    label(d,x+24,191,'+%02d    '%(f-FIRST)+name,TEXT,24)
    render_tile(img,worker,f,x-74,217,500,p)
    space=(p['arms'][0][-1]-p['basket']-42*Z).length
    label(d,x+23,594,'篮底 Z  %.1f     手柄间距  %.1f'%(p['basket'].z,space),B if space else A,19)
img.save(OUT/'carry.png')

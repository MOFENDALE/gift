"""回灯渡 F · metre scale blocking study. Run in isolated Python with bpy 4.5.3.
Use an empty background process; never reset a scene in an interactive session.
"""
import sys
from pathlib import Path
from math import sin, cos, pi, sqrt, radians

import bpy, bmesh
from mathutils import Vector

assert bpy.app.background, '请在独立 Python 进程运行，不重置正在编辑的场景'
OUT = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.cycles.samples = 6
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.render.threads_mode = 'FIXED'
scene.render.threads = 5
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Skylight')
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value = (.73,.84,1,1)


def material(name, rgb, rough=.72, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb,1)
    node = m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value = (*rgb,1)
    node.inputs['Roughness'].default_value = rough
    if glow:
        node.inputs['Emission Color'].default_value = (*rgb,1)
        node.inputs['Emission Strength'].default_value = glow
    return m


lime = material('米白 · 抹灰',(.85,.79,.68))
stone = material('石',(.61,.60,.55))
worn = material('旧石',(.44,.46,.44))
slate = material('瓦',(.32,.38,.41))
beam = material('木',(.42,.30,.21))
gild = material('中庭 · 铜金',(.87,.43,.095),.37)
fire = material('主灯 · 透光纸',(1,.45,.06),.55,3.7)
paper = material('灯纸',(1,.61,.24),.65,.65)
pond = material('水面 · 平静',(.075,.24,.29),.085)
leaf = material('树冠',(.35,.46,.39))
red = material('狮 · 尺度',(.75,.105,.042))
indigo = material('人 · 尺度',(.085,.25,.29))

# One editable mesh per logical assembly; local pivots matter for the doors.
objects = {}
verts, faces, slots = [], [], []


def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def obj(name, data, pos):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.location = pos
    objects[name] = o
    return o


def finish(name, origin=(0,0,0)):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([Vector(v)-Vector(origin) for v in verts], [], faces)
    assert not mesh.validate(), name
    mats = list(dict.fromkeys(slots))
    for m in mats:
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index', [mats.index(m) for m in slots])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    verts.clear(); faces.clear(); slots.clear()
    return obj(name,mesh,origin)


def patch(v, f, m):
    n = len(verts)
    verts.extend(v)
    for inds in f:
        faces.append(tuple(i+n for i in inds))
        slots.append(m)


def loft(rows, m):
    k, n = len(rows[0]), len(rows)
    sides = [(i*k+j, i*k+(j+1)%k, (i+1)*k+(j+1)%k, (i+1)*k+j)
             for i in range(n-1) for j in range(k)]
    patch([v for row in rows for v in row], sides+[tuple(reversed(range(k))),tuple(range((n-1)*k,n*k))], m)


def box(x,y,z,w,d,h,m=stone):
    """Centre in plan, bottom in elevation."""
    loft([[(x+i*w/2,y+j*d/2,t) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for t in (z,z+h)],m)


def rod(a,b,r,m=beam,n=8,end=None):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    ring = [u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)]
    loft([[Vector(p)+d*s for d in ring] for p,s in ((a,r),(b,end or r))],m)


def ball(x,y,z,w,d,h,m=lime,n=12):
    loft([[(x+w*cos(a)*cos(2*pi*i/n),y+d*cos(a)*sin(2*pi*i/n),z+h*sin(a)) for i in range(n)]
          for a in (-1.54,-1.0,-.52,0,.52,1.0,1.54)],m)


def chain(points,r,m=beam):
    for a,b in zip(points,points[1:]):
        rod(a,b,r,m)


def light(name,pos,power,color=(1,.48,.145),radius=.7,target=None):
    lamp = bpy.data.lights.new(name, 'AREA' if target else 'POINT')
    lamp.energy = power
    lamp.color = color
    o = obj(name,lamp,pos)
    if target:
        lamp.size = radius
        o.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    else:
        lamp.shadow_soft_size = radius
    return o


def lantern(x,y,z,r=.22):
    ball(x,y,z,r,r,1.22*r,paper)
    rod((x,y,z-1.3*r),(x,y,z+1.3*r),.48*r,gild)
    rod((x,y,z+1.26*r),(x,y,z+2.5*r),.013,beam)
    rod((x,y,z-1.2*r),(x,y,z-2*r),.028,gild)


def roof(x,y,z,w,d,h,turn=False,trim=stone,tiles=False):
    # Four pitches share curved hips. Solid 16 cm eave, raised ridge, swept corners.
    def point(side,u,t):
        i,j = ((-1,-1),(1,-1),(1,1),(-1,1))[side]
        a,b = ((1,-1),(1,1),(-1,1),(-1,-1))[side]
        dx,dy = (i*(1-u)+a*u),(j*(1-u)+b*u)
        xx = dx*(w/2-t*min(.38*w,.46*d))
        yy = dy*(d/2*(1-t)+.018*t)
        zz = h*(.49*t+.51*t*t+.24*(dx*dy)**4*(1-t)**2)
        return (x-yy,y+xx,z+zz) if turn else (x+xx,y+yy,z+zz)
    for side in range(4):
        pitch = lambda u: [point(side,u,i/7) for i in range(8)]
        rows = []
        for k in range(17):
            top = pitch(k/16)
            rows.append(top+[(a,b,c-.16) for a,b,c in top[::-1]])
        loft(rows,slate)
        chain([r[0] for r in rows],.085,trim)
        chain(pitch(0),.095,trim)
        if tiles:
            N = max(6,round((d if side%2 else w)/.32))
            for k in range(1,N):
                chain(pitch(k/N)[:6 if side%2 else 8],.033,slate)
    a,b = point(0,0,1),point(0,1,1)
    rod(a,b,.15,trim)
    for i,p in enumerate((a,b)):
        dx,dy = ((0,1) if turn else (1,0))
        rod(p,(p[0]+(2*i-1)*.32*dx,p[1]+(2*i-1)*.32*dy,p[2]+.25),.12,trim,end=.055)


group('01 · 北溪南流')

def river(y):
    bend = (2.1*sin(y/10)-1.5*sin(y/5)) * min(1,max(0,(abs(y)-3)/8))
    half = 6.5-3.8*min(1,max(0,(y-19)/22))
    return bend,half


for bank in (-1,1):
    rows = []
    for y in range(-48,57):
        x,r = river(y); x += bank*r
        rows.append([(x,y,-.5),(bank*50,y,-.5),(bank*50,y,1.5),(x,y,1.5)])
    loft(rows,stone)
    for a,b in zip(rows,rows[1:]):
        rod(a[-1],b[-1],.095,lime,6)
box(0,4,-.18,26,104,.18,pond)
finish('河岸 · 常水位 0')
# Mountain massing with a northern notch for the stream, not a hydrology model.
for x,y,r,h in ((-22,42,16,13),(-12,49,9,10),(17,46,13,18),(34,40,17,11),(-36,31,12,8)):
    rod((x,y,1.5),(x+1,y+2,h),r,leaf,10,1.6)
finish('北岭 · 溪口')

group('02 · 桥与水埠')

def deck(x): return 1.5+1.76*(1-(x/8)**2)

def under(x): return sqrt(max(0,8.875**2-x*x))-6.375


# Circular arch with stepped walking surface on a quadratic deck.
span = sqrt(8.875**2-6.375**2)
for i in range(32):
    a,b = (-span+2*span*j/32 for j in (i,i+1))
    loft([[(x,-2.1,under(x)),(x,2.1,under(x)),(x,2.1,deck(x)),(x,-2.1,deck(x))] for x in (a,b)],stone)
    for sign in (-1,1):
        loft([[(x,y,under(x)+dz) for y,dz in [(sign*2.09,0),(sign*2.22,0),(sign*2.22,.36),(sign*2.09,.36)]] for x in (a,b)],lime if i%2 else stone)
for sign in (-1,1):
    loft([[(x,-2.1,0),(x,2.1,0),(x,2.1,deck(x)),(x,-2.1,deck(x))] for x in (sign*span,sign*8)],worn)
    for i in range(-5,6):
        x,y = 1.6*i,sign*1.97
        box(x,y,deck(x)-.07,.24,.24,1.02,lime)
        ball(x,y,deck(x)+1.01,.14,.14,.14)
        if abs(i)==5:
            rod((x,y,deck(x)+.92),(x,y,deck(x)+2.35),.064)
            lantern(x,y,deck(x)+2.2,.29)
    for dz,r in ((.12,.13),(.45,.054),(.79,.078)):
        chain([(x/2,sign*1.97,deck(x/2)+dz) for x in range(-16,17)],r,lime)
    for i in range(11):
        # Crown has one broad continuous landing; all risers 16 cm.
        a,b = (8*sqrt(1-j/11) for j in (i,i+1))
        box(sign*(a+b)/2,0,1.5+i*.16-.065,a-b,3.81,.225,lime)
finish('平安桥 · 单孔')
for i in range(8):
    box(-6.55+i*.32,-6,-.2,.34,3.2,1.68-i*.19,worn if i%2 else stone)
# Moored skiff, stern toward the cutwater.
loft([[(x,y,z), (2*x0-x,y,z),(2*x0-x-.12,y,z+.43),(x+.12,y,z+.43)]
      for x,x0,y,z in [(-2.05,-2.15,-10.7,.27),(-1.42,-2.15,-9.35,-.11),(-1.42,-2.15,-6.7,-.11),(-2.05,-2.15,-5.2,.23)]],beam)
for y in (-9.1,-7.1):
    chain([(-2.15+.63*cos(t*pi/8),y,.32+.85*sin(t*pi/8)) for t in range(9)],.037)
box(-2.15,-8.1,1.12,.94,2.2,.09,slate)
finish('八级埠 · 乌篷船')

group('03 · 高埠回灯楼')
TX,TY,TZ = 19,18,4.5
box(TX,TY,1.5,17.8,14,2.87,worn)
box(TX,TY,4.37,18,14.2,.13,lime)
for i in range(20):
    box(TX,5.2+.30*i,1.5,4.2,.3,.15*(i+1),stone if i%2 else lime)
for s in (-1,1):
    for i in range(5):
        box(TX+s*2.16,5.1+i*1.45,1.5,.22,.22,1+.75*i,lime)
    rod((TX+s*2.16,5.1,2.43),(TX+s*2.16,10.9,5.43),.09)
    for i in range(5):
        box(TX+s*(2.8+1.45*i),11,4.5,.2,.2,.92,stone)
    rod((TX+s*2.8,11,5.28),(TX+s*8.6,11,5.28),.086,lime)
finish('高埠 · 南阶二十', (TX,TY,TZ))


def frame(x,y,z,w,d,m,r):
    for s in (-1,1):
        box(x+s*w/2,y,z,r,d+r,r,m)
        box(x,y+s*d/2,z,w-r,r,r,m)


def brace(x,y,z,w,d,m):
    for a in (-1,1):
        for b in (-1,1):
            X,Y=x+a*w/2,y+b*d/2
            for dx,dy in ((-a,0),(0,-b)):
                rod((X,Y,z-1.06),(X+dx,Y+dy,z+.33),.095,m,6)
            for i in range(3):
                q = .55+i*.28
                box(X,Y,z+i*.18,q,.44,.17,m)
                box(X,Y,z+i*.18+.09,.44,q,.17,m)


# One continuous light well: galleries stop short of the four main posts.
for a in (-1,1):
    for b in (-1,1):
        x,y = TX+a*2.78,TY+b*2.78
        rod((x,y,TZ),(x,y,20),.255,beam,12)
        rod((x,y,TZ),(x,y,TZ+.54),.42,stone,8)
        for z in (5.1,8.22,12,18.3):
            rod((x,y,z),(x,y,z+.19),.285,gild)
for z in (8.52,19.34):
    frame(TX,TY,z,5.56,5.56,beam,.38)
    frame(TX,TY,z+.39,5.56,5.56,gild,.18)
    brace(TX,TY,z-.19,5.56,5.56,beam)
# Gilded vertical fins, stepped inward to avoid filling the negative space.
for s in (-1,1):
    for x in (-2.3,2.3):
        rod((TX+x,TY+s*2.78,8.8),(TX+x,TY+s*2.78,19.4),.092,gild)
    for y in (-2.3,2.3):
        rod((TX+s*2.78,TY+y,8.8),(TX+s*2.78,TY+y,19.4),.092,gild)
    for x in (-1.5,1.5):
        lantern(TX+x,TY+s*2.78,7.74,.31)
finish('中庭 · 四柱通井', (TX,TY,TZ))
for s in (-1,1):
    x=TX+s*5.49
    for a in (-1,1):
        for b in (-1,1):
            p,q=x+a*1.96,TY+b*3.17
            rod((p,q,TZ),(p,q,12.76),.175)
            lantern(p,q,11.62,.32)
            for u in (4.5,8.62):
                rod((p,q,u),(p,q,u+.34),.28,stone)
    box(x,TY,8.43,5.22,7.7,.23,beam)
    for z in (8.07,12.26):
        frame(x,TY,z,3.92,6.34,beam,.32)
        brace(x,TY,z-.26,3.92,6.34,beam)
    for i in range(11):
        for a in (-1,1):
            box(x-2.45+.49*i,TY+a*3.71,8.64,.083,.083,.96,gild)
    frame(x,TY,9.5,4.9,7.42,beam,.125)
    roof(x,TY,12.79,9.2,5.95,2.14,True,gild,True)
    finish('西翼' if s==-1 else '东翼',(x,TY,TZ))
# Double roof over the central frame, smaller upper lantern stage.
roof(TX,TY,20,10.3,9.05,2.18,False,gild,True)
box(TX,TY,20.56,5.66,4.45,2.03,beam)
frame(TX,TY,22.36,5.66,4.45,gild,.24)
for s in (-1,1):
    for x in range(-3,4):
        box(TX+x*.715,TY+s*2.24,21.48,.48,.065,.69,paper)
    for y in range(-2,3):
        box(TX+s*2.85,TY+y*.74,21.48,.055,.47,.69,paper)
roof(TX,TY,22.63,7.6,6.7,1.92,False,gild,True)
rod((TX,TY,24.5),(TX,TY,25.77),.185,gild,end=.065)
ball(TX,TY,25.31,.25,.25,.25,gild)
finish('主檐 · 翘角', (TX,TY,20))


def diamond(r,z,depth,thick,m):
    pts=[(TX+r*cos(i*pi/2),z+1.2*r*sin(i*pi/2)) for i in range(5)]
    for a,b in zip(pts,pts[1:]):
        loft([[(x,TY+d,h) for x,h in (a,b)]+[(TX+(x-TX)*(1-thick/r),TY+d,z+(h-z)*(1-thick/r)) for x,h in (b,a)] for d in (-depth,depth)],m)


box(TX,TY,19.75,.26,5.75,.23,beam)
rod((TX,TY,17.23),(TX,TY,19.8),.058,gild)
diamond(2.06,14.9,.46,.14,gild)
diamond(1.92,14.9,.375,.82,fire)
diamond(1.10,14.9,.46,.11,gild)
for s in (-1,0,1):
    rod((TX+s*.21,TY,12.84),(TX+s*.21,TY,11.1+abs(s)*.38),.047,gild)
finish('主灯 · 菱心透空', (TX,TY,14.9))
for s in (-1,1):
    light('主灯洗柱 '+str(s),(TX+1.35*s,TY,14.9),530)
light('楼下',(TX,TY,7.8),520)


group('04 · 会馆与桥头街')

def pavilion(x,y,z,w,d,levels=1,turn=False,detail=False):
    # Facing south by default; turned front faces west.
    def block(u,v,h,a,b,c,m):
        if turn: box(x+v,y+u,z+h,b,a,c,m)
        else: box(x+u,y+v,z+h,a,b,c,m)
    block(0,0,0,w+.3,d+.3,.32,worn)
    for i in range(levels):
        H = 3.22*i+.32
        block(0,0,H,w,d-.48,3.18,lime)
        for side in (-1,1):
            v=side*d/2
            block(0,v,H+2.69,w+.27,.27,.37,beam)
            for j in (-1,0,1):
                u=j*w/3
                block(u,v-.19*side,H+.66,w*.26,.12,1.64,beam)
                block(u,v-.1*side,H+.77,w*.23,.11,1.39,stone)
                if detail:
                    for k in (-1,0,1):
                        block(u+w*k*.057,v,H+.67,.047,.08,1.49,beam)
                    block(u,v,H+1.85,w*.24,.085,.065,beam)
            for j in range(4):
                block((j/3-.5)*w,v,H,.21,.21,3.1,beam)
        if i+1<levels:
            block(0,0,H+3.06,w+.65,d+.65,.16,slate)
    roof(x,y,z+3.22*levels+.35,w+1.8,d+1.8,1.65,turn,stone,detail)


pavilion(30,0,1.5,12,7,2,True,True)
for y in (-6.5,6.5):
    box(23,y,1.5,7,.36,2.01,lime)
    box(23,y,3.51,7,.53,.2,slate)
    box(19.5,y*.72,1.5,.35,3.67,2.4,lime)
    box(19.5,y*.72,3.9,.52,3.67,.19,slate)
for y in (-2.7,2.7):
    for x in (18.8,20.2):
        rod((x,y,1.5),(x,y,5.66),.21)
        box(x,y,1.5,.56,.56,.5,stone)
    lantern(18.35,y,4.32,.36)
    for x in (21.2,22.35,23.5):
        rod((x,y*1.5,1.5),(x,y*1.5,2.23+abs(x-22.35)*.22),.19,beam)
box(19.5,0,5.18,1.72,5.7,.46,beam)
box(18.58,0,4.9,.17,2.4,.88,gild)
roof(19.5,0,5.74,8.44,4.07,1.55,True,stone,True)
for y in (-2,2):
    box(25,y,1.5,.68,1.38,.64,beam)
    rod((24.34,y,2.72),(25.55,y,2.72),.71,beam,16)
    rod((24.24,y,2.72),(24.38,y,2.72),.68,lime,16)
finish('会馆 · 门庭、狮桩与鼓', (19.5,0,1.5))
for i,(x,y,w,d,n,turn) in enumerate([
    (-14,11,7,6,1,True),(-13,19,7,6,2,True),(-12,27,7,6,1,True),
    (-22,14,8,8,2,False),(-27,24,9,6,1,False),(-34,15,9,8,1,False),
    (-15,-12,8,7,2,True),(-15,-22,8,7,1,True),(-27,-14,10,7,1,False),
    (16,-10,8,7,1,True),(16,-20,8,7,2,True),(26,-15,9,7,1,False),
    (12,31,9,6,1,False),(23,32,9,7,2,False),(34,14,8,7,2,True)]):
    pavilion(x,y,1.5,w,d,n,turn)
    finish('街宅 %02d'%i,(x,y,1.5))
for x in (-1,1):
    for i in range(23):
        for j in range(5):
            box(x*(8.24+i*.48),-1.8+j*.90,1.5,.465,.882,.019,lime if (j+i)%3==0 else stone)
finish('桥头街石板')


def tree(x,y,h):
    rod((x,y,1.5),(x+.12,y,1.5+.7*h),.067*h,beam,end=.024*h)
    for i in range(5):
        u,v=.21*cos(i*2.5)*h,.21*sin(i*2.5)*h
        z=1.5+h*(.59+.031*i)
        rod((x,y,1.5+.33*h),(x+u,y+v,z),.032*h,beam,end=.014*h)
        ball(x+u,y+v,z,.24*h,.24*h,.182*h,leaf,7)
    ball(x,y,1.5+.82*h,.277*h,.28*h,.18*h,leaf,8)


for x,y,h in [(-9.3,6,5),(-9.4,-9,4.4),(-24,8,6),(12,7,5.2),(9,-5.5,4.9),(29.5,20,7),(8.95,26,6.5),(-7,23,5),(14,-27,5)]:
    tree(x,y,h)
finish('水岸树群')
group('05 · 桥西外婆家')
HX,HF = -16.6,2.1
# Open court. The central door and its hinges sit on the bridge axis.
for s in (-1,1):
    box(-14.2,5*s,1.5,4.8,.23,1.55,lime)
    box(-14.2,5*s,3.05,4.8,.39,.14,slate)
    box(-11.8,3.2*s,1.5,.27,3.6,1.6,lime)
    box(-11.8,3.2*s,3.1,.41,3.6,.16,slate)
    box(-11.8,1.40*s,1.5,.33,.33,2.94,beam)
    box(-11.8,1.40*s,1.5,.49,.49,.33,stone)
    lantern(-11.33,1.4*s,3.79,.21)
box(-11.8,0,4.24,.47,3.22,.22,beam)
tree(-14.03,3.43,3.65)
for i in range(4):
    box(-13.35-.3*i,0,1.5,.3,3.04,.15*(i+1),stone)
box(-15.5,0,1.5,2.2,3.04,.6,lime)
box(-20.6,0,1.5,8,10,.6,worn)
for i in range(20):
    box(-20.6,-4.75+i*.5,HF-.006,7.91,.488,.011,beam)
finish('前院 · 桂树与四级踏步', (HX,0,HF))
for sign in (-1,1):
    box(-20.6,4.9*sign,HF,8,.2,3.48,lime)
    # Real perforated windows, sill, lattice and lintel.
    y=3.01*sign
    box(HX,y,HF,.2,3.92,.97,lime)
    box(HX,y,HF+2.43,.2,3.92,1.03,lime)
    for j in (-1,1):
        box(HX,y+j*1.55*sign,HF+.97,.2,.82,1.46,lime)
    for j in range(-4,5):
        box(HX,y+j*.275,HF+.97,.14,.049,1.46,beam)
    for z in (.97,1.35,2.11,2.43):
        box(HX,y,HF+z,.22,2.37,.065,beam)
    for k in (1.105,4.88):
        box(HX,k*sign,HF,.28,.21,3.52,beam)
    lantern(HX+.32,sign*1.34,HF+2.51,.223)
box(HX,0,HF+2.43,.24,2.06,1.07,beam)
box(HX+.15,0,HF+2.77,.10,1.72,.46,gild)
box(-24.5,0,HF,.2,9.6,3.5,lime)
# Kitchen, open passage near the long wall.
box(-19.04,-2.33,HF,4.9,.14,2.99,lime)
box(-23.43,-2.33,HF,2.2,.14,2.99,lime)
box(-22.23,-4.11,HF,3.5,.96,.82,stone)
for x in (-23.23,-21.23):
    rod((x,-4.1,HF+.82),(x,-4.1,HF+.98),.36,slate,16)
for i in range(5):
    box(-20.6,-4.8+i*2.4,HF+3.26,8,.2,.23,beam)
finish('堂屋 · 侧灶与槛窗', (HX,0,HF))
roof(-11.8,0,4.54,4.16,1.79,.91,True,stone,True)
roof(-20.6,0,5.59,11.9,10.2,2.47,True,stone,True)
finish('宅顶 · 可揭', (HX,0,HF+3.49))
leaves = []
for sign in (-1,1):
    box(HX,.5*sign,HF,.091,.997,2.43,beam)
    for h in (.17,1.03,2.22):
        box(HX+.063,.5*sign,HF+h,.05,.986,.095,gild)
    ball(HX+.133,.15*sign,HF+1.21,.074,.074,.092,gild)
    leaves.append(finish('门扇 '+str(sign),(HX,sign,HF)))


def doors(angle):
    for panel,s in zip(leaves,(-1,1)):
        panel.rotation_euler.z = -s*radians(angle)


# Tea set, table, sideboard, four chairs; leave the east chair for the traveller.
DX,DY = -20.2,1.32
rod((DX,DY,HF+.705),(DX,DY,HF+.78),.875,beam,32)
rod((DX,DY,HF),(DX,DY,HF+.705),.18,beam)
rod((DX,DY,HF),(DX,DY,HF+.09),.5,beam)
for i in range(4):
    u,v = round(cos(i*pi/2)),round(sin(i*pi/2))
    x,y=DX+u*1.22,DY+v*1.22
    box(x,y,HF+.4,.48,.48,.052,beam)
    for a in (-1,1):
        for b in (-1,1):
            box(x+a*.195,y+b*.195,HF,.048,.048,.96 if a*u+b*v==1 else .4,beam)
    box(x+u*.195,y+v*.195,HF+.74,.065+.4*abs(v),.065+.4*abs(u),.22,beam)
    rod((DX+.64*u,DY+.64*v,HF+.78),(DX+.64*u,DY+.64*v,HF+.88),.063,lime,16,.107)
    rod((DX+.64*u,DY+.64*v,HF+.881),(DX+.64*u,DY+.64*v,HF+.884),.095,worn,16)
rod((DX,DY,HF+.78),(DX,DY,HF+.86),.28,lime,24)
box(-23.97,2.25,HF,.75,3.6,.89,beam)
for k in range(3):
    ball(-24,1.27+k*.42,HF+1.08,.15,.15,.20,lime)
lantern(DX,DY,HF+2.41,.39)
finish('留一副碗筷',(DX,DY,HF))
light('门内恒亮',(HX-1.71,.28,HF+1.67),220,(1,.44,.113),.36)
light('饭桌',(DX,DY,HF+1.98),96,(1,.53,.22),.22)


group('06 · 尺度替身')

def human(name,x,y,z,h):
    # Stature measured from sole to crown (not an acting rig).
    for s in (-1,1):
        u=x+s*h*.073
        box(u,y-.026*h,z,.084*h,.15*h,.058*h,slate)
        rod((u,y,z+.05*h),(u,y,z+.48*h),.047*h,indigo)
        rod((x+s*.13*h,y,z+.49*h),(x+s*.113*h,y,z+.74*h),.043*h,indigo)
        ball(x+s*.13*h,y,z+.463*h,.033*h,.033*h,.046*h,lime)
    rod((x,y,z+.36*h),(x,y,z+.78*h),.153*h,indigo,10,.118*h)
    ball(x,y,z+.786*h,.087*h,.087*h,.047*h,gild)
    ball(x,y,z+.894*h,.098*h,.098*h,.106*h,lime)
    finish(name,(x,y,z))


def lion(name,x,y,z):
    for s in (-1,1):
        for q in (-.41,.48):
            rod((x+q,y+.24*s,z+.07),(x+q,y+.237*s,z+.56),.115,red)
            ball(x+q-.041,y+.24*s,z+.095,.176,.138,.095,gild)
        ball(x-.48,y+s*.37,z+1.049,.13,.119,.14,red)
        ball(x-.725,y+s*.187,z+.988,.133,.148,.169,lime)
        ball(x-.833,y+s*.187,z+.981,.056,.066,.078,slate)
        ball(x-.713,y+s*.201,z+1.127,.137,.171,.068,gild)
    ball(x+.16,y,z+.58,.718,.364,.364,red)
    ball(x+.86,y,z+.69,.151,.139,.168,gild)
    ball(x-.479,y,z+.866,.386,.434,.392,red)
    ball(x-.822,y,z+.791,.125,.132,.077,gild)
    ball(x-.732,y,z+.644,.134,.28,.089,lime)
    ball(x-.475,y,z+1.29,.108,.108,.11,gild)
    finish(name,(x,y,z))


human('归人 · 1.72',-1.25,1.13,deck(0),1.72)
human('女孩 · 1.18',-.57,1.04,deck(0),1.18)
lion('狮 · 1.40',.91,.12,deck(0))
# Second blocking mark at the doorstep, not a second simultaneous lion.
lion('门前落点',-15.39,0,HF)
objects['门前落点'].hide_render=True
human('外婆 · 1.55',-21.68,.49,HF,1.55)
human('师傅 · 1.72',22.4,.6,1.5,1.72)
human('楼下 · 1.72',18,12.6,TZ,1.72)

group('07 · 日光与机位')
sun = obj('午后 · 西南',bpy.data.lights.new('午后','SUN'),(-28,-40,56))
sun.data.color = (1,.86,.68)
sun.data.angle = .11
sun.rotation_euler = Vector((.82,1,-1.26)).to_track_quat('-Z','Y').to_euler()

# position, look-at, focal length (+mm) or orthographic horizontal span (-m), W,H
views = {
    'town': ((-31,-67,51),(2,7,7.7),-77,1320,960),
    'bridge': ((.35,-27,3.45),(4.8,5,6.79),31,1280,840),
    'tower': ((16.3,-6.8,6.4),(19,18,13.1),30,900,1080),
    'court': ((9.1,-.81,3.1),(22,0,3.84),24,1080,720),
    'home': ((-8.4,-1.61,3.17),(-16.6,0,3.52),23,1080,720),
    'inside': ((-23.31,-.86,3.69),(-17,.84,3.13),23,1080,720),
    'scale': ((0,-4.82,6.65),(0,.5,4.01),43,960,600),
    'closed': ((-13.01,-2.36,3.82),(-16.15,.08,3.12),28,960,640),
    'open': ((-13.01,-2.36,3.82),(-16.15,.08,3.12),28,960,640),
    'cheek0': ((-16.18,-2.1,3.23),(-15.57,.0,2.84),30,720,480),
    'cheek1': ((-16.18,-2.1,3.23),(-15.57,.0,2.84),30,720,480),
    'plan': ((2,6,80),(2,6,0),-72,1440,1080),
    'floor': ((-17.5,0,40),(-17.5,0,0),-18,1080,780),
}
for name,(pos,target,lens,w,h) in views.items():
    cam = obj(name,bpy.data.cameras.new(name),pos)
    cam.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    if lens < 0:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = -lens
    else:
        cam.data.lens = lens
    cam.data.clip_end=300


def set_view(name):
    twilight = name in ('closed','open','cheek0','cheek1')
    scene.cycles.samples = 8 if name in ('home','inside','open','closed') else 5
    if name in ('plan','floor','scale','cheek0','cheek1'):
        scene.cycles.samples = 3
    sky.inputs[1].default_value=.087 if twilight else .56
    sun.data.energy=.082 if twilight else 3.15
    doors(0 if name in ('closed','cheek0') else 89)
    objects['宅顶 · 可揭'].hide_render = name=='floor'
    objects['门前落点'].hide_render = not twilight
    objects['狮 · 1.40'].hide_render = twilight
    for key in ('宅顶 · 可揭','门前落点','狮 · 1.40'):
        objects[key].hide_viewport = objects[key].hide_render
    scene.camera=objects[name]
    scene.render.resolution_x,scene.render.resolution_y=views[name][-2:]
    scene.render.filepath = '//'+name+'.png'
    bpy.context.view_layer.update()


set_view('town')
assert not verts and not faces and not slots
assert abs(under(span))<1e-6 and abs(deck(8)-1.5)<1e-6
assert abs(objects['归人 · 1.72'].dimensions.z-1.72)<.001
assert abs(objects['狮 · 1.40'].dimensions.z-1.4)<.001
assert views['closed']==views['open'] and views['cheek0']==views['cheek1']
print('MESHES',len(bpy.data.meshes),'FACES',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
# Keep the bridge and central lamp physically open; verify actual walkable surface levels.
graph=bpy.context.evaluated_depsgraph_get()
def ray(start,vec,limit):
    return scene.ray_cast(graph,Vector(start),Vector(vec),distance=limit)
assert not ray((0,-3,2.3),(0,1,0),6)[0]
assert not ray((19,10,14.9),(0,1,0),15)[0]
assert ray((20.4,10,14.9),(0,1,0),15)[0]
for x,z in [(0,3.26),(-9,1.519),(-13.35,1.65),(-15,2.1),(-17.2,2.1)]:
    hit,point,*_=ray((x,0,4),(0,0,-1),5)
    assert hit and abs(point.z-z)<.005, (x,z,point)
args = sys.argv[1:]
if not args or 'save' in args:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ferry.blend'),compress=True)
for name in (args or list(views)):
    if name=='save': continue
    set_view(name)
    scene.render.filepath = str(OUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)

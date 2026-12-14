"""回灯渡 · 一场夜。独立 bpy 4.5.3 后台进程；只读 V2.1 白模，不覆盖其任何文件。"""

import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, radians, hypot
from random import Random

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "3"
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from shots import shots

assert bpy.app.background, "只能在独立进程中运行"
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.unit_settings.system = "METRIC"
s.render.engine = "CYCLES"
s.render.threads_mode, s.render.threads = "FIXED", 3
s.cycles.device = "CPU"
s.cycles.use_denoising = True
s.cycles.denoising_use_gpu = False
s.cycles.max_bounces, s.cycles.diffuse_bounces = 4, 2
s.cycles.sample_clamp_indirect = 3
s.cycles.use_adaptive_sampling = False
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.file_format = "PNG"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
sides = (-1, 1)
rng = Random(22019)
rand = rng.uniform
pick = rng.choice


def group(name):
    global coll
    coll = bpy.data.collections.new(name)
    s.collection.children.link(coll)


def obj(name, data, xyz):
    o = bpy.data.objects.new(name, data)
    coll.objects.link(o)
    o.location = xyz
    return o


def look(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(xyz, power, width=0.45, rgb=(1, 0.33, 0.078), target=None, name="灯脚"):
    data = bpy.data.lights.new(name, "AREA" if target else "POINT")
    data.energy, data.color = power, rgb
    o = obj(name, data, xyz)
    o.visible_glossy = False
    if target:
        look(o, target)
        data.shape, data.size = "DISK", width
    else:
        data.shadow_soft_size = width
    return o


# V2.1 four posts, upper and lower storeys, actual hinges and furniture are appended, never linked.
with bpy.data.libraries.load(str(ROOT.parents[1] / "space/ferry.blend"), link=False) as (src, dst):
    dst.collections = [n for n in src.collections if n[:2] in ("03", "04", "05", "06")]
for c in dst.collections:
    s.collection.children.link(c)
    if c.name.startswith("04"):
        for o in list(c.objects):
            if not o.name.startswith("会馆"):
                bpy.data.objects.remove(o, do_unlink=True)
    if c.name.startswith("06"):
        c.hide_viewport = c.hide_render = True
O = bpy.data.objects
# Set back the whole hall (including drums and walls) clear of the lantern stair.
O["会馆 · 门庭、狮桩与鼓"].location.x = 22
for a in sides:
    O["门扇 " + str(a)].rotation_euler.z = -a * radians(89)
for o in list(s.objects):
    if o.type == "LIGHT":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)


def gradient(nt, socket, stops):
    g = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(socket, g.inputs[0])
    ramp = g.color_ramp
    ramp.elements.remove(ramp.elements[1])
    for i, (p, rgb) in enumerate(stops):
        e = ramp.elements.new(p) if i else ramp.elements[0]
        e.position, e.color = p, (*rgb, 1)
    return g.outputs[0]


def texture(nt, scale, detail=3):
    # World coordinates keep the stone grain in metres across assemblies of very different sizes.
    pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = scale
    nt.links.new(pos, mul.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = detail
    nt.links.new(mul.outputs[0], noise.inputs[0])
    return noise.outputs[0]


def mat(name, rgb, rough=0.64, scale=None, relief=0, glow=0, metal=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    nt = m.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    if scale:
        tex = texture(nt, scale)

        def tone(a):
            return [a * c for c in rgb]

        shade = gradient(nt, tex, [(0.26, tone(0.38)), (0.72, tone(1.28))])
        nt.links.new(shade, bs.inputs["Base Color"])
        if relief:
            b = nt.nodes.new("ShaderNodeBump")
            b.inputs["Distance"].default_value = relief
            nt.links.new(tex, b.inputs["Height"])
            nt.links.new(b.outputs[0], bs.inputs["Normal"])
    bs.inputs["Emission Strength"].default_value = glow
    if glow:
        m.cycles.emission_sampling = (
            "NONE"  # explicit warm lights, rather than thousands of tiny sampling targets
        )
        if scale:
            nt.links.new(shade, bs.inputs["Emission Color"])
        else:
            bs.inputs["Emission Color"].default_value = (*rgb, 1)
    return m


lime = mat("米白 · 抹灰", (0.71, 0.64, 0.495), 0.79, (1, 1, 1.4), 0.009)
stone = mat("石", (0.36, 0.36, 0.355), 0.49, (2, 2, 4), 0.021)
old = mat("旧石", (0.19, 0.205, 0.21), 0.57, (2, 2, 6), 0.028)
pale = mat("青石 · 挑白", (0.49, 0.48, 0.435), 0.46, (3, 3, 5), 0.014)
wet = mat("沁水", (0.071, 0.1, 0.104), 0.27, (1, 1, 6), 0.03)
rock = mat("云母斑", (0.255, 0.264, 0.27), 0.46, (3, 3, 5), 0.018)
blocks = (rock, stone, rock, old, stone)
tile = mat("瓦", (0.052, 0.083, 0.119), 0.36, (2, 2, 3), 0.012)
tile2 = mat("瓦沟 · 青", (0.088, 0.144, 0.173), 0.31)
tile3 = mat("瓦当 · 霜", (0.205, 0.268, 0.297), 0.37)
wood = mat("木", (0.195, 0.054, 0.021), 0.41, (6, 6, 0.85), 0.009)
cedar = mat("刨花 · 榉木", (0.356, 0.151, 0.047), 0.48, (1, 5, 13), 0.008)
pine = mat("漆 · 烟松", (0.068, 0.026, 0.016), 0.41, (9, 9, 0.74), 0.004)
reed = mat("藤编", (0.49, 0.266, 0.079), 0.58, (1, 1, 47), 0.009)
red = mat("朱漆", (0.52, 0.036, 0.012), 0.38)
silk = mat("朱砂绸", (0.64, 0.021, 0.009), 0.52, (7, 7, 1), 0.006, 0.08)
blue = mat("蓝印布", (0.024, 0.083, 0.124), 0.81, (6, 4, 1), 0.013)
jade = mat("石青", (0.026, 0.153, 0.142), 0.42)
gold = mat("中庭 · 铜金", (0.69, 0.317, 0.052), 0.33, metal=0.47)
foil = mat("泥金", (0.97, 0.619, 0.185), 0.38, glow=0.34, metal=0.27)
fire = mat("主灯 · 透光纸", (1, 0.473, 0.076), 0.5, (1.4, 1.4, 2.1), 0, 10)
paper = mat("灯纸", (1, 0.202, 0.033), 0.51, (1, 1, 2), 0, 3.8)
heart = mat("灯腹", (1, 0.422, 0.065), 0.63, glow=6)
ruby = mat("绛纱", (1, 0.032, 0.004), 0.54, glow=2.2)
windows = [
    mat("窗 · " + str(i), rgb, 0.57, (1.6, 1.6, 1), 0, glow)
    for i, (rgb, glow) in enumerate(
        [
            ((0.12, 0.16, 0.16), 0),
            ((0.86, 0.173, 0.027), 0.55),
            ((1, 0.32, 0.058), 2.15),
            ((1, 0.49, 0.139), 3.12),
        ]
    )
]
porcelain = mat("白瓷", (0.83, 0.806, 0.682), 0.21)
clay = mat("紫砂", (0.13, 0.04, 0.021), 0.42)
leaf = mat("树冠", (0.035, 0.143, 0.073), 0.71, (5, 4, 6), 0.038)
leaf2 = mat("背阴", (0.016, 0.076, 0.065), 0.75, (3, 4, 6), 0.025)
leaf3 = mat("冬青", (0.118, 0.258, 0.115), 0.58)
bark = mat("老皮", (0.095, 0.058, 0.038), 0.81, (7, 7, 1), 0.047)
water = mat("涟漪 · 南流", (0.021, 0.139, 0.209), 0.067, (0.83, 6.6, 1), 0.015, metal=0.31)
water.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.334

# Small closed solids grouped by editable assembly, as in space/ferry.py.
verts, faces, slots = [], [], []


def finish(name, origin=(0, 0, 0)):
    x, y, z = origin
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(p - x, q - y, r - z) for p, q, r in verts], [], faces)
    assert not mesh.validate(), name
    ids = {m: i for i, m in enumerate(dict.fromkeys(slots))}
    for m in ids:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index", [ids[m] for m in slots])
    verts.clear()
    faces.clear()
    slots.clear()
    return obj(name, mesh, origin)


def loft(rows, m):
    n, t, k = len(verts), len(rows), len(rows[0])
    for row in rows:
        verts.extend(row)
    for i in range(n, n + (t - 1) * k, k):
        for j in range(k):
            a, b = i + j, i + (j + 1) % k
            faces.append((a, b, b + k, a + k))
    faces.extend((tuple(reversed(range(n, n + k))), tuple(range(n + (t - 1) * k, n + t * k))))
    slots.extend([m] * ((t - 1) * k + 2))


def box(x, y, z, w, d, h, m=wood, bevel=0):
    """Centre in plan; bottom in elevation."""
    a, b = w / 2, d / 2

    def ring(inset, level):
        return [
            (x + i * (a - inset), y + j * (b - inset), level) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]

    if bevel:
        e = min(bevel, 0.35 * h, 0.64 * a, 0.64 * b)
        loft([ring(e, z), ring(0, z + e), ring(0, z + h - e), ring(e, z + h)], m)
    else:
        loft([ring(0, z), ring(0, z + h)], m)


def lathe(x, y, rings, m, n=12):
    loft(
        [[(x + r * cos(i * 2 * pi / n), y + r * sin(i * 2 * pi / n), z) for i in range(n)] for z, r in rings],
        m,
    )


def rod(a, b, r, m=wood, n=8, r2=None):
    axis = (Vector(b) - Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    circle = [u * cos(2 * pi * i / n) + v * sin(2 * pi * i / n) for i in range(n)]
    loft([[Vector(p) + v * k for v in circle] for p, k in ((a, r), (b, r2 or r))], m)


def chain(pts, r, m, n=6):
    for a, b in zip(pts, pts[1:]):
        rod(a, b, r, m, n)


def lamp(x, y, z, r=0.27, power=0, hook=0):
    # Bamboo ribs against a lighter middle band, scalloped cap and silk tassel.
    levels = [(-1, 0.53), (-0.79, 0.84), (-0.38, 1), (0.38, 1), (0.79, 0.84), (1, 0.53)]

    def pt(i, h, w):
        return x + r * w * cos(i * pi / 8), y + r * w * sin(i * pi / 8), z + r * h

    for j, ((h, w), (h1, w1)) in enumerate(zip(levels, levels[1:])):
        lathe(x, y, [(z + r * h, w * r), (z + r * h1, w1 * r)], (ruby, paper, heart, paper, ruby)[j], 16)
    for i in range(0, 16, 2):
        for k in range(2):
            h = (0.4, 1)[k]
            rod(pt(i, -h, (1, 0.54)[k]), pt(i, h, (1, 0.54)[k]), 0.024 * r, silk, 4)
    for a in sides:
        lathe(x, y, [(z + r * (a - 0.092), r * 0.61), (z + r * (a + 0.092), r * 0.61)], gold)
    rod((x, y, z - 1.1 * r), (x, y, z - 1.76 * r), r * 0.087, silk, 6, r * 0.14)
    if hook > z + r:
        rod((x, y, z + r), (x, y, hook), 0.013, pine, 5)
    if power:
        light((x, y, z - r * 1.36), power, r * 1.14)


group("01 · 靛蓝天光")
sky = s.world = bpy.data.worlds.new("薄暮 · 天水相接")
sky.use_nodes = True
nt = sky.node_tree
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"], sep.inputs[0])
alt = nt.nodes.new("ShaderNodeMath")
alt.operation = "MULTIPLY"
alt.inputs[1].default_value = 1.32
nt.links.new(sep.outputs["Z"], alt.inputs[0])
hue = gradient(
    nt,
    alt.outputs[0],
    [
        (0, (0.19, 0.358, 0.664)),
        (0.19, (0.064, 0.163, 0.484)),
        (0.46, (0.026, 0.065, 0.225)),
        (0.84, (0.01, 0.019, 0.077)),
    ],
)
mix = nt.nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = (0.052, 0.105, 0.259, 1)
nt.links.new(nt.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"], mix.inputs[0])
nt.links.new(hue, mix.inputs[2])
nt.links.new(mix.outputs[0], nt.nodes["Background"].inputs[0])
sun = obj("西北 · 冷边", bpy.data.lights.new("西北天光", "SUN"), (-27, 35, 46))
sun.data.color, sun.data.energy, sun.data.angle = (0.24, 0.476, 1), 1.92, 0.12
look(sun, (0, 0, 0))
# Optical spread confined to the brightest practical lights; kept editable in the blend.
s.use_nodes = True
nt = s.node_tree
g = nt.nodes.new("CompositorNodeGlare")
g.glare_type, g.quality = "FOG_GLOW", "HIGH"
g.inputs["Threshold"].default_value = 1.26
g.inputs["Strength"].default_value = 0.65
g.inputs["Size"].default_value = 0.35
nt.links.new(nt.nodes.get("Render Layers").outputs[0], g.inputs[0])
nt.links.new(g.outputs[0], nt.nodes.get("Composite").inputs[0])


# Hydraulic section and bridge levels follow space/ferry.py exactly.
def bank(side, y):
    bend = (2.1 * sin(y / 10) - 1.5 * sin(y / 5)) * min(1, max(0, (abs(y) - 3) / 8))
    return bend + side * (6.5 - 3.8 * min(1, max(0, (y - 19) / 22)))


def deck(x):
    return 1.5 + 1.76 * (1 - (x / 8) ** 2)


def under(x):
    return sqrt(8.875**2 - x * x) - 6.375


span = sqrt(8.875**2 - 6.375**2)


group("02 · 南流水道与驳岸")
box(0, 0, -0.48, 25, 150, 0.48, water)
finish("常水面 0 · 法线细波")
for a in sides:
    for y in range(-61, 72):

        def run(y0, y1, i, j, z, h, m):
            loft(
                [
                    [(bank(a, t) + a * u, t, v) for u, v in ((i, z), (i, z + h), (j, z + h), (j, z))]
                    for t in (y0, y1)[::a]
                ],
                m,
            )

        run(y, y + 1, 0, 66, -0.68, 2.18, old)
        if abs(y) > 37:
            continue
        for i in range(5):
            z = -0.197 + i * 0.32
            for j in range(1 + (i % 2)):
                d = 1 / (1 + (i % 2))
                run(
                    y + j * d + 0.009,
                    y + (j + 1) * d - 0.009,
                    -rand(0.043, 0.097),
                    0.02,
                    z,
                    0.307,
                    wet if i == 0 else pick(blocks),
                )
        run(y + 0.008, y + 0.992, -0.128, 0.272, 1.396, 0.126, pick((rock, pale, stone)))
    finish("西岸" if a < 0 else "东岸")
    # Paved towpath follows the bank instead of a rigid second street through the water.
    for i in range(-29, 31):
        if -2 <= i < 2:
            continue
        for j in range(7):
            loft(
                [
                    [
                        (bank(a, v) + a * (0.29 + j * 0.489 + u), v, z)
                        for u, z in ((0, 1.485), (0, 1.519), (0.476, 1.519), (0.476, 1.485))
                    ]
                    for v in (i + 0.009, i + 0.991)[::a]
                ],
                pick(blocks),
            )
    for side_x in range(8, 12 if a < 0 else 20):
        for j in range(6):
            box(a * (side_x + 0.5), -1.875 + j * 0.75, 1.49, 0.986, 0.736, 0.029, pick(blocks), 0.007)
    finish("河街 · 纵向错缝 " + str(a))


group("03 · 平安桥")
# The arch ring is split radially; each of the five soffit rows has its own stone joints.
for i in range(35):
    lo, hi = [span * (2 * j / 35 - 1) for j in (i, i + 1)]
    for j in range(5):
        y = (j - 2) * 0.835
        loft(
            [
                [
                    (x, y + u, under(x) + v)
                    for u, v in ((-0.416, 0), (0.416, 0), (0.416, 0.38), (-0.416, 0.38))
                ]
                for x in (lo + 0.005, hi - 0.005)
            ],
            pick(blocks),
        )
    for a in sides:
        for r, h, q, front, m in [
            (0, 0.34, 0.008, 2.192, pick((pale, stone, stone, rock))),
            (0.343, 0.102, 0.003, 2.245, pale),
        ]:
            loft(
                [
                    [
                        (x * (1 + v / 8.875), a * y, under(x) + (under(x) + 6.375) * v / 8.875)
                        for y, v in ((2.015, r), (front, r), (front, r + h), (2.015, r + h))
                    ]
                    for x in (lo + q, hi - q)[::a]
                ],
                m,
            )
for i in range(-16, 16):
    a, b = i / 2, (i + 1) / 2
    floor = lambda x: max(0, under(x)) + 0.22 * (abs(x) < span)
    loft(
        [
            [
                (x, y, z)
                for y, z in ((-2.083, floor(x)), (2.083, floor(x)), (2.083, deck(x)), (-2.083, deck(x)))
            ]
            for x in (a, b)
        ],
        old,
    )
    for j in sides:
        for k in range(3):

            def brick(x):
                h, d = max(0.05, under(x) + 0.39), deck(x) - 0.085
                z = h + (d - h) * k / 3
                return [
                    (x, j * y, z + v)
                    for y, v in (
                        (2.063, 0),
                        (2.124, 0),
                        (2.124, (d - h) / 3 - 0.012),
                        (2.063, (d - h) / 3 - 0.012),
                    )
                ]

            loft([brick(x) for x in (a + 0.006, b - 0.006)[::j]], pick(blocks))
        # coping course and moulding
        loft(
            [
                [
                    (x, j * y, deck(x) + v)
                    for y, v in ((1.84, -0.126), (2.18, -0.126), (2.18, 0.084), (1.84, 0.084))
                ]
                for x in (a + 0.003, b - 0.003)[::j]
            ],
            stone,
        )
for a in sides:
    for i in range(11):
        u, v = [8 * sqrt(1 - j / 11) for j in (i, i + 1)]
        z = 1.5 + i * 0.16
        # Continuous mortar bed: leave the 6 mm joints visible without exposing the ramp below.
        box(a * (u + v) / 2, 0, z - 0.075, u - v, 3.8, 0.229, old)
        for j in range(4):
            box(
                a * (u + v) / 2,
                (j - 1.5) * 0.95,
                z - 0.075,
                u - v - 0.003,
                0.944,
                0.235,
                pick((pale, stone, rock)),
                0.011,
            )
        if i < 10:
            box(a * (u - 0.041), 0, z + 0.153, 0.038, 3.72, 0.008, pale)
finish("单孔 · 三十五瓣石券和二十二级踏步")
for a in sides:
    y = a * 1.973
    for i in range(-5, 6):
        x = i * 1.6
        z = deck(x)
        for dz, w, h, m in [
            (-0.04, 0.296, 0.243, rock),
            (0.177, 0.236, 0.674, pale),
            (0.238, 0.26, 0.07, stone),
            (0.809, 0.29, 0.098, pale),
            (0.899, 0.244, 0.1, stone),
        ]:
            box(x, y, z + dz, w, w, h, m, 0.016)
        lathe(
            x,
            y,
            [
                (z + d, r)
                for d, r in ((0.97, 0.094), (1.02, 0.151), (1.085, 0.14), (1.163, 0.078), (1.19, 0.016))
            ],
            pale,
            8,
        )
        if abs(i) == 5:
            rod((x, y, z + 0.98), (x, y, z + 2.19), 0.061, pine)
            rod((x, y, z + 2.1), (x, y, z + 2.34), 0.094, gold)
            lamp(x, y, z + 2.425, 0.301, 48)
            rod((x, y, z + 2.72), (x, y, z + 2.84), 0.055, foil, 8, 0.019)
        if i == 5:
            continue
        for dz, w, h, m in (
            (0.18, 0.183, 0.128, rock),
            (0.595, 0.115, 0.081, stone),
            (0.719, 0.171, 0.112, pale),
        ):
            loft(
                [
                    [
                        (p, y + u, deck(p) + dz + v)
                        for u, v in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))
                    ]
                    for p in (x, x + 0.8, x + 1.6)
                ],
                m,
            )
        for dx in (0.36, 1.24):
            box(x + dx, y, deck(x + dx) + 0.256, 0.088, 0.095, 0.37, stone, 0.01)
        for j in sides:
            p = x + 0.8
            chain(
                [
                    (p, y, deck(p) + 0.27),
                    (p + j * 0.241, y, deck(p + j * 0.241) + 0.444),
                    (p, y, deck(p) + 0.619),
                ],
                0.038,
                stone,
            )
finish("莲瓣望柱 · 回纹透栏")


def basket(x, y, z, r):
    lathe(
        x,
        y,
        [
            (z, r * 0.82),
            (z + 0.95 * r, r),
            (z + r, r * 0.97),
            (z + 0.88 * r, 0.89 * r),
            (z + 0.27 * r, 0.77 * r),
        ],
        reed,
        14,
    )
    for i in range(12):
        u, v = r * cos(i * pi / 6), r * sin(i * pi / 6)
        rod((x + 0.829 * u, y + 0.829 * v, z), (x + u, y + v, z + r), 0.031 * r, reed, 4)
    for h in (0.16, 0.39, 0.63, 0.79, 0.99):
        lathe(
            x,
            y,
            [(z + h * r, r * (0.86 + 0.16 * h)), (z + (h + 0.054) * r, r * (0.86 + 0.16 * h))],
            cedar,
            14,
        )
    chain(
        [(x + 0.93 * r * cos(j * pi / 8), y, z + r * (0.92 + 0.84 * sin(j * pi / 8))) for j in range(9)],
        r * 0.044,
        reed,
    )


group("04 · 八级水埠")
for i in range(8):
    for j in range(3):
        box(
            -6.55 + i * 0.32,
            -6 + (j - 1) * 1.11,
            -0.26,
            0.318,
            1.101,
            1.74 - i * 0.19,
            wet if i >= 6 else pick(blocks),
            0.015,
        )
for y in (-7.96, -4.06, -12.2, 3.5, 7.8, 12.5, 16.9):
    x = bank(-1, y) - 0.418
    lathe(
        x,
        y,
        [(1.49, 0.17), (1.73, 0.153), (1.76, 0.11), (1.86, 0.1), (1.884, 0.152), (1.958, 0.151)],
        rock,
        8,
    )
    for h in (1.78, 1.806, 1.833):
        lathe(x, y, [(h, 0.126), (h + 0.02, 0.126)], reed)
for x, y, r in ((-7.34, -8.19, 0.32), (-7.83, -8.37, 0.244), (-7.92, -7.73, 0.304), (-7.12, -3.9, 0.246)):
    basket(x, y, 1.519, r)
finish("踏水 · 驳船石与篓")
# Flared hull, open ribbed canopy, tied alongside the low step instead of in mid-channel.
xboat = -3.32
stations = [
    (-10.98, 0.11, 0.67),
    (-10.41, 0.492, 0.413),
    (-9.25, 0.738, 0.29),
    (-6.58, 0.75, 0.29),
    (-5.44, 0.492, 0.426),
    (-4.98, 0.125, 0.61),
]
loft(
    [
        [(xboat + r * u, y, h + z) for u, z in ((0.72, -0.53), (-0.72, -0.53), (-1, 0), (1, 0))]
        for y, r, h in stations
    ],
    pine,
)
for a in sides:
    for dz, r, m in [(0, 0.052, cedar), (-0.086, 0.022, gold), (-0.18, 0.035, wood)]:
        chain([(xboat + a * w * (1 + 0.45 * dz), y, h + dz) for y, w, h in stations], r, m)
for i in range(17):
    y = -9.22 + 0.158 * i
    box(xboat, y, 0.279, 1.34, 0.153, 0.026, cedar if i % 3 else wood)
for j in range(20):
    t = j * pi / 20

    def arc(h, r, y):
        return (xboat + r * cos(h), y, 0.314 + 1.34 * r * sin(h))

    loft(
        [
            [arc(a, r, y) for a, r in ((t, 0.653), (t, 0.683), (t + pi / 20, 0.683), (t + pi / 20, 0.653))]
            for y in (-9.04, -6.98)
        ],
        tile if j % 3 else tile2,
    )
for i in range(5):
    chain([arc(j * pi / 16, 0.692, -9.05 + 0.52 * i) for j in range(17)], 0.021, reed)
rod((xboat - 0.43, -10, 0.389), (xboat - 0.43, -10, 1.59), 0.03, cedar)
rod((xboat - 0.55, -10, 1.58), (xboat + 0.11, -10, 1.58), 0.023, reed)
lamp(xboat, -10, 1.17, 0.196, 24, 1.58)
rod((xboat + 0.55, -6.11, 0.47), (xboat + 1.39, -10.91, 0.046), 0.037, cedar)
basket(xboat, -6.21, 0.34, 0.279)
chain([(-6.9, -7.96, 1.805), (-5.23, -7.4, 0.74), (xboat - 0.74, -6.58, 0.28)], 0.023, reed)
finish("乌篷 · 棚肋与橹", (xboat, -8, 0))
# A pair of watch lamps belongs to the landing, not to the pedestrian deck.
for a in sides:
    x, y = a * 5.72, -3.06
    lathe(x, y, [(-0.23, 0.13), (1.54, 0.103)], pine)
    lathe(x, y, [(1.45, 0.137), (1.58, 0.137)], gold)
    lamp(x, y, 1.84, 0.237, 36)
    lathe(x, y, [(2.06, 0.302), (2.16, 0.084), (2.23, 0.026)], tile2, 8)
finish("埠头守夜")
light((-2, -9, 9), 632, 8, (0.36, 0.567, 1), (0, 0, 2), "云隙 · 桥侧冷光")
light((0, 3, 1.26), 62, 1.25, (0.19, 0.49, 1), name="桥北水返光")


def jar(x, y, z, r, seal=True):
    lathe(
        x,
        y,
        [
            (z, 0.58 * r),
            (z + 0.91 * r, 0.962 * r),
            (z + 1.32 * r, r),
            (z + 1.66 * r, 0.56 * r),
            (z + 1.88 * r, 0.56 * r),
        ],
        clay,
    )
    lathe(
        x,
        y,
        [(z + 1.64 * r, 0.76 * r), (z + 1.93 * r, 0.61 * r), (z + 2 * r, 0.33 * r)],
        silk if seal else reed,
    )
    lathe(x, y, [(z + 1.71 * r, 0.74 * r), (z + 1.79 * r, 0.72 * r)], reed)


def cup(x, y, z, r):
    lathe(
        x,
        y,
        [
            (z, 0.55 * r),
            (z + 0.14 * r, 0.59 * r),
            (z + 0.38 * r, 0.88 * r),
            (z + 0.78 * r, r),
            (z + 0.78 * r, 0.919 * r),
            (z + 0.52 * r, 0.77 * r),
            (z + 0.18 * r, 0.503 * r),
        ],
        porcelain,
        16,
    )
    lathe(x, y, [(z + 0.66 * r, 0.982 * r), (z + 0.723 * r, 0.996 * r)], blue, 16)


# Each facade has local u to the visitor's right and v into the room.
def house(label, x, y, w, d, levels, side=0, shop="", detail=True, base=1.5):
    def p(u, v, h):
        return (x + v * side, y - u * side, base + h) if side else (x + u, y + v, base + h)

    def block(u, v, h, a, b, t, m, e=0):
        box(*p(u, v, h), *((b, a) if side else (a, b)), t, m, e)

    def bar(a, b, r, m=wood):
        rod(p(*a), p(*b), r, m, 6)

    def line(pts, r, m):
        chain([p(*a) for a in pts], r, m)

    ht = 3.18 * levels + 0.26
    front = -d / 2

    def f(u, v, h):
        return (u, v + front, h)

    def street(u, v, h):
        return p(*f(u, v, h))

    def board(u, v, h, a, b, t, m, e=0):
        block(u, v + front, h, a, b, t, m, e)

    block(0, 0, -0.1, w + 0.24, d + 0.24, 0.35, old)
    if not shop:
        block(0, 0, 0.249, w, d - 0.15, ht - 0.25, lime)
    if shop:
        block(0, d * 0.22, 0.249, w, d * 0.56, 3.05, lime)
        if levels > 1:
            block(0, 0, 3.288, w, d - 0.15, ht - 3.288, lime)
        for a in sides:
            block(a * (w / 2 - 0.087), -d * 0.28, 0.25, 0.175, d * 0.44, 3.16, lime)
        block(0, 0, 3.146, w + 0.32, d + 0.28, 0.18, pine)
    elif detail:
        for a in sides:
            block(a * w / 2, 0.05, 0.27, 0.12, d, 0.315, old)
            block(a * w / 2, 0.05, 1.99, 0.128, d, 0.065, cedar)
            for j in (-1, 0, 1):
                block(a * w / 2, j * d * 0.46, 0.28, 0.19, 0.168, ht - 0.29, pine)
            # Deep, narrow apertures on the gable ends.
            for j in range(levels):
                for k in sides:
                    block(a * (w / 2 + 0.04), k * d * 0.237, 1.56 + 3.18 * j, 0.1, d * 0.26, 0.912, pine)
                    block(
                        a * (w / 2 + 0.1),
                        k * d * 0.237,
                        1.66 + 3.18 * j,
                        0.049,
                        d * 0.224,
                        0.692,
                        pick(windows[:3]),
                    )
                    for i in (-1, 0, 1):
                        block(
                            a * (w / 2 + 0.14),
                            k * d * 0.237 + i * 0.29,
                            1.59 + 3.18 * j,
                            0.046,
                            0.042,
                            0.855,
                            pine,
                        )
    for j in range(levels):
        z = 0.25 + 3.18 * j
        board(0, -0.008, z + 2.744, w + 0.251, 0.259, 0.275, pine)
        for a in range(4):
            board((a / 3 - 0.5) * w, -0.061, z, 0.163, 0.165, 3.12, wood)
        if j and detail:
            block(0, -0.15, z - 0.167, w + 0.53, d + 0.762, 0.159, pine)
            board(0, -0.36, z - 0.08, w + 0.55, 0.494, 0.087, tile3)
        if j == 0 and shop:
            continue
        for i in (-1, 0, 1):
            u, ww = i * w / 3, w * 0.269
            glow = pick(windows if j else windows[:3])
            if i == 0 and not j:
                ww = min(ww, 1.794)
                board(u, -0.067, z, ww, 0.158, 2.429, wood)
                for k in (-1, 0, 1):
                    board(u + k * ww * 0.472, -0.166, z, 0.069, 0.081, 2.437, pine)
                for k in (0.064, 0.875, 2.148, 2.41):
                    board(u, -0.166, z + k, ww, 0.076, 0.058, cedar)
                board(u, -0.199, 0.017, ww + 0.34, 0.464, 0.122, stone, 0.018)
                continue
            board(u, 0.027, z + 0.689, ww + 0.15, 0.199, 1.75, pine)
            board(u, -0.079, z + 0.798, ww, 0.046, 1.517, glow)
            for k in range(-3, 4) if detail else (-1, 1):
                board(u + k * ww * 0.125, -0.119, z + 0.74, 0.046 if k else 0.07, 0.058, 1.632, wood)
            for k in (0.778, 1.92, 2.283) if detail else (2.273,):
                board(u, -0.116, z + k, ww, 0.061, 0.051, wood)
            board(u, -0.168, z + 0.632, ww + 0.266, 0.373, 0.095, cedar)
    if detail and levels > 1:
        board(0, -0.44, 3.317, w + 0.33, 0.877, 0.124, wood)
        board(0, -0.825, 4.21, w + 0.38, 0.105, 0.106, cedar)
        for i in range(24):
            board((i / 23 - 0.5) * w, -0.825, 3.403, 0.056, 0.058, 0.831, wood)
        for a in sides:
            board(a * w / 2, -0.449, 4.213, 0.09, 0.753, 0.083, cedar)
            bar(f(a * w / 2, 0, 2.632), f(a * w / 2, -0.795, 3.317), 0.094)
    if detail:
        for a in sides:
            for j in range(levels):
                z = 0.26 + 3.18 * j
                block(a * w / 2, 0, z + 2.76, 0.29, d + 0.91, 0.164, wood)
        if not shop:
            u = pick(sides) * w * 0.184
            lamp(*street(u, -0.568, 2.332), 0.22, 23, base + 3.034)
            board(u, -0.354, 3.016, 0.091, 0.793, 0.092, cedar)
    finish(label + " · 粉墙与格扇", (x, y, base))

    # Gable, layered swept eaves, ridge-end kicks and rounded cover tiles.
    W, D = w / 2 + 0.48, d / 2 + 0.882
    rise = min(2.34, d * 0.231)

    def pt(a, u, t, extra=0):
        return (
            u,
            a * D * (1 - t),
            ht + rise * (0.66 * t + 0.34 * t * t + 0.113 * (u / W) ** 8 * (1 - t)) + extra,
        )

    for a in sides:
        pieces = 4 if detail else 2
        sections = 10 if detail else 4
        for i in range(pieces):
            t, t1 = i / pieces, (i + 1) / pieces
            loft(
                [
                    [
                        p(*pt(a, W * (2 * j / sections - 1), v, e))
                        for v, e in ((t, -0.165), (t1, -0.165), (t1, 0), (t, 0))
                    ]
                    for j in range(sections + 1)
                ][::-a],
                tile,
            )
        line([pt(a, W * (2 * j / sections - 1), 0, -0.072) for j in range(sections + 1)], 0.076, tile3)
        for k in sides:
            line([pt(a, k * W, j / pieces, 0.053) for j in range(pieces + 1)], 0.089, tile2)
        if detail:
            n = round(2 * W / 0.238)
            for j in range(1, n):
                u = W * (2 * j / n - 1)
                line([pt(a, u, t, 0.008) for t in (0, 0.33, 0.69, 1)], 0.066, pick((tile, tile, tile2)))
                bar(pt(a, u, -0.009, -0.009), pt(a, u, 0.025, -0.009), 0.078, tile3 if j % 4 == 0 else tile2)
                if j % 2 == 1:
                    bar(pt(a, u, 0, -0.187), pt(a, u, 0.477, -0.194), 0.073, cedar)
            for j in range(4):
                u = (j / 3 - 0.5) * w
                block(u, a * (d / 2 + 0.272), ht - 0.33, 0.136, 1.269, 0.138, cedar)
                bar((u, a * d / 2, ht - 0.911), (u, a * (d / 2 + 0.721), ht - 0.281), 0.081)
    # Solid infill under the ridge; some party walls rise above the tiles.
    loft(
        [
            [p(u, v, h) for v, h in ((-d / 2, ht - 0.32), (d / 2, ht - 0.32), (0, ht + rise - 0.154))]
            for u in (-w / 2, w / 2)
        ],
        lime,
    )
    bar((-W, 0, ht + rise), (W, 0, ht + rise), 0.146, tile2)
    for a in sides:
        bar((a * (W - 0.14), 0, ht + rise), (a * (W + 0.17), 0, ht + rise + 0.212), 0.119, tile3)
        if detail and (shop == "茶" or label in ("磨坊", "临水民居")):
            for j in (-2, -1, 0, 1, 2):
                z = ht + rise + 0.426 - abs(j) * rise * 0.338
                block(a * w / 2, j * d / 5, ht - 0.411, 0.213, d / 5 + 0.006, z - ht + 0.411, lime)
                block(a * w / 2, j * d / 5, z, 0.385, d / 5 + 0.164, 0.138, tile2)
    finish(label + " · 覆瓦与山墙", (x, y, base))
    if not shop:
        return

    textile = {"竹": jade, "茶": blue, "酒": red}[shop]
    for i in range(4):
        u = (i / 3 - 0.5) * w
        for v in (-1.06, 0.068):
            bar(f(u, v, 0.061), f(u, v, 3.263), 0.104, pine)
            board(u, v, 0.019, 0.291, 0.31, 0.351, stone, 0.036)
            board(u, v, 2.61, 0.251, 0.247, 0.166, cedar, 0.026)
        for a in sides:
            if i == 0 and a < 0 or i == 3 and a > 0:
                continue
            bar(f(u, -1.06, 2.46), f(u + a * 0.457, -1.06, 2.914), 0.068, cedar)
        bar(f(u, -1.06, 2.47), f(u, -1.65, 2.886), 0.066, cedar)
    board(0, -1.06, 2.788, w + 0.41, 0.194, 0.174, wood)
    board(0, -1.08, 2.934, w + 0.445, 0.253, 0.069, cedar)
    for i in range(34):
        u = (i / 33 - 0.5) * (w + 0.55)
        bar(f(u, 0.04, 3.305), f(u, -1.791, 2.94), 0.089, tile2)
        bar(f(u, -1.79, 2.941), f(u, -1.862, 2.926), 0.086, tile3)
    loft(
        [
            [street(u, v, h) for v, h in ((-1.8, 2.84), (0.025, 3.22), (0.025, 3.309), (-1.8, 2.939))]
            for u in (-w / 2 - 0.35, w / 2 + 0.35)
        ],
        tile,
    )
    for i in range(9):
        u = (i % 3 - 1) * w / 3 + (i // 3 - 1) * w * 0.092
        h = 0.349 + 0.082 * cos(i * 1.2)
        board(u, -1.69, 2.882 - h, w * 0.088, 0.031, h, textile)
        board(u, -1.715, 2.927 - h, w * 0.087, 0.015, 0.022, reed)
    for a in sides:
        lamp(*street(a * w * 0.336, -1.49, 2.085), 0.259 if shop != "茶" else 0.217, 26, base + 2.936)
        for i in range(3):
            board(
                a * (w / 2 - 0.29) - a * i * 0.223, 0.06, 0.23, 0.212, 0.139, 2.414, cedar if i % 2 else wood
            )
        board(a * w * 0.312, 0.275, 0.239, 1.751, 0.648, 0.737, wood)
        board(a * w * 0.312, 0.262, 0.917, 1.892, 0.831, 0.112, cedar, 0.019)
        board(a * w * 0.285, 2.31, 0.459, 1.886, 0.182, 2.291, pine)
        for j in range(3):
            board(a * w * 0.285, 2.121, 0.524 + j * 0.708, 1.939, 0.442, 0.079, cedar)
            for k in (-1, 0, 1):
                pos = street(a * w * 0.285 + k * 0.52, 2.104, 0.605 + j * 0.708)
                if shop == "竹":
                    if (a + j + 2 * k) % 4 == 1:
                        jar(*pos, 0.169, False)
                    elif (k - j) % 4 != 1:
                        basket(*pos, 0.19 + 0.037 * cos(3 * j + k))
                else:
                    jar(*pos, 0.223, shop == "酒")
    board(0, -0.186, 0.008, 1.836, 1.061, 0.13, stone, 0.015)
    board(0, -0.125, 0.138, 1.826, 0.536, 0.12, pale, 0.016)
    board(0, 2.636, 1.41, 1.404, 0.253, 1.327, windows[2])
    for j in range(-3, 4):
        board(j * 0.17, 2.482, 1.412, 0.045, 0.059, 1.33, pine)
    for j in range(3):
        if shop == "竹":
            basket(*street(w * 0.3 + (j - 1) * 0.537, 0.156, 1.029), 0.233)
            for k in range(4):
                u = -w * 0.352 + j * 0.182 + k * 0.046
                bar(
                    f(u, 0.16, 1.035),
                    f(u + (k - 2) * 0.082, 0.19, 1.72 + 0.2 * cos(j * 1.4 + k)),
                    0.021,
                    reed,
                )
        if shop == "酒":
            for a in sides:
                jar(*street(w * 0.304 * a + (j - 1) * 0.537, 0.165, 1.029), 0.208)
        if shop == "茶":
            for a in sides:
                cup(*street(w * 0.304 * a + (j - 1) * 0.337, 0.13, 1.029), 0.116)
    for a in sides:
        u = a * w * 0.345
        if shop == "竹":
            for i in range(2):
                basket(*street(u + i * 0.54, -0.727, 0.021), 0.268)
            for i in range(5):
                v = -i * 0.113 + 0.22
                bar(
                    f(a * (w / 2 - 0.41), v, 0.249),
                    f(a * (w / 2 - 0.138), v, 2.46 - 0.427 * (i % 2)),
                    0.049,
                    reed,
                )
        elif shop == "酒":
            for i in (-1, 1):
                jar(*street(u + i * 0.379, -0.893, 0.026), 0.346)
        else:
            board(u, -0.633, 0.648, 1.04, 0.846, 0.116, cedar)
            for i in sides:
                for j in sides:
                    board(u + i * 0.398, -0.633 + j * 0.337, 0.028, 0.076, 0.087, 0.635, wood)
                cup(*street(u + i * 0.26, -0.55, 0.766), 0.085)
            jar(*street(u, -0.766, 0.766), 0.126, False)
    # Shop sign, single hand-built gilt glyph rather than an external texture or font.
    board(-w * 0.46, -1.538, 1.64, 0.582, 0.117, 1.012, pine, 0.032)
    board(-w * 0.46, -1.607, 1.686, 0.508, 0.018, 0.916, gold)
    board(-w * 0.46, -1.621, 1.713, 0.464, 0.021, 0.86, textile)
    bar(f(-w * 0.46, -1.538, 2.48), f(-w * 0.46, -1.538, 3), 0.024, gold)
    strokes = {
        "竹": ["30 22 04", "22 42", "33 39", "70 62 54", "62 92", "73 79 69"],
        "茶": ["12 82", "30 33", "60 63", "54 26 06", "54 76 96", "27 77", "55 59 49", "38 19", "78 89"],
        "酒": ["11 22", "04 15", "27 09", "31 91", "51 55 46", "71 75 85", "33 39 99 93 33", "47 87"],
    }[shop]
    for coords in strokes:
        pts = [(int(v[0]), int(v[1])) for v in coords.split()]
        if len(pts) > 1 and pts[0] != pts[1]:
            line(
                [f(-w * 0.46 + (i - 4.5) * 0.047, -1.646, 2.13 + (5 - j) * 0.059) for i, j in pts],
                0.015,
                foil,
            )
    light(street(0, 1.39, 2.54), 183, 1.32, (1, 0.446, 0.147), street(0, -0.38, 0.651), label + "堂灯")
    light(street(-1.56, -2.66, 2.863), 98, 1.58, (1, 0.58, 0.256), street(-1.52, 0.836, 1.31), label + "檐灯")
    finish(label + " · 可卸排门、檐廊与柜台", (x, y, base))


group("06 · 拱桥两岸")
house("竹器铺", -15, -12, 8, 7, 2, -1, "竹")
house("酒坊", -15.45, -21.49, 8.25, 6, 1, -1, "酒")
house("桥东茶栈", 14.85, -10.71, 8, 7, 1, 1, "茶")
for args in [
    ("磨坊", -13.81, 10.74, 7, 6.19, 1, -1),
    ("双层花窗", -11.77, 19.01, 7.05, 6.27, 2, -1),
    ("染坊", -10.83, 27.7, 7.95, 6.39, 1, -1),
    ("民房", -22.27, 14.08, 7.5, 7.69, 2, 0),
    ("临水民居", 10.98, -20.48, 8.51, 6.87, 2, 1),
    ("河口小楼", 9.18, -30, 8.14, 5.23, 2, 1),
    ("上溪", 10.78, 31.23, 8.19, 6.42, 2, 0),
    ("北面厢房", 20.98, 32.41, 9.56, 6.18, 1, 0),
    ("西南厢房", -15.23, -31.64, 9.77, 6.34, 2, -1),
]:
    house(*args)

# Warmth is local: lattice light, recessed roof pockets and the shaded south stair.
group("07 · 灯楼飞檐与明间")


def flying(x, y, z, w, d, h, turned=False):
    def point(a, b, t):
        u = a * (w / 2 - t * min(0.38 * w, 0.46 * d))
        v = b * (d / 2 * (1 - t) + 0.018 * t)
        level = z + h * (0.49 * t + 0.51 * t * t + 0.24 * (a * b) ** 4 * (1 - t) ** 2)
        return (x - v, y + u, level) if turned else (x + u, y + v, level)

    for k in range(4):
        along = k % 2 == 0
        sign = (1, -1, -1, 1)[k]

        def roofpt(t, u, e):
            a, b, c = point(u, sign, t) if along else point(sign, u, t)
            return a, b, c + e

        n = round((w if along else d) / 0.279)
        for i in range(1, n):
            u = 2 * i / n - 1
            for t, v, e, r, m in [(0, 0.29, -0.206, 0.065, red), (0.066, 0.47, -0.319, 0.067, wood)]:
                rod(roofpt(t, u, e), roofpt(v, u, e), r, m, 6)
            rod(roofpt(-0.008, u, -0.058), roofpt(0.023, u, -0.046), 0.073, tile3)
        for t, offset, m in ((0.062, -0.299, gold), (0.154, -0.458, jade)):
            chain([roofpt(t, j / 8, offset) for j in range(-8, 9)], 0.074, m)
        chain([roofpt(i / 6, -1, -0.246) for i in range(5)], 0.165, wood)
        tip = roofpt(0.009, -1, 0.057)
        rod(tip, roofpt(-0.058, -1, 0.429), 0.098, gold, 8, 0.054)
        lamp(*roofpt(0.037, -1, -0.94), 0.214, 0, tip[2])
    for a in sides:
        for b in sides:
            p1, p2, _ = point(0.63 * a, 0.63 * b, 0)
            for j in range(3):
                box(p1, p2, z - 0.84 + 0.173 * j, 0.35 + 0.37 * j, 0.247, 0.148, red if j == 1 else jade)
                box(p1, p2, z - 0.771 + 0.173 * j, 0.239, 0.39 + 0.37 * j, 0.151, cedar)
    for a in sides:
        light(
            (x, y + a * 0.27 * (w if turned else d), z - 1.19),
            154,
            2.1,
            (1, 0.36, 0.108),
            (x, y + a * (w if turned else d) / 2, z),
            "檐里暖返",
        )


flying(19, 18, 20, 10.3, 9.05, 2.18)
flying(19, 18, 22.63, 7.6, 6.7, 1.92)
for a in sides:
    x = 19 + a * 2.78
    for b in sides:
        y = 18 + b * 2.78
        lathe(x, y, [(8.71, 0.269), (19.3, 0.269)], red, 16)
        for h in (8.83, 9.06, 11.98, 12.24, 17.92, 18.24, 18.59):
            lathe(x, y, [(h, 0.286), (h + 0.079, 0.286)], gold, 16)
        for j in range(3):
            for u, v in ((-a, 0), (0, -b)):
                p = 1.09 + j * 0.31
                chain(
                    [
                        (x, y, 17.62 + j * 0.366),
                        (x + u * 0.496, y + v * 0.496, 18.58 + j * 0.23),
                        (x + u * p, y + v * p, 19.26),
                    ],
                    0.093 - j * 0.016,
                    jade if j == 1 else gold,
                )
        for h in (8.98, 18.94):
            box(19, y, h, 5.54, 0.339, 0.23, jade)
            box(x, 18, h, 0.349, 5.54, 0.228, jade)
            box(19, y, h + 0.225, 5.63, 0.367, 0.059, foil)
    # Roof pocket around the central aperture. No backing, front plane or fake water image.
    for i in range(13):
        box(19 + (i - 6) * 0.375, 18 + a * 2.8, 9.13, 0.076, 0.242, 0.64, red)
    box(19, 18 + a * 2.8, 9.699, 5.61, 0.342, 0.134, cedar)
    x = 19 + a * 5.49
    flying(x, 18, 12.79, 9.2, 5.95, 2.14, True)
    for b in sides:
        y = 18 + b * 2.02
        for i in range(5):
            u = x + (i - 2) * 0.681
            box(u, y, 8.684, 0.674, 0.113, 2.76, wood)
            box(u, y + 0.08 * b, 9.21, 0.541, 0.06, 1.973, windows[2 if (i + a) % 3 else 1])
            box(u, y + 0.122 * b, 9.18, 0.046, 0.063, 2.03, pine)
            for h in (9.43, 10.82, 10.98):
                box(u, y + 0.122 * b, h, 0.565, 0.063, 0.046, pine)
        for i in range(6):
            u = x + (i - 2.5) * 0.641
            box(u, 18 + b * 3.169, 11.926, 0.636, 0.296, 0.295, jade)
            rod((u, 18 + b * 3.02, 12.04), (u, 18 + b * 3.35, 12.04), 0.099, gold)
        for h in (8.125, 8.341, 11.754):
            box(x, 18 + b * 3.221, h, 4.43, 0.406, 0.099, red)
        for i in range(5):
            box(x + (i - 2) * 0.847, 18 + b * 3.17, 7.569, 0.76, 0.14, 0.466, windows[1])
        light((x, 18 + b * 2.79, 10.644), 114, 0.773)
    # Side walls recessed behind an open balcony.
    for sign in sides:
        box(x + sign * 1.676, 18, 8.675, 0.105, 4.018, 2.76, wood)
        for i in range(5):
            y = 18 + (i - 2) * 0.788
            box(x + sign * 1.742, y, 9.24, 0.075, 0.598, 1.891, windows[1 if i % 3 else 2])
            box(x + sign * 1.789, y, 9.22, 0.066, 0.048, 1.932, pine)
    light((19 + a * 1.524, 17.34, 14.995), 465, 1.056, (1, 0.419, 0.123), name="照菱心")
    light((19 + a * 4.64, 14.16, 7.063), 204, 1.178)
    light((19 + a * 1.53, 15.952, 17.44), 173, 0.925)
    for j in (0, 2, 4):
        lamp(19 + a * 2.16, 5.1 + j * 1.45, 2.78 + 0.75 * j, 0.199, 15)
    for j in range(3):
        x = 19 + a * (3.813 + 2.148 * j)
        lamp(x, 11.08, 5.67, 0.224, 24)
    # Split-face masonry returns on the platform, below rather than over the stair.
    for i in range(7):
        for j in range(8):
            box(
                19 + a * (2.595 + 0.836 * j),
                10.991,
                1.507 + i * 0.411,
                0.821,
                0.114,
                0.395,
                pick(blocks),
                0.019,
            )
        for j in range(13):
            box(19 + a * 8.899, 11.56 + j * 1.07, 1.507 + i * 0.411, 0.125, 1.055, 0.395, pick(blocks), 0.016)
light((19, 18, 7.164), 303, 1.14)
finish("平安灯楼 · 翼廊槛窗、梁枋与飞椽", (19, 18, 4.5))
for a in sides:
    for b in sides:
        for j in range(1, 6):
            t = j / 6
            rod(
                (19 + a * 1.1 * t, 17.61, 14.9 + b * 1.32 * (1 - t)),
                (19 + a * 1.927 * t, 17.61, 14.9 + b * 2.31 * (1 - t)),
                0.021,
                gold,
                6,
            )
for j in (-1, 0, 1):
    x, z = 19 + j * 0.211, 11.09 + abs(j) * 0.38
    lathe(x, 18, [(z - 0.123, 0.116), (z, 0.114), (z + 0.182, 0.081)], gold)
    lathe(x, 18, [(z - 0.671, 0.086), (z - 0.116, 0.043)], red)
finish("主灯 · 十字骨和下穗", (19, 18, 14.9))


group("08 · 西院留灯")
# The original tree was a single blocking mesh welded into the court assembly. Keep the steps intact.
import bmesh

bpy.context.view_layer.update()
court = O["前院 · 桂树与四级踏步"]
bm = bmesh.new()
bm.from_mesh(court.data)
cut = []
for v in bm.verts:
    x, y, z = court.matrix_world @ v.co
    if -15.8 < x < -12.256 and 1.86 < y < 4.95:
        cut.append(v)
bmesh.ops.delete(bm, geom=cut, context="VERTS")
bm.to_mesh(court.data)
bm.free()
for a in sides:
    y = a * 1.4
    for z, w, h, m in (
        (1.84, 0.392, 0.129, rock),
        (1.966, 0.375, 0.046, foil),
        (3.929, 0.362, 0.072, gold),
        (4.111, 0.407, 0.096, cedar),
    ):
        box(-11.8, y, z, w, w, h, m, 0.016)
    rod((-11.78, y, 3.662), (-11.78, y - a * 0.648, 4.254), 0.083, cedar)
    rod((-11.76, y, 3.909), (-11.75, y - a * 0.763, 4.23), 0.046, gold)
    box(-11.8, y, 4.335, 1.181, 0.197, 0.146, cedar)
    for j in range(5):
        box(-11.802, a * (1.993 + 0.685 * j), 1.498, 0.34, 0.676, 0.311, rock, 0.018)
        for k in range(4):
            v = a * (1.627 + 0.177 * (4 * j + k))
            rod((-12.06, v, 3.226), (-11.8, v, 3.371), 0.075, tile2)
            rod((-11.8, v, 3.371), (-11.541, v, 3.226), 0.075, tile2)
    rod((-11.8, 1.43 * a, 3.364), (-11.8, 5.141 * a, 3.364), 0.074, tile3)
    box(-11.616, y, 2.073, 0.029, 0.224, 1.46, silk)
    for j in range(5):
        z = 2.242 + 0.274 * j
        chain(
            [(-11.588, y + 0.075 * sin(i * pi / 2), z + 0.094 * cos(i * pi / 2)) for i in range(5)],
            0.011,
            foil,
        )
    for x, z, h in [(-11.33, 3.79, 0.21), (-16.28, 4.61, 0.223)]:
        Y = a * (1.4 if x > -12 else 1.34)
        lathe(x, Y, [(z - 0.242, 0.119), (z - 0.211, 0.144)], gold)
        lathe(x, Y, [(z - 0.539, 0.045), (z - 0.271, 0.017)], silk)
        for j in range(12):
            u = j * pi / 6
            chain(
                [
                    (x + h * cos(u) * cos(t), Y + h * sin(u) * cos(t), z + 1.22 * h * sin(t))
                    for t in (-1.09, -0.57, 0, 0.57, 1.09)
                ],
                0.006,
                silk,
                4,
            )
        light((x + 0.1, Y, z - 0.346), 22, 0.316)
    for j in range(4):
        x = -12.266 - 0.949 * j
        for i in range(4):
            box(x, a * (1.995 + i * 0.738), 1.493, 0.927, 0.714, 0.03, pick(blocks), 0.009)
    if a < 0:
        for i in range(3):
            box(-12.085 - 0.466 * i, 0, 1.491, 0.46, 3.068, 0.027, rock, 0.008)
    box(-16.425, a * 1.094, 2.248, 0.062, 0.208, 2.121, red)
    for j in range(5):
        y = a * (1.894 + 0.539 * j)
        for z in (3.277, 4.273):
            box(-16.47, y, z, 0.065, 0.49, 0.042, cedar)
    box(-16.466, 3.01 * a, 3.014, 0.428, 2.629, 0.097, cedar, 0.015)
    box(-16.46, 3.01 * a, 4.529, 0.412, 2.641, 0.096, wood, 0.015)
    for y in (1.113, 4.785):
        rod((-16.46, a * y, 4.716), (-15.82, a * y, 5.38), 0.079, wood)
        box(-16.16, a * y, 5.32, 0.967, 0.176, 0.149, cedar)
    for x in (-16.86, -18.29, -20.44, -22.88, -24.16):
        box(x, 0, 5.219, 0.153, 9.81, 0.207, wood)
        box(x, 4.735 * a, 2.106, 0.181, 0.206, 3.32, pine)
    finish("门罩及窗棂 " + str(a))
    # Open door trim follows each existing local pivot as an editable child.
    panel = O["门扇 " + str(a)]
    for y in (0.12, 0.89):
        box(-0.053, -a * y, 0.106, 0.046, 0.058, 2.211, cedar, 0.009)
    for z in (0.141, 0.78, 1.958, 2.271):
        box(-0.061, -a * 0.499, z, 0.055, 0.869, 0.066, cedar, 0.007)
    for y in (0.26, 0.743):
        box(-0.067, -a * y, 0.768, 0.036, 0.032, 1.215, wood)
    rod((-0.063, -a * 0.835, 1.21), (-0.112, -a * 0.835, 1.21), 0.079, gold, 12)
    chain(
        [(-0.121, -a * 0.831 + 0.059 * cos(i * pi / 8), 1.157 + 0.081 * sin(i * pi / 8)) for i in range(17)],
        0.012,
        foil,
    )
    finish("门扇背面 " + str(a)).parent = panel
for i in range(15):
    y = (i - 7) * 0.241
    rod((-15.593, y, 5.392), (-17.28, y, 5.655), 0.079, cedar)
    rod((-11.054, y, 4.414), (-11.813, y, 4.956), 0.063, cedar)
for a in sides:
    box(-16.435, a * 3.155, 2.144, 0.31, 3.677, 0.137, old)
    for j in range(3):
        y = a * (2.108 + j * 0.533)
        jar(-16.058, y, 1.527, 0.218, j == 2)
box(-16.415, 0, 4.89, 0.089, 1.651, 0.396, pine, 0.025)
box(-16.45, 0, 4.553, 0.34, 2.68, 0.13, cedar, 0.024)
# Hand-set horizontal 平安.
for offset, strokes in [
    (0.241, ["18 88", "27 44", "77 65", "14 94", "58 51"]),
    (-0.222, ["59 47", "17 87 86", "15 95", "56 34 72 91", "75 63 31 11"]),
]:
    for stroke in strokes:
        chain(
            [(-16.346, offset - (int(v[0]) - 5) * 0.036, 4.866 + int(v[1]) * 0.04) for v in stroke.split()],
            0.017,
            foil,
        )
for i in range(7):
    box(-14.564 - 0.311 * i, 0, 2.093, 0.303, 3.009, 0.012, pick((rock, stone)), 0.004)
finish("门匾、瓦垄与花缸", (-16.6, 0, 2.1))
# A seating still life on the original 78 cm high table. The empty east chair stays on axis.
tx, ty, tz = -20.2, 1.32, 2.88
lathe(tx, ty, [(2.834, 0.892), (2.859, 0.892), (2.883, 0.873)], cedar, 36)
for j in range(4):
    a, b = round(cos(j * pi / 2)), round(sin(j * pi / 2))
    x, y = tx + 0.64 * a, ty + 0.64 * b
    for u in (0.141, 0.163):
        rod(
            (x + 0.143 * a - u * b, y + 0.143 * b + u * a, tz + 0.011),
            (x - 0.124 * a - u * b, y - 0.124 * b + u * a, tz + 0.011),
            0.009,
            cedar,
            6,
            0.005,
        )
    cup(tx + 0.554 * a - 0.269 * b, ty + 0.554 * b + 0.269 * a, tz, 0.068)
    for u in (-0.165, 0.165):
        box(
            tx + 1.22 * a + 0.194 * a - u * b,
            ty + 1.22 * b + 0.194 * b + u * a,
            2.553,
            0.043,
            0.043,
            0.392,
            cedar,
        )
for j in range(13):
    u = j * 2 * pi / 13
    x, y = tx + 0.196 * cos(u), ty + 0.196 * sin(u)
    lathe(x, y, [(tz + 0.081, 0.038), (tz + 0.124, 0.053), (tz + 0.16, 0.014)], lime, 8)
    rod(
        (x - 0.038 * cos(u), y - 0.038 * sin(u), tz + 0.144),
        (x + 0.038 * cos(u), y + 0.038 * sin(u), tz + 0.144),
        0.014,
        porcelain,
    )
for j in range(5):
    u = j * 2 * pi / 5
    lathe(
        tx + 0.074 * cos(u),
        ty + 0.074 * sin(u),
        [(tz + 0.081, 0.035), (tz + 0.134, 0.042), (tz + 0.167, 0.016)],
        paper if j == 1 else red,
    )
for j in range(6):
    box(-18.943 - 0.611 * j, -2.231, 2.141, 0.065, 0.091, 2.928, cedar)
box(-19.049, -2.21, 2.921, 4.677, 0.131, 0.097, wood)
box(-19.049, -2.21, 4.509, 4.677, 0.131, 0.117, wood)
for a in sides:
    box(-16.785, a * 1.091, 2.111, 0.122, 0.166, 2.876, pine)
    box(-16.78, a * 2.944, 4.54, 0.224, 2.486, 0.136, cedar)
# Inside ribs and collars on the large dining lamp.
for j in range(16):
    u = j * pi / 8
    chain(
        [
            (tx + 0.393 * cos(u) * cos(t), ty + 0.393 * sin(u) * cos(t), 4.51 + 0.482 * sin(t))
            for t in (-1.15, -0.66, 0, 0.66, 1.15)
        ],
        0.012,
        silk,
        4,
    )
lathe(tx, ty, [(4.019, 0.166), (4.092, 0.216)], gold)
lathe(tx, ty, [(3.866, 0.05), (4.036, 0.029)], red)
finish("灶壁、堂灯、团圆盘和四副箸", (tx, ty, tz))
light((-18.384, 0.266, 3.846), 216, 0.62, (1, 0.446, 0.143), name="门内常明")
light((tx, ty, 3.915), 92, 0.369, (1, 0.56, 0.242), name="桌上暖返")
light((-21.913, -0.471, 4.749), 176, 2.166, (1, 0.598, 0.274), (-17, 0.68, 3.36), "堂内漫射")
light((-14.563, 1.33, 4.6), 62, 1.116, (1, 0.471, 0.167), (-15.51, 0.736, 2.517), "门台暖返")
light((-14.062, -0.422, 4.692), 153, 1.664, (0.277, 0.476, 1), (-11.26, 0, 2.768), "院内冷返")


group("09 · 两岸常绿")


def cloud(x, y, z, r, m, n=7):
    spin = rand(0, pi)

    def ring(level, rad):
        return [
            (
                x + r * rad * rand(0.77, 1.23) * cos(spin + 2 * pi * i / n),
                y + r * rad * rand(0.75, 1.15) * sin(spin + 2 * pi * i / n),
                z + r * (level + rand(-0.087, 0.087)),
            )
            for i in range(n)
        ]

    loft([ring(-0.44, 0.42), ring(-0.126, 1), ring(0.295, 0.756), ring(0.552, 0.245)], m)


def tree(x, y, h, close=False, z=1.519):
    angle = rand(-pi, pi)
    mid = (x + 0.046 * h * cos(angle), y + 0.042 * h * sin(angle), z + h * 0.361)
    rod((x, y, z - 0.129), mid, 0.058 * h, bark, 9, 0.043 * h)
    if close:
        for j in range(7):
            u, v = 0.11 * h * cos(j * 2.37), 0.1 * h * sin(j * 2.37)
            rod((x + u, y + v, z), (x, y, z + 0.13 * h), 0.019 * h, bark, 5, 0.045 * h)
    for i in range(9 if close else 6):
        u = angle + i * 2.408
        d = (0.31 - 0.022 * i) * h
        knee = (mid[0] + d * cos(u) * 0.462, mid[1] + d * sin(u) * 0.462, z + h * (0.398 + 0.04 * i))
        end = (mid[0] + d * cos(u + 0.244), mid[1] + d * sin(u + 0.244), z + h * (0.555 + 0.047 * i))
        rod(mid, knee, h * (0.029 - i * 0.001), bark, 7, h * 0.021)
        rod(knee, end, h * 0.022, bark, 6, 0.011 * h)
        cloud(*end, h * 0.153, leaf2)
        for j in range(5 if close else 2):
            t = u + 1.419 * j
            r = h * rand(0.065, 0.131)
            a, b, c = end[0] + r * cos(t), end[1] + r * sin(t), end[2] + rand(0.11, 0.87) * r
            if close:
                rod(knee, (a, b, c), h * 0.012, bark, 5, h * 0.003)
            cloud(a, b, c, r * 1.157, pick((leaf, leaf2, leaf)))
            if close:
                for k in range(12):
                    q = t + k * 2.76
                    xx, yy, zz = (
                        a + r * rand(0.3, 1.142) * cos(q),
                        b + r * rand(0.5, 1.086) * sin(q),
                        c + r * rand(0.04, 0.65),
                    )
                    e, g = r * rand(0.114, 0.276), r * rand(0.049, 0.133)
                    verts.extend(
                        [
                            (xx - e * cos(q), yy - e * sin(q), zz),
                            (xx - g * sin(q), yy + g * cos(q), zz + g),
                            (xx + e * cos(q), yy + e * sin(q), zz - g),
                            (xx + g * sin(q), yy - g * cos(q), zz),
                        ]
                    )
                    faces.append(tuple(range(len(verts) - 1, len(verts) - 5, -1)))
                    slots.append(pick((leaf, leaf, leaf3)))
    finish("香樟" if h > 6 else "桂与冬青", (x, y, z))


tree(-14.03, 3.43, 3.71, True, 1.507)
for x, y, h in [
    (-10.688, -5.972, 6.8),
    (-10.437, 6.02, 5.31),
    (10.53, 5.486, 5.13),
    (9.431, -4.559, 4.74),
    (-7.51, 13.08, 6.37),
    (-21, -8, 7.91),
    (-19, 7.45, 6.16),
    (6.52, 27.03, 5.31),
]:
    tree(x, y, h, True)
for x, y, h in [
    (-8.01, 23.446, 5.843),
    (-29, 9.2, 6.827),
    (29.328, 21, 8.152),
    (35, 8, 6.81),
    (-19, -22.61, 5.573),
    (5.12, -25.445, 5.447),
    (17.915, -16.443, 7.53),
    (8.98, 36.91, 8.12),
    (-10.697, -25.55, 4.22),
]:
    tree(x, y, h)
for a in sides:
    for i in range(28):
        y = rand(-32, 33)
        if -8.5 < y < 4.8 or a < 0 and y < -3:
            continue
        x = bank(a, y) + a * 0.519
        for j in range(4):
            cloud(x, y + j * 0.267, 1.67, rand(0.24, 0.504), pick((leaf, leaf2, leaf3)))
finish("河沿矮丛")


group("10 · 高巷与北岭")
for i, args in enumerate(
    [
        (-27, -15, 11, 7, 1),
        (-24, -25, 7, 6, 2),
        (-32, -26, 7, 7, 1),
        (-31, 18, 7, 7, 2),
        (-22, 24, 9, 7, 2),
        (-28, 34, 10, 7, 1),
        (-16, 34, 9, 6, 1),
        (-31, 2, 8, 10, 1),
        (27, -14, 9, 7, 2),
        (29, -22, 10, 6, 1),
        (20, -26, 6, 5, 1),
        (35, 14, 8, 9, 2),
        (32, 28, 9, 6, 2),
        (20, -34, 8, 6, 2),
        (-5.675, -38, 8, 6, 1),
        (-22, -35, 8, 6, 1),
    ]
):
    house("背街 %02d" % i, *args, detail=False)
# Three actual ridgelines, blue atmospheric perspective increases at their foot.
for i, (dist, col, base, amp) in enumerate(
    [
        (76, (0.019, 0.054, 0.118), 8, 15),
        (96, (0.046, 0.105, 0.235), 15, 20),
        (119, (0.081, 0.164, 0.358), 24, 24),
    ]
):
    ridge = mat("远岫 · " + str(i), col, 0.92, glow=1)
    nt = ridge.node_tree
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"], xyz.inputs[0])
    alt = nt.nodes.new("ShaderNodeMapRange")
    alt.inputs["From Min"].default_value = base * 0.6
    alt.inputs["From Max"].default_value = base + amp
    nt.links.new(xyz.outputs[2], alt.inputs[0])
    mist = gradient(nt, alt.outputs[0], [(0, [v * 1.56 for v in col]), (0.82, [v * 0.63 for v in col])])
    nt.links.new(mist, nt.nodes["Principled BSDF"].inputs["Emission Color"])
    N = 438
    heights = [
        base
        + amp
        * (
            0.48
            + 0.303 * sin(t * 0.134 + i * 1.69)
            + 0.192 * cos(t * 0.37 + 0.46 * i)
            + 0.117 * sin(t * 0.852 + i)
            + rand(-0.072, 0.072)
        )
        for t in range(N)
    ]
    field = []
    for j in range(N):
        angle = j * 2 * pi / N
        h = heights[j] * min(1, 1.155 + 0.616 * sin(angle))
        # Keep the low valley open northwards; both the stream and the lamp need the gap.
        x = dist * cos(angle)
        if sin(angle) > 0.73:
            h *= min(1, 0.42 + abs(x - 2) / 27)
        r = dist + 2.77 * cos(j * 0.204 + i * 1.314)
        field.append(
            [
                ((r + offset) * cos(angle), (r + offset) * sin(angle), level)
                for offset, level in [
                    (-9, 0),
                    (-3.98 + rand(-1, 1), h * 0.59),
                    (-1.58 + rand(-1, 1), h * 0.846),
                    (0, h),
                    (4, h * 0.762),
                    (9, 0),
                ]
            ]
        )
    loft(field + [field[0]], ridge)
    finish("重山 · " + str(i))
# Small roofs built up the northern bank. Never camera billboards.
for a in sides:
    for row in range(3):
        for j in range(5):
            x, y = a * (8.35 + j * 7.47 + 0.832 * row), 39.2 + 6.7 * row - 0.27 * j
            h = 1.57 + row * 3.481 + rand(0.3, 2.67)
            w, d = rand(5.47, 6.15), rand(3.99, 4.477)
            box(x, y, -0.3, w + 0.697, d + 0.765, h + 0.3, old)
            house("远村 %s %02d %02d" % (a, row, j), x, y, w, d, pick((1, 1, 2)), detail=False, base=h)
        for j in range(4):
            tree(a * (11.81 + j * 7.579 + 0.937 * row), 37.91 + row * 6.55, rand(4.81, 7.42), z=1.501)
# A dark temple ridge, not a second focal light.
x, y = -15.5, 60
for j in range(3):
    z = 13.13 + j * 2.845
    w = 10.5 - j * 2.149
    if j == 0:
        box(x, y, 0, 7.5, 8.4, z, old)
    box(x, y, z, w * 0.58, w * 0.53, 2.36, pine)
    for k in range(5):
        box(x + (k - 2) * 0.97, y - w * 0.268, z + 0.56, 0.519, 0.114, 0.88, windows[1])
    loft(
        [
            [(x + w * a * r, y + w * b * r, z + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for r, h in ((0.505, 2.038), (0.526, 2.279), (0.287, 2.869), (0.031, 3.828))
        ],
        tile,
    )
    for a in sides:
        for b in sides:
            rod(
                (x + w * a * 0.451, y + w * b * 0.451, z + 2.23),
                (x + w * a * 0.584, y + w * b * 0.584, z + 2.809),
                0.149,
                tile3,
                6,
                0.051,
            )
rod((x, y, z + 3.647), (x, y, z + 5.783), 0.221, tile3, 7, 0.049)
finish("山中寺", (x, y, 0))

star = mat("稀星", (0.469, 0.779, 1), glow=3.1)
for i in range(560):
    u, v = rand(0, 2 * pi), rand(0.138, 1.119)
    x, y, z = 143 * cos(u) * cos(v), 143 * sin(u) * cos(v), 143 * sin(v)
    r = rand(0.032, 0.111)
    lathe(x, y, [(z - r, r * 0.16), (z, r), (z + r, r * 0.16)], star, 4)
finish("冬夜稀星")

# Edge of the set: farm terraces support the northern hamlets, with alleys looking back to the water.
group("11 · 灯下人家")
for a in sides:
    for j in range(3):
        box(a * 23, 43.71 + j * 6.721, 1.49, 36.86, 13.872, 0.32 + j * 3.086, rock)
    for i in range(7):
        x = a * rand(42.6, 44.24)
        y = -31 + i * 10.33
        house("外街", x, y, rand(7.6, 8.4), 6.49, pick((1, 2)), a, detail=False)
        tree(a * 38.49, y + 4.61, rand(5, 8.5))
    for i in range(6):
        x = a * (6.7 + i * 8.2)
        house("桥南", x, -45.17 + rand(-0.6, 0.6), 6.61, 5.6, pick((1, 2)), detail=False)
    for x, y in [
        (17, 25.92),
        (17.98, -5.89),
        (11.61, 8.78),
        (28, 7.2),
        (9.98, -15.42),
        (22.19, -22.56),
        (7.47, 33.23),
        (18.442, 28.117),
        (31.46, -6.588),
        (35.71, -16.841),
        (25.237, 19.762),
    ]:
        if (a < 0 and (y < 0 or x < 12)) or (a > 0 and 10 < x < 28 and 11 < y < 25):
            continue
        light((a * x, y, 3.11), 64, 0.571)
for x, y in [
    (-20.6, -9.78),
    (-18.2, -20.7),
    (-28.54, -4),
    (-8.48, 19.59),
    (-24.62, 9.62),
    (12, 24.5),
    (15.819, -6.7),
    (34.32, -10.25),
    (35, 24.26),
    (26, -30.48),
    (-22, 30.36),
    (-16, 29.41),
    (-22, -28.944),
    (5.927, 35.51),
    (-8.27, 28.27),
]:
    light((x, y, 3.991), 136, 1.468)
for a in sides:
    x = 18.32
    light((x, 2.7 * a, 3.816), 46, 0.36)
    x = 19.192
    light((x, 2.7 * a, 4.587), 48, 0.42)
light((23.07, 0, 5.28), 234, 2.08)
light((-0.42, -0.4, 8.736), 215, 5.516, (0.387, 0.613, 1), (0, 0, 3.1), "桥顶天光")
# Two actual low quay lamps break up the dark strip through the arch.
for a, y in ((-1, 10.611), (1, 12.166), (-1, 23.12), (1, 29.846)):
    x = bank(a, y) + a * 0.193
    box(x, y, 1.5, 0.424, 0.424, 0.194, rock, 0.026)
    lathe(x, y, [(1.684, 0.086), (2.603, 0.069)], pine)
    lamp(x, y, 2.689, 0.198, 35)
    lathe(x, y, [(2.889, 0.258), (3.044, 0.037)], tile2, 6)
finish("上游灯桩")

# A half-finished fish and its papered mate hang above the bamboo counter.
for right in (False, True):
    x, y, z = -11.647, -12 + (2.164 if right else -2.291), 3.509

    def fin(u, v, w):
        return x + v, y + u, z + w

    rings = [
        (-0.546, 0.077),
        (-0.393, 0.219),
        (-0.163, 0.291),
        (0.135, 0.256),
        (0.357, 0.173),
        (0.482, 0.084),
    ]

    def section(u, r):
        return [fin(u, r * 0.717 * cos(t * pi / 8), r * sin(t * pi / 8)) for t in range(16)]

    if right:
        loft([section(u, r) for u, r in rings], paper)
        light((x + 0.322, y, z - 0.14), 9, 0.31)
    for u, r in rings:
        ring = section(u, r + 0.006)
        chain(ring + [ring[0]], 0.011, reed if not right else gold, 5)
    for t in range(0, 16, 2):
        chain([section(u, r + 0.009)[t] for u, r in rings], 0.008, reed if not right else silk, 5)
    for a in sides:
        loft(
            [
                [fin(u, v, w * a) for u, w in ((0.44, 0), (0.814, 0.327), (0.747, 0.044), (0.656, 0))]
                for v in (-0.039, 0.041)
            ],
            silk if right else reed,
        )
        if right:
            rod(fin(-0.321, 0.142 * a, 0.061), fin(-0.321, 0.189 * a, 0.061), 0.093, foil, 12)
            rod(fin(-0.321, 0.184 * a, 0.061), fin(-0.321, 0.201 * a, 0.061), 0.054, pine, 12)
    chain([fin(-0.315, 0, 0.184), fin(-0.031, 0, 0.629), fin(0.287, 0, 0.16)], 0.011, cedar)
    rod(fin(-0.031, 0, 0.629), fin(-0.031, 0, 1.24), 0.008, reed)
    finish("糊纸鱼" if right else "竹篾鱼架", (x, y, z))

# Paper-cut transom, winter plum and small lidded tea caddy beside the family meal.
for a in sides:
    for i in range(5):
        y = a * (0.219 + i * 0.148)
        box(-16.795, y, 4.651, 0.073, 0.038, 0.414, cedar)
    for z in (4.641, 5.029):
        box(-16.795, a * 0.49, z, 0.079, 0.856, 0.045, wood)
    for i in range(4):
        y = a * (1.969 + i * 0.677)
        box(-16.742, y, 4.565, 0.146, 0.081, 0.637, pine)
for y in (-0.875, 0, 0.875):
    box(-24.337, y, 3.134, 0.038, 0.572, 1.37, jade)
    box(-24.306, y, 3.217, 0.034, 0.486, 1.212, lime)
    for z in (3.1, 4.517):
        rod((-24.327, y - 0.346, z), (-24.327, y + 0.346, z), 0.036, wood)
    for j in range(4):
        u = y + rand(-0.154, 0.167)
        rod((-24.282, u, 3.252), (-24.282, u * 0.98, 4.294 + rand(-0.24, 0.082)), 0.014, jade)
        for a in sides:
            rod((-24.28, u, 3.975), (-24.279, u + a * 0.083, 3.841), 0.026, jade, 5, 0.009)
for x, y, z in [(-16.974, 2.317, 3.1), (-20.11, -1.964, 3.044), (-16.104, 3.724, 1.537)]:
    box(x, y, z - 0.092, 0.479, 0.776, 0.1, cedar, 0.012)
    for a in sides:
        box(x, y + 0.338 * a, z - 0.324, 0.397, 0.041, 0.236, wood)
    lathe(
        x,
        y,
        [(z, 0.127), (z + 0.163, 0.183), (z + 0.286, 0.074), (z + 0.38, 0.065), (z + 0.396, 0.09)],
        jade,
        16,
    )
    for j in range(4):
        px, py, pz = x + rand(-0.131, 0.21), y + rand(-0.426, 0.413), z + rand(0.724, 1.278)
        rod((x, y, z + 0.279), (px, py, pz), 0.013, wood, 6, 0.007)
        for k in range(4):
            u, v = rand(-0.091, 0.106), rand(-0.139, 0.118)
            pos = px + u, py + v, pz - 0.074 * k
            frac = 0.074 * k / (pz - z - 0.279)
            rod((px + (x - px) * frac, py + (y - py) * frac, pz - 0.074 * k), pos, 0.007, wood, 5)
            for i in range(5):
                a, b, c = pos[0], pos[1] + 0.023 * cos(i * 2 * pi / 5), pos[2] + 0.023 * sin(i * 2 * pi / 5)
                rod((a - 0.011, b, c), (a + 0.011, b, c), 0.02, lime if j == 3 else silk, 6)
            rod(pos, (pos[0] + 0.028, pos[1], pos[2]), 0.012, foil, 6)
for y in (2.078, 2.579):
    jar(-16.97, y, 3.101, 0.121, False)
finish("冬梅与竹影")
assert not (verts or faces or slots)

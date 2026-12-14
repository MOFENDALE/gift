"""Southern lion • metres, +X downstage, +Y lion left. F90–359 at 30 Hz."""

from math import sin, cos, pi, radians as rad, sqrt

import bpy
from mathutils import Vector as V, Matrix, Euler

X, Y, Z = (V(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
HEAD = V((0.57, 0, 1.165))
JAW = HEAD + V((0.057, 0, -0.193))
FEET = ("F.L", "F.R", "H.L", "H.R")
SIDES = ((1, ".L"), (-1, ".R"))
FIRST, LAST = 90, 359
DOOR = V((-1.25, 5.63, 1.39))
BALL_R = 0.158
BEATS = {
    90: "01  入场 / Approach",
    132: "弯道 / Turn",
    180: "02  发现 / Notice",
    212: "试爪 / Test",
    225: "坐胯 / Coil",
    233: "腾空 / Flight",
    238: "近掌 / Catch L",
    240: "远掌 / Catch R",
    243: "沉肩 / Load",
    245: "后脚齐 / Settle",
    275: "03  门响 / Listen",
    279: "转眼 / Glance",
    286: "回头 / Look back",
    313: "换重 / Transfer",
    337: "抬掌 / Greet",
}


def rot(z):
    return Matrix.Rotation(rad(z), 3, "Z")


def sample(rows, f):
    # 与项目支点稿一致：同向斜率用调和均值，在反向或定住的关键帧停下。
    if f <= rows[0][0]:
        return rows[0][1:]
    if f >= rows[-1][0]:
        return rows[-1][1:]
    i = next(j for j, row in enumerate(rows) if row[0] > f)
    a, b = rows[i - 1 : i + 1]
    dt = b[0] - a[0]
    t = (f - a[0]) / dt

    def slope(k, j):
        if k == 0 or k == len(rows) - 1:
            return 0
        x, y, z = rows[k - 1 : k + 2]
        u = (y[j] - x[j]) / (y[0] - x[0])
        v = (z[j] - y[j]) / (z[0] - y[0])
        return 2 * u * v / (u + v) if u * v > 0 else 0

    return tuple(
        a[j]
        + (b[j] - a[j]) * t * t * (3 - 2 * t)
        + dt * t * (1 - t) * ((1 - t) * slope(i - 1, j) - t * slope(i, j))
        for j in range(1, len(a))
    )


def ball(f):
    (x,) = sample([(90, 1.82), (171, 1.82), (205, 1.856), (238, 1.987), (276, 2.186), (319, 2.249)], f)
    return V((x, 0.236, BALL_R))


def eye_frame(s):
    m = rot(19 * s)
    return HEAD + V((0.333, 0.245 * s, 0.058)), m @ X, m @ Y


def leg(which):
    front = which[0] == "F"
    s = 1 if which[-1] == "L" else -1
    a = V((0.385 if front else -0.434, 0.19 * s, 0.625 if front else 0.61))
    c = V((0.455 if front else -0.504, 0.243 * s, 0.105))
    d = (c - a).normalized()
    bend = V((-1 if front else 1, 0.44 * s, 0))
    bend = (bend - d * bend.dot(d)).normalized()
    b = (a + c) * 0.5 + bend * sqrt(0.346**2 - (a - c).length_squared * 0.25)
    return a, b, c, bend


TAIL = [
    V(p)
    for p in [(-0.634, 0, 0.715), (-0.839, 0, 0.753), (-0.995, 0, 0.896), (-1.032, 0, 1.086), (-1, 0, 1.225)]
]
RIBBON = [
    V(p)
    for p in [(-0.49, 0.35, 0.705), (-0.607, 0.416, 0.589), (-0.739, 0.45, 0.485), (-0.898, 0.461, 0.469)]
]


def build(collection):
    arm = bpy.data.armatures.new("南狮 / Ground lion")
    ob = bpy.data.objects.new("BEAST • Controls", arm)
    collection.objects.link(ob)
    ob.show_in_front = True
    arm.display_type = "STICK"
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    groups = {}

    def bone(name, start, parent=None, end=None, group="01 • 身段 Body", connected=False):
        b = arm.edit_bones.new(name)
        b.head = V(start)
        b.tail = V(end) if end is not None else b.head + Y * 0.125
        if parent:
            b.parent = arm.edit_bones[parent]
            b.use_connect = connected
        groups[name] = group
        return b

    bone("root", (0, 0, 0.01), end=(0, 0.55, 0.01))
    bone("travel", (0, 0, 0), "root", (0, 0.4, 0))
    for name, x, z in [
        ("pelvis", -0.434, 0.61),
        ("spine.01", -0.16, 0.66),
        ("spine.02", 0.112, 0.68),
        ("chest", 0.385, 0.625),
    ]:
        bone(name, (x, 0, z), "travel", (x, 0.26, z))
    bone("neck", (0.402, 0, 0.739), "chest")
    bone("head", HEAD, "neck", HEAD + Y * 0.32)
    face, trim = "03 • 五官 Face", "04 • 拖随 Overlap"
    bone("jaw", JAW, "head", JAW + 0.245 * Y, face)
    bone("beard", HEAD + V((0.39, 0, -0.296)), "jaw", group=trim)
    bone("pom", HEAD + V((-0.037, 0, 0.49)), "head", group=trim)
    bone("gaze", (1.65, 0, 0.35), "root", (1.65, 0.206, 0.35), "02 • 支点 Targets")
    for s, side in SIDES:
        p, n, u = eye_frame(s)
        bone("eye" + side, p, "head", p + n * 0.216, face)
        bone("lid" + side, p, "head", p + u * 0.155, face)
        bone("lash" + side, p, "head", p + u * 0.194, face)
        bone("brow" + side, HEAD + V((0.305, s * 0.25, 0.229)), "head", group=face)
        bone("ear" + side, HEAD + V((-0.025, s * 0.38, 0.16)), "head", group=face)
    for prefix, path in [("tail", TAIL), ("sash", RIBBON)]:
        parent = "pelvis"
        for i, p in enumerate(path[:-1]):
            name = f"{prefix}.{i + 1:02d}"
            bone(name, p, parent, group=trim)
            parent = name
    for foot in FEET:
        a, b, c, d = leg(foot)
        parent = "chest" if foot[0] == "F" else "pelvis"
        upper = bone("upper." + foot, a, parent, b, "05 • 腿 FK")
        upper.align_roll((b - a).cross(d))
        lower = bone("lower." + foot, b, upper.name, c, "05 • 腿 FK", True)
        lower.align_roll((c - b).cross(d))
        bone("paw." + foot, c, lower.name, c + 0.14 * Y, "05 • 腿 FK", True)
        bone("IK." + foot, c, "root", c + 0.205 * Y, "02 • 支点 Targets")
        bone("pole." + foot, b + 0.48 * d, parent, group="06 • 屈向 Poles")
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, group in groups.items():
        b = arm.bones[name]
        coll = arm.collections.get(group) or arm.collections.new(group)
        coll.assign(b)
        b.color.palette = ("THEME04", "THEME03", "THEME02", "THEME09", "THEME01", "THEME06")[
            int(group[:2]) - 1
        ]
        b.use_deform = not name.startswith(("IK.", "pole.", "gaze", "root", "travel"))
        ob.pose.bones[name].rotation_mode = "XYZ"
    for s, side in SIDES:
        c = ob.pose.bones["eye" + side].constraints.new("DAMPED_TRACK")
        c.name, c.target, c.subtarget = "Follow gaze", ob, "gaze"
        c.track_axis, c.influence = "TRACK_Y", 0.59
    for foot in FEET:
        ctrl = ob.pose.bones["IK." + foot]
        ctrl["IK"] = 1.0
        ctrl.id_properties_ui("IK").update(
            min=0.0, max=1.0, description="1 = IK / 0 = FK • elbow or knee and wrist or ankle"
        )
        c = ob.pose.bones["lower." + foot].constraints.new("IK")
        c.name, c.chain_count, c.use_stretch = "Pin • 2 bones", 2, False
        c.pole_target, c.pole_subtarget = ob, "pole." + foot
        c.pole_angle = pi
        r = ob.pose.bones["paw." + foot].constraints.new("COPY_ROTATION")
        for item in (c, r):
            item.target, item.subtarget = ob, ctrl.name
            driver = item.driver_add("influence").driver
            driver.type = "AVERAGE"
            v = driver.variables.new()
            v.name, v.type = "ik", "SINGLE_PROP"
            v.targets[0].id = ob
            v.targets[0].data_path = ctrl.path_from_id('["IK"]')
    bpy.context.view_layer.update()
    for foot in FEET:
        assert (ob.pose.bones["lower." + foot].head - leg(foot)[1]).length < 0.001, foot
    # Real wire widgets stay out of the render and stay useful when the skin is opaque.
    for kind, r, h in [
        ("IK.", 0.184, -0.103),
        ("gaze", 0.116, 0),
        ("head", 0.549, 0),
        ("chest", 0.397, 0),
        ("pelvis", 0.383, 0),
    ]:
        pts = [(r * cos(i * pi / 16), r * sin(i * pi / 16), h) for i in range(32)]
        edges = [(i, (i + 1) % 32) for i in range(32)]
        if kind == "gaze":
            pts.extend([(0, r * cos(i * pi / 16), r * sin(i * pi / 16)) for i in range(32)])
            edges.extend([(i + 32, (i + 1) % 32 + 32) for i in range(32)])
        elif kind == "IK.":
            pts.extend([(0.15, 0.087, h), (0.276, 0, h), (0.15, -0.087, h)])
            edges.extend([(32, 33), (33, 34)])
        wire = bpy.data.meshes.new("WGT • " + kind)
        wire.from_pydata(pts, edges, [])
        shape = bpy.data.objects.new(wire.name, wire)
        for b in ob.pose.bones:
            if b.name.startswith(kind):
                b.custom_shape = shape
                b.use_custom_shape_bone_size = False
    return ob


# x, y, yaw. The back half follows the bend later than the shoulders.
ROAD = [
    (78, -2.16, -1.41, 40),
    (90, -1.913, -1.188, 43),
    (114, -1.39, -0.71, 39),
    (138, -0.84, -0.262, 25),
    (162, -0.22, -0.033, 7),
    (178, 0, 0, 0),
    (196, 0.025, 0, 0),
    (211, 0.009, -0.047, 0),
    (218, -0.012, -0.043, 0),
    (225, -0.084, -0.019, 0),
    (227, -0.069, -0.012, 0),
    (230, 0.047, 0, 0),
    (233, 0.311, 0.018, -2),
    (236, 0.542, 0.021, -2),
    (238, 0.669, 0.016, -1),
    (240, 0.746, 0.01, 0),
    (243, 0.791, 0.005, 0),
    (249, 0.77, 0.009, 0),
    (263, 0.759, 0, 0),
    (277, 0.762, 0, 0),
    (287, 0.73, -0.018, 2),
    (301, 0.719, 0.005, 16),
    (313, 0.745, 0.007, 32),
    (321, 0.773, -0.039, 35),
    (335, 0.803, -0.048, 37),
    (344, 0.814, -0.037, 37),
    (359, 0.808, -0.04, 37),
]

# Forward station, lateral station, lift above sole, heading, toe pitch.
SETTLE = {
    "F.L": [
        (199, 0.536, 0.263, 0, 4, 0),
        (205, 0.558, 0.28, 0.132, 8, 15),
        (212, 0.775, 0.291, 0.225, 6, -16),
        (216, 0.753, 0.294, 0.186, 4, -7),
        (224, 0.486, 0.272, 0, 4, 0),
        (227, 0.486, 0.272, 0, 4, 0),
        (230, 0.722, 0.29, 0.196, 5, 13),
        (233, 1.151, 0.289, 0.317, 3, -6),
        (236, 1.483, 0.27, 0.19, 2, -12),
        (238, 1.537, 0.267, 0, 2, 0),
        (287, 1.537, 0.267, 0, 2, 0),
        (294, 1.311, 0.42, 0.169, 27, 10),
        (302, 1.056, 0.426, 0, 53, 0),
        (318, 1.056, 0.426, 0, 53, 0),
        (324, 1.024, 0.442, 0.168, 57, 17),
        (334, 0.921, 0.833, 0.421, 76, -31),
        (339, 0.967, 0.75, 0.315, 78, -13),
        (346, 0.933, 0.826, 0.396, 78, -28),
        (359, 0.96, 0.778, 0.363, 76, -14),
    ],
    "F.R": [
        (225, 0.372, -0.248, 0, -3, 0),
        (229, 0.372, -0.248, 0, -3, 0),
        (234, 0.855, -0.262, 0.296, -2, 25),
        (237, 1.164, -0.251, 0.211, -5, 2),
        (240, 1.296, -0.247, 0, -4, 0),
        (302, 1.296, -0.247, 0, -4, 0),
        (308, 1.33, -0.136, 0.115, 24, 13),
        (315, 1.286, 0.024, 0, 48, 0),
    ],
    "H.L": [
        (231, -0.557, 0.235, 0, 4, 0),
        (235, -0.414, 0.239, 0.173, 2, 33),
        (238, -0.227, 0.237, 0.223, 1, 28),
        (242, 0.073, 0.239, 0.102, 2, 11),
        (245, 0.173, 0.245, 0, 5, 0),
        (301, 0.173, 0.245, 0, 5, 0),
        (307, 0.119, 0.082, 0.103, 23, 11),
        (314, 0.196, -0.108, 0, 31, 0),
    ],
    "H.R": [
        (230, -0.407, -0.241, 0, -4, 0),
        (234, -0.291, -0.241, 0.135, -3, 36),
        (238, 0.011, -0.235, 0.172, -3, 22),
        (243, 0.356, -0.233, 0, -5, 0),
        (289, 0.356, -0.233, 0, -5, 0),
        (294, 0.446, -0.338, 0.122, 14, 16),
        (301, 0.562, -0.44, 0, 26, 0),
    ],
}


def footprints(foot):
    n = FEET.index(foot)
    start = (90, 102, 98, 86)[n]
    track = []
    for t in range(start, 180, 24):
        x, y, yaw = sample(ROAD, t - 6)
        p = V((x, y, 0)) + rot(yaw) @ leg(foot)[2]
        track.append((t, p.x, p.y, 0, yaw, 0))
        if t + 24 >= 180:
            q = SETTLE[foot][0][1:]
        else:
            u, v, w = sample(ROAD, t + 18)
            dest = V((u, v, 0)) + rot(w) @ leg(foot)[2]
            q = (dest.x, dest.y, 0, w, 0)
        h = (0.155 if n < 2 else 0.122) * (0.74 if t > 157 else 1)
        track += [
            (t + 5, p.x * 0.63 + q[0] * 0.37, p.y * 0.63 + q[1] * 0.37, h, yaw * 0.7 + q[3] * 0.3, 20),
            (t + 9, p.x * 0.16 + q[0] * 0.84, p.y * 0.16 + q[1] * 0.84, h * 0.687, q[3], -8),
            (t + 12, *q),
        ]
    return track + SETTLE[foot]


STEPS = {foot: footprints(foot) for foot in FEET}

# F, shoulder height, hip height, shoulder reach, hip lag, chest yaw, pelvis yaw.
LOAD = [
    (90, 0.622, 0.604, 0, 0, 0, 0),
    (114, 0.613, 0.609, 0, 0, -2, 3),
    (140, 0.611, 0.602, 0, 0, -6, 5),
    (165, 0.607, 0.605, 0, 0, -4, 3),
    (175, 0.584, 0.588, 0.012, 0, -2, 0),
    (182, 0.627, 0.615, 0, 0, 0, 0),
    (195, 0.577, 0.615, 0.043, 0.01, 0, 0),
    (204, 0.614, 0.601, 0.029, 0, -2, 0),
    (212, 0.621, 0.596, 0.012, 0.006, -6, 1),
    (218, 0.562, 0.54, 0.005, 0.009, -3, 0),
    (225, 0.428, 0.443, -0.014, 0.024, 0, 0),
    (227, 0.449, 0.467, 0, 0.015, 0, 0),
    (230, 0.616, 0.588, 0.059, -0.024, -3, 1),
    (233, 0.718, 0.703, 0.104, -0.071, -6, 4),
    (236, 0.662, 0.732, 0.086, -0.069, -6, 3),
    (238, 0.554, 0.711, 0.054, -0.034, -6, 3),
    (240, 0.481, 0.624, 0.052, -0.018, -4, 1),
    (243, 0.443, 0.521, 0.061, -0.012, -2, 0),
    (246, 0.459, 0.484, 0.049, -0.005, 0, 0),
    (252, 0.471, 0.51, 0.037, 0.003, 0, 0),
    (263, 0.499, 0.549, 0.01, 0.017, 1, 0),
    (271, 0.466, 0.531, 0, 0.015, 1, 0),
    (279, 0.479, 0.538, 0.018, 0.012, 1, 0),
    (288, 0.516, 0.566, 0.016, 0.017, 6, -3),
    (296, 0.619, 0.574, -0.042, 0.018, 13, -6),
    (304, 0.643, 0.614, 0, 0.009, 17, -5),
    (315, 0.602, 0.585, 0.013, 0.009, 14, -4),
    (323, 0.642, 0.58, 0.016, 0, 11, -3),
    (334, 0.656, 0.614, 0.04, 0.003, 15, -3),
    (340, 0.608, 0.582, 0.025, 0, 12, -3),
    (348, 0.644, 0.599, 0.035, 0, 14, -3),
    (359, 0.639, 0.604, 0.03, 0, 12, -3),
]

# F, head roll, pitch (down +), local yaw, vertical offset, jaw aperture.
FACE = [
    (90, -5, -4, -13, 0, 12),
    (103, 2, 0, -9, 0.012, 8),
    (118, 4, 3, -12, -0.015, 6),
    (134, 1, -3, -17, 0.019, 13),
    (150, -6, 4, -7, 0, 7),
    (166, -1, -5, 7, 0.018, 12),
    (178, 3, 0, 12, 0, 8),
    (184, 6, 1, 13, 0.005, 6),
    (193, 9, 17, 5, -0.041, 2),
    (199, 8, 17, 4, -0.034, 2),
    (210, -7, 7, 6, 0.012, 10),
    (214, -6, 9, 5, 0.009, 9),
    (222, 2, 12, 3, -0.048, 1),
    (226, 2, 13, 3, -0.046, 1),
    (231, -2, 1, 2, 0.04, 13),
    (235, -5, 5, 5, 0.041, 16),
    (238, -3, 10, 7, 0.025, 12),
    (241, 2, 15, 9, -0.018, 4),
    (244, 5, 17, 8, -0.051, 1),
    (249, 5, 14, 5, -0.025, 1),
    (254, 2, 13, 4, -0.031, 2),
    (261, -7, 3, 8, 0.008, 8),
    (266, -9, 4, 11, 0.012, 8),
    (271, -3, 7, 12, -0.012, 4),
    (278, -3, 7, 12, -0.012, 3),
    (283, 3, 5, 14, 0, 5),
    (290, 9, -2, 34, 0.008, 12),
    (299, 5, -6, 61, 0.023, 14),
    (305, -2, -3, 65, 0.018, 10),
    (314, -8, -2, 60, 0, 4),
    (320, -7, 0, 58, 0, 3),
    (332, 8, -7, 61, 0.024, 11),
    (341, 10, 1, 59, -0.013, 6),
    (349, 5, -3, 58, 0.012, 4),
    (359, 4, -1, 59, 0.007, 2),
]


def animate(ob):
    pose = ob.pose.bones

    def key(name, f, loc=None, angles=None):
        b = pose[name]
        if loc is not None:
            b.location = loc
            b.keyframe_insert("location", frame=f, group=name)
        if angles is not None:
            b.rotation_euler = Euler(tuple(rad(x) for x in angles))
            b.keyframe_insert("rotation_euler", frame=f, group=name)

    for foot, rows in STEPS.items():
        for f in range(FIRST, LAST + 1):
            x, y, lift, yaw, pitch = sample(rows, f)
            key("IK." + foot, f, V((x, y, lift + 0.105)) - leg(foot)[2], (0, pitch, yaw))
    for f in range(FIRST, LAST + 1):
        x, y, yaw = sample(ROAD, f)
        sh, hip, reach, lag, sc, pc = sample(LOAD, f)
        (walk,) = sample([(90, 1), (161, 1), (178, 0)], f)
        step = (f - 90) * pi / 12
        sway = -0.032 * walk * sin(step)
        sh += walk * 0.034 * sin(step * 2 - 1.55)
        hip += walk * 0.031 * sin(step * 2 + 0.05)
        key("travel", f, (x, y, 0), (0, 0, yaw))
        key("chest", f, (reach, sway, sh - 0.625), (2.8 * walk * sin(step), 0, sc + 3.4 * walk * cos(step)))
        key(
            "pelvis",
            f,
            (lag, -sway * 0.74, hip - 0.61),
            (-2.7 * walk * sin(step), 0, pc - 3 * walk * cos(step)),
        )
        for i, t in enumerate((0.333, 0.667)):
            key(
                "spine.0" + str(i + 1),
                f,
                (
                    lag + (reach - lag) * t,
                    sway * (2 * t - 1),
                    (hip - 0.61) * (1 - t) + (sh - 0.625) * t + 0.016 * walk * cos(step * 2 - 0.63),
                ),
                (0, 0, pc * (1 - t) + sc * t),
            )
        roll, pitch, turn, h, jaw = sample(FACE, f)
        dip = walk * 2.8 * cos(step * 2 - 0.4)
        key("neck", f, (0, 0, h * 0.55), (0, 0, turn * 0.24))
        key("head", f, (0, 0, h * 0.45), (roll + 2 * walk * sin(step), pitch + dip, turn * 0.76))
        key("jaw", f, angles=(0, jaw + walk * 2.8 * cos(step * 2), 0))
        follow = sample(FACE, f - 3)[2]
        key(
            "beard",
            f,
            angles=(0, -pitch * 0.65 - jaw * 0.8 + (follow - turn) * 0.44 + 4 * sin(step * 2) * walk, 0),
        )
        key(
            "pom",
            f,
            angles=(turn - follow, 6 * walk * sin(step * 2) + 0.8 * (pitch - sample(FACE, f - 3)[1]), 0),
        )
        for s, side in SIDES:
            (flap,) = sample(
                [
                    (90, 0),
                    (144, 0),
                    (149, 13),
                    (156, 0),
                    (186, 0),
                    (192, -12),
                    (209, 4),
                    (224, -22),
                    (233, 14),
                    (244, -26),
                    (251, 5),
                    (259, 0),
                    (275, 0),
                    (278, 29),
                    (282, -6),
                    (288, 17),
                    (304, 0),
                    (327, 0),
                    (334, 13),
                    (340, 0),
                ],
                f - (0 if s == 1 else 3),
            )
            key("ear" + side, f, angles=(s * (flap + walk * 9 * sin(step * 2 - 0.75)), 0, s * flap * 0.78))
        for i in range(4):
            t = f - 2.5 * i
            (arc,) = sample(
                [
                    (90, 2),
                    (176, 0),
                    (190, 6),
                    (211, -4),
                    (224, 17),
                    (235, -25),
                    (245, 15),
                    (254, -11),
                    (268, 1),
                    (276, 0),
                    (282, 16),
                    (300, -13),
                    (320, 6),
                    (341, -7),
                    (359, 4),
                ],
                t,
            )
            key(
                f"tail.{i + 1:02d}",
                f,
                angles=(5 * cos(t * 0.17), arc * 0.74 + 5 * sin(t * 0.31), 10 * sin(t * 0.171)),
            )
            if i < 3:
                key(
                    f"sash.{i + 1:02d}",
                    f,
                    angles=(0, arc * -0.57 + 7 * sin(t * 0.39), -3 + 4 * sin(t * 0.23)),
                )
    for s, side in SIDES:
        for f, k in [
            (90, 0),
            (112, 0),
            (115, 1),
            (118, 0),
            (168, 0),
            (171, 1),
            (174, 0),
            (192, 0),
            (199, 0.13),
            (209, 0),
            (218, 0),
            (225, 0.23),
            (230, 0),
            (239, 0),
            (243, 1),
            (245, 1),
            (249, 0),
            (264, 0),
            (267, 1),
            (271, 1),
            (275, 0),
            (311, 0),
            (314, 1),
            (317, 0),
            (339, 0.08),
            (345, 0),
        ]:
            key("lid" + side, f, angles=(0, k * 127, 0))
            key("lash" + side, f, angles=(0, k * 77, 0))
            key("brow" + side, f, (0, 0, -0.023 * k), (s * k * 8, 0, 0))
    for f, pt in [
        (90, (0.1, -0.5, 0.82)),
        (126, (0.44, -0.38, 0.64)),
        (167, (1.49, 0.22, 0.924)),
        (181, (1.49, 0.22, 0.924)),
        (185, ball(185)),
        (238, ball(238)),
        (251, ball(251)),
        (256, (2.39, 0.46, 0.64)),
        (278, (2.39, 0.46, 0.64)),
        (282, DOOR),
        (359, DOOR),
    ]:
        key("gaze", f, V(pt) - V((1.65, 0, 0.35)))
    action = ob.animation_data.action
    action.name = "入巷 • 失手 • 听门  |  Turn, miss, answer"
    for curve in action.fcurves:
        if len(curve.keyframe_points) > 100:
            for k in curve.keyframe_points:
                k.interpolation = "LINEAR"
    for f, name in BEATS.items():
        bpy.context.scene.timeline_markers.new(name, frame=f)

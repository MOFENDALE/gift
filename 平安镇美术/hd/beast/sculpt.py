"""Editable lofts, mouldings, lids and weighted cloth. No image planes or external assets."""

from math import cos, sin, pi, radians as rad, sqrt

import bmesh
import bpy
from mathutils import Vector as V

from rig import X, Y, Z, HEAD, SIDES, TAIL, RIBBON, FEET, leg, eye_frame

TAU = 2 * pi
INK, COAL, DARK, CLAY, LIGHT, FUR, GLASS = range(7)


def palette():
    materials = []
    for name, v, rough in [
        ("01 / Ink", 0.014, 0.33),
        ("02 / Charcoal", 0.058, 0.61),
        ("03 / Slate", 0.17, 0.65),
        ("04 / Clay", 0.32, 0.67),
        ("05 / Ash", 0.54, 0.58),
        ("06 / Chalk", 0.805, 0.68),
        ("07 / Mirror", 0.71, 0.26),
    ]:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        color = (v * 1.015, v, v * 0.959, 1)
        m.diffuse_color = color
        shader = m.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = rough
        if name.startswith("07"):
            shader.inputs["Metallic"].default_value = 0.7
        materials.append(m)
    return materials


def blend(a, b, t):
    if t <= 0:
        return a
    if t >= 1:
        return b
    return {a: 1 - t, b: t}


def span(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def smooth(keys, n=3):
    out = []
    data = [tuple(k) for k in keys]
    for i in range(len(data) - 1):
        left, a, b, right = (data[max(0, min(len(data) - 1, k))] for k in (i - 1, i, i + 1, i + 2))
        for t in span(0, 1, n)[:-1]:
            out.append(
                tuple(
                    v + (w - v) * t * t * (3 - 2 * t) + 0.5 * t * (1 - t) * ((1 - t) * (w - u) - t * (x - v))
                    for u, v, w, x in zip(left, a, b, right)
                )
            )
    return out + [data[-1]]


class Mesh:
    def __init__(self, name, bone, origin=(0, 0, 0)):
        self.name, self.bone, self.origin = name, bone, V(origin)
        self.vertices, self.faces, self.shades, self.weights = [], [], [], {}

    def grid(self, rows, mat, *, wrap=True, loop=False, caps=True, weights=None):
        start = len(self.vertices)
        cols = len(rows[0])
        for i, row in enumerate(rows):
            assert len(row) == cols
            w = self.bone if weights is None else weights[i]
            if w:
                for name, value in ({w: 1.0} if isinstance(w, str) else w).items():
                    ids = self.weights.setdefault((name, round(value, 6)), [])
                    ids.extend(range(len(self.vertices), len(self.vertices) + cols))
            self.vertices.extend(self.origin + V(point) for point in row)
        last = start + cols * (len(rows) - 1)
        for i in range(len(rows) - 1 + int(loop)):
            a, b = start + i * cols, start + ((i + 1) % len(rows)) * cols
            for j in range(cols - 1 + int(wrap)):
                k = (j + 1) % cols
                self.faces.append((a + j, a + k, b + k, b + j))
        if caps and wrap and not loop:
            self.faces.extend([tuple(reversed(range(start, start + cols))), tuple(range(last, last + cols))])
        self.shades.extend([mat] * (len(self.faces) - len(self.shades)))

    def oval(self, center, radii, mat, axes=(X, Y, Z), n=24):
        u, v, w = (a * r for a, r in zip(axes, radii))
        q = V(center)
        self.grid(
            [
                [q + cos(b) * (cos(a) * u + sin(a) * v) + sin(b) * w for a in span(0, TAU, n)[:-1]]
                for b in span(-1.565, 1.565, n // 2)
            ],
            mat,
        )

    def tube(self, points, radii, mat, n=9, *, loop=False, weights=None):
        axis = None
        rows = []
        pts = [V(q) for q in points]
        for i, q in enumerate(pts):
            d = (
                pts[(i + 1) % len(pts) if loop else min(i + 1, len(pts) - 1)] - pts[i - 1 if i or loop else 0]
            ).normalized()
            if axis is None:
                axis = min((X, Y, Z), key=lambda a: abs(d.dot(a)))
            axis = (axis - d * axis.dot(d)).normalized()
            v = d.cross(axis)
            r = radii[i] if isinstance(radii, list) else radii
            rows.append([q + r * (cos(a) * axis + sin(a) * v) for a in span(0, TAU, n)[:-1]])
        self.grid(rows, mat, loop=loop, weights=weights)

    def curl(self, keys, mat, n=10):
        pts = smooth(keys)
        self.tube([k[:3] for k in pts], [max(k[3], 0.001) for k in pts], mat, n)

    def ring(self, center, u, v, r, mat, n=32):
        self.tube([V(center) + u * cos(a) + v * sin(a) for a in span(0, TAU, n)[:-1]], r, mat, loop=True)

    def finish(self, collection, mats, rig=None):
        data = bpy.data.meshes.new(self.name)
        data.from_pydata(self.vertices, [], self.faces)
        for m in mats:
            data.materials.append(m)
        data.polygons.foreach_set("material_index", self.shades)
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
        data.update()
        ob = bpy.data.objects.new(self.name, data)
        collection.objects.link(ob)
        if rig:
            ob.parent = rig
            for (name, w), ids in self.weights.items():
                assert name in rig.pose.bones, name
                group = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
                group.add(ids, w, "REPLACE")
            mod = ob.modifiers.new("Skin • " + self.name, "ARMATURE")
            mod.object = rig
            mod.use_deform_preserve_volume = True
        return ob


def eyes(s, side):
    c, n, u = eye_frame(s)
    axes = n, u, Z
    socket = Mesh("Eye • socket" + side, "head", c)
    socket.oval((0, 0, 0), (0.157, 0.159, 0.159), FUR, axes, 32)
    socket.ring(-0.019 * n, 0.184 * u, 0.185 * Z, 0.036, COAL, 44)
    socket.ring(0.008 * n, 0.181 * u, 0.179 * Z, 0.023, LIGHT, 44)
    socket.ring(0.026 * n, 0.161 * u, 0.162 * Z, 0.012, INK, 44)
    yield socket
    iris = Mesh("Eye • pupil" + side, "eye" + side, c)
    for extent, radius, mat in [(46, 0.1595, INK), (39, 0.161, CLAY), (32, 0.1625, COAL), (27, 0.164, INK)]:
        iris.grid(
            [
                [radius * (cos(t) * n + sin(t) * (cos(a) * u + sin(a) * Z)) for a in span(0, TAU, 32)[:-1]]
                for t in span(0.005, rad(extent), 7)
            ],
            mat,
            caps=False,
        )
    iris.oval(n * 0.15 + Z * 0.045 - u * 0.034, (0.009, 0.023, 0.023), FUR, axes, 16)
    iris.oval(n * 0.151 - Z * 0.021 + u * 0.043, (0.01, 0.009, 0.009), FUR, axes, 12)
    yield iris
    lid = Mesh("Blink • lid and lashes" + side, "lid" + side, c)
    lip = rad(58)

    def dome(t, b, r):
        return r * (cos(b) * (cos(t) * n + sin(t) * Z) + sin(b) * u)

    lid.grid(
        [[dome(t, b, 0.177) for b in span(-1.49, 1.49, 28)] for t in span(lip, rad(224), 24)],
        CLAY,
        wrap=False,
    )
    yield lid
    lid = Mesh("Lash ? fan" + side, "lash" + side, c)
    lid.tube([dome(lip, b, 0.182) for b in span(-1.485, 1.485, 28)], 0.0145, INK)
    for i in range(10):
        b = s * (-0.72 + i * 0.223)
        p = dome(lip, b, 0.182)
        length = 0.049 + 0.052 * (i / 9) ** 1.6
        path = [
            p + length * (t * (n * 0.88 + u * s * 0.49) + Z * (0.68 * t * t - 0.13 * t))
            for t in span(0, 1, 5)
        ]
        lid.tube(path, [0.011, 0.012, 0.01, 0.007, 0.004, 0.0015], INK, 7)
    yield lid
    brow = Mesh("Brow • sweep" + side, "brow" + side, HEAD)
    brow.curl(
        [
            (0.424, 0.088 * s, 0.183, 0.012),
            (0.404, 0.127 * s, 0.239, 0.04),
            (0.351, 0.225 * s, 0.285, 0.057),
            (0.281, 0.352 * s, 0.274, 0.063),
            (0.257, 0.443 * s, 0.304, 0.042),
            (0.254, 0.474 * s, 0.355, 0.003),
        ],
        FUR,
        14,
    )
    brow.curl(
        [
            (0.365, 0.114 * s, 0.217, 0.018),
            (0.326, 0.223 * s, 0.315, 0.034),
            (0.28, 0.323 * s, 0.333, 0.024),
            (0.271, 0.382 * s, 0.372, 0.002),
        ],
        LIGHT,
    )
    brow.curl(
        [(0.301, 0.323 * s, 0.24, 0.027), (0.26, 0.443 * s, 0.234, 0.025), (0.219, 0.501 * s, 0.28, 0.002)],
        FUR,
    )
    yield brow


def head():
    mask = Mesh("Mask • head shell", "head", HEAD)
    mask.oval((-0.029, 0, 0.024), (0.425, 0.488, 0.428), CLAY, n=40)
    mask.oval((-0.063, 0, -0.13), (0.373, 0.429, 0.229), DARK, n=36)
    for s, side in SIDES:
        yield from eyes(s, side)
        mask.oval((0.167, s * 0.291, -0.071), (0.215, 0.193, 0.18), CLAY)
        mask.oval((0.155, s * 0.461, -0.075), (0.091, 0.04, 0.091), DARK)
        mask.ring((0.155, s * 0.493, -0.075), 0.083 * X, 0.083 * Z, 0.014, LIGHT)
        mask.oval((0.156, s * 0.501, -0.075), (0.048, 0.022, 0.048), GLASS)
        for i in range(3):
            z = -0.12 - i * 0.049
            mask.curl(
                [
                    (0.193, s * (0.421 - i * 0.018), z, 0.032),
                    (0.063, s * (0.436 - i * 0.018), z - 0.042, 0.059),
                    (-0.063, s * (0.424 - i * 0.021), z - 0.059, 0.038),
                    (-0.165, s * (0.394 - i * 0.015), z - 0.017, 0.002),
                ],
                FUR if i != 1 else LIGHT,
            )
        # The ear is a flared folded shell, not a front-facing decal.
        ear = Mesh("Ear • conch" + side, "ear" + side, HEAD)
        leaf = [
            (-0.018, 0.356, 0.116, 0.057, 0.074),
            (-0.049, 0.45, 0.156, 0.082, 0.139),
            (-0.078, 0.538, 0.23, 0.069, 0.124),
            (-0.058, 0.595, 0.335, 0.045, 0.082),
            (-0.012, 0.63, 0.435, 0.005, 0.006),
        ]
        for scale, off, shade in [(1, 0, LIGHT), (0.749, 0.037, DARK), (0.49, 0.061, CLAY)]:
            ear.grid(
                [
                    [
                        (
                            x + off + rx * scale * cos(t),
                            s * (y - rz * scale * sin(t) * 0.48),
                            z + rz * scale * sin(t) * 0.874,
                        )
                        for t in span(0, TAU, 20)[:-1]
                    ]
                    for x, y, z, rx, rz in smooth(leaf, 4)
                ],
                shade,
            )
        ear.curl(
            [
                (0.036, s * 0.43, 0.094, 0.02),
                (0.047, s * 0.507, 0.18, 0.032),
                (0.026, s * 0.56, 0.278, 0.013),
                (0.04, s * 0.578, 0.319, 0.002),
            ],
            FUR,
        )
        yield ear
        for i in range(4):
            z = 0.245 - i * 0.101
            y = (0.29, 0.343, 0.358, 0.317)[i] * s
            mask.curl(
                [
                    (-0.13, y, z, 0.077),
                    (-0.248, y, z - 0.029, 0.093),
                    (-0.351, y * 0.87, z - 0.126, 0.057),
                    (-0.399, y * 0.79, z - 0.157, 0.002),
                ],
                LIGHT if i % 2 else CLAY,
            )
    yield mask
    crown = Mesh("Crown • mirror and horn", "head", HEAD)
    n, v = (X * 0.816 + Z * 0.578, X * -0.578 + Z * 0.816)
    center = V((0.298, 0, 0.277))
    crown.oval(center, (0.072, 0.143, 0.147), COAL, (n, Y, v))
    crown.ring(center + n * 0.053, 0.116 * Y, 0.116 * v, 0.019, LIGHT)
    crown.ring(center + n * 0.062, 0.089 * Y, 0.089 * v, 0.011, DARK)
    crown.oval(center + n * 0.064, (0.026, 0.083, 0.082), GLASS, (n, Y, v))
    for i in range(7):
        t = -0.96 + i * 0.32
        crown.oval(
            (0.43 - 0.042 * abs(t), 0.142 * sin(t), 0.183 - 0.113 * cos(t)),
            (0.029, 0.03, 0.03),
            LIGHT if i % 2 else CLAY,
            n=16,
        )
    crown.curl(
        [
            (0.045, 0, 0.374, 0.137),
            (0.013, 0, 0.45, 0.114),
            (-0.055, 0, 0.531, 0.077),
            (-0.078, 0, 0.594, 0.044),
            (-0.049, 0, 0.641, 0.014),
        ],
        DARK,
        22,
    )
    for x, z, r in [(0.027, 0.443, 0.112), (-0.041, 0.519, 0.077), (-0.077, 0.577, 0.044)]:
        crown.ring((x, 0, z), X * r, Y * r, 0.014, LIGHT)
    yield crown
    pom = Mesh("Crown • tuft", "pom", HEAD)
    pom.oval((-0.055, 0, 0.643), (0.082, 0.082, 0.082), FUR)
    yield pom
    muzzle = Mesh("Muzzle • nostrils and moustache", "head", HEAD)
    muzzle.oval((0.333, 0, -0.17), (0.179, 0.312, 0.106), DARK, n=32)
    muzzle.oval((0.456, 0, -0.06), (0.099, 0.144, 0.082), DARK)
    muzzle.oval((0.512, 0, -0.084), (0.059, 0.096, 0.053), COAL)
    for s, _ in SIDES:
        muzzle.oval((0.463, 0.119 * s, -0.081), (0.066, 0.075, 0.049), CLAY)
        muzzle.oval((0.518, 0.115 * s, -0.084), (0.022, 0.035, 0.024), INK)
        muzzle.curl(
            [
                (0.51, 0, -0.138, 0.046),
                (0.498, s * 0.093, -0.151, 0.055),
                (0.431, s * 0.223, -0.147, 0.053),
                (0.32, 0.346 * s, -0.118, 0.044),
                (0.286, s * 0.4, -0.07, 0.004),
            ],
            FUR,
            14,
        )
        muzzle.curl(
            [
                (0.453, s * 0.178, -0.167, 0.029),
                (0.39, s * 0.279, -0.181, 0.03),
                (0.272, s * 0.38, -0.155, 0.024),
                (0.203, s * 0.421, -0.103, 0.004),
            ],
            LIGHT,
        )
        muzzle.oval((0.445, 0.195 * s, -0.211), (0.031, 0.034, 0.051), FUR, n=18)
    for i in range(-2, 3):
        muzzle.oval((0.491 - 0.008 * i * i, 0.062 * i, -0.213), (0.029, 0.033, 0.036), FUR, n=16)
    yield muzzle
    jaw = Mesh("Mandible • tongue and teeth", "jaw", HEAD)
    jaw.oval((0.257, 0, -0.265), (0.267, 0.306, 0.069), CLAY, n=32)
    jaw.oval((0.29, 0, -0.234), (0.214, 0.268, 0.046), INK, n=32)
    jaw.oval((0.354, 0, -0.219), (0.104, 0.145, 0.03), DARK)
    jaw.tube(
        [(0.202 + 0.307 * cos(t), 0.303 * sin(t), -0.267 - 0.021 * cos(t)) for t in span(-1.81, 1.81, 32)],
        0.035,
        LIGHT,
        14,
    )
    for i in range(-3, 4):
        jaw.oval((0.481 - 0.009 * i * i, i * 0.056, -0.253), (0.027, 0.03, 0.025), FUR, n=16)
    yield jaw
    beard = Mesh("Chin • fan", "beard", HEAD)
    for i in range(-5, 6):
        u = i / 5
        x, y = 0.436 - 0.141 * u * u, 0.239 * u
        beard.curl(
            [
                (x, y, -0.302, 0.029),
                (x - 0.019, y * 0.95, -0.35 + 0.026 * abs(u), 0.04),
                (x - 0.053, y * 0.874, -0.455 + 0.095 * abs(u), 0.023),
                (x - 0.033, y * 0.809, -0.531 + 0.143 * abs(u), 0.002),
            ],
            LIGHT if i % 3 else FUR,
        )
    yield beard


def limbs():
    for foot in FEET:
        a, b, c, d = leg(foot)
        up, lo = "upper." + foot, "lower." + foot
        cloth = Mesh("Sleeve • " + foot, up)
        normal = (b - a).cross(d).normalized()

        def hoop(q, t, r):
            u = normal.cross(t).normalized()
            return [q + r * (normal * cos(v) + u * sin(v)) for v in angles]

        angles = span(0, TAU, 24)[:-1]
        sections = [
            (a.lerp(b, -0.16), b - a, 0.048, 0),
            (a, b - a, 0.114, 0),
            (a.lerp(b, 0.22), b - a, 0.129, 0),
            (a.lerp(b, 0.54), b - a, 0.116, 0),
            (a.lerp(b, 0.78), b - a, 0.1, 0.09),
            (a.lerp(b, 0.9), (b - a) * 0.74 + (c - b) * 0.26, 0.099, 0.25),
            (b, c - a, 0.099, 0.5),
            (b.lerp(c, 0.104), (b - a) * 0.26 + (c - b) * 0.74, 0.093, 0.75),
            (b.lerp(c, 0.251), c - b, 0.092, 0.94),
            (b.lerp(c, 0.46), c - b, 0.087, 1),
            (b.lerp(c, 0.762), c - b, 0.078, 1),
            (c, c - b, 0.065, 1),
            (c.lerp(b, -0.057), c - b, 0.035, 1),
        ]
        cloth.grid(
            [hoop(q, t, r) for q, t, r, _ in sections],
            DARK,
            weights=[blend(up, lo, m) for _, _, _, m in sections],
        )
        for t, r, w, shade in [
            (0.31, 0.092, 0.015, LIGHT),
            (0.63, 0.083, 0.009, CLAY),
            (0.794, 0.08, 0.018, FUR),
        ]:
            path = [q + (c - b) * 0.048 * sin(5 * v) for q, v in zip(hoop(b.lerp(c, t), c - b, r), angles)]
            cloth.tube(path, w, shade, loop=True, weights=[lo] * len(path))
        yield cloth
        paw = Mesh("Pad • " + foot, "paw." + foot, c)
        paw.grid(
            [
                [(dx + rx * cos(a), ry * sin(a), z) for a in angles]
                for z, dx, rx, ry in [
                    (-0.105, 0.024, 0.114, 0.082),
                    (-0.101, 0.029, 0.135, 0.099),
                    (-0.078, 0.033, 0.149, 0.112),
                    (-0.042, 0.025, 0.141, 0.111),
                    (0.02, 0.007, 0.105, 0.101),
                    (0.051, 0, 0.078, 0.08),
                    (0.058, 0, 0.049, 0.046),
                ]
            ],
            CLAY,
        )
        for i in (-1, 0, 1):
            x, y = 0.136 - 0.021 * abs(i), 0.068 * i
            paw.oval((x, y, -0.054), (0.072, 0.049, 0.049), LIGHT, n=20)
            paw.oval((x + 0.047, y, -0.059), (0.032, 0.024, 0.024), FUR, n=14)
        paw.oval((0.024, 0, -0.101), (0.079, 0.067, 0.004), DARK, n=16)
        yield paw


def body():
    def skin(x):
        names = ["pelvis", "spine.01", "spine.02", "chest"]
        t = max(0, min((x + 0.434) * 3 / 0.819, 3))
        i = min(2, int(t))
        return blend(names[i], names[i + 1], t - i)

    vest = Mesh("Body • thorax to haunch", "chest")
    stations = smooth(
        [
            (-0.71, 0.633, 0.01, 0.022),
            (-0.659, 0.632, 0.184, 0.155),
            (-0.486, 0.643, 0.265, 0.237),
            (-0.233, 0.655, 0.259, 0.208),
            (0.006, 0.662, 0.236, 0.214),
            (0.27, 0.668, 0.317, 0.302),
            (0.422, 0.664, 0.305, 0.341),
            (0.553, 0.721, 0.195, 0.217),
            (0.624, 0.749, 0.01, 0.025),
        ],
        4,
    )
    vest.grid(
        [[(x, r * cos(a), z + h * sin(a)) for a in span(0, TAU, 32)[:-1]] for x, z, r, h in stations],
        DARK,
        weights=[skin(x) for x, _, _, _ in stations],
    )
    yield vest
    bib = Mesh("Neck • ruff", "neck")
    bib.oval((0.383, 0, 0.778), (0.369, 0.335, 0.342), CLAY)
    for i in range(-5, 6):
        a = i * 0.34
        x, y = 0.373 + 0.297 * cos(a), 0.333 * sin(a)
        bib.curl(
            [
                (x, y, 0.912, 0.043),
                (x + 0.039, y, 0.804, 0.084),
                (x + 0.042, y, 0.639, 0.061),
                (x - 0.016, y, 0.475 + 0.125 * abs(sin(a)), 0.003),
            ],
            LIGHT if i % 2 else FUR,
        )
    yield bib
    # Same cross-section and weights for the cloth and its raised scalloped trims.
    coat = Mesh("Mantle • scalloped drape", "spine.01")
    sections = smooth(
        [
            (-0.72, 0.59, 0.083, 0.109),
            (-0.674, 0.609, 0.227, 0.224),
            (-0.53, 0.621, 0.311, 0.314),
            (-0.332, 0.63, 0.326, 0.292),
            (-0.09, 0.659, 0.302, 0.264),
            (0.214, 0.683, 0.368, 0.342),
            (0.357, 0.679, 0.374, 0.353),
            (0.445, 0.69, 0.341, 0.319),
        ],
        6,
    )

    def cloth(row, t, extra=0):
        x, z, r, h = row
        fold = cos(21 * x + 0.53 * cos(3 * t))
        width = r + 0.011 * fold + 0.006 * cos(9 * t) + extra
        return V(
            (
                x,
                width * sin(t),
                z + (h + extra + 0.013 * fold) * cos(t) - 0.022 * (t / 2.21) ** 4 * cos(21 * x),
            )
        )

    weights = [skin(k[0]) for k in sections]
    coat.grid(
        [[cloth(row, t) for t in span(-2.21, 2.21, 48)] for row in sections],
        CLAY,
        wrap=False,
        weights=weights,
    )
    for s, _ in SIDES:
        for t, r, shade in [
            (1.008, 0.021, DARK),
            (1.148, 0.018, LIGHT),
            (1.672, 0.014, COAL),
            (1.789, 0.019, FUR),
            (2.127, 0.013, DARK),
            (2.209, 0.026, LIGHT),
        ]:
            path = [cloth(k, s * (t + 0.109 * sin(21 * k[0])), 0.006) for k in sections]
            coat.tube(path, r, shade, weights=weights)
    for k in sections[::7]:
        path = [cloth(k, t, 0.004) for t in span(-1.052, 1.052, 18)]
        coat.tube(path, 0.016, LIGHT, weights=[skin(k[0])] * len(path))
    yield coat
    knot = Mesh("Knot • twin loops", "pelvis", RIBBON[0])
    for s in (-1, 1):
        knot.curl(
            [
                (0, 0, 0, 0.029),
                (0.073 * s, 0.013, 0.073, 0.034),
                (0.126 * s, 0, 0.055, 0.032),
                (0.121 * s, 0.002, -0.006, 0.026),
                (0.023 * s, 0.004, -0.016, 0.02),
            ],
            DARK,
        )
    knot.oval((0, 0.048, 0), (0.071, 0.036, 0.062), COAL)
    knot.oval((0, 0.082, 0), (0.041, 0.014, 0.039), LIGHT)
    yield knot
    ribbon = Mesh("Sash • split ends", "sash.01")
    for s in (0, 1):
        pts = [V(p) for p in smooth(RIBBON, 6)]
        rows, weights = [], []
        for i, q in enumerate(pts):
            t = i / (len(pts) - 1)
            q += V((s * 0.207 * t, 0.019 * s + s * 0.077 * t, -s * 0.164 * t))
            v = V((0.556 + s * 0.38, 0.14 * cos(t * TAU), -0.843 + s * 0.53)).normalized()
            row = []
            for a in span(-1, 1, 8):
                notch = V((0.044, 0, 0.026)) * (1 - abs(a)) if i == len(pts) - 1 else V()
                row.append(q + v * a * (0.038 + 0.014 * t) + Y * (0.006 * cos(a * pi)) + notch)
            rows.append(row)
            k = min(2, (i + 3) // 6)
            weights.append(blend("sash.%02d" % max(1, k), "sash.%02d" % (k + 1), (i - 6 * k + 3) / 6))
        ribbon.grid(rows, COAL if s else DARK, wrap=False, weights=weights)
        for edge in (0, -1):
            ribbon.tube([row[edge] for row in rows], 0.006, LIGHT, weights=weights)
    yield ribbon
    tail = Mesh("Tail • crest", "tail.01")
    arc = [V(k) for k in smooth(TAIL, 6)]
    weights = []
    for i in range(len(arc)):
        k = min(3, (i + 3) // 6)
        weights.append(blend("tail.%02d" % max(1, k), "tail.%02d" % (k + 1), (i - 6 * k + 3) / 6))
    tail.tube(arc, [0.081 - i * 0.00153 for i in range(len(arc))], DARK, 16, weights=weights)
    for i in (4, 9, 15):
        v = (arc[i + 1] - arc[i - 1]).normalized().cross(Y)
        r = 0.086 - i * 0.00153
        path = [arc[i] + r * (cos(a) * v + sin(a) * Y) for a in span(0, TAU, 24)[:-1]]
        tail.tube(path, 0.014, LIGHT, loop=True, weights=[weights[i]] * len(path))
    yield tail
    tuft = Mesh("Tail • tuft", "tail.04", TAIL[-1])
    for i in range(-2, 3):
        v = i * 0.049
        tuft.curl(
            [
                (0, 0, -0.106, 0.033),
                (v, 0.045 * sin(i * 1.8), -0.018, 0.054),
                (v * 0.919, 0.032 * sin(i * 1.8), 0.055, 0.033),
                (0.047 + v * 0.76, 0, 0.165 - 0.039 * abs(i), 0.002),
            ],
            FUR if i % 2 else LIGHT,
        )
    yield tuft

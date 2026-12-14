"""Repaint the drape and the rolling target in rest coordinates. No screen-space decals."""

from math import atan2, acos, pi, sin, cos, tau

import bpy
import numpy as np
from PIL import Image, ImageDraw


def dye(mat, silk):
    nt = mat.node_tree
    paint = nt.nodes.new("ShaderNodeTexImage")
    image = bpy.data.images.new(mat.name, *silk.size)
    image.pixels.foreach_set((np.asarray(silk.convert("RGBA"), dtype="f")[::-1] / 255).ravel())
    image.update()
    paint.image = image
    bs = nt.nodes["Principled BSDF"].inputs
    nt.links.new(paint.outputs[0], bs["Base Color"])
    bs["Roughness"].default_value = 0.56
    bs["Sheen Weight"].default_value = 0.19


def petal(d, x, y, size, n=5):
    for i in range(n):
        a = i * tau / n - 0.5 * pi
        for r, c in [(1, "#721332"), (0.91, "#ffb737"), (0.75, "#dc3b21"), (0.52, "#fa8451")]:
            d.polygon(
                [
                    (x + size * r * (u * cos(a) + v * sin(a)), y + size * r * (u * sin(a) - v * cos(a)))
                    for u, v in [
                        (0, 0),
                        (0.4, 0.28),
                        (0.81, 0.32),
                        (1, 0.13),
                        (0.94, 0),
                        (1, -0.13),
                        (0.81, -0.32),
                        (0.4, -0.28),
                    ]
                ],
                c,
            )
    for f, c in [(0.34, "#690d35"), (0.27, "#fdda68"), (0.17, "#00716a"), (0.093, "#eeffad")]:
        r = f * size
        d.ellipse((x - r, y - r, x + r, y + r), c)


def mantle(mesh):
    # 43 irregular x-sections by 49 cross-loops, before the appliqued relief cords.
    assert len([q for q in mesh.polygons if q.material_index == 3]) == 42 * 48
    tile = Image.new("RGB", (1536, 864), "#bd0f29")
    d = ImageDraw.Draw(tile)
    for y in range(864):
        t = y / 864
        d.line(
            (0, y, 1536, y),
            (round(134 + 69 * sin(t * pi) + 30 * cos(11 * t)), 10, round(32 + 15 * cos(9 * t))),
        )
    for band in [80, 282, 531, 744]:
        for mid in range(-128 if band in (80, 531) else 0, 1680, 256):
            y = band + 37 * sin(mid * 0.017)
            for side in [-1, 1]:
                x = mid + side * 88
                path = [
                    (x + side * (76 - q * 1.55) * cos(q * 0.243), y + (55 - q) * sin(q * 0.243))
                    for q in range(41)
                ]
                for w, color in [(40, "#92142b"), (29, "#ea5b20"), (12, "#ffc149"), (5, "#ffe593")]:
                    d.line(path, color, w, joint="curve")
                for k in range(3):
                    x = mid + side * (54 + 22 * k)
                    d.polygon(
                        [
                            (x, y - 47),
                            (x + side * 17, y - 75),
                            (x + side * 52, y - 80),
                            (x + side * 28, y - 54),
                        ],
                        "#ed961e",
                    )
            petal(d, mid, y, 77 if band == 282 else 58)
    for k in range(-850, 1540, 10):
        d.line((k, 0, k + 740, 864), "#cf4331", 1)
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        if face.material_index != 3:
            continue
        for j in face.loop_indices:
            idx = mesh.loops[j].vertex_index
            assert idx < 43 * 49
            v = mesh.vertices[idx].co
            uv[j].uv = ((v.x + 0.72) / 1.165, 1 - abs(idx % 49 - 24) / 24)
    dye(mesh.materials[3], tile)


def brocade(ball):
    tile = Image.new("RGB", (1536, 768), "#dc2423")
    d = ImageDraw.Draw(tile)
    for k in range(8):
        x = 192 * k
        d.rectangle((x, 0, x + 192, 768), ["#bf1129", "#8b1230", "#e53922", "#07585c"][k % 4])
        for sx in (x + 12, x + 180):
            d.line((sx, 0, sx, 768), "#ffcd44", 8)
        for j in range(9):
            y = 46 + j * 83
            d.polygon(
                [(x + 96, y - 71), (x + 163, y), (x + 96, y + 71), (x + 29, y)], outline="#f0aa39", width=6
            )
        petal(d, x + 96, 398 if k % 2 else 306, 90)
    mesh = ball.data
    uv = mesh.uv_layers.new(name="八瓣花球").data
    for face in mesh.polygons:
        if face.material_index != 2:
            continue
        points = [mesh.vertices[i].co.normalized() for i in face.vertices]
        us = [atan2(p.z, p.y) / tau % 1 for p in points]
        seam = max(us) - min(us) > 0.5
        for j, p, u in zip(face.loop_indices, points, us):
            uv[j].uv = (u + int(seam and u < 0.5), acos(p.x) / pi)
    mesh.materials[2] = mesh.materials[2].copy()
    dye(mesh.materials[2], tile)

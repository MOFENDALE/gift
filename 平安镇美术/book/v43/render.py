"""Rebuild the silent 7-second test from the approved source art with Pillow and NumPy."""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent / 'v42' / 'art'
LOAF = Image.open(ART / 'loaf4.png').convert('RGB')
CLOSED = Image.open(ART / 'bliss3.png').convert('RGB')
FPS = 30
FRAMES = 7 * FPS
SIZE = 832
assert LOAF.size == (SIZE, SIZE) and CLOSED.size == (800, 800)


def ease(value):
    u = np.clip(value, 0, 1)
    return u * u * (3 - 2 * u)


def pulse(t, start, peak, release, end):
    return ease((t - start) / (peak - start)) * ease((end - t) / (end - release))


def patch(x, y, cx, cy, rx, ry, core=0.35):
    radius = np.hypot((x - cx) / rx, (y - cy) / ry)
    return ease((1 - radius) / (1 - core))


# Measured outside edges of each eye on loaf4. The fringe crosses the iris
# while the lower ring and the two gold nose ornaments stay on the skull.
EYES = [
    ((330, 275, 474, 446),
     [343, 346, 353, 364, 378, 395, 410, 425, 440, 452, 462, 469, 471],
     [366, 335, 314, 303, 297, 294, 296, 301, 312, 327, 343, 361, 379],
     [366, 386, 405, 418, 428, 435, 436, 435, 431, 424, 413, 398, 379],
     (343, 237, 437, 287)),
    ((616, 290, 721, 448),
     [622, 624, 628, 635, 645, 656, 667, 679, 691, 701, 707, 711],
     [388, 370, 353, 340, 328, 319, 313, 310, 311, 315, 329, 363],
     [388, 408, 421, 430, 438, 441, 440, 435, 426, 412, 393, 363],
     (603, 239, 665, 289)),
]


def eyelid(box, positions, top, bottom, swatch, amount, far):
    # Sample the ivory lid from the closed-eye artwork. Track the lash
    # along both arches; its outer tips sweep down with the white tufts.
    left, up, right, down = box
    y, x = np.mgrid[up:down, left:right]
    roof = np.interp(x, positions, top)
    floor = np.interp(x, positions, bottom)
    # Widen over the original lash tips and feather only over surrounding fur.
    if far:
        left_edge = np.interp(y, [292, 335, 380, 408, 449], [651, 626, 619, 621, 644])
        right_edge = np.interp(y, [292, 334, 389, 444], [719, 719, 719, 695])
        top_edge = np.interp(x, [615, 626, 651, 673, 707, 720], [395, 337, 314, 296, 300, 319])
    else:
        left_edge = np.interp(y, [285, 316, 370, 411, 445], [331, 333, 332, 344, 382])
        right_edge = np.interp(y, [280, 308, 344, 389, 448], [432, 452, 471, 474, 443])
        top_edge = np.interp(x, [330, 347, 395, 434, 452, 474], [283, 285, 278, 292, 311, 362])
    center, curve = (656, 0.008) if far else (411, 0.0055)
    closed_edge = (427 if far else 420) - curve * (x - center)**2
    outer = 696 if far else 360
    length = (x - outer) * (1 if far else -1)
    edge = roof + (closed_edge - roof) * amount
    edge = np.where(length > 0, edge[0, outer-left] - 0.32*length, edge)
    sides = np.minimum(x-left_edge, right_edge-x)
    coverage = ease(sides/5) * ease((y-top_edge)/9) * ease((floor-y+7)/6)
    shade = CLOSED.crop(swatch).resize((right-left, down-up), Image.Resampling.BICUBIC)
    pigment = np.asarray(shade, dtype=float)
    # Shade at the root blends the closed-eye swatch into the eyebrow.
    pigment -= (1-ease((y-top_edge)/37))[..., None] * [1, 27, 37]
    dist = y - edge
    width = 4 + 3 * amount
    stroke = ease((width + 1 - abs(dist)) / 2) * ease((12-length)/11)
    root = edge[0, outer-left]
    wing = np.zeros_like(edge)
    for slope, reach in [(-0.52, 21), (0.14, 15)]:
        taper = width * (1 - length / reach)
        tip = ease((taper + 1 - abs(y - root - slope*length)) / 2)
        wing = np.maximum(wing, tip * ease((length+5)/5))
    wing = np.maximum(wing, stroke) * ease((x-left-1)/4) * ease((right-1-x)/4)
    ink = wing * ease((sides+4)/7)
    paint = coverage * ease((1-dist+ease((amount-0.92)/0.08)*46)/2)
    source = np.asarray(LOAF.crop(box), dtype=float)
    fill = source + (pigment-source) * paint[..., None]
    color = fill + (np.array([65, 10, 8])-fill) * ink[..., None]
    pixels = source + (color-source) * ease(amount/0.15)
    return Image.fromarray(np.rint(pixels).astype('uint8'))


def face(t):
    amount = max(pulse(t, 0.56, 0.66, 0.71, 0.86),
                 pulse(t, 4.31, 4.47, 4.59, 4.86),
                 pulse(t, 5.83, 5.93, 5.96, 6.09))
    if amount == 0:
        return LOAF
    image = LOAF.copy()
    for index, eye in enumerate(EYES):
        image.paste(eyelid(*eye, amount, index == 1), eye[0])
    return image


# Inverse mesh: transform the original texture once per frame. Foot contacts
# use the identity map. Feather only through the mane, collar and shoulder.
STEP = 8
Y, X = np.mgrid[0:SIZE+1:STEP, 0:SIZE+1:STEP].astype(float)
HEAD = ease((np.interp(X, [240, 330, 477, 499, 527, 602, 760],
                       [490, 592, 600, 612, 645, 598, 578]) - Y) / 103)
HEAD *= ease((X - 182) / 107)
RIBS = patch(X, Y, 255, 417, 122, 169)
TAIL = ease((477 - Y)/110) * ease((Y-267)/51) * ease((238-X)/50) * ease((X-56)/35)
TAIL *= ease((584-X-Y)/48)
BOXES = [(x, y, x+STEP, y+STEP) for y in range(0, SIZE, STEP) for x in range(0, SIZE, STEP)]


def mesh(t):
    breath = math.sin(t*math.tau*2/7) + 0.17*math.sin(t*math.tau*4/7)
    look = pulse(t, 1.40, 1.60, 4.35, 5.66)
    lift = pulse(t, 1.56, 2.23, 4.24, 5.76)
    tilt = pulse(t, 2.30, 3.02, 3.82, 5.05)
    twitch = pulse(t, 1.05, 1.21, 1.24, 1.53)
    settle = pulse(t, 5.54, 5.88, 5.91, 6.40)
    angle = math.radians(5.6*tilt - 1.3*lift + 0.7*pulse(t, 2.66, 2.94, 2.97, 3.29))
    dx = X - 500 + 3*lift + 4*tilt
    dy = Y - 410 + 2.5*breath + 25*lift - 4*settle
    u = 500 + dx*math.cos(angle) + dy*math.sin(angle)
    v = 410 - dx*math.sin(angle) + dy*math.cos(angle)
    # Ears hear the step separately, before the head rises.
    near = patch(u, v, 286, 109, 132, 158)
    far = patch(u, v, 704, 123, 100, 147)
    flick = twitch + 0.44*pulse(t, 3.34, 3.48, 3.49, 3.77)
    reply = pulse(t, 1.24, 1.40, 1.43, 1.78)
    u += near*(17*flick - 5*lift) - far*(13*reply - 4*lift)
    v += near*(7*flick + 3*look) + far*(6*reply + 3*look)
    # Only the gaze moves within the rings. Leave the lower rims anchored.
    iris = patch(u, v, 417, 369, 55, 68, 0.46) + patch(u, v, 656, 383, 39, 57, 0.44)
    iris *= 1 - pulse(t, 4.29, 4.45, 4.62, 4.91)
    u += iris*(3*look - 1.5*tilt)
    v += iris*(6*look + 1.5*tilt)
    whisker = patch(u, v, 329, 493, 75, 71) + patch(u, v, 713, 512, 58, 68)
    v += whisker*(2.4*math.sin(7*(t-1.75))*lift)
    tail_beat = pulse(t, 1.86, 2.41, 2.55, 3.14) - 0.35*pulse(t, 2.90, 3.28, 3.36, 4.12)
    tail_beat += 0.46*pulse(t, 4.18, 4.57, 4.62, 5.34)
    swing = TAIL*(0.20*tail_beat + 0.023*breath)
    sx = X + HEAD*(u-X) + (465-Y)*swing - 2*RIBS*breath
    sy = Y + HEAD*(v-Y) + (X-161)*swing + RIBS*(3*breath + 6*lift)
    edge = ease((SIZE-X)/46) * ease(Y/36)
    points = np.stack((X+(sx-X)*edge, Y+(sy-Y)*edge), axis=-1)
    # Keep the warp one-to-one. A folded cell can duplicate a distant tuft.
    quads = np.stack((points[:-1, :-1], points[1:, :-1], points[1:, 1:], points[:-1, 1:]), axis=2)
    edges = quads - np.roll(quads, 1, axis=2)
    previous = np.roll(edges, 1, axis=2)
    assert (edges[..., 0]*previous[..., 1] > edges[..., 1]*previous[..., 0]).all(), t
    return list(zip(BOXES, quads.reshape(-1, 8).tolist()))


def frame(number):
    t = number / FPS
    return face(t).transform(LOAF.size, Image.Transform.MESH, mesh(t), Image.Resampling.BICUBIC)


def encode(ffmpeg, target):
    assert frame(0).tobytes() == frame(FRAMES).tobytes() == LOAF.tobytes()
    command = [ffmpeg, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{SIZE}x{SIZE}', '-r', str(FPS), '-i', 'pipe:0', '-an', '-c:v',
               'libx264', '-crf', '13', '-pix_fmt', 'yuv420p', '-g', '15', '-movflags', '+faststart', str(target)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for number in range(FRAMES):
            image = frame(number)
            # Both supporting paws stay planted, even at maximum head tilt.
            for box in [(360, 622, 492, 708), (606, 608, 725, 672)]:
                assert image.crop(box).tobytes() == LOAF.crop(box).tobytes(), number
            encoder.stdin.write(image.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('Video encoding failed')


if __name__ == '__main__':
    encode(sys.argv[1], Path(sys.argv[2]))

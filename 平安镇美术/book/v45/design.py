"""Model sheets. Use v44 on PYTHONPATH; no model, clipboard or network at export."""

import cv2 as cv
import numpy as np
from fur import EAR, HERE, Stage, a, ease, source
from PIL import Image
from score import pose

ART = HERE / "art"


def grade(img):
    # Transfer the deeper red back toward the warm vermilion of the master.
    paper = np.float32([255, 249, 239])
    c = img.astype("float32")
    white = ease((c[:, :, 1] - 214) / 41)
    d = ease((c[:, :, 0] - c[:, :, 1]) / 82)
    c += d[:, :, None] * [-9, 13, 13]
    c += white[:, :, None] * ([0, -3, -9])
    mask = a.silhouette(img)
    mask = cv.GaussianBlur(mask, (5, 5), 0.95).astype("float32") / 255
    return np.clip(
        c * mask[:, :, None] + (1 - mask[:, :, None]) * paper, 0, 255
    ).astype("uint8")


def groom(pic, name):
    # Borrow only the high frequency brushwork from the flank and belly originals.
    # Sweep the tufts around each haunch, not across the ink or jewellery.
    regions = {
        "side": [
            (240, 650, 114, 163, -0.25),
            (531, 690, 93, 165, 0.4),
            (374, 699, 100, 46, 0.6),
        ],
        "back": [
            (394, 299, 118, 150, -0.35),
            (537, 298, 101, 132, 0.58),
            (347, 576, 129, 152, -0.38),
            (534, 558, 111, 136, 0.49),
        ],
        "rear": [
            (487, 287, 132, 138, -0.32),
            (568, 308, 81, 100, 0.56),
            (492, 656, 136, 162, 0.4),
            (328, 653, 78, 132, -0.5),
        ],
        "soft": [(422, 662, 94, 115, -0.37), (799, 842, 62, 51, 0.56)],
    }
    for cx, cy, w, h, r in regions[name]:
        ivory = name == "side" and cy == 699
        patch = (
            source("ribs2")[463:636, 347:553]
            if ivory
            else source("stand2")[590:728, 179:255]
        )
        plane = cv.cvtColor(patch, cv.COLOR_RGB2GRAY).astype("float32")
        brush = plane - cv.GaussianBlur(plane, (0, 0), 4)
        block = pic[cy - h : cy + h, cx - w : cx + w]
        y, x = np.mgrid[-h:h, -w:w].astype("float32")
        x /= w
        y /= h
        shift = x + r * y + 0.24 * x * y
        k = cv.remap(
            brush,
            (0.5 + 0.38 * shift) * brush.shape[1]
            if ivory
            else (0.47 + 0.71 * y - 0.22 * x) * brush.shape[1],
            (0.5 + 0.46 * y) * brush.shape[0]
            if ivory
            else (0.47 - 0.64 * shift) * brush.shape[0],
            cv.INTER_CUBIC,
            borderMode=cv.BORDER_REFLECT_101,
        )
        tint = (
            ease((block[:, :, 1].astype("float32") - 141) / 53)
            if ivory
            else ease((block[:, :, 0].astype("float32") - block[:, :, 1] - 86) / 65)
        )
        amt = (
            tint
            * ease((1 - x * x - y * y) / 0.65)
            * (0.56 if ivory else 0.23 if cy < 400 else 0.31)
        )
        block[:] = np.clip(np.rint(block + (k * amt)[:, :, None]), 0, 255).astype(
            "uint8"
        )


def setting(name):
    orig = {
        "front": "bfront",
        "stand": "stand2",
        "side": "sbare",
        "back": "bback",
        "rear": "rear3",
        "curl": "sleep3",
    }
    pic = grade(source(orig[name]))
    if name in ("rear", "back", "side"):
        groom(pic, name)
    if name == "stand":
        # Keep the face and flame of C intact. The standing anatomy was painted from V42/stand.
        pic = cv.resize(pic, (1280, 1280), interpolation=cv.INTER_LANCZOS4)
        field = EAR.copy()
        field[:623, 331:] = 255
        field[613:655, 401:] = 255
        field[655:673, 440:] = 255
        field = cv.GaussianBlur(field, (3, 3), 0.8)
        pic = cv.blendLinear(
            a.C, pic, field.astype("float32") / 255, 1 - field.astype("float32") / 255
        )
    if name == "curl":
        # Reduce the magenta cast of this individual study, not of its white whiskers.
        d = cv.subtract(pic[:, :, 0], pic[:, :, 1])
        pic[:, :, 2] = cv.subtract(pic[:, :, 2], cv.convertScaleAbs(d, alpha=0.19))
        pic[:, :, 0] = cv.add(pic[:, :, 0], cv.convertScaleAbs(d, alpha=0.065))
    return Image.fromarray(pic)


def prone(kind):
    p = pose(0)
    p.kind = kind
    p.x = 960
    p.y = 941
    p.s = 0.94
    p.breath = 0
    p.gy = -6
    p.gx = -4
    st = Stage(p, 1920)
    st.lag = p
    body = grade(source("flank"))
    ink = a.silhouette(body)
    # Keep the rump, tucked thigh, tail root and toes of this actual lying study.
    # Replace the model's amber toe tips with the planted paw's vermilion pigment.
    y, x = np.mgrid[0:896, 0:896].astype("float32")
    tips = (
        ease((x - 621) / 41)
        * ease((y - 552) / 80)
        * ease((body[:, :, 1].astype("float32") - 42) / 96)
    )
    tips *= ease((body[:, :, 0].astype("float32") - body[:, :, 2]) / 87)
    body[:] = body * (1 - tips[..., None] * [0.19, 0.70, 0.49])
    m = cv.min(
        ink,
        a.mask(
            [
                (0, 231),
                (284, 261),
                (350, 376),
                (440, 402),
                (478, 415),
                (515, 513),
                (562, 592),
                (611, 601),
                (699, 628),
                (735, 636),
                (814, 600),
                (887, 573),
                (880, 764),
                (32, 751),
            ],
            ink.shape,
        ),
    )

    def layout(x, y):
        return (x + 126) / 1.44, (y - 151) / 1.50

    st.shade(509, 1180, 824, 78, 0.28)
    st.shade(441, 1171, 430, 39, 0.28)
    st.paint(body, m, (-167, 477, 1190, 1244), layout)
    if kind != "rest":
        below = st.rgb.copy()
        st.trunk()
        # The top of the torso is concealed under the cub's scapula, not a painted seam.
        y, x = np.ogrid[:1080, :1920]
        reveal = ease((y - (639 if kind == "down" else 692)) / 40) * ease(
            (x - 372) / 54
        )
        if kind == "down":
            # Keep the golden whorl inside the existing belly silhouette, not the rear paw.
            reveal *= ease((x - 571) / 61) * (
                1 - ease((y - 846 + 0.0016 * (x - 760) ** 2) / 19)
            )
        st.rgb = cv.blendLinear(
            st.rgb, below, reveal.astype("float32"), (1 - reveal).astype("float32")
        )
    # Foreground haunch takes the weight. Its inside edge is the inked crease in flank.png.
    left = a.mask(
        [
            (0, 197),
            (179, 206),
            (251, 396),
            (287, 455),
            (307, 499),
            (315, 518),
            (320, 535),
            (317, 559),
            (309, 587),
            (291, 611),
            (267, 629),
            (239, 636),
            (217, 639),
            (228, 682),
            (211, 712),
            (5, 737),
        ],
        m.shape,
    )
    right = a.mask(
        [
            (428, 417),
            (458, 418),
            (523, 445),
            (660, 516),
            (874, 574),
            (880, 772),
            (455, 738),
            (461, 661),
            (448, 635),
            (441, 605),
            (434, 593),
            (430, 549),
        ],
        m.shape,
    )
    st.paint(body, cv.min(m, cv.max(left, right)), (-167, 477, 1190, 1244), layout)
    st.head()
    crop = st.rgb[24:1056, 148:1772]
    if kind == "soft":
        groom(crop, kind)
    return Image.fromarray(crop)


if __name__ == "__main__":
    for name in ["front", "stand", "side", "rear", "back", "curl"]:
        im = setting(name)
        im.save(ART / f"{name}.png")
    for kind in ["rest", "soft", "down"]:
        im = prone(kind)
        im.save(ART / f"{kind}.png")
    setting("stand").save(ART / "free.jpg", subsampling=0, quality=97)
    worn = np.array(
        Image.open(HERE.parent / "v42/art/stand.png")
        .convert("RGB")
        .resize((1280, 1280), Image.Resampling.LANCZOS)
    )
    # Align the expression in the garment study with the bare pose; don't recolour the head.
    field = EAR.copy()
    field[:606, 335:] = 255
    field[498:748, 478:] = 255
    field = cv.GaussianBlur(field, (5, 5), 1).astype("float32") / 255
    Image.fromarray(cv.blendLinear(a.C, worn, field, 1 - field)).save(
        ART / "wear.jpg", quality=97, subsampling=0
    )

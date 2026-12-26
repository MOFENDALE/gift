"""其余三张各自从 V52 起笔。坐标按 1024，成图二倍。"""

from PIL import Image

from .brush import palette
from .pen import Pen
from .portraits import (
    body_jewel,
    crest,
    drop,
    iris,
    petal_brow,
    stitch,
    stitched_bloom,
)
from .regalia import (
    blade,
    brocade,
    coin,
    eyebrow,
    pinion,
    sun,
    whisker,
    wing,
)
from .silk import leaf, peach_coin, peach_pin


def bezel(p, lion):
    if lion == "pink":
        p.oval(
            0,
            0,
            34,
            34,
            (-11, -18, 42, 51, "FFFFF5", "FFE5D9", "F08F97"),
            2.4,
            "9A4733",
        )
        p.path("M-32 6 Q0 35 31 5 Q28 30 -8 31 Q-25 27 -32 6", "DD657B", alpha=0.54)
        p.oval(-13, -12, 9, 8, "FFFFF4")
        p.oval(5, -18, 3.5, 3.5, "FFF8E1")
    else:
        coin(p.at(0, 0, 0.435), lion, True)


def pin(p, lion):
    if lion == "pink":
        peach_pin(p.at(0, 0, 1.15))
    else:
        wing(p, lion)


def pendant(p, lion):
    if lion in ("pink", "white", "jade"):
        c = {"white": "309EDE", "pink": "DB3063", "jade": "24BC99"}[lion]
        drop(p.at(-20, 32, 0.61, 28), c)
        if lion != "jade":
            drop(p.at(-4, 40, 0.55, 10), c)
    if lion == "pink":
        peach_coin(p.at(0, 0, 0.508, 0, 0.58))
    else:
        coin(p.at(0, 0, 0.504, 0, 0.57), lion)


def sweep(p, lion):
    # Across the exposed outer cheek the white tips come to a point, with
    # only the underside picked out in blue. Nose end blends into white wool.
    if lion == "white":
        p.path(
            "M-148 -69 Q-118 -2 -24 -17 L-37 -9 Q-5 -7 39 -26 Q15 -1 -6 2 L8 5 Q-71 54 -114 21 L-99 22 Q-160 3 -148 -69",
            (-107, -29, 108, 92, "FFFFFF", "E0F2FF", "A7CDEC"),
            1.4,
            "7D93B6",
        )
        p.path(
            "M-143 -43 Q-116 2 -20 -10 Q-115 20 -143 -43 M-113 6 Q-59 29 15 -10 Q-66 45 -113 6",
            "FFFFFF",
        )
    elif lion == "gold":
        p.path(
            "M-114 -7 Q-128 -40 -95 -45 C-61 -49 -59 -1 -91 -12 Q-78 -18 -87 -27 Q-105 -34 -101 -11 Q-77 17 -27 -3 Q-79 34 -114 -7",
            (-75, -29, 66, 75, "FFEB93", "F6B540", "B35922"),
            1.5,
            "B25F22",
        )
    elif lion == "jade":
        p.path(
            "M-115 -61 Q-173 -17 -119 14 Q-91 40 -46 25 Q-108 14 -115 -61",
            (-108, -25, 92, 78, "FDFBF1", "D6F2D7", "75CEB4"),
            2.4,
            "235253",
        )
        p.path("M-111 -24 Q-109 15 -63 28 Q-126 15 -111 -24", "FEFFDE")


def front(p, lion):
    # The plume stands behind the left cheek in the frontal original.
    tail(p, lion, "front")
    for x, y, flip in [(400, 386, 1), (678, 377, -1)]:
        iris(p.at(x, y, 0.443 * flip, -2 * flip, 0.453), lion)
    for x, y, s in [(377, 280, 1), (698, 268, -1)]:
        q = p.at(x, y, s, 4 * s, 1)
        if lion == "pink":
            petal_brow(q.at(-18, -9, 0.455, -7, 0.483))
            q.path("M-67 50 Q-27 34 21 55 Q-38 44 -94 14 Q-99 45 -67 50", "5A1D36")
            q.path("M-47 58 Q-72 52 -85 30 Q-82 53 -74 59", "5A1D36")
        elif lion == "black":
            eyebrow(q.at(-3, -4, 1.13, -1, 1.05), lion)
            q.path("M-86 23 Q-44 13 24 56 Q-58 24 -64 41 L-51 40 L-82 43Z", "211B2F")
        else:
            eyebrow(q.at(-6, -7, 0.982, -6, 0.84), lion)
            q.path("M-85 28 Q-64 48 -17 41 Q-74 61 -85 28", palette(lion)["ink"])
    bezel(p.at(536, 293), lion)
    crest(p.at(554, 95, 0.48, 15), lion)
    pin(p.at(308, 223, 0.734, -22), lion)
    pin(p.at(745, 209, -0.49, 22, 0.49), lion)
    if lion == "black":
        whisker(p.at(399, 514, 1.48, -5, 1.44), lion)
        whisker(p.at(669, 514, -1.46, 5, 1.44), lion)
    else:
        sweep(p.at(403, 515, 0.858), lion)
        sweep(p.at(672, 515, -0.858, 0, 0.858), lion)
    if lion in ("pink", "white", "jade"):
        c = {"white": "4683DF", "pink": "D64162", "jade": "28AA90"}[lion]
        drop(p.at(265, 440, 0.47, 42), c)
        drop(p.at(785, 439, 0.41, -48), c)
        if lion != "jade":
            drop(p.at(267, 444, 0.445, 18), c)
    for x, y, s in ((345, 682, 1), (703, 682, -1)):
        body_jewel(p.at(x, y, s * 0.457, 6 * s, 0.457), lion)
    if lion == "black":
        p.path(
            "M234 910 Q260 875 270 904 Q251 892 234 910 M265 926 Q278 882 307 909 Q282 901 265 926 M326 924 Q340 889 366 918 Q345 913 326 924 M689 928 Q703 888 731 921 Q707 909 689 928 M747 910 Q763 891 784 920 Q770 908 747 910 M685 863 Q747 872 791 846 Q779 878 685 863 M250 856 Q309 885 356 867 Q313 896 250 856",
            "929EC2",
            alpha=0.72,
        )


def tail(p, lion, view):
    # The clip sits just inside the original tufts, keeping their ink edge visible.
    rect, outline, pose = {
        "front": (
            (58, 307, 294, 666),
            "M122 344 Q164 329 198 373 L196 346 Q225 364 237 417 L238 393 Q246 446 268 456 L264 497 Q259 555 243 631 Q223 647 187 648 L201 636 Q131 651 91 590 L106 593 C42 509 89 446 120 418 L122 464 C127 415 155 392 122 344",
            (180, 490, 1.06, -11, 1.4),
        ),
        "03": (
            (50, 400, 244, 632),
            "M68 491 L76 505 Q87 441 137 412 Q134 442 195 489 L196 474 Q242 503 224 563 Q183 600 175 619 Q142 636 99 610 L112 608 Q75 598 66 564 L82 571 Q55 546 68 491",
            (150, 515, 1, -8, 1.07),
        ),
        "back": (
            (690, 493, 964, 805),
            "M708 743 Q697 676 788 611 L780 633 Q892 589 850 521 Q892 537 908 579 L910 558 Q970 620 922 695 L941 692 Q901 778 804 769 L824 780 Q727 789 708 743",
            (831, 662, -1.33, 34, 1.26),
        ),
    }[view]
    x, y = rect[:2]
    box = tuple(v * 2 for v in rect)
    live = p.image.crop(box)
    mask = Image.new("RGB", live.size)
    Pen(mask).at(-2 * x, -2 * y, 2).path(outline, "FFFFFF")
    plume(Pen(live).at(-2 * x, -2 * y, 2).at(*pose), lion)
    p.image.paste(live, box, mask.getchannel(0))


def plume(p, lion):
    # Outer dark rim remains from each original. Lay the pale locks down
    # over it, following the flow all the way to the tip.
    if lion == "pink":
        p.path(
            "M-70 -9 Q-78 -82 -9 -97 Q-11 -71 37 -37 Q44 -32 34 -51 Q67 -23 66 12 Q34 81 -28 53 Q-64 32 -73 12 Q-53 37 -19 30 Q-56 10 -66 -36",
            (-33, -51, 99, 122, "FFFBE8", "FFC4B8", "F36F87"),
        )
        p.path(
            "M-68 -23 Q-62 -67 -15 -91 Q-41 -55 -14 -23 L-33 -44 Q-19 -13 16 4 Q-49 -12 -44 -57 M13 22 Q56 16 49 -23 Q64 11 13 22",
            "FFF4E5",
        )
        p.path("M-59 34 Q-17 70 42 18 Q24 76 -59 34", "FF9D9C", alpha=0.76)
        leaf(p.at(17, 63, 0.56, -56))
        leaf(p.at(19, 63, 0.58, 18), True)
        p.bead(19, 63, 8)
    if lion == "black":
        p.path(
            "M-54 -32 Q-50 -73 -9 -95 Q-44 -76 -35 -31 L-46 -50 Q-51 -45 -54 -32 M-57 -9 Q-14 29 23 2 Q5 32 -57 -9",
            (-39, -47, 92, 97, "B6B4C6", "79758A", "4A485F"),
        )
        p.path(
            "M-58 14 Q-46 31 -14 29 L-44 -12 L13 3 L5 -14 L65 23 L21 10 L28 23 L-20 7 L3 41 Q-45 53 -58 14",
            (-48, -16, 86, 68, "FFF1AC", "FECA58", "DE942A"),
            2,
            "925022",
        )
        p.bead(40, 39, 7)
    if lion == "gold":
        p.path(
            "M-65 3 Q-76 -45 -14 -98 C-30 -53 47 -40 33 24 Q14 5 2 -14 Q-11 39 -58 21 L-46 16 Q-68 16 -71 -27",
            (-14, -53, 47, 88, "FFFFE8", "FFF6B2", "FEC045"),
        )
        p.path(
            "M-28 -67 C-32 -38 -5 -38 3 -3 Q-32 -29 -28 -67 M-57 -5 Q-23 24 17 17 Q-27 44 -57 -5",
            "FFFDD7",
        )
        sun(p.at(16, 54, 0.356))
    if lion == "white":
        for x, y, a, s in [(6, 54, -37, 1.14), (6, 59, -4, 1.55), (6, 54, 29, 1.21)]:
            pinion(p.at(x, y, s, a))
        p.bead(7, 59, 13, "39B4DE", "2E4578")
    if lion == "jade":
        p.path(
            "M-63 -22 Q-51 -79 -13 -89 Q-31 -60 23 9 Q-16 -24 -40 -7 L-38 -27Z",
            (-13, -72, 49, 84, "E6FFC6", "83F1B5", "29B08A"),
        )
        for a in (-54, -15, 39):
            blade(p.at(8, 57, 0.94, a))
        p.bead(8, 56, 11)


def side(p, lion):
    tail(p, lion, "03")
    iris(p.at(729, 363, 0.44, -4, 0.49), lion)
    if lion == "pink":
        petal_brow(p.at(644, 258, 0.545, 1))
        p.path("M651 324 Q616 321 614 290 Q640 315 708 295 Q678 317 627 326Z", "631A34")
    else:
        eyebrow(p.at(681, 272, 1.074, -2, 1.14 if lion == "black" else 0.9), lion)
    if lion == "black":
        whisker(p.at(664, 504, 1.42, -5, 1.36), lion)
        whisker(p.at(849, 470, -0.73, -5, 0.686), lion)
        p.path(
            "M142 925 Q167 889 183 917 Q157 904 142 925 M199 921 Q221 891 241 931 Q223 910 199 921 M568 893 Q619 872 628 915 Q607 890 568 893 M637 888 Q671 884 683 925 Q665 898 637 888 M514 839 Q562 865 603 838 Q569 874 514 839",
            "8E97C2",
            alpha=0.78,
        )
    else:
        sweep(p.at(674, 503, 0.91), lion)
    bezel(p.at(824, 276, 0.46, -19, 0.97), lion)
    crest(p.at(736, 100, 0.51, 16), lion)
    pendant(p.at(514, 399), lion)
    pin(p.at(527, 241, 0.73, -15), lion)
    c = palette(lion)
    p.path(
        "M198 601 Q224 662 295 612 Q340 661 377 629 Q419 669 484 620 Q480 657 434 671 Q387 654 372 674 Q332 717 303 674 Q288 674 259 692 Q212 713 164 665Z",
        (231, 664, 223, 76, c["light"], c["main"], c["deep"]),
    )
    p.path(
        "M199 602 Q224 662 295 612 Q332 663 377 629 Q432 670 481 625 Q436 684 373 642 Q328 677 293 629 Q207 663 199 602",
        c["ink"],
        alpha=0.24,
    )
    if lion == "pink":
        stitch(
            p,
            "M179 665 Q206 680 256 655 Q284 635 334 663 Q359 677 387 652 Q363 689 324 663 Q273 645 246 665 Q193 694 179 665 M240 667 Q193 674 209 695 Q223 692 240 667 M272 646 Q306 638 310 659 Q273 656 272 646",
        )
        stitched_bloom(p, 235, 662, 0.308, -7)
        stitched_bloom(p, 338, 666, 0.262, 9)
    else:
        brocade(p.at(240, 663, 0.49, -9, 0.39), lion)
        brocade(p.at(348, 665, 0.42, -11, 0.34), lion)
    body_jewel(p.at(549, 691, 0.45, -2), lion)


def back(p, lion):
    # The larger comb sits on the lion's right. Its clasp shows behind the ear
    # in this view. The rest of the spray stays on the far side of the head.
    pin(p.at(722, 237, 0.497, 43), lion)
    crest(p.at(519, 70, -0.45, -13, 0.45), lion)
    tail(p, lion, "back")
    c = palette(lion)
    p.path(
        "M303 639 Q345 700 452 645 Q525 673 586 641 Q630 672 683 655 Q664 666 662 677 Q621 695 577 682 Q528 703 515 670 Q482 699 372 677 Q325 719 257 684 Q277 653 303 639",
        (389, 658, 288, 64, c["light"], c["main"], c["deep"]),
    )
    if lion == "pink":
        for dx, s in [(370, 1), (654, -1)]:
            q = p.at(dx, 675, s, 0, 1)
            stitch(
                q,
                "M-64 2 Q-33 -14 5 -6 Q67 4 103 -12 Q60 11 7 -1 Q-32 -11 -64 2 M25 -2 Q4 13 -9 5 Q6 3 25 -2 M40 -2 Q55 -20 67 -14 Q58 -5 40 -2",
            )
            stitched_bloom(q, -32, -1, 0.225, 16)
            stitched_bloom(q, 59, -3, 0.233, -12)
        # Peach branch hairline below the ruff.
        q = p.at(517, 438, 1, -4)
        q.path(
            "M-87 -173 C-146 -43 -43 12 -21 78 Q-49 42 -82 15 Q-139 -64 -87 -173 M125 -109 Q153 -28 46 56 Q108 9 125 -109",
            "FDADB5",
            alpha=0.69,
        )
    else:
        brocade(p.at(431, 672, 0.63, -5, 0.31), lion)
        brocade(p.at(592, 669, -0.59, 4, 0.31), lion)
        if lion == "jade":
            for x, y, a in [(324, 296, -32), (711, 289, 42)]:
                blade(p.at(x, y, 0.85, a))
        if lion == "white":
            p.path(
                "M284 288 Q341 269 404 182 Q370 272 305 293 L329 291 Q306 332 246 329 Q288 322 284 288 M678 240 Q728 312 756 303 Q766 331 798 320 Q761 348 723 310 L735 311 Q704 301 678 240",
                "F8FEF9",
                alpha=0.92,
            )
        if lion == "black":
            p.path(
                "M279 307 L365 256 L343 286 L422 248 L308 326 L329 294 M675 281 L745 317 L713 306 L718 329 L685 305",
                "B0ADBB",
                alpha=0.65,
            )
        if lion == "gold":
            p.path(
                "M403 233 Q378 390 449 427 L427 377 Q470 466 507 500 Q445 460 417 432 Q350 365 403 233",
                "FFED97",
                alpha=0.78,
            )
    # Expose the coloured knot from behind the near coin only.
    if lion in ("pink", "white", "jade"):
        drop(
            p.at(756, 405, 0.58, -24),
            {"pink": "DF3764", "white": "269FD6", "jade": "1FAB87"}[lion],
        )


def other(p, lion, view):
    {"front": front, "03": side, "back": back}[view](p, lion)

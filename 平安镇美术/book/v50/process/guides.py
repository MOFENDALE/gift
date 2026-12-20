"""Recreate hand-edited model inputs and verify against the painted reference files."""

import hashlib
import json
import os
import sys
from pathlib import Path

import aggdraw as agg
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

book = Path(__file__).resolve().parents[1]
root = book.parent / "v42/art"


def layout():
    def ref(s):
        return Image.open(root / (s + ".png")).convert("RGB")

    def sheet():
        return Image.new("RGB", (960, 960), (255, 249, 241))

    def cut(n, p, box, ang=0):
        src = ref(n)
        m = Image.new("L", src.size)
        ImageDraw.Draw(m).polygon(p, fill=255)
        a = np.array(src).astype(int)
        bg = ((a[:, :, 1] > 222) & (a[:, :, 2] > 203)).astype("uint8")
        cv2.floodFill(bg, None, (0, 0), 2)
        m = Image.fromarray(np.where(bg == 2, 0, np.array(m)).astype("uint8"))
        src.putalpha(m.filter(ImageFilter.GaussianBlur(1)))
        return src.crop(box).rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)

    def place(im, x, y, w):
        r = im.resize((w, round(im.height * w / im.width)), Image.Resampling.LANCZOS)
        i.paste(r, (x, y), r.getchannel("A"))

    def line(s, c, w=3, outline="#581910"):
        d = agg.Draw(i)
        d.symbol(
            (0, 0),
            agg.Symbol(s),
            agg.Pen(outline, w) if w else None,
            agg.Brush(c) if c else None,
        )
        d.flush()

    def eyes(x, y, w, h, dx, dy):
        # tilt pupil within its socket
        a = np.array(i)
        sy, sx = np.mgrid[: i.height, : i.width].astype("f")
        u = ((sx - x) / w) ** 2 + ((sy - y) / h) ** 2
        r = np.clip((1 - u) * 1.4, 0, 1)
        i.paste(
            Image.fromarray(cv2.remap(a, sx - r * dx, sy - r * dy, cv2.INTER_CUBIC))
        )

    i = sheet()
    place(
        cut(
            "right4",
            [
                (0, 180),
                (245, 188),
                (264, 391),
                (313, 394),
                (321, 460),
                (473, 500),
                (579, 543),
                (701, 788),
                (0, 788),
            ],
            (0, 185, 708, 780),
        ),
        20,
        153,
        835,
    )
    line("M355 424 Q390 363 457 345 L490 463 L412 497 Z", "#d04821")
    line(
        "M456 545 C484 573 500 613 559 633 L553 616 Q592 662 666 650 L648 635 Q705 648 719 611 L703 611 Q720 564 669 477 L543 478 Z",
        "#fbe5cd",
    )
    line(
        "M468 548 Q514 606 592 620 L573 600 Q649 633 687 607 L673 605 Q713 577 686 543 L676 503 L579 463 Z",
        "#c49175",
        0,
    )
    line(
        "M689 496 Q740 441 749 372 Q752 404 745 422 L759 414 Q763 457 729 493 L743 488 Q713 537 654 549 L661 516 Z",
        "#a22b1e",
    )
    hd = cut(
        "left5",
        [
            (0, 0),
            (487, 0),
            (459, 352),
            (427, 358),
            (333, 433),
            (240, 468),
            (207, 495),
            (60, 461),
            (0, 419),
        ],
        (0, 0, 545, 544),
        22,
    )
    place(hd, 169, 2, 772)
    eyes(518, 420, 43, 56, -5, -3)
    i.save("lookbase.png")
    i = sheet()
    hd = cut(
        "reverse2",
        [(0, 0), (627, 0), (524, 367), (497, 501), (374, 642), (0, 595)],
        (15, 12, 630, 654),
        33,
    )
    bk = cut(
        "right4",
        [
            (150, 490),
            (322, 321),
            (451, 429),
            (387, 588),
            (278, 769),
            (14, 773),
            (20, 568),
        ],
        (14, 320, 453, 777),
        -28,
    )
    line(
        "M316 436 C130 493 66 580 115 674 Q168 753 347 757 L352 715 Q255 719 179 665 C118 619 185 558 269 523 Z",
        "#c53a23",
        5,
    )
    line(
        "M300 456 C97 541 39 685 307 738 Q119 680 163 589 L161 608 Q167 544 239 515 Z",
        "#ec5931",
        0,
    )
    line("M262 439 Q308 301 454 293 L596 338 L665 552 Q555 478 415 492 Z", "#bd3324")
    line(
        "M291 394 Q315 346 357 324 Q406 340 476 320 L493 355 Q425 358 367 348 Q321 386 291 394 Z",
        "#ffbf52",
    )
    place(bk, 120, 146, 602)
    line(
        "M366 498 Q439 580 500 584 L569 560 L661 621 L712 565 L564 402 L422 412 Z",
        "#9a291f",
    )
    line(
        "M458 483 C520 492 509 588 457 652 Q447 688 470 704 Q494 725 548 701 Q576 673 546 652 L553 551 L573 468 Z",
        "#ba3621",
    )
    line(
        "M475 575 Q526 588 553 556 L552 610 Q525 646 464 614 L473 597 L462 591 Z",
        "#fbd9b4",
    )
    line("M467 567 Q501 588 553 555 L552 571 Q528 604 466 586 Z", "#ffb452")
    line(
        "M469 709 Q450 691 469 669 M491 712 Q473 685 496 672 M521 708 Q508 683 526 676",
        None,
    )
    line("M581 467 Q743 317 756 543 L735 641 L693 665 L582 534 Z", "#b63620")
    f = cut(
        "right4",
        [
            (392, 485),
            (514, 502),
            (534, 605),
            (506, 658),
            (562, 753),
            (356, 752),
            (355, 630),
        ],
        (344, 490, 570, 751),
        11,
    )
    line(
        "M671 350 Q755 332 757 421 L774 407 Q785 442 765 476 L775 465 Q772 520 741 548 L689 552 Z",
        "#fcead7",
    )
    line("M648 419 Q758 419 766 568 L710 652 L627 617 L575 500 Z", "#dc4225")
    line("M637 594 Q708 571 757 541 L749 575 Q707 624 642 618 Z", "#ebb352")
    place(f, 542, 468, 299)
    line(
        "M730 528 Q760 575 764 610 L746 605 L755 616 Q742 644 727 640 L734 651 Q671 660 662 622 L679 628 Q726 606 730 528 Z",
        "#d54120",
    )
    line(
        "M665 651 Q711 665 743 623 L766 631 Q766 645 754 649 L767 653 Q754 686 714 687 L719 682 Q671 694 659 681 L674 675 Z",
        "#f9dec7",
    )
    line(
        "M731 530 Q770 570 761 603 L745 588 Q718 640 665 642 L658 618 Q700 612 727 565 L750 579 Z",
        "#ffc866",
    )
    line(
        "M458 643 Q474 631 490 644 Q508 633 520 651 C559 638 563 672 539 696 Q555 651 520 670 Q491 654 478 673 Q463 666 457 683 Z",
        "#d54821",
        0,
    )
    line(
        "M471 622 Q477 627 498 628 L484 634 L509 632 Q545 632 551 616 L548 606 Q513 625 478 601 L463 611 L478 612 Z",
        "#eed0b1",
        0,
    )
    place(hd, 206, 41, 701)
    eyes(568, 381, 44, 53, -5, 10)
    t = cut(
        "run",
        [(48, 230), (210, 288), (223, 391), (185, 429), (60, 460)],
        (48, 236, 228, 456),
        -107,
    )
    place(t, 221, 633, 222)
    i.save("coilbase.png")
    i = sheet()
    run = cut(
        "run",
        [
            (0, 490),
            (170, 482),
            (220, 400),
            (225, 347),
            (265, 303),
            (228, 13),
            (799, 0),
            (799, 799),
            (0, 799),
        ],
        (32, 28, 792, 692),
        -27,
    )
    line(
        "M307 425 C17 339 7 661 182 729 Q356 804 596 763 L579 718 C213 780 92 627 130 511 Q154 440 288 486 Z",
        "#b93722",
        4,
    )
    line(
        "M273 441 C78 390 21 598 171 693 Q195 701 200 704 Q136 634 132 602 L151 629 Q71 436 241 459 Z",
        "#ec5833",
        0,
    )
    line(
        "M219 702 Q362 761 552 742 Q446 768 346 751 L367 762 Q297 755 219 702 Z",
        "#f16a40",
        0,
    )
    place(run, 57, 23, 850)
    place(t, 521, 649, 258)
    eyes(556, 364, 48, 50, 6, 9)
    eyes(675, 417, 29, 33, 2, 5)
    i.save("rushbase.png")


def protect_face():
    def src(name):
        return (
            Image.open(name + ".png")
            .convert("RGB")
            .resize((1152, 1152), Image.Resampling.LANCZOS)
        )

    def paint(prior, window, feather=4):
        m = Image.new("L", i.size)
        ImageDraw.Draw(m).polygon(window, 255)
        i.paste(prior, (0, 0), m.filter(ImageFilter.GaussianBlur(feather)))

    def sweep(pic, x, y, w, h, dx, dy):
        data = np.array(pic)
        v, u = np.mgrid[:1152, :1152].astype("f")
        q = np.clip((1 - ((u - x) / w) ** 2 - ((v - y) / h) ** 2) * 1.6, 0, 1)
        q = q * q * (3 - 2 * q)
        pic.paste(
            Image.fromarray(cv2.remap(data, u - dx * q, v - dy * q, cv2.INTER_CUBIC))
        )

    def paper():
        a = np.array(i)
        fg = (a[:, :, 1] < 190).astype("uint8")
        _n, l, s, _ = cv2.connectedComponentsWithStats(fg)
        k = 1 + s[1:, 4].argmax()
        alpha = cv2.dilate((l == k).astype("uint8") * 255, np.ones((7, 7), "uint8"))
        cv2.floodFill(alpha, None, (0, 0), 64)
        i.paste(
            "#fff9f1",
            (0, 0, *i.size),
            Image.fromarray(np.where(alpha == 64, 255, 0).astype("uint8")).filter(
                ImageFilter.GaussianBlur(1.0)
            ),
        )

    i = src("glance")
    a = src("lookbase")
    sweep(a, 605, 506, 54, 60, -4, 9)
    paint(
        a,
        [
            (448, 476),
            (500, 339),
            (543, 187),
            (643, 190),
            (622, 317),
            (677, 381),
            (734, 523),
            (708, 593),
            (707, 661),
            (574, 695),
            (495, 666),
            (454, 615),
        ],
        8,
    )
    paper()
    i.save("lookclean.png")
    i = src("coil4")
    a = src("coilbase")
    sweep(a, 672, 468, 52, 58, -5, 7)
    paint(
        a,
        [
            (463, 438),
            (609, 305),
            (732, 361),
            (800, 431),
            (746, 554),
            (730, 678),
            (663, 699),
            (610, 654),
            (509, 652),
            (455, 563),
        ],
        8,
    )
    paint(a, [(678, 702), (755, 684), (799, 739), (808, 821), (675, 834)], 4)
    paper()
    i.save("coilclean.png")
    i = src("jump4")
    a = src("rushbase")
    sweep(a, 688, 450, 52, 52, -2, 12)
    sweep(a, 812, 520, 39, 47, -3, 8)
    paint(
        a,
        [
            (484, 415),
            (512, 191),
            (723, 145),
            (968, 241),
            (956, 505),
            (918, 633),
            (790, 665),
            (691, 680),
            (614, 579),
            (578, 553),
            (571, 498),
            (503, 457),
        ],
        4,
    )
    paper()
    i.save("jumpclean.png")


def palm_and_tail():
    im = Image.open("rollB.png").convert("RGB")

    def fix(path, c, pen=False):
        g = agg.Draw(im)
        g.symbol(
            (0, 0),
            agg.Symbol(path),
            agg.Pen("#4f0e09", 3) if pen else None,
            agg.Brush(c),
        )
        g.flush()

    fix(
        "M545 259 L563 273 L578 282 Q605 293 611 319 L625 316 L632 313 L632 316 L640 313 L679 311 L706 198 L558 165 Z",
        "#fffefe",
    )
    fix(
        "M568 277 Q602 289 611 318 L634 312 L652 314 L627 318 L611 321 Q600 291 568 277",
        "#531008",
    )
    fix(
        "M403 436 Q393 378 432 358 Q477 322 494 351 Q522 353 512 382 Q520 401 500 413 Q503 429 480 429 Q463 454 403 436 Z",
        "#bf2519",
        True,
    )
    fix(
        "M414 417 Q395 386 438 357 Q477 330 491 355 L485 361 Q511 352 511 379 Q504 375 492 379 Q518 386 498 408 L486 401 Q507 424 478 425 Q435 435 414 417",
        "#ef3922",
    )
    fix(
        "M479 363 Q495 351 508 360 Q497 353 479 363 M487 377 Q505 375 512 389 Q501 380 487 377 M484 399 Q494 401 500 412 Q491 403 484 399",
        "#63180b",
    )
    fix("M431 381 Q457 348 480 352 Q456 357 431 381", "#ff8152")
    im.save("palm.png")
    im = Image.open("pounce.png").convert("RGB")
    fix(
        "M36 297 L264 295 L231 375 L220 387 L216 398 L202 396 L177 402 L153 412 L135 420 L120 432 L116 444 L116 454 L121 464 L128 480 L237 573 L450 606 L617 622 L795 500 L845 836 L14 847 Z",
        "#fff9f1",
    )
    fix(
        "M226 387 C276 365 310 602 423 616 L428 606 Q473 648 531 621 C436 713 281 635 239 530 L245 542 Q206 489 204 447 Q213 410 226 387 Z",
        "#a52719",
        True,
    )
    fix(
        "M228 429 C278 533 279 598 424 633 L414 623 Q440 646 497 636 C378 688 258 602 229 487 L236 506 Z",
        "#f74726",
    )
    fix(
        "M386 628 C433 578 443 631 514 619 L499 634 Q580 628 608 573 Q624 597 601 627 Q636 609 663 615 Q618 636 594 668 Q540 725 443 681 L458 696 Q405 696 383 660 L397 666 L379 641 L396 649 Z",
        "#df301e",
        True,
    )
    fix(
        "M401 626 Q445 595 480 637 L464 646 Q580 626 600 604 Q592 641 538 651 Q605 638 629 625 Q551 702 470 669 L481 677 Q423 676 397 647 L426 657 Z",
        "#ff7136",
    )
    fix("M633 539 L712 533 L710 596 L658 610 L636 597 Z", "#fff9f1")
    old = Image.open("pounce.png").convert("RGB")
    m = Image.new("L", im.size)
    ImageDraw.Draw(m).polygon(
        [
            (227, 376),
            (220, 388),
            (218, 397),
            (200, 398),
            (154, 405),
            (153, 468),
            (213, 471),
            (242, 485),
            (203, 507),
            (192, 557),
            (303, 555),
            (327, 515),
            (440, 562),
            (496, 397),
            (341, 311),
            (238, 326),
        ],
        255,
    )

    bg = np.uint8(np.array(old)[:, :, 1] > 190)
    cv2.floodFill(bg, None, (0, 0), 2)
    m = Image.fromarray(np.uint8(np.asarray(m) * (bg != 2)))
    im.paste(old, (0, 0), m.filter(ImageFilter.GaussianBlur(1)))
    im.save("leapmini.png")


def nape():
    for name, prior, pts in [
        (
            "rearLt",
            "rearL",
            [
                (0, 426),
                (200, 447),
                (251, 417),
                (334, 395),
                (401, 381),
                (490, 377),
                (547, 386),
                (572, 404),
                (609, 428),
                (800, 442),
            ],
        ),
        (
            "rearRt",
            "rear2",
            [
                (0, 362),
                (299, 361),
                (322, 357),
                (396, 362),
                (468, 371),
                (556, 387),
                (600, 410),
                (800, 448),
            ],
        ),
    ]:
        img = Image.open(root / (prior + ".png")).convert("RGB").resize((800, 800))
        base = Image.open(name + ".png").convert("RGB")
        mask = Image.new("L", img.size)
        ImageDraw.Draw(mask).polygon([(0, 0), (800, 0)] + pts[::-1], 255)
        img.paste(base, (0, 0), mask.filter(ImageFilter.GaussianBlur(1)))
        img.save(name + "base.png")


def belly():
    def mask(im, points):
        m = Image.new("L", im.size)
        ImageDraw.Draw(m).polygon(points, 255)
        return m.filter(ImageFilter.GaussianBlur(0.8))

    def soften(name):
        pic = (
            Image.open(name + ".png")
            .convert("RGB")
            .resize((832, 832), Image.Resampling.LANCZOS)
        )
        a = np.array(pic)
        b = cv2.bilateralFilter(cv2.medianBlur(a, 5), 13, 55, 7)
        r, g, _blue = a.astype("f").transpose(2, 0, 1)
        alpha = np.clip((r - g - 55) / 65, 0, 1) * np.clip((120 - g) / 50, 0, 1)
        red = b[:, :, 0].astype(float)
        b[:, :, 0] = np.clip(red * 0.90 + 25, 0, 255)
        b[:, :, 1] = np.clip(0.79 * b[:, :, 1] + (red - 60) * 0.26 + 14, 0, 255)
        b[:, :, 2] = np.clip(0.6 * b[:, :, 2] + red * 0.12 + 4, 0, 255)
        img = Image.fromarray(
            (a + (b.astype("f") - a) * alpha[:, :, None]).astype("uint8")
        )
        return img

    soften("bare7").save("bare7soft.png")
    a = Image.open("up3.png").convert("RGB")
    p = soften("upfree")
    a.paste(
        p,
        (0, 0),
        mask(
            a,
            [
                (206, 158),
                (333, 147),
                (323, 239),
                (309, 235),
                (285, 233),
                (257, 234),
                (234, 238),
                (199, 252),
            ],
        ),
    )
    a.save("reveal.png")


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    if work.is_relative_to(book.parents[2]):
        raise SystemExit("Choose an external folder")
    work.mkdir(parents=True, exist_ok=False)
    os.chdir(work)
    files = json.loads((book / "process/recipes.json").read_text(encoding="utf8"))[
        "images"
    ]
    for name in [
        "glance",
        "coil4",
        "jump4",
        "rollB",
        "pounce",
        "rearLt",
        "rearRt",
        "bare7",
        "up3",
        "upfree",
    ]:
        Path(name + ".png").write_bytes((book / files[name][0]).read_bytes())
    layout()
    protect_face()
    palm_and_tail()
    nape()
    belly()
    for name in [
        "lookbase",
        "coilbase",
        "rushbase",
        "lookclean",
        "coilclean",
        "jumpclean",
        "palm",
        "leapmini",
        "rearLtbase",
        "rearRtbase",
        "bare7soft",
        "reveal",
    ]:
        f = Path(name + ".png")
        if hashlib.sha256(f.read_bytes()).hexdigest() != files[name][1]:
            raise ValueError(name)
        print(name, "OK")

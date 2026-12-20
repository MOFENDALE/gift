"""Right profile of Jinxiu. All paths refer to the 800-square right4 drawing."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from brush import blend, paint, path
from dress.draw import fasten
from fur import ease as fade
from PIL import Image
from plates import silhouette
from tone import warm

HERE = Path(__file__).resolve().parents[1]
BOOK = HERE.parent
PAPER = (255, 249, 239)
S = 2.05
OX, OY = 1080 - 385 * S, 1500 - 742 * S
Y, X = np.indices((1620, 2160), dtype="f")
X = (X - OX) / S
Y = (Y - OY) / S


def load(name):
    with Image.open(BOOK / name) as image:
        return np.asarray(image.convert("RGB"))


def area(stroke, blur=0):
    m = np.zeros(X.shape, "uint8")
    pts = np.rint((path(stroke) * S + [OX, OY]) * 8).astype("i")
    cv.fillPoly(m, [pts], 255, cv.LINE_AA, shift=3)
    if blur:
        m = cv.GaussianBlur(m, (0, 0), blur * S)
    return m.astype("f") / 255


def sample(tex, x=X, y=Y):
    return cv.remap(tex, x, y, cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)


def dab(im, c, strength, line, blur=0.5):
    p = path(line) * S + [OX, OY]
    guard = int(4 * S * blur + 3)
    x, y = (p.min(axis=0) - guard).astype(int)
    r, b = (p.max(axis=0) + guard).astype(int)
    m = np.zeros((b - y, r - x), "uint8")
    cv.fillPoly(m, [np.rint((p - [x, y]) * 8).astype("i")], 255, cv.LINE_AA, shift=3)
    if blur:
        m = cv.GaussianBlur(m, (0, 0), blur * S)
    blend(im[y:b, x:r], c, m * (strength / 255.0))


def bare():
    src = load("v45/art/side.png")
    original = sample(src, X * 1.2, Y * 1.2).astype("f")
    matte = (
        sample(cv.GaussianBlur(silhouette(src), (5, 5), 0.64), X * 1.2, Y * 1.2).astype(
            "f"
        )
        / 255
    )
    ground = np.full(original.shape, PAPER, "f")
    for x, y, rx, ry, a in [
        (338, 715, 405, 74, 0.17),
        (145, 737, 111, 26, 0.44),
        (282, 684, 88, 20, 0.36),
        (492, 730, 113, 27, 0.44),
        (564, 684, 87, 21, 0.36),
    ]:
        k = np.maximum(1 - ((X - x) / rx) ** 2 - ((Y - y) / ry) ** 2, 0) ** 3
        ground *= 1 - k[..., None] * a * [0.51, 0.8, 0.92]
    # The red tips overlap the abdomen. Keep the ink of the inner haunch and elbow.
    red = area("244 535/371 506/402 613/311 645/233 614", 4)
    chest = area("502 495/515 513 533 545 557 552/548 574 519 592 497 596", 1)
    k = fade((original[:, :, 1] - 55) / 74) * np.maximum(red, chest)
    k = cv.dilate(k, np.ones((3, 3), "uint8")) * fade((original[:, :, 1] - 28) / 40)
    u = (X - 228) * 1.72
    v = (Y - 545) * 1.43 + 0.0017 * (X - 318) ** 2
    belly = np.full(original.shape, (187, 46, 35), "f")
    blend(belly, "fc673f", np.exp(-(((X - 307) / 70) ** 2) - ((Y - 582) / 38) ** 2))
    paint(
        belly,
        1
        - 0.24 * fade((v - 75) / 38)
        - 0.23 * fade((X - 341) / 67)
        - 0.18 * fade((279 - X) / 36),
        u,
        v,
        "A",
    )
    blend(original, belly, k)
    blend(
        original,
        belly,
        area("254 546/292 538 324 554 362 525/374 573/327 611 269 600 260 580", 6)
        * fade((original[:, :, 1] - 28) / 31),
    )
    dab(
        original,
        "d34a31",
        0.70,
        "513 529/521 541 532 552 548 555/531 571 519 577 509 576/506 555",
        4,
    )
    dab(
        original,
        "501012",
        0.9,
        "490 489/504 493 511 501 511 505/507 502 500 495 490 489",
    )
    dab(
        original, "551512", 1, "500 493/511 512 501 541 504 547/500 538 508 510 500 493"
    )
    # Soft crossing locks at the upper arms.
    dab(
        original,
        "a92721",
        0.4,
        "245 532/261 556 272 561 291 566/274 566 268 566 262 565/268 570 278 573 282 574/251 572 248 557 245 532",
        1.4,
    )
    dab(
        original,
        "f37144",
        0.24,
        "269 545/294 564 304 546 324 552/313 551 310 554 306 558/327 548 346 554 358 550/345 561 307 573 269 545",
        1.8,
    )
    dab(
        original,
        "972119",
        0.36,
        "358 554/343 574 326 578 316 581/336 579 345 575 349 572/347 578 342 581 336 586/361 576 368 555 358 554",
        0.9,
    )
    dab(
        original,
        "a12724",
        0.28,
        "337 590/314 605 287 598 263 590/273 618 349 619 380 594/361 601 333 608 318 603/327 601 334 598 337 590",
        0.9,
    )
    for x, y, r in [
        (139, 703, 12),
        (166, 702, 10),
        (183, 703, 6),
        (487, 703, 15),
        (515, 698, 10),
        (533, 691, 8),
        (580, 659, 11),
        (290, 663, 9),
    ]:
        row = int(OY + S * y)
        col = int(OX + S * x)
        box = np.s_[row - 55 : row + 55, col - 110 : col + 110]
        blend(
            original[box],
            "ff8e54",
            0.30 * np.exp(-(((X[box] - x) / r) ** 2) - ((Y[box] - y) / 7) ** 2),
        )
    blend(ground, original, cv.GaussianBlur(matte, (3, 3), 0.5))
    return ground


def outfit(base):
    im = base.copy()
    src = warm(load("v42/art/right4.png"))
    ink = silhouette(src)
    cloth = sample(src)
    outline = sample(ink).astype("f") / 255
    # Cuffs lie in front of the elbows and heels, toe prints belong to the animal.
    hindY = Y + 4 * fade((250 - X) / 55)
    cuffs = area(
        "82 660/118 629/161 636/191 631/223 628/263 633/291 631/316 623/312 655/245 669/218 663/214 695/188 722/80 722"
    )
    strength = (
        fade((Y - 630) / 11)
        * fade((716 - Y) / 19)
        * fade((668 - Y + 57 * fade((243 - X) / 33)) / 15)
    )
    blend(
        im,
        sample(src, X, hindY),
        strength * cuffs * sample(ink, X, hindY).astype("f") / 255,
    )
    dab(im, "681815", 0.94, "182 697/192 694 194 700 197 704/190 698 188 697 182 697")
    # The far binding ends behind the near leg.
    dab(
        im,
        "571211",
        1,
        "224 649/238 626/256 615/284 623 300 623 315 624/306 642 285 640 272 637/266 643 251 641 237 641/233 646 230 649 224 649",
    )
    dab(
        im,
        "b9612c",
        1,
        "233 642/242 628/256 618/274 623 289 625 310 626/304 638 288 638 271 634/266 640 250 639 240 637",
    )
    dab(im, "e69545", 0.65, "253 621/270 625 285 627 304 627/289 631 282 629 266 626")
    dab(
        im,
        "5b1714",
        1,
        "106 642/117 623 129 610 134 609/158 623 187 622 211 604/221 616 239 620 250 617/249 631 243 646 222 655/213 647 208 647 200 644/176 654 136 650 106 642",
    )
    dab(
        im,
        "ad3021",
        1,
        "112 640/124 621/174 646 211 618/223 627 234 627 247 623/245 638 235 648 222 652/216 650 209 641 200 639/158 652 123 639 112 644",
    )
    dab(im, "de4628", 1, "124 631/143 637 174 643 193 634/180 642 151 645 124 631")
    dab(
        im,
        "e89340",
        1,
        "110 639/121 621 129 615 134 612/157 625 188 625 211 608/222 618 234 622 248 620/245 625/234 628 219 624 211 620/184 635 162 638 133 624",
    )
    dab(
        im,
        "ffd077",
        0.85,
        "151 621/180 631 207 610 211 608/216 614/207 612 186 637 151 621",
    )
    # Cut the back higher on the ribs and round the fall over the hip.
    v = Y + (Y - 385) * (
        0.82 - 0.57 * fade((252 - X) / 155) - 0.20 * fade((X - 290) / 102)
    )
    cape = sample(src, X, v)
    mask = sample(ink, X, v).astype("f") / 255
    edge = "76 585/108 502/128 497/146 469 164 451 186 431/221 385/318 377/389 456/424 524/367 581/341 600 328 603 314 605/296 616 253 654 215 619/180 641 119 646 76 611"
    rim = sample(area(edge), X * S + OX, v * S + OY)
    dab(im, "8b211a", 1, "116 482/140 459 169 430 184 428/169 443 140 481 129 484")
    dab(
        im,
        "591919",
        1,
        "112 484/125 484 137 462 155 447/144 463 139 474 130 485/119 485",
    )
    dab(im, "fff9ef", 1, "182 424/251 362/307 379/309 398/266 401/220 405/190 419")
    flap = np.clip(mask * rim, 0, 1)
    shadow = cv.GaussianBlur(flap, (0, 0), 6)
    shade = np.roll(shadow, 9, axis=0) * (im[:, :, 1] < 214)
    im *= 1 - shade[..., None] * [0.25, 0.39, 0.39]
    blend(im, cape, flap)
    dab(
        im,
        "601714",
        1,
        "114 484/125 486 128 479 130 472/135 458 147 448 159 439/143 456 136 461 131 481/128 486 125 485 114 484",
        0.45,
    )
    dab(im, "5b1518", 0.89, "125 486/129 484 127 495 125 498/125 491 123 487 124 484")
    collar = area(
        "305 390/330 350/449 380/562 420/634 599/608 683/566 685/534 704/384 704/369 643/376 585/390 495/407 486/398 486 366 486 357 475/338 468 328 445 326 434/311 426 311 418 312 409/302 411 303 406 305 390"
    )
    fore = collar * fade((Y - 353) / 36)
    fore *= 1 - fade((Y - 687) / 10)
    fore *= 1 - fade((X - 527) / 18) * fade((Y - 658) / 19)
    fore *= 1 - fade((404 - X) / 17) * fade((Y - 575) / 16)
    fore *= 1 - fade((323 - X) / 13) * fade((400 - Y) / 14)
    fore *= 1 - fade((X - 413) / 50) * fade((450 - Y) / 25)
    joint = area("383 481/391 489 414 486 424 484/398 575/381 591/372 567")
    blend(im, cloth, outline * fore * (1 - joint))
    # A small sleeve pleat turns under the ruff instead of cutting a second cuff.
    dab(
        im,
        "601812",
        1,
        "397 483/407 485 417 480 432 479/423 504 417 543 401 568/398 589/391 593/387 580/383 581/384 550/380 551/383 533/379 536/385 499",
    )
    dab(
        im,
        "a62b20",
        1,
        "398 485/411 486 421 481 430 481/421 519 416 540 408 555/393 590/387 565/381 536/386 505",
    )
    dab(
        im,
        "d94226",
        0.82,
        "410 502/404 523 407 547 414 563/420 550 420 530 421 517/416 526 409 517 410 502",
        2,
    )
    dab(
        im,
        "8e1e1b",
        0.86,
        "395 530/394 548 397 565 406 574/399 571 392 566 390 557/394 561 395 564 396 564/392 555 391 544 395 530",
    )
    dab(
        im,
        "60151a",
        0.91,
        "385 484/403 487 416 478 431 478/436 479 431 496 425 498/428 492 431 483 427 482/423 480 396 491 385 484",
    )
    dab(
        im,
        "83201a",
        0.74,
        "388 484/413 488 426 473 431 483/412 483 401 503 392 513/392 501 396 493 388 484",
        1.1,
    )
    dab(
        im,
        "5b1813",
        1,
        "389 509/384 538 387 562 397 589/393 573 392 553 389 534/390 524 393 513 397 509/391 512 389 522 389 525",
        0.9,
    )
    dab(
        im,
        "571814",
        0.92,
        "380 483/388 486 403 487 414 482/414 484 384 493 380 483",
        0.6,
    )
    dab(
        im,
        "99211c",
        0.92,
        "378 522/384 506 394 498 398 495/382 532 403 563 402 581/398 575 391 547 389 551/385 546 386 535 386 532/383 534 382 535 382 536/383 510",
        1.4,
    )
    dab(
        im,
        "741917",
        0.82,
        "378 523/384 507 388 505 393 500/390 505 387 509 386 514/391 507 391 508 394 506/388 515 387 525 390 536/385 519 387 519 387 516/385 516 381 522 378 523",
        1.0,
    )
    dab(
        im,
        "ab3728",
        1,
        "379 541/383 547 388 547 390 544/390 566 392 589 382 598/388 584 388 581 387 565",
        1.2,
    )
    dab(im, "5c1517", 1, "388 580/391 592 395 602 402 610/394 607 389 595 388 580", 0.6)
    # Carry the ink over the three small exposed joins at tail, wrist and heel.
    dab(
        im, "681815", 1, "123 479/124 466 135 451 145 445/135 457 134 472 123 479", 0.45
    )
    dab(
        im,
        "651511",
        1,
        "396 604/402 608 410 628 409 632/405 633 401 626 398 614/394 612",
        0.45,
    )
    dab(
        im, "5b1113", 1, "185 690/192 689 195 697 197 703/191 699 186 694 184 693", 0.45
    )
    dab(
        im, "5b1612", 1, "297 641/302 639 302 645 305 647/299 648 296 646 297 641", 0.45
    )
    return im, flap


def drape(base, flap, kind):
    im = base.copy()
    fabric, matte = fasten(kind)
    # Follow the sloping hem and turn the point under the rib cage.
    bib = kind == "B"
    x = X - 271
    if bib:
        t = (Y - 465 + 0.028 * x - 0.0007 * x * x) / 177
        u = 320 + (x - 36 * fade(t)) * (3.16 + 0.24 * t)
        v = 546 * t * (0.89 + 0.11 * t)
    else:
        t = (Y - 503 + 0.16 * x - 0.0005 * x * x) / (88 if kind == "A" else 110)
        u = 320 + (x - 18 * fade(t)) * (3.11 + 0.39 * t)
        v = (372 if kind == "A" else 546) * t * (0.89 + 0.11 * t)
    alpha = cv.remap(matte, u, v, cv.INTER_LINEAR).astype("f") / 255
    layer = sample(fabric, u, v).astype("f")
    # The bottom point of the bib goes under the animal; keep the whole coin.
    if bib:
        alpha *= fade((622.5 - 0.002 * (X - 321) ** 2 - Y) / 1.4)
    else:
        alpha *= 1 - flap
    depth = fade((Y - 565) / 61)
    layer *= (
        1 - 0.14 * depth - 0.075 * fade((245 - X) / 58) - 0.07 * fade((X - 335) / 42)
    )[..., None]
    if not bib:
        layer *= (1 - 0.19 * np.roll(cv.GaussianBlur(flap, (0, 0), 6), 9, axis=0))[
            ..., None
        ]
    layer = cv.GaussianBlur(layer, (5, 5), 0.68)
    sh = np.roll(cv.GaussianBlur(alpha, (0, 0), 6), 8, axis=0)
    im *= 1 - (sh * fade((623 - Y) / 4))[..., None] * [0.24, 0.37, 0.37]
    blend(im, layer, alpha)
    assert alpha.max() > 0.98
    return im, alpha


def save(im, target):
    pixels = np.uint8(np.clip(np.rint(im), 0, 255))
    assert pixels.shape == (1620, 2160, 3)
    assert np.all(pixels[[0, -1]] == PAPER) and np.all(pixels[:, [0, -1]] == PAPER)
    # Keep the near and far prints on their separate ground lines.
    assert [
        np.where(pixels[:, x, 1] < 99)[0].max() for x in (600, 890, 1315, 1480)
    ] == [1497, 1386, 1480, 1389]
    Image.fromarray(pixels).save(target)
    with Image.open(target) as pic:
        assert pic.mode == "RGB" and np.array_equal(pixels, np.asarray(pic))
    print(target.name, flush=True)


def export(out):
    body = bare()
    save(body, out / "side-off.png")
    dressed, flap = outfit(body)
    assert np.array_equal(body[:700], dressed[:700])
    hems = {}
    for k in "ABC":
        frame, alpha = drape(dressed, flap, k)
        y, x = np.where(alpha > 0.5)
        hems[k] = y.max()
        assert x.min() > 600 and x.max() < 1100 and y.min() > 900 and y.size > 23000
        assert np.array_equal(frame[:900], dressed[:900])
        if k != "B":
            assert not np.any(alpha[flap > 0.95] > 0.06)
        save(frame, out / f"side-{k}.png")
    print({k: int(y) for k, y in hems.items()})
    assert hems["A"] < hems["C"] < hems["B"]


if __name__ == "__main__":
    export(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "art")

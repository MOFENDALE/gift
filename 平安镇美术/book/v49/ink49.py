"""Original ink islands and pivots. All paths in local crop pixels."""

from pathlib import Path

import cv2 as cv
import numpy as np
import plates
from PIL import Image

ROOT = Path(__file__).resolve().parent
C = plates.C[60:1000, 330:1200].copy()


def key(name, x, y):
    src = np.asarray(Image.open(ROOT.parent / f"v42/art/{name}.png").convert("RGB"))[
        y:, x:
    ]
    warm = np.clip((src[:, :, 0] * 1.0 - src[:, :, 1] - 54) / 150, 0, 1)[..., None]
    return np.uint8(src * (1 - 0.07 * warm) + warm * [0, 7, 6])


side = key("right4", 280, 40)
side_l = key("left5", 40, 20)
back = key("back7", 180, 30)
aft = key("rear2", 220, 30)


def cut(src, xy, path):
    a = np.int32(path.split()).reshape(-1, 2)
    x, y, w, h = cv.boundingRect(a)
    mat = cv.fillPoly(
        np.zeros((h, w), np.uint8), [a - np.int32([x, y])], 255, cv.LINE_AA
    )
    return (src[y : y + h, x : x + w].copy(), mat, (xy[0] - x, xy[1] - y))


# fmt: off
brow=cut(C,(307,412),"""144 305 136 282 137 264 148 271 148 255 156 250 196 232 172 222 201 212 236 214 260 218 247 197 268 202 299 212 321 224 336 220 364 239 393 268 415 309 429 352 433 374 422 382 412 394 405 405 402 422 391 439 384 461 372 481 357 497 334 512 312 524 280 531 238 534 220 531 232 526 216 523 193 512 176 491 167 471 162 455 162 438 173 444 158 425 149 400 146 373 144 351 157 360 145 344 138 330 131 314 130 307 136 310""")
horn=cut(C,(430,167),"""342 169 341 148 348 130 361 116 368 113 368 98 376 82 390 68 395 67 401 55 417 40 435 33 451 32 466 26 495 24 513 28 522 34 518 55 508 71 511 89 505 104 509 118 506 138 520 150 527 167 519 182 499 194 475 201 442 203 397 198 363 188 350 183""")
mirror=cut(C,(509,294),"""435 283 441 263 459 240 481 229 507 223 530 225 553 237 571 257 582 279 582 311 573 333 553 353 529 363 502 365 478 359 456 344 439 322 434 301""")
dot=cut(C,(446,414),"""400 411 407 394 420 381 440 373 456 373 478 381 489 394 494 414 490 431 474 451 455 459 432 457 415 449 405 435""")
nostril=cut(C,(542,477),"""450 482 454 466 465 450 490 436 503 438 495 425 515 428 528 427 548 430 558 425 572 429 587 432 603 445 616 464 616 486 607 504 581 509 549 521 516 515 484 518 466 512""")
curl=cut(C,(407,508),"""359 518 366 496 380 483 407 472 436 469 451 476 454 499 465 518 431 535 396 547 371 543 362 534""")
beard=cut(C,(508,728),"""300 652 482 577 695 577 720 628 750 680 760 741 734 715 731 742 722 764 696 786 691 767 679 801 651 824 654 810 634 835 639 806 625 837 591 879 573 890 586 864 560 892 550 915 550 938 540 934 522 912 490 886 463 864 445 833 449 854 465 870 442 854 432 838 422 865 385 840 371 816 373 829 352 809 336 788 328 769 330 797 312 769 310 726 316 689""")
ear=cut(side,(134,182),"""41 118 50 118 49 87 55 68 66 51 74 45 85 48 114 70 153 81 137 74 165 86 185 103 194 121 196 139 176 151 177 179 186 193 168 210 143 212 112 204 86 194 62 172 48 155 69 165 51 147 44 136""")
ear2=cut(aft,(337,175),"""280 151 278 128 284 105 299 85 319 77 348 66 379 44 387 45 396 54 402 74 401 112 395 138 380 162 361 179 379 176 357 195 333 201 316 199 293 185""")
money=cut(side,(124,273),"""81 259 88 239 97 229 113 222 135 222 149 227 163 243 169 266 165 293 155 311 140 323 120 327 102 320 89 306 81 284""")
money2=cut(side_l,(327,302),"""283 291 293 268 306 254 324 250 347 256 363 271 370 296 364 319 353 337 338 347 317 348 301 341 289 324""")
# fmt: on


def rim(piece, amount=1.5):
    src, ma, piv = piece
    alpha = cv.copyMakeBorder(ma, 5, 5, 5, 5, cv.BORDER_CONSTANT)
    image = cv.copyMakeBorder(src, 5, 5, 5, 5, cv.BORDER_REPLICATE)
    contour = cv.GaussianBlur(cv.dilate(alpha, np.ones((3, 3), np.uint8)), (3, 3), 0.6)
    edge = cv.GaussianBlur(cv.erode(alpha, np.ones((3, 3), np.uint8)), (3, 3), 0.65)
    k = np.clip((255.0 - edge) * amount / 255, 0, 1)[..., None]
    image = np.uint8(image * (1 - k) + np.array([89, 25, 17]) * k)
    return image, contour, (piv[0] + 5, piv[1] + 5)


for patch in (ear, ear2):
    im, mask, _ = patch
    mask[im[:, :, 1] > 199] = 0
# Extend the red root inside its concha, bounded by the temple.
sy, sx = np.indices(ear[1].shape)
ii = (sx > 112) & (sy > 88)
ear[0][ii] = ear[0][sy[ii], (109 - (sy[ii] - 110) * 0.18).astype(int)]
ear[1][ii] = np.uint8(
    np.clip((1 - np.hypot((sx[ii] - 94) / 57, (sy[ii] - 109) / 55)) * 18, 0, 1) * 255
)
beard[1][:, -30:][beard[0][:, -30:, 2] > 228] = 0
brow = rim(brow)
horn[1][:] = cv.min(
    horn[1], plates.EXTERIOR[84 : 84 + horn[1].shape[0], 671 : 671 + horn[1].shape[1]]
)
horn = rim(horn)
ear = rim(ear)
ear2 = rim(ear2)
money = rim(money)
money2 = rim(money2)
mirror = rim(mirror)
nostril = rim(nostril)
curl = rim(curl)
dot = rim(dot)

beard = rim(beard)


def brain():
    # The flat rear reference ends at the collar. Continue the dark ruff
    # from inside its rim, preserving the illuminated dome of back7.
    y, x = np.mgrid[-278:279, -344:345].astype("f")
    d = np.hypot(x / 338, y / 266)
    u = 226 + x * 0.476 * (1 - 0.085 * np.maximum(0, y / 265))
    v = 253 + y * 0.598 - 7
    u = 226 + (u - 226) * 0.86
    v = 246 + (v - 246) * 0.85
    v = np.minimum(v, 343 - 0.0019 * (u - 226) ** 2)
    img = cv.remap(back, u, v, cv.INTER_CUBIC)
    img = np.minimum(img, [221, 65, 39]).astype("uint8")
    edge = np.clip((1 - d) * 62, 0, 1)[..., None]
    img = np.uint8(img * edge + (1 - edge) * np.array([81, 12, 12]))
    return img, np.uint8(np.clip((1.007 - d) * 250, 0, 1) * 255), (344, 278)


shell = brain()

# The soft cheek tuft directly below the rear ear coin in back7.
ruff = rim(
    cut(
        back,
        (383, 326),
        """375 310 392 314 404 321 411 336 415 341 411 344 406 344
        412 353 414 360 411 363 407 363 408 368 405 376 400 375
        397 383 391 392 382 394 372 385 361 377 369 346""",
    )
)


front = key("front3", 0, 0)
whisk = rim(
    cut(
        front,
        (414, 387),
        """199 388 207 391 207 383 211 373 219 363 226 359 235 359 245 364 255 385 267 394 283 397 297 396 308 391 324 390 346 381 368 373 390 368 405 369 414 374 422 369 436 368 452 369 471 373 501 384 519 389 537 395 553 396 567 392 577 384 585 365 592 360 602 357 612 360 620 366 625 377 624 391 634 386 631 401 626 413 616 426 600 436 608 440 594 446 580 452 562 455 541 455 520 451 498 442 481 435 488 441 471 435 467 429 448 423 415 407 406 412 376 423 350 436 355 428 339 440 343 435 317 449 295 455 278 457 255 454 239 450 229 445 224 438 230 438 216 431 206 417""",
    ),
    1,
)
frontGold = cut(
    front,
    (413, 198),
    """303 185 324 163 359 148 359 163 381 179 416 181 440 176 461 164 464 148 484 156 509 175 521 184 473 235 460 249 415 239 353 236 335 210""",
)


def gild(piece):
    tex, ma, pivot = piece
    mask = cv.min(ma, np.uint8(np.clip((tex[:, :, 1] * 1.0 - 89) / 53, 0, 1) * 255))
    mask[tex[:, :, 2] > 146] = 0
    mask = cv.morphologyEx(
        mask, cv.MORPH_OPEN, np.ones((2, 2), np.uint8), anchor=(0, 0)
    )
    return tex, mask, pivot


crown = gild(frontGold)
smudge = gild(cut(front, (414, 296), "397 283 431 283 430 312 397 311"))
cheek = gild(cut(front, (286, 379), "254 368 320 368 309 384 291 393 270 394 260 388"))


# Vermilion under-plane of the bridge, behind the nose ornaments.
bridge = rim(
    cut(
        shell[0],
        (310, 241),
        "208 210 222 195 256 181 310 171 358 178 387 191 401 212 406 233 402 253 396 266 385 279 368 288 342 294 270 301 219 285 204 254",
    )
)

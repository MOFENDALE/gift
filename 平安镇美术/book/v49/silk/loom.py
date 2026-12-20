"""Draw the satin panel at twice the sampling density of the loom."""

from pathlib import Path

import cv2 as cv
import numpy as np
from brush import blend, path, rgb
from PIL import Image

HERE = Path(__file__).resolve().parent
CUT = (
    "21 21/159 31 386 13 614 19"
    "/611 77 638 144 619 205/611 242 580 263 565 303"
    "/541 365 547 428 455 478/411 503 329 544 278 544"
    "/207 545 116 494 93 433/68 365 80 339 46 284"
    "/-4 206 21 156 21 21"
)
Y, X = np.mgrid[:1120, :1280].astype("f") / 2


def satin(d):
    # The lower roll turns away from the light. The four deeper folds
    # radiate from the pinned shoulder, each with a different flare.
    def bell(z):
        return np.exp(-z * z)

    def patch(x, y, w, h):
        return bell((X - x) / w) * bell((Y - y) / h)

    tone = (
        0.45
        + 0.28 * patch(274, 249, 260, 196)
        - 0.31 * patch(500, 455, 213, 143)
        - 0.27 * np.exp(-d / 20)
    )
    for center, width, strength in [
        (
            32 + 0.55 * X - 0.00103 * X**2,
            12 + 21 * bell((X - 143) / 150),
            0.7 * patch(150, 117, 245, 149),
        ),
        (
            180 + 0.405 * X - 0.00098 * X**2,
            10 + 34 * bell((X - 200) / 170),
            patch(185, 175, 279, 179),
        ),
        (
            379 - 0.115 * X - 0.0005 * X**2,
            13 + 38 * bell((X - 380) / 148),
            patch(436, 223, 221, 252),
        ),
        (
            458 + 0.13 * X - 0.00066 * X**2,
            12 + 20 * bell((X - 228) / 164),
            0.92 * patch(394, 410, 218, 153),
        ),
    ]:
        t = (Y - center) / width
        tone += strength * (
            0.32 * bell((t + 0.58) * 1.45)
            - 0.44 * bell((t - 0.27) * 2.17)
            - 0.14 * bell((t - 0.7) * 0.7)
        )
    tone += 0.024 * np.sin(0.115 * Y + 0.016 * X + 0.000105 * X * X)
    colors = np.array(
        [
            rgb(c)
            for c in [
                "550e1c",
                "8d1422",
                "bc1c24",
                "e83024",
                "fc532e",
                "ff8250",
                "ffc188",
            ]
        ]
    )
    return np.stack(
        [np.interp(tone, np.linspace(-0.18, 1.18, 7), ch) for ch in colors.T], -1
    ).astype("f")


def paint():
    mask = np.zeros(X.shape, "uint8")
    cv.fillPoly(mask, [np.rint(path(CUT) * 2).astype("i")], 255, cv.LINE_AA)
    d = cv.GaussianBlur(cv.distanceTransform(mask, cv.DIST_L2, 5) / 2, (9, 9), 1.8)
    cloth = satin(d)

    def dab(stroke, color, opacity=1, blur=0.63):
        pts = np.int32(np.round(path(stroke) * 2))
        x, y, w, h = cv.boundingRect(pts)
        b = round(blur * 7 + 2)
        x0, y0 = max(x - b, 0), max(y - b, 0)
        target = cloth[y0 : y + h + b, x0 : x + w + b]
        m = cv.fillPoly(
            np.zeros(target.shape[:2], "uint8"),
            [pts - np.int32([x0, y0])],
            255,
            cv.LINE_AA,
        )
        m = cv.GaussianBlur(m, (0, 0), blur * 2)
        blend(target, color, opacity / 255 * m)

    # Overlapping lips, reflected underside and narrow satin glints.
    for stroke in [
        "23 63/115 185 246 91 358 61/241 87 113 157 23 63",
        "26 159/155 288 412 175 539 111/391 206 107 322 26 159",
        "20 215/54 315 152 273 286 271/158 282 62 338 20 215",
        "604 107/458 219 527 280 274 326/394 322 461 287 494 242/527 193 533 165 604 107",
        "551 297/451 374 445 380 325 427/411 402 483 398 551 297",
        "105 380/152 441 202 456 344 438/230 459 160 477 105 380",
        "138 453/198 503 270 541 393 469/300 554 189 499 138 453",
    ]:
        dab(stroke, "600918", 0.35, 6)
        dab(stroke, "760c1f", 0.62, 1.7)
    for stroke in [
        "45 70/128 127 141 114 286 77/181 111 112 158 45 70",
        "72 147/218 222 364 162 483 121/327 183 211 235 72 147",
        "42 237/101 274 177 258 253 263/142 260 65 295 42 237",
        "517 168/487 266 360 300 301 304/395 289 445 247 517 168",
        "95 330/133 410 216 447 324 412/239 432 183 401 95 330",
        "345 410/432 368 493 300 510 304/476 324 431 398 345 410",
        "165 463/228 483 294 495 349 467/305 500 235 498 165 463",
    ]:
        dab(stroke, "ffab73", 0.39, 5.8)
        dab(stroke, "ffb06c", 0.47, 1.6)
    for stroke in [
        "80 150/163 195 273 188 366 158/258 203 151 194 80 150",
        "219 208/274 212 340 184 367 182/303 205 254 218 219 208",
        "55 261/110 270 180 252 203 263/164 261 110 277 55 261",
        "127 362/176 415 242 423 307 412/238 431 157 406 127 362",
        "465 232/513 198 516 146 564 131/516 175 528 188 465 232",
        "417 372/464 340 494 298 505 301/474 330 465 352 417 372",
        "193 481/223 487 265 496 318 480/279 502 224 494 193 481",
    ]:
        dab(stroke, "ffdf9d", 0.43, 1.0)
    for stroke in [
        "51 200/83 223 89 237 158 238/82 247 57 212 51 200",
        "81 282/111 294 136 291 172 283/123 302 102 296 81 282",
        "598 137/520 211 578 257 423 332/581 274 539 209 598 137",
        "267 519/355 508 385 453 443 442/393 465 366 508 267 519",
        "139 386/151 418 196 436 245 436/200 444 160 428 139 386",
    ]:
        dab(stroke, "630a21", 0.48, 1.8)
    # Gold drawn in tapering strokes. Gilt follows the folds at the same
    # grain and picks up their cast shadows, including on the rolled hem.
    gold = np.zeros_like(mask)
    for s in MOTIF:
        cv.fillPoly(gold, [np.int32(np.round(path(s) * 2))], 255, cv.LINE_AA)
    # Only thicken the main stem and the two open curls, so the smaller
    # needle tips stay tapered in the unrolled view.
    main = np.zeros_like(mask)
    for stroke in (MOTIF[0], MOTIF[1], MOTIF[8]):
        cv.fillPoly(main, [np.int32(np.round(path(stroke) * 2))], 255, cv.LINE_AA)
    widened = cv.dilate(main, cv.getStructuringElement(cv.MORPH_ELLIPSE, (11, 11)))
    weight = np.clip((X - 168) / 140, 0, 1) * np.clip((553 - X) / 90, 0, 1)
    weight = np.maximum(
        weight, np.exp(-(((X - 267) / 73) ** 2) - ((Y - 359) / 39) ** 2)
    )
    gold = cv.max(gold, np.uint8(widened * weight))
    for x, y, r in (
        (442, 176, 5),
        (467, 144, 3),
        (251, 286, 4),
        (200, 372, 5),
        (143, 338, 3),
        (366, 361, 4),
    ):
        cv.circle(gold, (x * 2, y * 2), 2 * r, 255, -1, cv.LINE_AA)
    blend(cloth, "57101c", np.clip((7 - d) / 3, 0, 1))
    rim = 10 + 1.7 * np.cos(0.038 * X + 0.014 * Y)
    gold[np.abs(d - rim) < 4.4] = 255
    dist = cv.GaussianBlur(cv.distanceTransform(gold, cv.DIST_L2, 5), (5, 5), 1.0)
    dy, dx = np.gradient(dist)
    sheen = 0.17 * np.sin(X * 0.034 + 0.046 * Y) + 0.08 * np.sin(0.096 * X + 0.062 * Y)
    sheen += 0.68 * (cloth[:, :, 1] - 60) / 135 + 0.31 * dx + 0.39 * dy
    thread = rgb("ffb34c") + sheen[..., None] * [58, 95, 92]
    blend(
        cloth,
        "621424",
        cv.GaussianBlur(np.roll(gold, 5, 0), (15, 15), 3) * (0.54 / 255),
    )
    blend(cloth, thread, gold / 255)
    for glint in (
        "398 195/373 185 347 200 340 219/343 190 377 177 398 195",
        "315 281/355 274 382 252 394 245/369 269 347 282 315 281",
        "227 339/223 365 239 383 262 380/242 376 230 368 227 339",
        "312 335/339 320 374 285 397 279/377 290 345 327 312 335",
    ):
        dab(glint, "fff3ae", 0.65, 1.2)
    dab("101 172/183 208 248 187 272 187/224 204 138 203 101 172", "ffb04e", 0.54, 1.3)
    dab("155 443/201 475 269 481 314 472/236 493 174 464 155 443", "ff9142", 0.66, 1.8)
    cloth += (
        2.7 * np.sin(2.27 * X + 2.7 * Y + 0.005 * X * Y) + 1.5 * np.sin(3.57 * Y - X)
    )[..., None]
    image = np.dstack((cloth.clip(0, 255), mask)).astype("uint8")
    return Image.fromarray(image).resize((640, 560), Image.Resampling.LANCZOS)


MOTIF = (
    # Long stem from the chest to the belly.
    "562 104/474 163 461 209 396 261/338 307 206 302 145 367/207 282 331 302 385 252/455 195 494 136 562 104",
    "406 249/438 196 388 171 351 211/328 240 353 268 380 249/396 232 367 216 368 241/354 231 374 205 392 222/412 245 368 285 339 259/303 226 350 175 391 184/421 189 441 215 406 249",
    "411 187/402 132 462 108 503 98/470 127 424 130 411 187",
    "449 200/499 155 545 204 579 148/573 185 551 192 511 191/480 189 458 191 449 200",
    "424 230/458 214 482 193 519 210/460 203 472 225 424 230",
    "411 271/381 318 350 340 313 336/333 323 340 299 411 271",
    "316 281/263 283 232 221 150 267/213 211 252 247 316 281",
    "248 301/210 309 177 280 133 310/158 271 215 298 248 301",
    "242 323/209 361 251 389 284 368/300 358 290 340 278 351/274 355 277 358 282 358/266 365 261 344 276 339/310 328 312 366 288 381/248 409 192 364 242 323",
    "229 385/264 417 333 384 355 377/326 410 249 424 229 385",
    "265 474/374 457 476 389 514 330/475 416 358 475 265 474",
    "378 462/449 430 447 409 484 395/446 447 435 438 378 462",
    "130 391/148 434 180 456 207 464/138 449 135 420 130 391",
)

if __name__ == "__main__":
    paint().save(HERE / "silk.png")

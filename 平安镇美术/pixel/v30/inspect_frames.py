"""原画与像素检查；只报告可测事实，不作自动审美评分。"""

import itertools
import json
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
from direct import ORDER, ROOT, s, text
from PIL import Image


def audit(u):
    # 固定窗。比较原图层，杜绝压缩噪声、镜头跟踪造成的假抖动。
    out = Image.new("RGB", (1992, 1864), "#142139")
    text(out, 36, 20, "同一格的两次表演    /    左起按时间推进", 40)
    text(
        out,
        38,
        90,
        "每组上排 V2.9 · 下排 V3.0      暖金为旧版，浅青为返修。取景窗固定在世界原格。",
        24,
        "#98d8cd",
    )
    rows = [
        ("头颈与耳坠", "mom", range(251, 257), (316, 140, 422, 266)),
        ("急停时的手腕", "kid", range(342, 348), (460, 270, 586, 421)),
        ("收回来以后", "kid", (475, 482, 490, 497, 504, 509), (461, 242, 591, 423)),
    ]
    for i, (label, key, indices, box) in enumerate(rows):
        top = 151 + i * 536
        text(out, 32, top, label, 28)
        for k, f in enumerate(indices):
            x = 36 + 322 * k
            for j, extra in enumerate(("Old", "")):
                p = s.load(u / (key + extra), f).crop(box)
                # 原格双倍，保留关节周围的背景缝
                p = (
                    p.crop((0, 0, p.width, 111))
                    if i == 0
                    else p.crop(
                        (0, 28 if i == 1 else 26, p.width, 139 if i == 1 else 137)
                    )
                )
                y = top + 52 + j * 230
                out.paste(s.neutral(p).resize((p.width * 2, 222), 0), (x, y))
                text(
                    out,
                    x + 2 * p.width + 2,
                    y + 4,
                    f"{f:03}",
                    19,
                    "#90ddcc" if j else "#ffd28e",
                )
    text(
        out,
        34,
        1774,
        "整身与落脚看「旧新同拍」；轮廓差异按透明原稿排查，不在成片上找关节点。",
        23,
    )
    out.save(ROOT / "audit.png")
    report = {}
    for key, source in [("mom", "adult"), ("kid", "repair")]:
        rows = s.table(ROOT / source / "exposure.csv")
        assert len(rows) == 510
        for extra in ("Old", ""):
            prev = prev2 = None
            delta = []
            single = []
            sig = sha256()
            for f, row in enumerate(rows):
                p = s.load(u / (key + extra), f)
                sig.update(p.tobytes())
                assert p.size == (960, 540) and int(row["frame"]) == f
                old = s.row(key, f)
                assert all(
                    row[t] == old[t]
                    for t in [
                        "x",
                        "y",
                        "nearX",
                        "nearY",
                        "nearLift",
                        "farX",
                        "farY",
                        "farLift",
                    ]
                )
                assert not (int(row["nearLift"]) and int(row["farLift"]))
                # 以角色根而不是头作为配准点，记相邻轮廓变化和仅一帧进出区域。
                x, y = int(row["x"]), int(row["y"])
                box = (x - 128, y - 266, x + 128, y + 16)
                assert (
                    p.crop(box).getchannel("A").histogram()[255]
                    == p.getchannel("A").histogram()[255]
                )
                alpha = np.asarray(p.crop(box).getchannel("A")) > 0
                if f:
                    delta.append(int((alpha ^ prev).sum()))
                if f > 1:
                    single.append(int(((alpha ^ prev) & (prev2 ^ prev)).sum()))
                prev2, prev = prev, alpha

            def peaks(xs):
                return {int(k) + 1: xs[k] for k in np.argsort(xs)[-8:][::-1]}

            report[key + extra] = {
                "rgba": sig.hexdigest(),
                "transitions": len(delta),
                "silhouetteXor": peaks(delta),
                "singleFrame": peaks(single),
                "medianSingle": float(np.median(single)),
            }
    for key, h in [("kidOld", "74012e13"), ("momOld", "d99702f3")]:
        assert report[key]["rgba"].startswith(h)
    hits = []
    for f in range(510):
        r = s.row("lion", f)
        x = int(r["x"]) - 125
        y = int(r["y"]) - 247
        box = (x, y, x + 250, y + 250)
        mask = np.asarray(s.lion(u, f, "B"))[::2, ::2, 3] > 0
        child, hand = [
            np.asarray(s.load(u / name, f).crop(box))[:, :, 3] > 0
            for name in ("kid", "kidPalm")
        ]
        assert not (mask & child & ~hand).any(), f
        n = int((mask & child & hand).sum())
        if n:
            hits.append((f, n))
    assert [i for i, n in hits] == list(range(399, 462))
    report["touch"] = hits
    print(str(report)[:1460])
    (ROOT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")


def pages(u):
    report = {}
    out = Image.new("RGB", (1976, 2186), "#132139")
    text(out, 36, 25, "盲场    /    站姿、抬掌与收势", 40)
    text(
        out,
        36,
        88,
        "同曝光 · 原尺寸、剪影、手部 3×   /   先看小指与拇根方向，再看手腕进入袖口的深度。",
        24,
        "#99dacc",
    )
    for i, key in enumerate(ORDER):
        top = 151 + 678 * i
        text(out, 36, top, "壹贰叁"[i], 27)
        frames = [s.load(u / key, f) for f in range(165)]
        unique = {a.tobytes(): a for a in frames}
        boxes = [a.getbbox() for a in frames]
        for col, f in enumerate(
            (0, 29, 62, 75, 80, 84, 87, 92, 97, 110, 122, 131, 139, 164)
        ):
            x = 32 + 137 * col
            a = frames[f].crop((66, 74, 201, 246))
            y = top + 48
            out.paste(s.neutral(a), (x, y))
            sil = Image.new("RGB", a.size, "#dbc6a1")
            sil.paste("#131727", (0, 0, *a.size), a.getchannel("A"))
            out.paste(sil, (x, y + 174))
            text(out, x + 34, y + 349, f"F{f:03}", 18)
        for col, f in enumerate(range(81, 91)):
            a = s.neutral(frames[f].crop((139, 90, 203, 168)))
            x = 30 + 192 * col
            out.paste(a.resize((192, 234), 0), (x, top + 430))
            text(out, x + 3, top + 433, str(f), 16)
        mapping = []
        raws = []
        cost = []
        for start in range(0, 165, 15):
            cells = {p.tobytes(): p for p in frames[start : start + 15]}
            atlas = Image.new("RGBA", (1200, 256 * ((len(cells) + 4) // 5)))
            slots = {key: index for index, key in enumerate(cells)}
            mapping.extend(slots[a.tobytes()] for a in frames[start : start + 15])
            for j, p in enumerate(cells.values()):
                atlas.paste(p, (240 * (j % 5), 256 * (j // 5)))
            buf = BytesIO()
            atlas.save(buf, format="PNG")
            raws.append(len(buf.getvalue()))
            cost.append(4 * atlas.width * atlas.height)
            (u / f"{key}-{start:03}.png").write_bytes(buf.getvalue())
        assert len(mapping) == 165
        (u / f"{key}-pages.json").write_text(json.dumps(mapping))
        report[key] = {
            "unique": len(unique),
            "holds": sum(
                a.tobytes() == b.tobytes() for a, b in itertools.pairwise(frames)
            ),
            "heightRange": [
                min(b[3] - b[1] for b in boxes),
                max(b[3] - b[1] for b in boxes),
            ],
            "rawRGBA": len(unique) * 240 * 256 * 4,
            "pagePNG": sum(raws),
            "twoPageRGBA": max(a + b for a, b in itertools.pairwise(cost)),
        }
    out.save(ROOT / "print.png")
    (ROOT / "cost.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


def sequence_board(u):
    from play import actor, shot

    sheet = Image.new("RGB", (1984, 2280), "#152339")
    text(sheet, 32, 22, "阿禾第一次遇见醒狮    /    铃声、脚步与掌心", 39)
    text(
        sheet,
        32,
        94,
        "上：同一场地，人物原格。中：跟随髋下的脚步与收势。下：固定手掌窗口，按时间从左至右，四倍。",
        23,
        "#95dccc",
    )
    for i, f in enumerate([21, 91, 188, 257, 277, 375, 399, 415, 430, 461, 478, 509]):
        bg = shot(u, f)
        x = 32 + (i % 3) * 644
        y = 156 + (i // 3) * 303
        sheet.paste(bg.crop((456, 300, 1736, 900)).resize((640, 300), 0), (x, y))
        text(sheet, x + 10, y + 8, f"F{f:03}", 20)
        if f == 430:
            bg.crop((760, 338, 1720, 878)).save(ROOT / "cover.png")
    for i, f in enumerate(
        [164, 165, 177, 185, 187, 191, 197, 208, 219, 230, 257, 339, 415, 509]
    ):
        a = actor(u, f)[0].crop((55, 70, 191, 244))
        x = 32 + 137 * i
        sheet.paste(s.neutral(a), (x, 1380))
        sil = Image.new("RGB", a.size, "#dac2a2")
        sil.paste("#14162a", (0, 0, *a.size), a.getchannel("A"))
        sheet.paste(sil, (x, 1556))
        text(sheet, x + 30, 1733, f"F{f:03}", 19)
    for i, f in enumerate(
        [392, 396, 398, 399, 400, 404, 410, 415, 421, 430, 442, 445, 455, 461, 462, 465]
    ):
        a = shot(u, f).crop((1092, 574, 1212, 676))
        x = 32 + 240 * (i % 8)
        y = 1778 + 246 * (i // 8)
        sheet.paste(a.resize((240, 204), 0), (x, y))
        text(sheet, x + 8, y + 206, f"F{f:03}", 18)
    sheet.save(ROOT / "sequence.png")


if __name__ == "__main__":
    u = Path(sys.argv[1]).resolve()
    assert u.is_dir() and not u.is_relative_to(ROOT.parents[2])
    for k in sys.argv[2:]:
        {"sequence": sequence_board, "audit": audit, "pages": pages}[k](u)

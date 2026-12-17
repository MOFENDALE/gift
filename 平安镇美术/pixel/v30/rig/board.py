"""每格贴原图，不随裁切重心重排。"""

from PIL import Image, ImageDraw, ImageFont


def board(frames):
    sheet = Image.new("RGB", (2220, 3620), "#141d30")
    pen = ImageDraw.Draw(sheet)
    ivory = "#ffe3ae"
    jade = "#86d7c4"

    def label(x, y, text, size, color=ivory):
        pen.text((x, y), text, font=ImageFont.truetype("msyh.ttc", size), fill=color)

    def strip(start, count, cols, top, window, scale, stride):
        for i in range(count):
            f = start + i
            tile = frames[f].crop(window)
            if scale == 1:
                assert (
                    tile.getbbox()
                    and tile.getchannel("A").histogram()[255]
                    == frames[f].getchannel("A").histogram()[255]
                )
            w, h = tile.width * scale, tile.height * scale
            tile = tile.resize((w, h), Image.Resampling.NEAREST)
            x = 30 + (i % cols) * 2160 // cols
            y = top + (i // cols) * stride
            bg = "#293347" if i % 2 == 0 else "#232e41"
            pen.rectangle((x, y, x + 2160 // cols - 4, y + stride - 4), bg)
            label(x + 7, y + 1, f"{f:03}", 15, jade if f % 5 else ivory)
            sheet.paste(tile, (x + (2160 // cols - w) // 2, y + stride - h - 5), tile)

    label(32, 14, "阿禾   /   听见了！", 45)
    label(
        586,
        32,
        "程序骨骼   ·   斜襟短袄    /    本人左手，画右    /    30 帧每秒    /    5.5 秒",
        25,
        jade,
    )
    label(
        32,
        90,
        "01    全段原粒  1:1      从左向右，每行半秒。两鞋锁定；先转眼，再转头，最后胸口跟上。",
        24,
    )
    strip(0, 165, 15, 148, (68, 76, 204, 244), 1, 196)
    label(32, 2320, "02    眼先找声  3:1      F021 瞳移，F025 开始转面。", 24)
    strip(19, 12, 12, 2370, (94, 84, 152, 139), 3, 194)
    label(32, 2582, "03    肘领腕  3:1      手从袄边送出，腕走外弧，袖口盖着掌根。", 24)
    strip(74, 18, 9, 2636, (124, 103, 202, 197), 3, 318)
    label(
        32,
        3290,
        "04    摆过再回  3:1      手掌保持张开，向画外、向脸侧、再向画外。",
        24,
    )
    strip(92, 15, 15, 3346, (147, 102, 193, 177), 3, 255)
    return sheet

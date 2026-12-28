"""同一足谱、同一机位。参数为旧 films 目录和输出 MP4。"""

import sys
from pathlib import Path

import av
from PIL import Image, ImageDraw

from check import GOLD, INK, RED, ROOT, font, read, steps

PAPER = (255, 245, 224)


def compare(old, target):
    # 慢步末格已向右走 72 像素，交给下一段的画幅偏移。
    shots = [
        ("right", "转身", 0, 69, 1),
        ("glanceR", "回望", 0, 72, 1),
        ("walk", "慢步", 0, 54, 1),
        ("brake", "收步", 0, 70, 1),
        ("turn", "转左", 18, 63, 2),
    ]
    count = 0
    with av.open(str(target), "w") as out:
        stream = out.add_stream("libx264", rate=30)
        stream.cctx.width, stream.cctx.height = 1920, 624
        stream.cctx.pix_fmt = "yuv420p"
        stream.cctx.thread_count = 2
        stream.cctx.options = {"crf": "15", "preset": "fast"}
        for key, title, start, end, repeat in shots:
            pairs = [read(folder / "red" / (key + ".webm")) for folder in (old, ROOT / "films")]
            for i, pair in enumerate(zip(*pairs, strict=True)):
                if not start <= i < end:
                    continue
                board = Image.new("RGB", (1920, 624), PAPER)
                for j, frame in enumerate(pair):
                    assert abs(frame.time * 30 - i) < 0.03
                    lion = Image.fromarray(frame.to_ndarray(format="rgba"))
                    if repeat == 2:
                        lion = lion.crop((72, 14, 840, 446)).resize((960, 540), Image.Resampling.LANCZOS)
                    x = 0 if repeat == 2 else 36 if key == "brake" else -36
                    board.paste(lion, (960 * j + x, 76), lion)
                draw = ImageDraw.Draw(board)
                draw.text((46, 43), "原版", INK, font(38), "lm")
                draw.text((1874, 43), "新稿", RED, font(38), "rm")
                speed = "半速" if repeat == 2 else "原速"
                draw.text((960, 43), f"金绣    /    {title}    {speed}    F{i:03}", INK, font(28, "msyh.ttc"), "mm")
                draw.line((960, 89, 960, 600), GOLD, 1)
                for _ in range(repeat):
                    out.mux(stream.encode(av.VideoFrame.from_image(board)))
                    count += 1
            assert i + 1 == steps.clips[key][0]
        out.mux(stream.encode())
    with av.open(str(target)) as video:
        assert sum(1 for _ in video.decode(video=0)) == count == 355


if __name__ == "__main__":
    compare(Path(sys.argv[1]), Path(sys.argv[2]))

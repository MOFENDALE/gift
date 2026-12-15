"""Lay out Chrome device-pixel screenshots from proof.cjs, retaining two native face-and-wrist crops."""

from pathlib import Path
import sys
from PIL import Image

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from reference.board import text

folder = Path(sys.argv[1])
sheet = Image.new("RGB", (1470, 1960), "#142136")


def device(prefix, shot):
    return Image.open(folder / f"{prefix}-{shot}.png").convert("RGB")


def preview(im, x, y, w):
    sheet.paste(im.resize((w, round(w * im.height / im.width)), Image.Resampling.LANCZOS), (x, y))


text(sheet, 45, 24, "桥上的一眼    /    Chrome 视口实拍", 38)
text(sheet, 45, 86, "画布按 CSS 宽排版，下方两排直接截设备像素。非微信模拟器、非真机。", 22)
for x, (key, w) in zip((45, 513, 986), [("360-2", 360), ("390-3", 390), ("430-3", 430)]):
    text(sheet, x, 153, key.replace("-", " CSS   ·   DPR "), 22)
    preview(device(key, "pair"), x, 199, w)
    text(sheet, x, 468, "礼卡区域   /   等比留边", 20)
    preview(device(key, "card"), x, 512, round(w * 686 / 750))
text(sheet, 45, 900, "横屏 844 × 390   /   DPR 3", 24)
preview(device("844-3", "full"), 45, 956, 693)
text(sheet, 780, 900, "390 CSS   /   门镜与扑球", 24)
for i, shot in enumerate(["door", "lion", "turn"]):
    preview(device("390-3", shot), 780 + i % 2 * 318, 956 + i // 2 * 201, 306)
for col, n in enumerate((480, 720, 960)):
    text(sheet, 45 + col * 470, 1394, f"{n} 原档     F114    /    390 CSS", 23)
    for j, (k, dpr) in enumerate([("390-2", 2), ("390-3", 3)]):
        im = device(k, n)
        x = round(im.width * 0.496)
        y = round(im.height * 0.62)
        sheet.paste(im.crop((x - 215, y - 92, x + 215, y + 92)), (45 + 470 * col, 1446 + j * 244))
        text(sheet, 45 + 470 * col, 1634 + j * 244, f"DPR {dpr}   ·   局部 1:1", 18)
sheet.save(root / "phone.png")

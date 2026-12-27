# 六狮专场 · 睫线和虹膜同姿复验

2026-12-28 复看[小院半睑](../daily/eyelids.webp)，日常和专场现在共用 `_iris`。日常在闭合量 0 到 0.17 之间渐入保护稿，0.91 起接原闭眼稿。反向跑步时摄影机也换了方向，取色窗要跟着换向、平移。运行 [daily/check.py](../daily/check.py) 检查揉垫、嗅手与打盹三种表情。专场画面与时码保持不变。

2026-12-27，30 fps，F000 起。[render61.raw](../render61.py) 的 960×540 RGBA 工作图经[饰件画笔](../ornaments61.py)接入[虹膜上色](eyes.py)。侧眨与嘴部现从[侧转原画](../side61.py)投影。下列数值记于 `3c9cfd7` 的底稿，复现旧数需使用对应提交。新版另见[转面对照](../review.html#turn/white)。

玄雷 F183 的上睫先闭合，随后 [V6.0 画笔](../../v60/motion/costume.py) 在眼窝内整块染色，棕色弧越过睫线。旧专场另有侧转保护，范围限于未衔信的部分侧脸。正面半睑、全睁时偏看的眼白和负角度的鼻珠仍会沾色。

限定款从同一张已落睫的原图各取一次底色、瞳色。只沿金绣画稿可见的琥珀色下缘着色，按头向和滚转让开同色的两颗鼻珠。全睁和半睑沿用同一取色方法。闭合和金绣保留原处理。若更换原瞳配色或鼻珠位置，需重新核实取色和留白范围。

## 记录与复查

- 逐格取头部图，覆盖六场全部 `0 < lid < 0.91` 的 305 格，依金绣、玄雷、曜阳、霜雪、青岚、桃夭顺序各 38、38、68、59、49、53 格。另取全睁、闭合、首尾、转角等 49 格。检查透明通道、原姿、亮绒、高光、深睫及金绣原像素。大角度对照玄雷 F036–039、F047/049，霜雪 F125–135。霜雪 F128–129 远眼合帘还依赖[转面层](../turn61.py)。
- 另以完整角色复画以下 15 格。每格取同一底稿，比较套用旧上色步骤和新上色步骤后，各自相对禁用染瞳的亮区差异。源图蓝通道 ≥108、任一 RGB 通道差 >10 的点计一次。玄雷 F183 为 2453 → 0、F208 为 2596 → 0，霜雪 F127 为 41 → 0、F205 为 1675 → 0。该数用于定位染色越界，随底稿变化。还要看瞳内反光、眼眶厚度及遮挡先后。
- 本项只验绘制层。编码片、三饰叠加和实机播放另验。

按[审查工具说明](../audit/README.md)设 `$py`、`$v` 和单线程依赖，在仓库根目录运行。只读画稿，不落帧。

```powershell
$env:PYTHONPATH = "$(Resolve-Path $v);$env:PYTHONPATH"
@'
from copy import copy
from types import FunctionType
import cv2 as cv
import numpy as np
import render61 as r
from seams.eyes import costume
from seams.brush import repaint
from embroidery import paint

# 从实际合成器取上色前的源图，不替换共享模块。
raw = FunctionType(r.raw.__code__, dict(r.raw.__globals__, costume=lambda *_: None))
cases = dict(red=[30], black=[37, 39, 183, 184, 208], white=[11, 127, 129, 205],
             gold=[22, 99], jade=[34], pink=[36, 146])
for lion, frames in cases.items():
    for f in frames:
        src = raw(lion, f, 1280, False)
        p = copy(r.stage.pose(lion, f))
        p.ankles = [(0, 0, 0, r.action(p, i)[5]) for i in range(4)]
        lid, face = p.lid, p.face.copy()
        got = src.copy()
        assert costume(got, p, lion) is got
        assert p.lid == lid and np.array_equal(p.face, face)
        assert np.array_equal(got[:, :, 3], src[:, :, 3])
        if lion == "red":
            assert np.array_equal(got, src)
            continue
        brush = paint if lion == "pink" else repaint
        prev = brush(src.copy(), p, lion, "festival")
        p.lid = 1
        base = brush(src.copy(), p, lion, "festival")
        b = src[:, :, 2].astype("f")
        if 1.4 < face[2] < 2 and 0 < lid < 0.91 and not p.grip:
            keep = np.clip((b - 56) / 80, 0, 1)[:, :, None]
            prev[:] = prev * (1 - keep) + base * keep + 0.5
        def hits(img):
            return np.count_nonzero((cv.absdiff(img, base).max(2) > 10) & (b >= 108))
        assert np.array_equal(got[b >= 108], base[b >= 108])
        if lid >= 0.91:
            assert np.array_equal(got, base)
        print(lion, f, hits(prev), hits(got))
'@ | & $py -B -
```

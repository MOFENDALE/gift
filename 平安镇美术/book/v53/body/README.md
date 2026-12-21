# V5.3 · 披面与四掌

[body53.py](../body53.py) 复用 [V5.2 的底披、绘图及投影](../../v52/testfilm/paint.py) 和 [原足谱](../../v52/testfilm/chart.py)。新纹样、腕绒、三趾和袖片都在源文件中，无外置贴图。旧版工程保持只读。

## 接入

先由 [movie.py](../movie.py) 提供 `v52/testfilm` 的导入路径，再用 `from body53 import legs, trunk`。两者都在传入的 RGB 数组上直接落笔，坐标以 1280×720 为准。按远后、远前、近后的顺序调用 `legs(img, p, i)`，依次传入 0、1、2，再调用 `trunk(img, p)`、`legs(img, p, 3)`。头尾遮挡与地面投影由外层安排。

- 身体沿髋、胸之间的脊线弯曲。下摆的迟动叠加 [常驻谱](../life.py) 的 `p.hem`，与原 `trail` 同单位。正值使中下摆向左下走，未提供时为零。常驻沿用 `p.f = 0` 和实时髋胸位置。
- 先按趾底轮廓求出折腕时的最低点，再向上定腕。前肘回收，后腿经膝和飞节形成反向弧；胸压低时肩根上让。腿的轴线和宽度随支撑距离变化。各掌的接地和腾空仍由 `p.feet` 决定。
- 旧披面外沿复原墨线。绣线、白绒与暖影在 RGBA 画布上画好，最终才转成预乘透明度供投影采样。调色后重启 Python 进程，防止取到上一轮缓存。

## 复查

在已加载项目绘画依赖的 PowerShell 中进入 `v53`，用 `$py` 指定 Python 解释器后执行下段。检查用黑底隔离身体，按红通道大于 20 取实色轮廓，验证各腿与躯干有交叠，去头尾后仍为单片八连通，并逐趾查足底行。末段把相同姿态的 `hem` 清零复画，核对零值与非零值。

```powershell
@'
import cv2 as cv
import numpy as np
import movie
import body53 as b
import life

for tex in [b.mantle(), b.sleeve(False), b.sleeve(True), b.paw()]:
    assert not (tex[:, :, 1] > tex[:, :, 0]).any()
    assert not (tex[:, :, :3] > tex[:, :, 3:]).any()

img = np.zeros((720, 1280, 3), np.uint8)
count = 0
peak = 0
for f in range(162):
    pose = movie.chart.Pose(f)
    img.fill(0)
    b.trunk(img, pose)
    torso = img[:, :, 0] > 20
    whole = torso.copy()
    for i, ((x, y), lift) in enumerate(pose.feet):
        img.fill(0)
        b.legs(img, pose, i)
        limb = img[:, :, 0] > 20
        assert (limb & torso).any(), (f, i)
        assert cv.connectedComponents(np.uint8(limb), connectivity=8)[0] == 2, (f, i)
        bottom = np.flatnonzero(limb.any(axis=1))[-1]
        peak = max(peak, abs(bottom - y))
        if not lift:
            count += 1
            assert bottom == round(y) and limb[round(y) - 2, round(x)], (f, i)
        whole |= limb
    assert not whole[[0, -1]].any() and not whole[:, [0, -1]].any()
    assert cv.connectedComponents(np.uint8(whole), connectivity=8)[0] == 2, f
assert peak < 1, peak
print("contacts", count, "max error", peak)

for name, f in [("idle", 647), ("idle", 691), ("tap", 19), ("pet", 24), ("gift", 90)]:
    pose = life.pose(name, f)
    img.fill(0)
    b.trunk(img, pose)
    result = img.copy()
    hem, pose.hem = pose.hem, 0
    img.fill(0)
    b.trunk(img, pose)
    assert np.array_equal(result, img) == (hem == 0), (name, f)
'@ | & $py -B -
```

在原谱的 162 格上，464 次承重采样的末行都与足谱相同，全部足底的最大纵差约 0.69 格。实看时留意 F090–096 蹬地、F097–109 收腕腾空、F110 和 F112 前掌着地、F115 和 F118 后掌补落。F108 的金边暗部和白绒下缘应呈暖褐色。改动扑向或足谱后重新测量，以上数字仅对应原谱。

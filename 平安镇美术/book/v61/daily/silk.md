# 小院柔尾与触摸回正

[小院动作](README.md)按 30 fps 取样，首格 F000。先看候萤 F030 的反弯、F080 的低垂和 F109 的回钩。再看踩奶 F055 至 F093，尾杆先舒展，梢端稍迟卷回。轻嗅 F026–039 的末绒仍向上挑。趴着打盹时只在 F107 前后轻动尾尖。

## 接入画笔

在完整姿态序列上先排肩髋、脚、腰腹和原有的尾部节拍，再调用一次 [silk.prepare(lion, key, poses)](silk.py)。它原位设置 `p.silk` 并返回原序列。共用同一张原画的动作传 `"red"`，逐狮编排的进院、招呼和收礼传各自代号。取帧用各模块的 `sequence` 或 [opening](arrival.py)，直接取单帧 `pose` 会略过整段的传力计算。

- `p.silk` 保存相对髋点的 81×3 坐标。首末姿取 `None`，直接走 [V5.3 原尾](../../v53/tail.py)。`silk.spine(p)` 每次返回独立的世界坐标，平移髋点后仍能使用。尾根在髋点偏左 29、偏下 22 的位置。
- 黑白两底和着色使用同一帧的姿态。新画笔可直接 `import silk as tail`，原有分层函数参照 [draw.py](draw.py)，在本地使用 `layer, paint, paint_pink = map(silk.bind, (layer, paint, paint_pink))`。绑定后体色与尾绣共用一条曲线，绣心取第 61 点，方向取第 51 点至第 73 点。保留原 `fan`、`wag`、三槽和足谱。
- 每节按自身迟相取松垂、反弯和上钩的切向与纵深角，根至梢相差约 7–15 格。运动时髋部速度先带动根部，中段回弹时末绒还在外送。80 节各长 406/80，向纵深转可为画左留白。趴姿的调整限于尾骨后 45%。
- 进院只在 F045–078 叠加柔尾，其他格保留 [进院脚本](arrival.py) 已排好的原笔。长抚 F024 和 F060 的 81 点相同。

## 触摸回正

在回正片的髋线与腰腹排定后调用 [relax.prepare(source, f, poses)](relax.py)。`source` 为已解算的完整原段，`f` 为触摸帧，`poses` 含与 `source[f]` 同姿的首格和原站姿或趴姿的末格。沿用原段画笔，避免再跑一次 `silk.prepare` 覆盖这些接点。

首格借用触摸帧的尾骨，第一步延续上一格到触摸帧的逐节角速度。每节分别衰减惯性，剩余转角从根向梢依次收回，末格使用目标姿态的原笔。候萤 F080 的尾尖离站姿最远，应看回正中段能否完整收起、末梢是否在停下前减速。

| 原动作 | 触摸帧 | 回正格数，含两端 |
| --- | --- | --- |
| [候萤](listen_cuts.py) | F046 / 080 / 132 | 17 / 20 / 17 |
| [踩奶](knead_cuts.py) | F034 / 082 / 122 | 18 / 20 / 20 |
| [打盹](doze_cuts.py) | F044 / 096 / 144 | 18 / 18 / 18 |

九段回正共 166 格。按各组实际髋线单独画尾，候萤 F080 回正时留边最紧，最左墨线 x132。该段尾尖相对尾根的平面步长峰值 18.71，末步 0.37。打盹在 F044、F144 被触摸时，尾尖只随髋点移动。

## 核对原姿

按 1280×720 工作坐标，尾尖减去尾根，量纵坐标极差和相邻两格的平面距离。左右走跑在最终镜头变换之前取样。29 组共 2,996 个原姿，六狮共用的动作每组只计一次。单独逐格画尾时，最左墨线在青岚招呼 F031 的 x140。成片、挂饰和屏幕裁切另看各动作复验。

| 动作 | 相对根部的纵向行程 | 单格距离峰值 |
| --- | ---: | ---: |
| 候萤 / 踩奶 / 轻嗅 | 206.7 / 152.8 / 163.0 | 10.0 / 6.8 / 7.8 |
| 打盹 / 长抚 / 趴着抚摸 / 贴蹭 | 35.0 / 38.6 / 25.3 / 47.8 | 5.6 / 6.3 / 3.0 / 4.2 |
| 走 / 跑 | 158.8 / 127.2 | 10.0 / 15.8 |
| 六狮进院 | 29.7–52.0 | 10.9 |
| 六狮招呼 | 145.1–166.8 | 14.8 |
| 六狮收礼 | 157.8–177.5 | 9.0 |

在仓库根目录用 PowerShell 检查骨长、接点、绣向和行程。下列命令只读姿态，不编码。

```powershell
$py = "$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$env:PYTHONPATH = "E:/礼临时工作区/V61/lib"
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:OPENCV_FOR_THREADS_NUM = '1'
Push-Location -LiteralPath '平安镇美术/book/v61/daily'
try {
@'
import numpy as np
import draw, arrival, gait, listen, knead, doze, scent, affection, silk

def sources():
    for m in (listen, knead, scent, doze):
        yield m.__name__, m.sequence()
    for m, keys in ((affection, affection.BEATS), (gait, gait.KEYS)):
        for key in keys:
            yield key, m.sequence(key)
    for lion in arrival.IDS:
        yield 'intro', arrival.opening(lion)
        for key in draw.TAKES:
            yield key, draw.sequence(lion, key)

for key, ps in sources():
    q = np.stack([silk.spine(p) for p in ps])
    np.testing.assert_allclose(q[:, 0, :2], np.stack([p.hip for p in ps]) + [-29, 22])
    np.testing.assert_allclose(np.linalg.norm(np.diff(q, axis=1), axis=2), 406/80, atol=1e-10, rtol=0)
    t = q[:, 73, :2] - q[:, 51, :2]
    assert ((t[:-1]*t[1:]).sum(axis=1) > 0).all()
    tip = q[:, -1, :2] - q[:, 0, :2]
    step = np.linalg.norm(np.diff(tip, axis=0), axis=1).max()
    rise = np.ptp(tip[:, 1])
    assert step < 19
    if key in ('listen','knead','scent','tap','gift',*gait.KEYS):
        assert rise > 100
    if key == 'pet':
        np.testing.assert_array_equal(q[24], q[60])
    for i, p in enumerate(ps):
        if i in (0, len(ps)-1) or key == 'intro' and (i <= 44 or i >= 79):
            np.testing.assert_array_equal(q[i], silk.tail.spine(p))
    print(key, len(ps), round(rise, 2), round(step, 2))

import listen_cuts, knead_cuts, doze_cuts

for m, build, stops in (
    (listen, listen_cuts.sequence, listen_cuts.STOPS),
    (knead, knead_cuts.sequence, knead_cuts.STEPS),
    (doze, doze_cuts.release, doze_cuts.STOPS),
):
    src = m.sequence()
    for f in stops:
        poses = build(src, f)
        q = np.stack([silk.spine(p) for p in poses])
        np.testing.assert_array_equal(q[0], silk.spine(src[f]))
        np.testing.assert_array_equal(q[-1], silk.spine(src[-1]))
        np.testing.assert_allclose(np.linalg.norm(np.diff(q, axis=1), axis=2), 406/80, atol=1e-10, rtol=0)
        x, y, z = np.diff([silk.spine(src[f-1]), q[0], q[1]], axis=1).T
        for angles in (np.arctan2(y, x), np.arctan2(z, np.hypot(x, y))):
            np.testing.assert_allclose(np.diff(np.unwrap(angles), n=2), 0, atol=1e-10)
        print(m.__name__, f, len(poses), 'ok')
'@ | & $py -B -
} finally {
    Pop-Location
}
```

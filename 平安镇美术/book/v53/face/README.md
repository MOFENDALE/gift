# 金绣的转面、闭睫与惊讶口

[face53.py](../face53.py) 在 RGB 画面原位画头。入口 [movie.py](../movie.py) 先把 V5.2 的 testfilm 加入模块路径。原色和剪影由 [paint.portrait](../../v52/testfilm/paint.py) 读取 [01 斜面](../../v51/art/01.png) 与 [正面](../../v52/art/front.png)。依赖 NumPy、OpenCV、SciPy、Pillow 和原画笔环境。

## 改稿位置

- `p.face` 依次给头心 x、y，朝向 w，倾角，视线 x、y 和开颌量。坐标按宽 1280 计，画右、画下为正。另读 `p.ear` 与 `p.lid`。常驻保留 `p.f=0`、`w=1`，耳钱与颊宽沿用 01。追尾视线由 `movie.chase(f)` 传入。
- `POINTS` 每行是 800 方斜面点、正面对应点及反向对应点。改轮廓时同时看两边耳钱和须根。角、眉眼、颏分区接笔，外边只取一层。过正脸时保留额角和高光的实际左右。F033–036、F096–100 和 F141–144 重点看近远眼次序和颏线。耳纹、眉梢仍有两张原稿的笔形差。
- `EYES` 按斜面近、远和正面左右分别画内缘及瞳界。`curtain` 画红褐上眶、白绒、弯睫与暖色下缘。闭合时跳过瞳移。F113–119 观察压睫和重新见瞳。
- `surprise` 在 F115 后收口，F122–130 到峰，F137 回原形。`throat` 只在正面口内压暗，保留牙弧、舌尖与红颌。留意 F120、126、132。

## 局部复验

从 v53 目录、已配置绘制依赖的环境执行。下面只在内存中重画，便于多人同时审片。

```python
import movie
import face53
import numpy as np

for n in ("01", "front"):
    assert np.array_equal(face53.expression(n, 1, -.5, 1),
                          face53.expression(n, -1, 1, 1))
for f in range(162):
    p = movie.chase(f)
    before = p.face.copy()
    frame = movie.render(p, 960)
    assert frame.shape == (540, 960, 3) and frame.dtype == np.uint8
    assert np.array_equal(before, p.face)
```

同机位复建用 `python -B movie.py <临时目录>/chase.mp4 1920`，输出另存。成片可用 [verify.py](../verify.py) 核验。另看常驻 idle F000、152、425，tap F018、035，pet F024、036、048，gift F046、094，注意耳钱与眼下白绒。

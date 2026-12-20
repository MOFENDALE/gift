# 金绣 · 四向穿脱

从仓根运行 `python -B 平安镇美术/book/v47/views/draw.py`。可在末尾加 `side rear` 只重出这两对。脚本用与 V4.6 相同的 Python、NumPy、OpenCV、Pillow 与 SciPy 环境，离线写入 [art](../art/) 下的八张 2160 × 1620 RGB PNG，暖纸底为 `#fff9ef`。生成时回读像素，并核对画幅、纸色、头顶和掌底行。

| 机位 | 朱红本体 | 穿戴 | 取材与遮挡 |
| --- | --- | --- | --- |
| 正面站 | [裸身](../art/front-off.png) | [穿戴](../art/front-on.png) | 沿用 V4.5 正脸和颏绒，将第二层胸毛染回朱红。取 V4.2 front3 双肩与袖口，近腿遮住肋侧。 |
| 侧趴 | [裸身](../art/side-off.png) | [穿戴](../art/side-on.png) | 沿用 [V4.6 侧趴](../../v46/studio.py) 的 A 腹色和镜位。从 [V4.1 C](../../v41/art/C.png) 分出近侧两处腕口，沿背弧投影整幅绣被，保留腹底着地暗面。 |
| 斜后 | [裸身](../art/rear-off.png) | [穿戴](../art/rear-on.png) | 用 V4.5 rear 定位 V4.2 rear2，搭片顺右肋缩短，菱花扣和双卷随被缘转折。 |
| 正背 | [裸身](../art/back-off.png) | [穿戴](../art/back-on.png) | V4.2 back7 后摆绕过 V4.5 back 尾根。侧片止于肋侧，背后仍能看到整段白绒。 |

[合绘脚本](draw.py) 复用 [V4.5 分层投影](../../v45/roll/paint.py) 和 [V4.7 侧片](../robe.py) 的 `cloth()`、`panel()`。同对共用镜位与脚影。站姿原料来自不同尺寸的原画，袖边和脚趾笔触仍有细微差异。

# 金绣 · 朝夕相伴｜V4.5 画稿与制作记录

金绣是天生长着醒狮脸、穿绣被的幼兽。[V4.1 C 母版](../v41/art/C.png)是唯一正式造型。本卷研究身体和日常行为，不把以下局部处理当作全角度角色规范。原 [V4.4](../v44/index.html) 及其源文件保持不动。

## 先看绣被下面

[正面](art/front.png) · [斜前站](art/stand.png) · [侧面](art/side.png) · [斜后](art/rear.png) · [背面](art/back.png) · [蜷睡](art/curl.png)。比较同一站姿的[本体](art/free.jpg)和[穿戴](art/wear.jpg)，再看[关节关系](art/bones.jpg)与[六处近看](art/close.jpg)。肩胛绕胸廓滑动，膝在前、飞节在后；头颈的体积不能跟着披边一起收。各方向为独立造型研究，并非同一三维模型投影。背面短绒密度和正面描线精度仍有差别。

| 同一卧姿 | 取自 | 本次判断 |
| --- | --- | --- |
| [短绒暖杏](art/rest.png) | `fur3` | 留红腰和贴身薄绒，折线少，远看胸腹仍容易连成一团。 |
| [乳白层绒](art/soft.png) | `ribs2` | 近后腿挤入白绒，底部向外铺开，较长的腹绒能区别于腰背短毛。用于本次动态；不是已签收母版。 |
| [金旋云绒](art/down.png) | `ribs1` | 毛旋偏暖且厚，翻肚时可读，穿被时与金线争视线，暂不用于主片。 |

`ef10bbb` 的卧姿太薄；`9baa0e9` 增厚后，外弧仍像一整块填充物。新稿先拆胸、腹、屈膝和衣被，再让腹底受压向侧面展开。粗横笔试画像划痕，已放弃；保留腹底长短不一的毛束和腿根斜折。卧姿与站姿不能只改纵向比例。[翻身](05.mp4)从[侧卧](art/flank.png)经[肩先转](art/mid.png)到[仰卧](art/up.png)，用不同方向的背、腹和掌垫素材。淘汰多腿、错脸等完整废稿，只截取可用的毛面和四肢，见[八块分层原件与重切步骤](roll/README.md)。

## 画稿来源与重建

- [编辑配方](recipes.json)记录十张 `source/` 无损画料的源图、参考边长、输出边长、提示、种子和 SHA-256。使用 V4.2 [原有工具与外部权重校验值](../v42/recipes.json)，stable-diffusion.cpp 25168e5、Vulkan、FLUX.2 Klein 4B、Euler 4 步、CFG 1。局部材料不是整张可发布新母版。`sbare` 来自 V4.2 的 `right4`，`flank` 来自 `sbare`；`rib`、`box` 是 [remake.py](remake.py) 中明确坐标的裁窗。不同硬件重推结果未必逐位相同。
- [色调](tone.py)只处理新画料；[躯干与披边](fur.py)沿用 V4.4 的 C 原画分区和镜头坐标。胸与髋各自带动躯干，贴地处放宽、减少纵向运动。肩背固定披面，金边沿原稿下垂，取前一段动作的差值做边缘回落，并从实际披边遮罩投短影。耳钱下方、肩线及腰侧的露白和硬切口已经按原画收边。绣被仍是分层合成，不是解算整件布料。
- 离线复建不需模型。使用 Python 3.12、NumPy、Pillow、SciPy、OpenCV、FFmpeg/libx264，图板中文字体为微软雅黑。把 `book/v45`、`book/v44` 依次加入 `PYTHONPATH`，`FFMPEG` 指向编码器。以下从仓根运行；重出图板会写回本目录，请在单独工作副本操作。先备齐仓内 V4.1–4.4 资源和本卷的 `source/`、`roll/`。

```powershell
$z = (Resolve-Path '平安镇美术/book/v45').Path
$env:PYTHONPATH = "$z;$z/../v44;$env:PYTHONPATH"
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = '1'
python -B "$z/remake.py"  # 只验 C、输入和十张画料
python -B "$z/design.py"  # 裸身、穿戴和三种卧姿
python -B "$z/roll/check.py" $z
python -B "$z/sheets.py"  # 需要已有翻身三姿
```

要研究单幅画料，在库外的权重目录执行 `python -B "$z/remake.py" ribs2 --exe <sd-cli完整路径>`。程序先核权重，拒绝覆盖同名原稿。暖纸底图板和视频都不是可互换背景的透明角色包。

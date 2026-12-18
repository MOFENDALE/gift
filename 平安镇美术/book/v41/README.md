# V4.1｜只看这只红金狮

2026-12-18 · [对照页](index.html)可直接双击打开；请保留同级的 `../v40/art/B.png`。三张均为**来稿的图生图变体**，沿用原造型，不是三套从零设计的角色。未作独占性或商业权利判断。**V4.0 造型未通过**；`efa7d56` 可恢复，仅引用其 B 静稿比较，不把旧稿喂给模型。

2026-12-19 · 负责人选定 [C 款「金绣」](art/C.png)作为红金醒狮静态母版。

## 画面依据

- [本次六格 PNG](reference/original.png) 1248 × 832，与附件逐字节相同，SHA256 `7664dd725d174ac54ecbaeabfab5c9db7645798a987384b8025004d5e1d84bc8`。只取[左上红金狮](reference/red.png)，零起点半开窗 `(53,37)–(345,329)`，292 方，不抹去参考图上的星饰或桩顶。
- [去底输入](reference/input.png)：只做背景蒙版，剔除星、云、桩，在浅暖白 320 方上原大居中，四面各留 14 px。人物像素来自原图。画册按这 14 px 校正对照框，不拉宽、翻转或重画旧稿。旧 B 是四足立姿，不能假装与来稿同姿。
- 参考里的近眼有眉绒罩住，远眼随头向右收窄；嘴的上缘藏在须下，弧形下排齿与红舌把笑托住。左尾与右掌分开，一前两后落地，近前腕的白边压住三趾。先看远近与笑意，再比较勾线、耳钱、角纹和金边。不是靠把瞳画得更大来讨喜。

## 本地制作记录

当前会话有 ImageGen 技能说明，没有内置 `image_gen` 工具，未启用其付费 API 备用脚本。改用现成的 [stable-diffusion.cpp 25168e5](https://github.com/leejet/stable-diffusion.cpp/releases/tag/25168e5) Vulkan / GTX 1660 Ti 在本机完成专业图像编辑，没有将来稿送往在线生成服务。代码只用于素材准备、调用工具、对照排版和检查；未用几何图形、旧脸零件、拼接或局部调色制作候选。

1. 直接从去底图做 832 方编辑，种子 4101、强度 0.39：角被替换成毛簇，右掌底多出白色硬块，淘汰。1024 方直进时默认最近邻采样把高光、耳缘做成了阶梯。改用平滑输入后，1152 方的 417 保住了角和掌垫，但边缘偏软；993 把刺绣画上了脚心。都不作为母版。
2. 用 [Real-ESRGAN x4plus anime 6B](https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth) 从去底输入恢复轮廓，得到[重绘输入](reference/restored.png)。权重 SHA256 `f872d837d3c90ed2e05227bed711af5671a6fd1c9f7d7e91c911a61f155e99da`。**它只是中间图，并非候选。**
3. 分别从这张输入开始，用 [DreamShaper 8](https://huggingface.co/Lykon/DreamShaper) 整幅扩散重绘。`DreamShaper_8_pruned.safetensors` SHA256 `879db523c30d3b9017143d56705015e15a2cb5628762c11d086fed9538abd7fd`。交付为最后一次模型输出的无损 PNG，未做输出放大或二次编码。1280 指实际渲染像素，不意味着从 292 方来稿还原了原作者未提供的高清细节。笔触、毛尖和纹样是模型推断，不是分层手绘文件。

## 复核与续修

每张 PNG 自带 `parameters`（完整正负提示词、种子、步数、强度等）和 `dgl`（推理图）。例如用 Pillow 只读 `Image.open('art/A.png').info['parameters']`。本机在新工作目录用以下参数；先将去底输入另存为 `base.png`，权重分别命名为 `real.pth`、`art.safetensors`，将 `sd-cli.exe` 目录加入本次进程的 PATH。双显卡如卡在设备枚举，可仅对该进程用 `VK_DRIVER_FILES` 指定实际 NVIDIA ICD，并禁用 Vulkan 隐式叠层。不要改系统全局。不同驱动不保证位级复现，调整时另存，勿覆盖原件。

```text
sd-cli -M upscale --upscale-model real.pth --backend vulkan0 -i base.png -o anime.png
sd-cli -m art.safetensors --backend vulkan0 -i anime.png -W 1280 -H 1280 --steps STEPS -s SEED -b 1 --strength STRENGTH --cfg-scale CFG --sampling-method SAMPLER -p "完整正向词" -n "负向词" -o NEW.png --vae-tiling --vae-tile-size 512 --vae-tile-overlap 0.25
```

| 原稿 | Seed | Steps | Strength | CFG | Sampler |
|---|---:|---:|---:|---:|---|
| [A](art/A.png) | 9801 | 23 | 0.225 | 4.6 | dpm++2m |
| [B](art/B.png) | 1107 | 23 | 0.287 | 5.2 | euler |
| [C](art/C.png) | 4411 | 23 | 0.34 | 5.2 | dpm++2m |

共同正向词（将下方每行的内容替入 `STYLE`）：

```text
(Chinese lion dance:1.1), red and golden horned guardian lion cub, single striped spiral horn, white fluffy eyebrows, smiling mouth, amber eyes, raised paw showing round paw pads, finely detailed STYLE, isolated on ivory

A: Chinese hand painted game illustration, exquisite line quality, silky ivory fur, oriental embroidery on red silk, detailed paw pads
B: magnificent traditional Chinese ink and gouache, billowing silky ivory hair, delicate brush linework, sumptuous gold embroidery, playful animal eyes
C: gorgeous chinese fantasy game illustration, dramatic lighting, soft downy ivory fur, ornate golden filigree, intricate fine brush strokes
```

共同负向词：`3d, human, plastic, photograph, duplicate, sharp claws, teeth on paws, distortion, noise, blurry, text, watermark, border, objects`。普通离散调度、RNG `cuda`，实际计算后端为 Vulkan。

## 同尺复看｜制作时的观察

- **A 初晴**：眉、须的转折与抬掌的三小一大肉垫最接近来稿。原尺寸舌中央和近眼小高光里各有深色细点，额镜内圈有一道细线。
- **B 绒雪**：白须转折更软，笑口更开，趋近亲人的幼兽；下齿更齐，掌心几块亮色没有 A 的结构分明。
- **C 金绣**：眉峰更利、颏绒分束和金边明暗更明显，英气更重。鼻梁与原图平滑的鼓筒有差别，掌垫反差偏低。再试更浓的水彩（16408）时眼中出现过多亮点，掌心多出图记，未选。

三稿共享同一来稿，姿态和大轮廓非常接近。手机缩看更容易分辨眉眼和笑口，绣纹差别请打开原图。足下没有桩与投影；底色为模型生成的暖白，有轻微明度变化。细绣不全是可解释的图案，白毛也偏成束而不是逐丝精绘。

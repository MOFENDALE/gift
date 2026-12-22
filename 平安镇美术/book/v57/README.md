# 平安镇 · 三景迎春

[同屏评审](index.html) · [竖幅原稿](index.html#editions) · [品牌手册](index.html#guide) · [判断与验收](../../../醒狮拜年交接/V5.7界面艺术指导与验收.md) · [原年信](../v56/index.html)

在桌面 Edge 本地打开 index.html。先看「三案」的一份心意，再切零份和一百份。点「全屏」或「单开」可连续走一条路。手机默认单案，切「三案」横滑比较。宽度选项设定内页的 CSS 视口，外框按可用空间缩放，桌面标出比例。三窗独立播放，不用于同帧审片。

| 候选 | 从家出发 | 亲友收信 | 带一份心意回来 | 百福图 | 一家人送妈妈 |
| --- | --- | --- | --- | --- | --- |
| A 灯火平安镇 | [雪夜](experience.html?style=A&count=0) | [门帖](experience.html?style=A&view=receive) | [回灯](experience.html?style=A&view=return) | [万家灯火图](experience.html?style=A&view=album&count=100) | [合送](experience.html?style=A&view=family&count=0) |
| B 东方珍藏绘卷 | [绢画](experience.html?style=B&count=0) | [启封](experience.html?style=B&view=receive) | [梅印](experience.html?style=B&view=return) | [百福长卷](experience.html?style=B&view=album&count=100) | [合送](experience.html?style=B&view=family&count=0) |
| C 我的神兽小院 | [晴窗](experience.html?style=C&count=0) | [家书](experience.html?style=C&view=receive) | [铃音](experience.html?style=C&view=return) | [小院岁时记](experience.html?style=C&view=album&count=100) | [合送](experience.html?style=C&view=family&count=0) |

## 操作与数据

- 试一封自己的信，点头或滑过头顶、执笔、改字、预览、迎狮、读信、选一条带子、捎话或留白、跟金绣回家。主人点佩带可读最新一条，点景边串饰可读这一组。「心意」与年册能按姓名或三位编号找原话。只打开一份只消去这一份的新标记。
- 亲友视图只展示这一封。私人年册看参与者，转无名净图后轻触画面隐藏操作，截图留存，再触恢复。家人合送独立展示三句示例，点三个结饰分别揭开。没有邀请或真实揭晓服务。
- 所有亲友、数量、起始消息均为演示数据。AI 拟稿调用 [V5.4 本地模板](../v54/letters.js)，可以再拟，预览后才进入接信。每窗只在内存中修改，重载、切换评审方案或画面会复位。无账号、上传、支付、真实投递或跨年数据库。公开预览仅验证画面隐私，不能将当前页面当作脱敏后的分享文件。请用虚构资料演示。

## 制作与复核

- 分别见 [A 雪落长桥](A/README.md)、[B 松鹤](B/README.md)、[C 晴窗候信](C/README.md)、[三款手绘字标](marks/README.md)。空景、信笺底纹 leaf.svg、字标和 [器物图标](objects.js) 可独立改稿。主色和按钮材质见 [品牌手册](index.html#guide)。研究图不随产品发布。
- [体验页](experience.html) 的 base 指向 V5.6，使其复用原有相对资源地址。保留相邻 v53、v54、v55 与 v56 目录。角色、影子、声轨与挂点不改。三色只在当前彩带画布替换丝带渐变，梅扣金边照旧。更换 V5.3 画笔时同步核对 product.js 色值、三条样带与实际佩戴。评审工具与体验入口分离。
- 在仓根执行下列命令。本机 Node 24.13、Playwright 1.62.1、Edge 159。已有模块路径可由临时启动脚本载入。其他环境只需把 playwright 放入 Node 可查路径并安装 Edge，复建场景另需 @napi-rs/canvas 0.1.100。运行前检查工作盘和系统盘空间，逐案串行。只查看不需要安装制作工具。

```powershell
. E:/礼临时工作区/V44/start.ps1
$env:TEMP = $env:TMP = 'E:/礼临时工作区/V57'
node 平安镇美术/book/v57/check.cjs
node 平安镇美术/book/v57/gallery.cjs
node 平安镇美术/book/v57/proof.cjs
```

[触屏回归](check.cjs) 可设环境变量 REVIEW_DIR 保存分步图到指定临时目录。[总画册回归](gallery.cjs) 从画册首链进入评审，验证三窗、全屏和原稿大图。[竖幅出图](proof.cjs) 会重写 proof 下的交付图，末尾可传 A、B、C 或其组合。390 × 844 视口，2 倍采样，减弱过场，等字体、空景及实际视频帧再截取。常驻取 F012，归家取 F049。六幕顺序为首页、写信、收信、展信、归家、年册，另有六档首页与合家图。原稿包含每屏 780 × 1688 的界面采样，狮子沿用已编码透明视频的细节。导出不保证跨浏览器字节相同。

## 字库

[霞鹜文楷 Medium](https://raw.githubusercontent.com/lxgw/LxgwWenKai/main/fonts/TTF/LXGWWenKai-Medium.ttf) 与 [Noto Serif SC](https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifsc/NotoSerifSC%5Bwght%5D.ttf) 分别另存为临时目录的 Kai.ttf 和 Song.ttf。版权及 SIL OFL 1.1 见 [楷体许可](fonts/Kai.txt) 和 [宋体许可](fonts/Song.txt)。字标直接绘制路径。界面用改名子集 PinganProofKai 和 PinganProofSong，宋体取 630，缺字交给系统回落。新增固定文案后用 Python 3.12、fonttools 4.69.1、brotli 1.2.1 运行 [build.py](fonts/build.py)。

```powershell
python 平安镇美术/book/v57/fonts/build.py E:/礼临时工作区/V57/director
```

脚本核原文件 SHA256 后写回两个 WOFF2。上游变更时先核许可和版本，再更新校验与页面截图。

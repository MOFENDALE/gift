# 百灵过年 · V3.3 静态概念验证

[打开画册](index.html) · [灯火夜景](night.png) · [雪后白昼](day.png) · [甲组原幅](night-play.png) · [乙组原幅](other.png) · [白昼原幅](day-play.png)

人间有四季，镇中有百灵。年关将近，醒狮过桥出门。玉兔在矮案边替它留一份桂糕，灵狐把最后一盏灯放到路边，等它回来。人间的亲友送出祝福，神兽带去各家，又把收到的彩带与心意带回镇中。一年一只，收藏的是那年谁祝福过谁。平安镇已确定采用[全神兽世界观](../../../醒狮拜年交接/首期开发文档.md)。本版为静态画册。

## 看图与选稿

同一条街、同一座桥、同一只歪头狮。两种身量的掌柜都能从柜下弧门出入；矮案让兔爪够到糕，提灯上留环让狐衔，屋檐有歇脚枝，水面留出桥洞和通道。近处低门对应小兽，非大兽正门。今天只画出生活痕迹，没证明实际通行、叼灯和抓握可行。画册末尾同脚线比的是屏幕高度，不是现实尺寸。

|掌柜|透明原格|取稿（批内从 0 数）|判断|
|---|---|---|---|
|玉兔甲·捧月|[101×143](sprites/pearl.png)|moon_0 反向|正面圆身，前爪拢一枚糕，眼尾微低。小尺寸最容易读出温顺，头饰还可减。|
|玉兔乙·卷酥|[120×133](sprites/sweet.png)|bun_0 反向|侧坐露出后腿与前爪，眉眼更机敏。卷尾像松鼠，不能只靠长耳说明身份。|
|灵狐甲·灯芯|[156×165](sprites/ember.png)|sun_0|赤背白胸、黑足、炭色大尾。回看灯的眼神和铺面暖光相接；初稿目光过凶，改过眉、眼和嘴角。|
|灵狐乙·青焰|[142×173](sprites/mist.png)|snow_3|长腿、青白毛和挑起的尾梢，在夜色里更出挑；像过路的灵使，邻里感弱些。|
|送福使者·醒狮|[188×205](sprites/lion.png)|[O 歪头](../v25/O/tilt.png)|复用原 192 方格，最近邻投到 250 方格再去透明边；不重画五官、不加角色调色。|

本轮优先看甲组。两位掌柜一静一动，金色与青色小件呼应醒狮，红狮仍是画面最大的角色。乙组检验不同体态，不是甲组换色。三者站位仍有合影感，兔狐饰品偏华丽，狐毛暗部比狮更硬，白昼店灯偏亮。四套兔狐造型均纳入[神兽居民规划](../../../醒狮拜年交接/平安镇世界观设定.md#神兽居民规划)，比例与制作工艺待验证。

## 从概念到原格

本机没有可直接调用的内置 ImageGen。使用本地 GTX 1660 Ti、[stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp/releases/tag/25168e5) Vulkan 和 [DreamShaper 8](https://huggingface.co/Lykon/DreamShaper) 纯文字生成 10 组共 40 张 512 方草图；没有把历史狮稿、用户文件或商业角色送入模型。三批起始种子 1833 / 453 / 861，步数 21 / 18 / 18。筛掉拟人、错肢、多尾和装饰压过身体的稿。四张入选全在第二批，下附实际指令，提示词是期望而非出图描述。模型文件 DreamShaper_8_pruned.safetensors SHA256 `879db523c30d3b9017143d56705015e15a2cb5628762c11d086fed9538abd7fd`。仅作概念探索，[模型发布信息](https://civitai.com/api/v1/models/4384)不等于形象独占权或商用清权，正式采用前另查权利与近似性。

[概念层](source/)是选稿抠图修复版，非像素原画。IS-Net 去底后补耳和白毛，青焰因身上出现破洞改按灰底差异提取。`pixels.py` 收色、压轮廓、统一暗部，再叠同名 `-ink.png` 独立透明点修层，眼眉、糕、金桂和火星均可单改。`sprites/` 才是静态二值透明 PNG，不是可直接驱动的多向角色。场景不是整张模型直出：从旧回灯渡绘景关闭人物、舞队与艄公，重排店面与地面陈设；先改山天再叠塔，避免天光盖掉塔尖。`market.py` 以整数倍贴角色，夜里仅给兔狐补暖边及地影。高清概念合成 1920×1080，实际合成 960×540；不意味着已接入游戏。

### 参考如何影响画面

- [李白《把酒問月》](https://zh.wikisource.org/wiki/把酒問月)的白兔捣药给了前爪劳作的出发点，糕印与糕铺是本镇改编。[《南山經》](https://zh.wikisource.org/wiki/山海經/南山經)中青丘狐以尾辨形，本稿借尾形区分性格，不称九尾，也不把掌灯说成古代传说。
- [SLYNYRD 色板](https://www.slynyrd.com/blog/2018/1/10/pixelblog-1-color-palettes)启发亮面偏杏金、暗面偏靛灰；[像素狐作者展示](https://kyukei-dot.itch.io/fox-asset-pack)把小身形与大脸图区分，故分开检查原幅耳尾和放大眼神，不取其素材。
- [Eastward](https://www.eastwardgame.com/) 与[上轮城镇画面观察](../../../醒狮拜年交接/V3.2生活化表演与动作减法.md)：先看店招下的眼线与足位，再定前景小物。借鉴[迪士尼视觉开发流程](https://www.disneyanimation.com/process/visual-development/)中角色与世界一起设计的思路，用案、灯和低门交代职业而不是穿人衣。

### 复建（仓库根目录 PowerShell）

Windows 项目字体、Python Pillow / NumPy、Node 可解析 @napi-rs/canvas。已保存所选概念层和笔触，不需要模型或外网。以下会重写本目录成图，不写正式小程序或历史店铺 PNG。

```powershell
$out='E:\礼临时工作区\V33\retest'
New-Item -Force -ItemType Directory $out
node 平安镇美术/hd/shops/shops.cjs --shops-only $out
python -B 平安镇美术/pixel/v33/town.py $out
python -B 平安镇美术/pixel/v33/pixels.py
python -B 平安镇美术/pixel/v33/market.py $out
```

本机另建空临时目录，复建 PNG 哈希未变。重新推理和跨字体、硬件环境不保证逐粒一致。以下仅为入选批次生成留档，工作目录另备工具与模型，以 `moon bun sun snow` 为参数；二进制和废稿不入库。

```python
import subprocess as sp,sys
prompts={
'moon': 'a tiny round magical baby bunny rabbit, (huge fluffy ears:1.3), pastel ivory and turquoise with long upright ears, soft white fur, little pink paws holding one golden mooncake, golden osmanthus flowers behind ear, moon pendant, shy brown eyes, sitting, facing right',
'bun':'a cute round baby lop eared rabbit, floppy ears, curled up, light brown fur, pink peach blossoms tucked behind ear, red knotted collar with a golden bell, sitting, big brown eyes, cream paws, facing right',
'sun':'cute elegant little red fox cub in profile facing left, sitting, big sweeping fluffy curled bushy tail with white tip, black paws, red and golden tassels with a brass bell, pointed ears, expressive amber eyes, white chest',
'snow':'one beautiful small white arctic fox, blue and white fluffy tails curling upwards, gold ornaments and red tassels, turquoise eyes, blue tipped ears, trotting, side view, facing left'}
for i in sys.argv[1:]:
 p='(full body:1.2), chibi, big head, short legs, mythical familiar, (ornate eastern fantasy accessories:1.3), teal and gold ornaments, '+prompts[i]+', chinese fantasy spirit animal, detailed jrpg mascot, enchanting, intricate design, exquisite japanese game illustration, painterly cel shading, ink outline, character design, (isolated on plain gray background:1.3), masterpiece'
 neg='human, person, clothes, hands, duplicate, anthropomorphic, biped, cropped, out of frame, text, signature, watermark, multiple animals, extra legs, extra ears, photo, 3d, plastic, scenery, grass, floor'
 cmd=['vk/sd-cli.exe','-m','art.safetensors','--backend','vulkan0','-W','512','-H','512','--steps','18','-s','453','-b','4','-p',p,'-n',neg,'-o',i+'.png']
 with open(i+'.log','w') as f:sp.run(cmd,stdout=f,stderr=f,check=True)
```

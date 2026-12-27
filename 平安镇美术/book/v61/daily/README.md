# 六狮的招呼与回礼

[日常互动](../review.html#daily/red)可换角色、摸头、点鼻和试挂三件。[新旧同看](../review.html#compare/pink)选择招呼或回礼后，可在同一秒停下放大。帧号从 F000 起，每秒 30 格。

## 看动作

每只狮重画一条 `tap` 和一条 `gift`。回礼各 120 格，新礼在 F023 由播放器系到近耳。片子有透明通道，佩饰另画，角色本身和动作不会随佩饰更换。

| 角色 | 招呼 | 收礼 | 独处时偏好的路线 |
| --- | --- | --- | --- |
| 金绣 | 84 格。F032 探掌，F044–052 颊贴趾，F065 落回 | F039 垂眼认结，F062、077 前掌依次向你靠，F082 闭笑 | 亲近人、追尾，歇下后侧躺翻肚皮 |
| 玄雷 | 84 格。先侧耳，F027、042 两掌击节，F051–066 摇鬃 | F029 闻响小退，F037–055 侧听，F078、090 两下轻重不同 | 盯远处，转背巡视再折返 |
| 曜阳 | 108 格。F019 先看披边，F053–069 用掌顺过金披 | F047、063 整步，F084–093 低拜，回眼后抬头 | 端坐理毛，缓步过庭 |
| 霜雪 | 111 格。F027、044 收掌，F058–066 枕腕，F073 起身 | F044、055 两次轻嗅，F086 闭眼蹭向人 | 蜷卧、侧蹭，打呵欠后伸腰 |
| 青岚 | 96 格。F027 沉肩，F034–041 腾空，F042、044、046、049 依次接地 | 四掌交错退一步，F070–077 腾起，F078、080、082、085 回到站位 | 先嗅探，忽然转身加速跑 |
| 桃夭 | 105 格。F021 偏头，F042–055 捧花，F072 藏脸 | F049 抬眼，F070–076 掩口，F098 回眸 | 先看灯再踱步，偏爱贴人、受抚 |

## 选片与接姿

[性格脚本](../mind61.js)继承 [Mind](../../v58/mind.js)。页面先载 [Library](../../v58/library.js)、旧 Mind 与 [V6.0 片单](../../v60/motion/films.js)，再载 [新轨迹](data.js)、性格脚本和 [总片单](../films.js)。本组只提供 `Daily61[id][key]` 的 n、title、from、to、track，路径交给总片单。新片统一从 stand 出发，回到同一站姿。其余接片沿用原动作库。

- `new Mind61(lion, scene, random)` 接受狮名代号、场景 A/B/C 和可选随机函数。`trial()` 从专属招呼开始，`clone()` 给播放器预读，复制动作历史和当前路线。实际播放后按片长调用 `done(key,seconds)`。
- `choose(available)` 只在接点选片，available 由播放器验证媒体与回程。桥边更常出游，山前更常驻足，软垫上更常休息。跑跳后先休整，去过的路线不会立即主动再走一遍。
- `touch(kind,side)` 取消原定路线。坐卧时优先原姿回应，收礼和惊喜保留到站稳。主动走动、睡醒、初遇和抚摸后续仍从各狮可用的旧动作中接续。点按中途有抬腕和换重，不能按旧 tap 的 75 格掐断。

## 画笔

[招呼谱](hello.py)和[回礼谱](thanks.py)分别安排四掌、肩髋、头颈、眼耳、下颌与尾梢。[姿态与佩带](acting.py)把移步限定在抬掌至落掌的区间。披缘、五段尾梢有独立滞后量。[出片](draw.py)逐格调用 [V5.8 的分层画笔](../../v58/rest58.py)，以 1280 × 720 黑白两底绘制，合成 960 × 540 RGBA。袖根在颏后，回折的腕掌在须前。[V6.0 衣绣](../../v60/motion/costume.py)按肩髋与额面定位，桃夭另用[花饰采样](../embroidery.py)收细瓣边缘。花和叶随镜绘入，青叶从趾后穿出。

三槽坐标为 1280 × 720 画幅内的扣心、角度、比例与显隐。金绣 F057–062、曜阳 F060–074 的近带沿前腕遮罩量出能露出的长度，腕口让开后再露带梢。佩饰行进由[挂饰画笔](../../v60/gifts/ornaments.js)计算，长度取长穗估值，实际摆幅受款式和播放间隔影响。

## 复验和复建

在仓库根的 PowerShell 运行。使用工程原有 NumPy、SciPy、aggdraw、Pillow、OpenCV、PyAV 和 Node。PyAV 需支持 libvpx-vp9，导出同窗另用 libx264 和本机微软雅黑。下列命令只向临时目录生成对照片或重建副本，重建前检查工作盘余量。

```powershell
$py = "$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$z = "平安镇美术/book/v61/daily"
$u = "E:/礼临时工作区/V61/daily"
New-Item -ItemType Directory -Force -Path "$u/rebuild" | Out-Null
$env:PYTHONPATH = "E:/礼临时工作区/V61/lib"
$env:TEMP = $env:TMP = $u
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
$env:OPENCV_FOR_THREADS_NUM = $env:NUMEXPR_NUM_THREADS = '1'
node "$z/check.cjs"
& $py -B "$z/check.py"
& $py -B "$z/check.py" --compare "$u/compare.mp4"
& $py -B "$z/draw.py" "$u/rebuild" tap
& $py -B "$z/draw.py" "$u/rebuild" gift
& $py -B "$z/draw.py" "$u/rebuild" data
```

可在 tap 或 gift 后追加角色代号，仅重画指定片。data 按正式 films 目录已存在的十二个同名文件和当前谱生成，复制前先核对片源。[同窗与解码自检](check.py)按表中顺序每狮先招呼后收礼，旧片左、新片右，均原速。旧招呼较短，播完保持末姿并标注。对照只看狮身，动态佩带请在审片页看。

[接片自检](check.cjs)覆盖三景 12,600 次选择、13 种落姿各五种触摸、缺片时回退、三槽和收腕。十二片共 1,308 格，逐格解 VP9 透明通道，核 30 fps、15 格关键帧间隔、边界和相邻重复帧。原谱计 4,547 次承重，连续承重掌轴无漂移。每片重画首末和三处动作窗，共 60 格，主体 RGB 逐通道平均绝对误差最高 7.232/255。此数据用来识别错片和错帧，原速观感与实体手机显示请另看。

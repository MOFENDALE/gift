# 六狮共用舞台

[迎狮入口](../index.html) 的舞台只画本狮与三件挂饰。背景、按钮、页面切换和身份归产品管理。可在[逐帧画册](../album.html#compare)按实际帧号核对动作与扣位。

## 接入

相对 `v60/`，先用普通脚本载入 `../v58/library.js`、`../v58/mind.js`、`../v54/tracks.js`、`motion/films.js` 和 `gifts/ornaments.js`，再载入 [player.js](../player.js)。容器为定位的透明 16∶9 舞台，交互时设 `touch-action:none`，允许键盘聚焦。

```js
const player = LionPlayer.mount(stage, {
  lion:'red', scene:'C', mode:'home', wear:[0,-1,-1], muted:true,
  onTouch(name) { cue.textContent = name },
  onEnd() { next.hidden = false }
})
```

- `trial` 从站姿接各自偏好的短表演。金绣转向招呼，玄雷转身雀跃，曜阳转向静听，霜雪趴下枕爪再轻蹭，青岚追尾，桃夭凑近歪头。`home` 先静听再随场景选动作。A 偏走跑，B 静看，C 能伏卧、翻身。沿用 V5.8 的落脚接点、历史和体力，触碰优先于预排，降动效只响应手动动作。
- `react('tap'|'nose'|'stroke'|'gift'|'surprise')` 按姿态请求回应，实际开始时才回调中文动作名。按住头部或抚过可触发抚摸。跑动中先到可接位置，静息可在中性帧提前回应。每次最多准备一条后续片，不把连续点按排成长队。
- `still` 只载本狮站姿海报。`greet` 使用本狮专场的声轨和真实时长。`gift` 用第 0 槽展示新礼，F023 才出现。两种演出结束保留末格并且只调用一次 `onEnd()`。重播时重新挂载。
- `dress(wear)` 传三个整数，各为 0 至 7 或空位 −1。每次以 1280 × 720 原坐标和当前片的同帧轨迹调用画笔。帧号从零起，容器的 `data-lion`、`data-clip`、`data-frame` 供同页读取。`mute(true)` 静音，自动播放受限降为静音并发出 `lionmuted`。
- 弹层用 `pause()`、`play()`，隐藏标签会停绘。离开页面调用 `destroy()`，取消触控、回调和定时器并卸下媒体。挂到同一容器会自动清旧实例。缺片事件 `lionmissing` 携带 `{lion,key}`。缺少回程时不进该转向，未交付的专场不借别款。

## 首段和接点

`home` 优先取本狮的 `LionFilms.get(lion,'intro')`。它是静听的 F000–089，与 `idle` 共用前 90 个挂点，舞台仍记为 idle。无短片或无法打开时才读同狮整段。无触碰时在 F064 开始预备下一段，到 F080 附近的中性姿态接下一个站姿动作。开场互动优先，F044 正合眼时若抚头，先播至 F079 再转受抚。首次触碰可直接打断尚在加载的待机。

| 角色 | A 试养与 C 回家首轮偏好 | 回到正面后的偏好 |
| --- | --- | --- |
| 金绣 | meet → hello | hello |
| 玄雷 | meet → hop | right → run → brake |
| 曜阳 | meet → watch | turn → passby → halt |
| 霜雪 | settle → peek → nuzzle | quiet |
| 青岚 | chase | turn → dash → halt |
| 桃夭 | tap | petface |

以上为无干预且片单齐备的起手。A 试养直接从同狮站姿入戏。B 书信场景避免主动发起偏好串。主动点按会取消待演串，后续交给 [Mind](../../v58/mind.js) 的场景、姿态、精力与近期动作决定。移动时画幅按容器收放，归位还原。每次只挂当前片和至多一条预备片，演出单片，静态为零片。

产品的 `scene()` 在清空舞台前调用旧实例的 destroy。演出直读年信、回小院和换人走同一条清理路径。销毁时同步停止播放、禁音、清回调、移除 src 并调用 load 释放媒体，再移除舞台。已销毁实例晚到的通知不改变新页。浏览器底层内存回收时机由浏览器控制。

## 复验

[check.cjs](check.cjs) 默认只用 Node。六狮三景推演 12,600 个动作接点，45 个日常动作均可到达，另 1 个探掌只供审片。[lifecycle.cjs](lifecycle.cjs) 用模拟媒体事件驱动正式播放器，核对短片预读、缺片回落、换人、销毁、降动效和佩戴时码，不解码影片。

```powershell
node 平安镇美术/book/v60/player/check.cjs
. E:/礼临时工作区/V44/start.ps1
$env:LION_PROOF = $env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force E:/礼临时工作区/V60/player).FullName
node 平安镇美术/book/v60/player/check.cjs --edge
node 平安镇美术/book/v60/player/check.cjs --edge --touch
```

浏览器检查用本机 Playwright，默认 Edge 离线单页。可选环境变量 `LION_SHELL` 指向本机已安装的 Chromium headless shell，改用低内存单进程，仅供小样，不等同于 Edge。截图目录 `LION_PROOF` 可省略。`--touch` 模拟 390 宽触屏，不带则 1366 桌面。`--quick` 只走红粉、演出开关声、点按抚头、谢礼跳看末段与销毁。正式版去掉它，另核所有已到款的试养、金绣原速末帧、私信中跳读后旧片卸载、回小院和换人。最终需另听设备外放并检查实体手机上的衔接。

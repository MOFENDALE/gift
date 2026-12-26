# V6.0 六狮迎春 · 数据接口

先加载 `family.js` 再加载 `store.js`。下文 S 为 `window.TownStore`，同步方法，失败抛可展示的中文 Error。用于本地虚拟演示。名字、署名、称呼限单行 12 字，年信 300 字，留言 100 字，按 Unicode 码点计，页面用 textContent。

- `S.people` 为 `{ning:'阿宁',mei:'阿梅',xia:'小夏'}`，`S.as('mei')` 切换本标签身份。初始 ning，三人都未请狮。`S.calendar(phase)` 返回切换后的本人当年状态，2027 用 `before/eve/lantern`，2028 用 `next/nextEve/nextLantern`。两届都支持请狮、密语和百福图。切年后重取 state，以返回值的 year 选年份，清空旧的视图、待发操作和卡片预览。进入 2028 后用 `S.state(2027)` 回看，没发生的年份不预填样本。
- **产品组请同步**　`state.phase` 对应六个时点，新增 `state.season` 只取 `before/eve/lantern`。判断可封密语用 `state.season==='before'`，元宵用 `state.season==='lantern'`。2027 归档的 season 为 lantern。可回拨到 2027 演示，此时不能读取 2028。卡片只看自身 owner 与 year，信件只看自身 sender、to 与 year。实际是否能看字以礼物的 hidden 为准。
- `S.state(year?)` 只读本人，返回 `{me,year,phase,season,archived,local,lion,name,names,owned,all,wear,slots,locks,gifts,given,sent,inbox,drafts,years}`。me 是身份 id，local 为 true 表示可持久化。lion 未请时 null，name 为当前狮名，names 按 lion id，owned 为可用 id 数组（含 red），all 为已选全集。wear 给播放器如 [0,-1,-1]，slots 为三格礼物 id 或 null，locks 三布尔。gifts、given、sent、inbox 新在前，drafts 按收件人 id 查，years 为本人有记录年份数组。
- `state.given` 仅取本人在所选年份送出的礼物，每件在礼物字段外加 `owner` 和 `card`。owner 为收礼人物 id。邀请挂件用 card 回到该届邀请，年信回礼的 card 为 null，用 letter 找原信。送礼人可读自己的原话，收礼人仍按 hidden 揭晓。即使未请狮、仅赠礼，该届也列入 years。真实服务按登录用户和年份筛选赠礼，禁止用署名查询。
- `S.trial(lion)` 返回 `{lion,name,wear}`，只预览，取消直接离开。`S.choose(lion,plan='owned')` 免费或已有用 owned，模拟单款传 'single'、全集 'all'，`S.prices={single:688,all:1988}` 单位分。`S.rename(name)` 当前狮改名。as/calendar/choose/rename 及以下佩戴操作均返回最新 state。
- `S.invite()` 主人取卡，`S.visit(id)` 任意身份按 id 看卡。卡 `{id,owner,year,lion,name,wear,mine}`，owner 为主人身份 id，mine 仅自己在此卡送的礼物数组。换狮仍是同一张卡。访客 `S.give(id,{index,from,msg='',sealed=false,token?})` 返回礼物。index 整数 0–7，from 为署名，sealed 表示除夕密语。空白不封。
- 礼物 `{id,year,index,from,msg,sealed,hidden,seen,letter}`，id 为独立字符串，letter 为来信 id 或 null。未到期主人只见 hidden=true、msg=''。主人 `S.seen(id)` 仅标这件已读并返回该礼。佩戴 `S.wear(slot,id)`，卸下传 null。`S.lock(slot,true|false)`，slot 从 0 起。新礼不自动换戴。
- `S.draft(to,data,expected?)` 存草稿，data 为 `{body,from,address,token?}`。to 为身份 id，address 为称呼、from 为落款，两者省略用角色名。返回草稿 `{year,sender,to,body,from,address,token}`。`S.draft(to,null,expected)` 清空后返回 null。`S.send(预览对象,expected?)` 发送并返回信，已送出的草稿不再列出。每份礼或信可用 `S.token()` 生成一次重试标识，重试传原 token。直接发送也可省略 token。
- **双页写信**　打开编辑器时取 `let base = S.state().drafts[to] ?? null`。每次保存或清空只在成功后更新 `base = S.draft(to,data,base)`，预览后用 `S.send(preview,base)`。base 保留七字段和原始空白，preview 可去首尾空白。另一页改动、删除或送出后，旧页改写、清空或首次发送会抛 `error.code === 'DRAFT_CHANGED'`。保留本页输入，等用户选择是否重载。明确传 null 表示期望尚无未发稿，省略或传 undefined 沿用旧调用，不比对页面快照。兼容联调时仅有 32 位随机 token 的草稿。
- 信 `{id,year,sender,to,from,address,lion,name,wear,opened,reply}`，sender/to 是身份 id，reply 为礼物或 null。sent/inbox 和 `S.letter(id)` 仅当事双方可查，发件方另有 body，收件方拆后才有 body。收件方 `S.open(id)` 拆信返回含 body 的信，`S.reply(id,{index,from,msg,token?})` 免费回礼一次，返回礼物。来信按发送时快照，不随换狮变化。
- 私人百福图用本人 state，`S.publicView(year?)` 净图仅 `{year,lion,wear,items}`，items 为全部挂饰款式整数数组，零份为空。揭晓由 phase 判断。元宵前可预览。所有 id 都是不透明字符串，分享只传卡或信 id。禁存储本页降为内存，显示 local=false，刷新不保留。

## 记录归属与可见范围

每次操作都重新读当前节令和数据。身份保存在本标签的 sessionStorage，其他记录只用当前浏览器的 localStorage，前缀 `pingan.v60:`。不读取旧版，不预填收到的礼物、朋友的话或往届经历。两年的初始状态都没有已请的狮，red 始终免费可用。未指定的昵称取自 [family.js](../family.js)。

| 本地记录 | 内容与投影 | 真服务对应职责 |
| --- | --- | --- |
| `phase` | 2027 丁未、2028 戊申各三个手动时点，初始 2027 节前，所有标签共用。没有定时器或真实揭晓时刻 | 由服务端确定春节年度、时区与揭晓时间，客户端不得改时钟或获得未揭晓正文 |
| `space/年/人物` | 主人的当年空间。card 为随机邀请号，lion 为当前狮，names 存各自小名，owned、all 表示本届试选权益，slots 存礼物 ID，locks 固定位置。多人卡沿用空间，按实时狮名与三槽款式展示。访客只见主人和自己的赠礼，不见其他署名 | 用户与年度空间唯一，邀请凭据只授权当届拜访。会话身份和权益校验放在服务端，交易另做合规、订单验签和退款处理 |
| `draft/年/发信人/收信人` | 每对人物一份未发草稿，仅本人可见。输入保留空白，确认时去首尾空白、保留正文换行。试用、取消、换狮不清稿 | 草稿按发件人鉴权，按版本处理并发修改 |
| 时间序号与随机尾码组成的记录 ID | kind 为 letter 或 gift。year 固定届次，actor 为发起人，other 为指定收件人或收礼主人。信里保留当时的狮、名字、款式和挂饰 ID，给收件人只传款式。礼物按 ID 收藏，每份都可单独读。回礼的 letter 指向原信 | 信件和礼物分别验证收发双方，服务端按用途选字段。不得用昵称、落款或卡面称呼鉴权 |
| `open/年信ID`、`seen/礼物ID` | 只有指定收信人能拆信，只有主人能标记单件礼物。浏览列表不改未读。未到期密语不返回正文、不能标已读，署名与款式照常给收礼人。空留言不封存，不生成代写 | 用服务端逐件回执和单条索引，不给访客整册读权。分享净图走独立字段白名单 |

回拨节令只改变演示投影，已经被人看到的文字无法撤回。两届都能从节前进除夕和元宵。到了次年，上一年只可回看、拆信和补读，原邀请停止新增，原信不再追加回礼，不转移权益和装扮。回拨到上一年时，未来卡、信、礼物不可读。要重演上一年可继续操作本机原有数据。没有实际记录时 `years` 为空。一个主人可以邀请两位朋友，每个人也可另开自己的当届空间。

**隐私边界**　只用虚构内容。模型按当前身份做字段投影，不能阻止本机操作者切换身份、调节演示节令、查看或改写浏览器明文存储。净图只使用 `publicView`，不把私人年册隐藏在公开页面里。模拟身份、署名与真实微信账户无关。双击文件时不同浏览器或文件路径可能分开存储，请用同一入口和浏览器。禁存储时仅当前页内存可用，切换身份仍可走完整流程。空间不足或记录损坏时报错，保留已有数据。

**重试和并发**　已确认但中断的草稿按收据隐藏。同一 token 携原内容重试返回原信，不清新稿。新 token 可以同款再送，年信回礼每封至多一份。按人、按年绑定新 token，身份和年份变化后重新确认。每封信、每份礼单独追加，按记录 ID 顺序合并重复请求和同信回礼，持久化后双方重读同一份。空间、草稿和节令写前比对再读回。草稿快照可以拦住已落盘的改动。localStorage 没有跨页事务，两个写入完全重叠时仍可能都显示成功或相互覆盖。真实服务需用事务、发起人和请求号的唯一约束、单信回礼唯一约束及空间和草稿版本校验。推送与分享另行确认送达。

## 复验

在仓库根目录运行以下命令。首条只需 Node，第二段使用本机已有 Playwright 和 Edge，新建离线测试上下文，不加载个人资料。

```powershell
node 平安镇美术/book/v60/store/check.cjs

. E:/礼临时工作区/V44/start.ps1
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force E:/礼临时工作区/V60/store).FullName
node 平安镇美术/book/v60/store/check.cjs --edge
```

1. 阿宁试用桃夭后取消，免费请金绣、改名，取一张邀请卡。阿梅只挂件，小夏送同款并封密语。检查两份编号不同，访客只见自己，主人能分别找回且提前拆密语被拒绝。
2. 固定一件，换狮、换下另一件，查看草稿和快照。私信寄给阿梅，小夏不能拆。阿梅免费拆信回礼，阿宁再送小夏，核对新旧信里各自的狮和装扮。
3. 除夕、元宵及下一年补读，净图不含名字与原话。2028 用新卡再走一次密语、回拨与归档。另验三页并发、重试、错误署名与长度、禁存储、配额和坏记录。测试不代表真实投递、支付、服务端鉴权或真机验证。
4. 两页同用阿宁写给阿梅，一页保存后另一页用旧快照修改、清空、发送均应失败。重新读取后可继续写。另查同 token 改动、另一页新建、跨年清空及重试已送出的信。

[接口源码](../store.js) · [自检源码](check.cjs) · [首期产品约定](../../../../醒狮拜年交接/首期开发文档.md)

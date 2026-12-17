# DNF 人物原画观察｜平安镇 V2.6

2026-12-16 · [量读及自绘原理板](https://github.com/MOFENDALE/gift/blob/314e6c7901cb819c03cf5ae9cf06c534fd533256/平安镇美术/pixel/v26/study/board.png) · [复建源](https://github.com/MOFENDALE/gift/blob/314e6c7901cb819c03cf5ae9cf06c534fd533256/平安镇美术/pixel/v26/study/board.py) · [前轮电影表演与走步分层](像素人物与电影表演观察.md)

**用街上的人校准轮廓，用职业制作稿检查身体，用真实关系决定表演。** 林晚娘的手离开腰，先得看清哪边是掌根、哪边是围裙；沈阿婆回招，要看出她招的是门外的人；阿禾跑停时，看鞋先站住还是袖子先停。三件事在原大不清楚，放大添纹也救不了。

下文「资料」指官方说明或文件属性，「观察」指下载公开原图后逐格所见，「采用」是本项目的提案。数字为**文件像素**，原点左上，坐标从 0 起，高度含两端。肩、胯、关节和下颏为按色块读出的投影，容许约 1–2 粒偏差；不等于解剖尺寸。GIF 按合成后显示帧从 F00 数，时间为该文件从头累计的每格曝光，非游戏内时钟。未提取客户端或将外部原图、取色、描线放入仓库。

## 01　职业人物怎么改到能穿衣、能走路

**资料**：[韩服 598098 女圣职者制作手记，2017-02-28](https://df.nexon.com/community/news/magazine/598098)。作者从[四案](https://bbscdn.df.nexon.com/data7/commu/201702/173426_58b3e4926df9b.jpg)中选第二案，缩脸眼、改眉和瞳色，发现[覆发后](https://bbscdn.df.nexon.com/data7/commu/201702/174004_58b3e5e4cba78.jpg)显呆，再调大眼。[身体调整](https://bbscdn.df.nexon.com/data7/commu/201702/174321_58b3e6a99fab9.jpg)有拉长上身、缩颈、脸及颈各减一像素等分步标注。不是所有改动都只有一粒，也不是每张都是完成稿。

**观察**：[500×444 身体演进图](https://bbscdn.df.nexon.com/data7/commu/201702/174603_58b3e74bb15c2.jpg) 最下一排从左第四个未着装的比例研究稿，取 x=160–201。和[同身换装图](https://bbscdn.df.nexon.com/data7/commu/201702/174504_58b3e710a708b.jpg)分开看，后者不是拿来反算骨架的。JPEG 有压缩杂点，不反推色数。

|观察部位|近读坐标或跨度|采用：先查哪里|
|---|---|---|
|头与肩|顶 y312、颏326、近脚末426，总高115 / 头高15 ≈ 7.7。头宽约13，肩外缘约20，斜身投影约1.5个头宽。|不含髻算头高；两肩不能夹在颈正下方，画远肩要收进去。|
|颈、胸、腰、骨盆|肩顶约332，颏到肩顶间约5行。胸下 y343、腰窄处348、髋隆处357、胯下363。躯干宽从胸到腰收、向胯展开；胸廓与胯的亮侧不在同一条直线上。|先画肩斜线和胯朝向，再接夹袄。围领可以吃掉颈根，不能让下巴直接压进肩。腰带跟胯转，不能横切成直尺。|
|臂、掌|画右肩332、肘351、腕367、指末376。上下臂纵向约19/16，掌指约9–10，约六成头高。|垂指略过胯；先定肘到袖口的空量，再画腕和覆指。摊手看短缩，不能只旋转同一片五指。|
|腿与足|胯到脚约64，占高约56%。膝约389、踝417；画左脚尖到跟横投影约14，画右约11，后者朝镜更短。|这是长腿职业稿，不套给母女。长裙下先定两膝和两鞋落点，脚尖朝向、鞋底高差、后跟负重一起改。|

换装图里短裤、长黑衣、制服露出的腿线不同，空着的袖腰夹缝、斜胯、鞋尖仍能认姿态。**采用**：先裸额、再合发、再加领与抬手，固定其余部件，只试眉下缘或一粒眼白；远眼随鼻梁转窄，别把整脸横压。遮掉绣纹仍要读出年龄与职业。

**走步实测**：[300×300 GIF](https://bbscdn.df.nexon.com/data7/commu/201702/185334_58b3f71e7a523.gif)，40 格各 150 ms。画面是五轮八格逐步加层，并非两个人左右并排的新旧对比；第一轮有动作色块，第二轮身体明暗，第三轮发块，第四轮梳出发束，末轮完整装束。取第四轮，逐帧找与左上底色不同的最上行：

|F|24|25|26|27|28|29|30|31|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|起点 / 秒|3.60|3.75|3.90|4.05|4.20|4.35|4.50|4.65|
|有色顶缘 y|100|102|100|96|97|99|100|99|
|读姿|开|压|相过|提膝|换边|回摆|交腿|再提|

F27 发根已上提，F28 梢仍内卷，F29–31 弧腹和梢方向才改。顶缘起伏 6 粒**不是质心位移**；没有地面，不判滑步。采用：肩颈先承重，发根跟颅，发腹改弧、梢最后折返。耳坠和髻也不能整块迟移。

## 02　普通城镇人物：站着也有动作

[Neople《Origin: Area》](https://www.dfoneople.com/news/updates/877/Origin/Origin%3A-Area) 点 See Original Image 看原宽，勿量 720 宽预览。以下按画面与位置找人，不用装束猜 NPC 姓名或年龄。

- [西海岸 04](https://static.dfoneople.com/img/etc/2018/0227/Origin_Area_04.png)，1568×560，x≈125 的绿裙人物。帽顶 y224、下颏244、鞋底352，约 129/21＝6.1 个**带帽头高**。腰与袖之间 y269 附近能看见墙，往下收成楔缝；袖口的红色断在转折处。近裙青亮面分成不等的长短簇，远侧暗面吞进边线，裙缘有起伏，不是一圈均匀描金。画面更右 x≈865 另有背身人，后脑亮、领窄、手藏，肩线仍可读。
- [街角 05](https://static.dfoneople.com/img/etc/2018/0227/Origin_Area_05.png)，x≈790 的抱臂者。横过胸口的手与深袖交错，衣摆近水平，髋到鞋却是一斜一竖；不是靠给每根手指画黑线交代抱臂。[酒馆 06](https://static.dfoneople.com/img/etc/2018/0227/Origin_Area_06.png) x≈105 举杯人，杯脚与指相接，余臂搭腰，橙褶顺胯斜起，暗红长裙下只露一尖鞋。炉火紧贴肩，提醒合景复查亮边。
- [街道 02](https://static.dfoneople.com/img/etc/2018/0227/Origin_Area_02.png) x≈1660 的人一手垂、一手背后；[03](https://static.dfoneople.com/img/etc/2018/0227/Origin_Area_03.png) x≈1830 坐柱边的人一膝折起、一脚下垂，袖下三角形亮墙分开肘与躯干。以上都是**静图**，不能当作连续动作。

**采用**：原粒先做纯色剪影，找肩到肘、腰到胯、后跟到脚尖三条不对称转折。外边暗侧连、亮侧断，内线优先给接触处。皮肤靠鬓下、鼻翼、掌根几小块暖暗色塑形，脸颊留整片；发亮沿束分叉，不铺平行梳纹；棉袄用宽缓亮面，硬金边只在转角给短高光，玉坠一长一短。原大先看脸手，若先看到两枚一样亮的袖箍，压远袖，不再加花。

## 03　年龄：区分插画、像素和特例

- [育儿活动第三季](https://www.dfoneople.com/pg/Adventurer_Maker_S3) 的[街上小孩](https://static.dfoneople.com/img/event/2024/0611f_ohmybabys/tab1_2_NPLy9m6SeqbC0F.png) x≈308，髻顶 y387、颅发约389、颏409、鞋底427，去髻 39/21≈1.9 头。脸颊两块红、短下巴，膝踝简省，两脚仍错一行。[成长立绘](https://static.dfoneople.com/img/event/2024/0611f_ohmybabys/tab2_5_NPhoyLNo9bWoyr.png)从低眼位、短颌变到鼻颏拉开、肩颈展开。前者是活动小人，后者不是完整等高身体；不据左上数字推断确切年龄，不拿两头身当普通小孩标准。
- [Zelva 官方人物页](https://www.dfoneople.com/news/updates/329/castle-of-the-dead/new-region%3A-zelva) 标 [Meryl Pioneer](https://static.dfoneople.com/publish/bbs_data_st1_neople/images/pds/c7dcfa07e5/Meryl-Pioneer.jpg) 83 岁。插画下颌清楚、仍露颈，灰发退开，眼尾、颊和唇侧才落短纹。并非年长就得弓背。与 [Bicgom 的制作记录](https://www.dfoneople.com/news/notices/870/Pixel-Art-Design-Notes-Wyatt)对看：[右侧白发版](https://static.dfoneople.com/publish/bbs_data_st1_neople/images/pds/e6491926b3/image.png)发顶约 y36、须底约64、靴底212，约177/29＝6.1 个含须头高。领吞颈、宽肩一高一低、腰腹前挺。后者是首领造型，不冒充普通老人或已知年龄。
- **采用**：阿禾扩大颅面比、短下颌短胫，掌指并组；林晚娘保留肩颈和胯的反向斜度；沈阿婆用上睑压低、颊面和笑纹分年龄，手部让拇根、关节更明确。三人共场先看身高和互看线，再看近景。三种来源的带帽、含须、去髻口径不一致，不能拟合年龄曲线。

## 04　日常待机：不让全身一起摆

**资料**：[Neople 2024 年 3 月手记，Mixin 的像素部分](https://www.dfoneople.com/news/notices/3895/Directors-Note-March-2024?page=1)。画师用城市场景色和职业服饰作参考，先比[四套候选](https://static.dfoneople.com/publish/bbs_data_st1_neople/images/pds/e4147daa2f/NPC_세리아시안0.png)，选定后增删细节，再动画。不是把职业插画整体缩成小人。

**观察**：[塞丽亚 GIF](https://static.dfoneople.com/publish/bbs_data_st1_neople/images/pds/319a4b5ca6/NPC_세리아_애니.gif) 300×250，取 x>170 的右侧。F00 停 1500 ms；01–05 各 200、06–11 各 150，共 3400 ms。画右手区 x>227、y<130，取 R>165 且 R−B>25 的暖色最下行，F00/04/06/09 分别 125/122/124/126。F04（2.10 s）掌摊至高，F06（2.50 s）口形有变化，F07（2.65 s）侧发散，F09（2.95 s）外摆最宽。右人非底色横界从 F00 的 x180–246 到 F09 的179–249，F11 回到180–245；脚下没有跨步，不等于鞋像素不变。**采用**：一次招来留出先停、翻掌、头跟、衣角回收；不把 GIF 首格时长硬套到正片。

[韩服 224434 职业介绍](https://df.nexon.com/community/news/magazine/224434)明确分出[城镇待机](https://bbscdn.df.nexon.com/data6/commu/201601/151210_5695eaba1256b.gif)与[步行](https://bbscdn.df.nexon.com/data6/commu/201601/151250_5695eae221e65.gif)。两文件均 350×250。前者 37 格 4.30 s，F01 停 300 ms，08/21/32/35 各 200，其余 100。F00/05/08/11 垂手、肩缘只有小幅起落，鞋仍开立；不像整人放缩。后者是**木地板演示**，20 格各 100 ms；F06（0.60 s）双腿开、07 近靴与另一胫交叠，08–09 前后再开，10 后跟高，13 再相过。下摆在交腿时盖掉一部分腿形，不能把遮挡读成缺脚。镜头有跟随，不取屏幕横移当真实步距。采用：先画打开、承重、交腿、提跟，再看中间格哪条腿在前。停步由脚先刹、髋落、袖梢最后收，不用匀速平移。

## 05　重制、职业原画与画师流程

[韩服女格斗家重制说明](https://df.nexon.com/pr/actupdate/MDAxNjI/?cat=2)「기본 아바타 변경」下[旧](https://bbscdn.df.nexon.com/data6/commu/202410/9b089b8a-42d0-b2a8-052d-b5591804619e.png)与[新](https://bbscdn.df.nexon.com/data6/commu/202410/ca2a982f-d01e-2fc7-e0b5-987373e3db74.png)分别为 153×142、156×142 含地板图。旧膝几乎相贴、新膝间透地；远鞋抬高，辫梢从臂旁伸到腿外。先改负形与重量，再添亮色，不能由框宽推断角色增高几粒。

实看国际服各职业页首图及其后前三张原画：[女法](https://www.dfoneople.com/gameinfo/character/Mage%28F%29)看厚发与短颌，[男圣职](https://www.dfoneople.com/gameinfo/character/Priest%28M%29)看领肩压颈，[女圣职](https://www.dfoneople.com/gameinfo/character/Priest%28F%29)看深短发托亮脸，[女格斗](https://www.dfoneople.com/gameinfo/character/Fighter%28F%29)看腰肩反扭，[弓箭手](https://www.dfoneople.com/gameinfo/character/Archer)看袖下空隙，[女枪手](https://www.dfoneople.com/gameinfo/character/Gunner%28F%29)看斜肩与侧颈。插画用于找重心线与大形，不用半身构图算像素头身，也不拿职业外观猜年龄。

Bicgom 先将[不同体量并排](https://static.dfoneople.com/publish/bbs_data_st1_neople/images/pds/6e451af023/image.png)，再从[姿态草案](https://static.dfoneople.com/publish/bbs_data_st1_neople/images/pds/cb8cf008f2/image.png)挑第四案，自己演姿势、做粗动、放回游戏增删动作。结合 598098 与 Mixin，平安镇采用同高试身段、合发覆领、原粒查手脚、真实背景复核的次序。原速静音先说出谁先看谁，再半速查掌背换面、支撑和衣摆收尾；这些是待验项，不是签收记录。

**重建**：在[历史试演副本](项目交接.md#历史试演归档)根目录运行 `python 平安镇美术/pixel/v26/study/board.py`，使用 Pillow 与 Windows 微软雅黑，输出同目录 `board.png`。分段是近读，曲线与曝光条用上表数据，四块脸、袖、布、发饰是自画点阵。临时研究图在 `E:/礼临时工作区/V26/study/`，如 `measure.png`、`west-woman.png`、`kid.png`、`old-test.png`、`jobs.png`、`idle-look.png`、`walk-second.png`、`town-idle.png`、`town-walk.png`。联系图标头偏移不计入原图 y；临时文件不参与重建。

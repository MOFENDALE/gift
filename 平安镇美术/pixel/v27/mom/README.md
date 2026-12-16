# 林晚娘 · 冬青袄

[三案与转面](board.png) ｜ [回望阿禾 · 动作与松握](keys.png) ｜ [逐格足印与表演](exposure.csv)

[A](A.png)、[B](B.png)、[C](C.png) 均为透明 240×256，脚下锚 (120,240)，实色从 y0 到 239。头身按除去髻高后的身高除以颅高计算：A 为 226/41，B 为 225/45，C 为 225/50。B 入戏。颏线、瞳、发髻、肩宽、领腰、袖手、脚距和裙长分调，不缩放整人。

## 画稿与接口

- `from mom import render, Paper`。`render()` 返回与静稿相同的原幅。`near`、`far` 可传 `(肩, 肘, 腕, 手)`；关节 x 相对 120、y 从髻顶起。手可用键名、以 (40,40) 为腕的 80 方 RGBA 或 `None`。也能传 `arm(paper)` 直接绘制。`feet=False` 只停用腿靴，保留裙摆，供 [招手](../wave/act.py) 衬入换步。
- [脸稿](face.py) 以同角色 V2.6 的发簪、发丝、唇与眼帘点阵为底，新增颊颏轮廓和眼神。`view` 按 `front → bias → half → oblique → three → between → edge → side → rear → back` 排列，另有 `down`。左转表演只用 `left-` 加 `bias/half/oblique/three/down`，簪仍在画左。侧后和背为设定试稿，并非桥上表演角度。
- [衣稿](__init__.py) 沿用 V2.6 冬装的襟片、滚边和鞋面。`chest` 控领襟与裥，`hip` 提胯、`stride` 挑摆、`hem` 横摆，头转、耳坠、鬓梢、肩与腰不同时换向。上身参考了实拍转头时先转鼻尖、后收窄远领的投影差，不把配饰当头部刚件。

## 桥镜合成

30 fps，F000–479，16 秒。`mom/` 和 `mom/grip/` 每层 480 张 960×540 RGBA，已按全景定位，不再偏移，无地影。**先铺 grip，再铺两名演员**；F270–353 先阿禾后晚娘，其他帧先晚娘后阿禾。握手根部藏在双方袖下。

- [时间轴](action.py) 读 [儿童锚](../kid/timing.py)。F000–262 母腕为儿童腕减 (18,16)，共用一张合握；F257 松拇，F260–262 指尖搭接。F263 起 `grip=-1`、图层全透，各画各的手；其后 `childX/Y` 只是时间轴参考，不代表自由手的实际指尖。
- F116 童停，F126 晚娘收近脚，F128 牵高。F145 听喊，F169 先动眼，F179–189 鼻尖转侧，F193 领肩跟上。F296–301 近脚在摆动中转向，F306 藏，F345 从左探，F354 换层，F365、377 两脚先后退稳。F429 晚娘先笑。
- 曝光表 `x,y` 是根，`far/near` 各有 `X,Y,Lift,Tilt`；X 为踝轴，Y 为地面末行，`Y-Lift` 是鞋底高度，只有 `Lift=0` 画紧贴影。原地脚点固定，不用包围盒推算。

## 复建与检查

在 `平安镇美术/pixel/v27` 下运行，需 Python、Pillow、NumPy、V2.6 同角色包；板面用微软雅黑。先由儿童组备好同版本 `$work/kid/000…479.png`。`$work` 指仓库外 V27 临时根。

```powershell
python -B -c "from mom import stand; [stand(k).save('mom/'+k+'.png') for k in 'ABC']"
python -B -m mom.action "$work/mom"
python -B -m mom.board "$work"
python -B -m mom.verify "$work"
```

[检查](verify.py) 比对 PNG 与重绘、CSV、二值透明、逐格共用支撑点、整人四连通、牵手全段与换层附近的实际遮挡。两层独立图数分别为 419、152（含空握图），单脚最大横移 7 格/帧。程序不判定表演质量；手机原速、半速和合景观感另验。

// 2027 年春节，索引 0 为除夕，1 至 15 对应正月日期。
const days = [
  { motto: '阖家团圆', title: '除夕 · 给你留一盏灯', duration: 26000, blessingAt: 23000, caption: '除夕吃团圆饭，灯留到夜里，一家人守岁迎新。', blessing: '愿今夜家人团圆，新岁平安，惦记的人常在身边。' },
  { motto: '新春大吉', title: '正月初一 · 登门拜年', caption: '初一登门拜年。醒狮起身采青，讨个好彩头。', blessing: '愿你推门见喜，抬头遇福，\n一家人岁岁平安。' },
  { motto: '喜乐安康', title: '正月初二 · 回娘家拜年', caption: '一些地方初二回娘家，带上成对的礼物拜年。', blessing: '新年好，愿惦记的人常能见面，到家就有一口热茶。' },
  { motto: '和和美美', title: '正月初三 · 北方年俗「吃合子」', caption: '北方有些地方初三吃合子，圆圆的样子取和美团圆之意。', blessing: '愿你新年家人和和美美，一家人有说有笑，常坐一桌。' },
  { motto: '灶暖家兴', title: '正月初四 · 迎灶神', caption: '一些地方初四迎灶神，盼新岁家中灶火兴旺。', blessing: '愿你家里常有热饭热汤，新年一屋暖意，平平安安。' },
  { motto: '开市大吉', title: '正月初五 · 破五开市', caption: '初五俗称破五，有些地方吃饺子、商铺开市。', blessing: '愿你新岁开门见喜，做的事情越做越顺，忙也忙得踏实。' },
  { motto: '辞旧迎新', title: '正月初六 · 扫除送穷', caption: '有些地方初六扫除送穷，盼新年辞旧迎新。', blessing: '愿新的一年把烦心事慢慢放下，日子清爽，处处顺心。' },
  { motto: '人日安康', title: '正月初七 · 人日七样菜', caption: '初七是人日，潮汕有些地方这天会吃七样菜。', blessing: '愿你新岁一路平安，相聚时桌上常有喜欢的家常菜。' },
  { motto: '星照前程', title: '正月初八 · 旧时北京「顺星」', caption: '旧时北京，正月初八有燃灯「顺星」的习俗。', blessing: '愿你新岁走夜路有灯，抬头有星，心里有盼头。' },
  { motto: '福佑平安', title: '正月初九 · 闽台民俗「拜天公」', caption: '闽台民间有正月初九拜天公的习俗。', blessing: '愿你新的一年家中安稳，出门顺意，所盼的好事慢慢有回音。' },
  { motto: '甜满心间', title: '正月初十 · 年俗专题「庙会糖画」', caption: '糖画用熔糖勾线，是一些地方庙会和市集上的手艺。', blessing: '送你一点甜，愿新年认真生活，也有小事让你笑起来。' },
  { motto: '心愿初成', title: '正月十一 · 年俗专题「选竹篾」', caption: '竹篾轻而可弯，常被用来做花灯骨架。', blessing: '愿你想做的事慢慢有了形，开头这一小步也走得顺。' },
  { motto: '同心如意', title: '正月十二 · 年俗专题「扎灯架」', caption: '扎灯把弯好的篾条接在一起，先做出花灯的形。', blessing: '愿新的一年有人与你搭把手，难事一点点做成。' },
  { motto: '灯火相亲', title: '正月十三 · 温州周岙「挑灯」', caption: '温州泽雅周岙，正月十三有各家挑灯上街的习俗。', blessing: '愿你一路有灯照，有人同行，新岁一点一点亮起来。' },
  { motto: '春雨润福', title: '正月十四 · 雨水', caption: '雨水是春季第二个节气，往后春雨渐多。', blessing: '愿春雨过后，出门有晴光，回家有暖灯。' },
  { motto: '花好月圆', riddle: '一口咬掉牛尾巴（打一字）', answer: '告', title: '正月十五 · 元宵赏灯', caption: '正月十五闹元宵，赏花灯、猜灯谜、吃元宵。', blessing: '愿你灯下有人相伴，碗里有暖，所盼的日子都圆圆满满。' },
]

function today(now = Date.now()) {
  const index = Math.floor((now - Date.UTC(2027, 1, 4, 16)) / 86400000)
  return days[index] ? index : 1
}

// 图集坐标以原图像素为单位，人物独立分层绘制。
const tiles = {
  hall: [0, 0, 448, 382],
  gate: [0, 383, 70, 256],
  night: [71, 383, 224, 191],
  shop: [0, 640, 224, 191],
  broom: [225, 640, 50, 142],
  tag: [276, 640, 48, 122],
  fish: [325, 640, 175, 102],
  stove: [0, 832, 158, 100],
  glow: [159, 832, 96, 96],
  desk: [256, 832, 208, 93],
  knot0: [0, 933, 60, 77],
  knot1: [61, 933, 60, 77],
  knot2: [122, 933, 60, 77],
  moon: [183, 933, 72, 72],
  basket: [256, 933, 83, 68],
  ember: [340, 933, 38, 60],
  lamp: [379, 933, 43, 54],
  cake: [0, 1011, 99, 51],
  wok: [100, 1011, 115, 50],
  bin: [216, 1011, 68, 49],
  bowl: [285, 1011, 112, 48],
  banner: [398, 1011, 96, 46],
  leaf0: [0, 1063, 29, 32],
  leaf1: [30, 1063, 29, 32],
  leaf2: [60, 1063, 29, 32],
  leaf3: [90, 1063, 29, 32],
  leaf4: [120, 1063, 29, 32],
  leaf5: [150, 1063, 29, 32],
  leaf6: [180, 1063, 29, 32],
  dumpling: [210, 1063, 40, 27],
  rice: [251, 1063, 29, 25]
}

function sprite(ctx, art, name, x, y, scale = 1, angle = 0) {
  const [u, v, w, h] = tiles[name]
  ctx.save()
  ctx.translate(x, y)
  if (angle) ctx.rotate(angle)
  ctx.drawImage(art.festival, u, v, w, h, -w * scale / 4, -h * scale / 4, w * scale / 2, h * scale / 2)
  ctx.restore()
}

function smoothStep(t, a, b) {
  const f = Math.max(0, Math.min(1, (t - a) / (b - a)))
  return f * f * (3 - 2 * f)
}

function arc(t, a, b) {
  return Math.sin(Math.PI * smoothStep(t, a, b))
}

function box(ctx, x, y, w, h, color) {
  ctx.fillStyle = color
  ctx.fillRect(Math.round(x), Math.round(y), w, h)
}

// 线条按半格落笔，让竹篾、糖丝和雨丝保留像素边。
function line(ctx, x, y, endX, endY, width, color) {
  const n = Math.ceil(Math.max(Math.abs(endX - x), Math.abs(endY - y)) * 2) || 1
  ctx.fillStyle = color
  for (let i = 0; i <= n; i++) {
    const u = Math.round(2 * (x + (endX - x) * i / n)) / 2
    const v = Math.round(2 * (y + (endY - y) * i / n)) / 2
    ctx.fillRect(u, v, width, width)
  }
}

function oval(ctx, x, y, w, h, color) {
  ctx.fillStyle = color
  ctx.beginPath()
  ctx.ellipse(x, y, w, h, 0, 0, Math.PI * 2)
  ctx.fill()
}

const cast = { elder: 0, man: 1, kid: 2, maker: 3, cook: 4 }

// 两段等长骨骼，先限可达距离再解关节。向画面深处弯曲时只缩短投影。
function jointAt(x, y, endX, endY, bend, bone = 16) {
  const dx = endX - x
  const dy = endY - y
  const distance = Math.hypot(dx, dy)
  const length = Math.min(2 * bone, distance)
  const half = length / 2
  const depth = Math.sqrt(Math.max(0, bone * bone - half * half))
  const offset = depth * bend / bone * Math.min(1, distance / (bone * .7))
  const scale = 1 / (distance || 1)
  return { x: x + (dx * half + dy * offset) * scale, y: y + (dy * half - dx * offset) * scale }
}

// 鞋底独立于裤管，支撑相的脚向后抵消身体位移，摆动相才提踵。
function footstep(walk, stride, near) {
  const phase = walk / (2 * Math.PI)
  const cycle = phase - Math.floor(phase)
  const start = near ? 0 : .5
  const swing = smoothStep(cycle, start, start + .5)
  return {
    x: stride * (2 * (swing - cycle) + (near ? -.5 : .5)),
    lift: 2.8 * Math.sin(Math.PI * swing)
  }
}

function trousers(ctx, art, row, side, dip, foot, crouch) {
  const hipX = side * 3.1
  const hipY = -14 + dip
  const x = hipX + foot.x
  const y = -3.4 - foot.lift
  const knee = jointAt(hipX, hipY, x, y, 4 + 2 * crouch, 6.6)
  function section(a, b, u, v, from, h) {
    ctx.save()
    ctx.translate(a, b)
    ctx.rotate(Math.atan2(a - u, v - b))
    ctx.drawImage(art.people, 240, row + from, 40, h, -4.5, -1.6, 9, 9.5)
    ctx.restore()
  }
  ctx.save()
  ctx.beginPath()
  ctx.rect(-24, -32, 48, y + 34)
  ctx.clip()
  section(hipX, hipY, knee.x, knee.y, 0, 30)
  section(knee.x, knee.y, x, y, 17, 30)
  ctx.restore()
  ctx.drawImage(art.people, 240, row + 43, 46, 21, x - 4.6, y - 1.3, 10.5, 5)
}

function person(ctx, art, name, x, floor, size, t, wave, bow = 0, face = 1, walk = 0, working = false, view = 1, crouch = 0, stride = 0, smile = false) {
  const row = cast[name] * 96
  const phase = t * 2.7 + cast[name] * 1.73
  const step = Math.sin(walk)
  const dip = .85 * Math.abs(step) + 2.1 * Math.max(0, bow) + 6.8 * crouch
  const bend = .38 * bow + .015 * Math.sin(phase) + .035 * step
  const lift = .32 * Math.sin(phase - .4)
  const head = .12 * bow + .032 * Math.sin(phase - .8) - .055 * wave
  const facing = Math.round(view)
  const back = facing >= 3
  const blink = (t + cast[name] * .71) % 3.21 < .125 || bow > .82 || smile
  const shoulder = -4.6 + 2 * Math.max(0, 1 - Math.abs(view - 2))
  function arm(sx, sy, px, py) {
    const dx = px - sx
    const dy = py - sy
    const reach = Math.max(1, Math.hypot(dx, dy) / 19.5)
    const wristX = sx + dx / reach
    const wristY = sy + dy / reach
    // 提篮和抱人时手腕从肩外绕到身前，肘尖向下，经过肩线时朝景深收拢。
    const elbow = jointAt(sx, sy, wristX, wristY, -9.75 * Math.tanh(dx / 3), 9.75)
    function sleeve(a, b, u, v, cuff) {
      ctx.save()
      ctx.translate(a, b)
      ctx.rotate(Math.atan2(v - b, u - a))
      ctx.drawImage(art.people, 288, row, cuff ? 68 : 48, 44, -3.8, -4.4, cuff ? 14 : 16.4, 8.8)
      ctx.restore()
    }
    sleeve(sx, sy, elbow.x, elbow.y, false)
    sleeve(elbow.x, elbow.y, wristX, wristY, true)
    ctx.drawImage(art.people, 356, row, 28, 28, wristX - 2.65, wristY - 2.7, 5.7, 5.7)
  }
  ctx.save()
  ctx.translate(x, floor)
  ctx.scale(size * face, size)
  oval(ctx, 0, -1, 12, 1.8, 'rgba(28,18,32,.32)')
  for (const side of [1, -1]) trousers(ctx, art, row, side, dip, footstep(walk, stride, stride < 0 ? side > 0 : side < 0), crouch)
  ctx.translate(0, -14 + dip)
  ctx.rotate(bend)
  ctx.translate(0, 14 + lift)
  arm(5, -26, 11 + wave * 3 - 2 * step, -13 - 11 * wave)
  if (back && !working) arm(shoulder, -26, 5, -16 - 10 * wave)
  const half = facing === 2 ? 9 : 10
  ctx.drawImage(art.people, back ? 864 : 160, row, 80, 96, -half, -34, half * 2, 26)
  ctx.save()
  ctx.translate(0, -31)
  ctx.rotate(head)
  const headSize = name === 'kid' ? 26 : 23.5
  const headX = [384, 0, 544, 704, 784][facing] + (blink && !back ? 80 : 0)
  ctx.drawImage(art.people, headX, row, 80, 80, -headSize / 2, 2 - .9 * headSize, headSize, headSize)
  ctx.restore()
  if (!working && !back) arm(shoulder, -26, 1 + 9 * wave + 3 * step, -13 - 15 * wave)
  ctx.restore()
  // 桌面或灯杆先入画，近臂从随躯干旋转的肩窝出发。
  if (working) return (px, py) => {
    ctx.save()
    ctx.translate(x, floor)
    ctx.scale(size * face, size)
    arm(shoulder * Math.cos(bend) + (12 - lift) * Math.sin(bend), -14 + dip + shoulder * Math.sin(bend) - (12 - lift) * Math.cos(bend),
      (px - x) * face / size, (py - floor) / size)
    ctx.restore()
  }
}

function light(ctx, art, x, y, t, size = 1) {
  sprite(ctx, art, 'glow', x, y - size * 6, size * (1.72 + .1 * Math.sin(t * 12 + x)))
  sprite(ctx, art, 'lamp', x, y, size)
  box(ctx, x - 1, y - (9 + Math.sin(t * 13 + x)) * size, 2, 4 * size, '#fffdd7')
}

function steam(ctx, x, y, t) {
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 11; j++) {
      const k = (t * .66 + i / 3 + j / 52) % 1
      box(ctx, x - 10 + 10 * i + 2.5 * Math.sin(k * 8 + i), y - k * 31, 2, 2, `rgba(255,245,220,${.43 * (1 - k)})`)
    }
  }
}

function dish(ctx, art, x, y, food, t, size = 1) {
  ctx.save()
  ctx.translate(x, y)
  ctx.scale(size, size)
  sprite(ctx, art, 'bowl', 0, 0)
  if (food === 'cake') sprite(ctx, art, food, 0, -10)
  else for (let i = 0; i < 7; i++) {
    const item = food === 'leaf' ? 'leaf' + i : food
    sprite(ctx, art, item, (i % 4 - (i < 4 ? 1.5 : 1)) * 11, i < 4 ? -12 : -6, .85, .32 * Math.sin(i * 5))
  }
  steam(ctx, 0, -14, t)
  ctx.restore()
}

function lantern(ctx, art, x, y, size, t, lit, answer) {
  const sway = Math.sin(t * 3.6 + x * .01)
  ctx.save()
  ctx.translate(x, y - 32 * size)
  ctx.scale(size, size)
  ctx.rotate(sway * .11)
  line(ctx, -20, 19, 0, 0, 1, '#ffd270')
  line(ctx, 0, 0, 14, 19, 1, '#ffd270')
  if (lit) sprite(ctx, art, 'glow', 0, 33, 2.75)
  sprite(ctx, art, 'fish', 0, 32, 1, sway * .04)
  if (lit) {
    sprite(ctx, art, 'glow', -2, 32, 1.1 + .15 * sway)
    const x = 3 + 9 * Math.sin(t * 2)
    box(ctx, x, 30, 2, 4, '#fff3a5')
    box(ctx, x - 1, 31, 4, 2, '#fffddc')
  }
  if (answer !== undefined) {
    // 灯笺系在鱼尾下方，随鱼灯摆动，绕挂绳翻面。
    ctx.translate(17, 43)
    ctx.rotate(-.16 * sway + .08 * Math.sin(t * 4))
    line(ctx, 0, 0, 0, 7, 1, '#e6ab49')
    ctx.translate(0, 22)
    ctx.scale(Math.abs(Math.cos(Math.PI * answer)), 1)
    sprite(ctx, art, 'tag', 0, 0, .64)
    if (answer >= .5) {
      box(ctx, -8, -12, 16, 24, '#ffe6aa')
      ctx.scale(.25, .25)
      ctx.fillStyle = '#972d23'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.font = 'bold 54px STKaiti, KaiTi, serif'
      ctx.fillText(days[15].answer, 0, 0)
    }
  }
  ctx.restore()
}

function nightSky(ctx, art, t, moon) {
  sprite(ctx, art, 'night', 112, 95.5, 2)
  if (moon) {
    sprite(ctx, art, 'glow', 150, 33, 2.4)
    sprite(ctx, art, 'moon', 150, 33, 1.25)
  }
  for (let i = 0; i < 19; i++) {
    const x = 10 + i * 57 % 202
    const y = 5 + i * 19 % 50
    const flash = Math.sin(t * 3 + i * 2.3)
    if (flash < .2) continue
    box(ctx, x, y, 1, 1, '#fffad7')
    if (flash > .94) {
      box(ctx, x - 1, y, 3, 1, '#fff6b6')
      box(ctx, x, y - 2, 1, 5, '#fff6b6')
    }
  }
}

function hall(ctx, art, t) {
  ctx.drawImage(art.lane, 44, 0, 132, 126, 46, 0, 132, 126)
  sprite(ctx, art, 'hall', 112, 95.5)
  for (const x of [13, 211]) {
    const sway = .07 * Math.sin(t * 2.3 + x)
    sprite(ctx, art, 'glow', x, 27, 1.75)
    ctx.save()
    ctx.translate(x, 6)
    ctx.rotate(sway)
    ctx.drawImage(art.details, 176, 0, 42, 74, -13, 0, 26, 46)
    ctx.restore()
  }
}

function family(ctx, art, t, act) {
  const home = smoothStep(t, 1.7, 5.6)
  const welcome = arc(t, 2.8, 6.3)
  const nod = arc(t, 6.5, 8.3)
  const wave = .55 + .3 * Math.sin(t * 5)
  const run = smoothStep(t, 1.2, 3.7)
  const offer = smoothStep(t, 6.3, 8.6)
  const take = smoothStep(t, 9.2, 12.7)
  const bx = 99 - 34 * home - 11 * offer - 16 * take
  const by = 136 - 16 * offer - 7 * take + 1.2 * Math.sin(t * 6) * (1 - home)
  const receive = person(ctx, art, 'elder', 25, 144, 1.34, t, wave * welcome, nod * .61 + .29 * offer, 1, 0, true, 2)
  const give = person(ctx, art, 'man', 118 - 39 * home, 153, 1.53, t, .34 + nod * .34, nod * .6 + .2 * offer, -1, 4 * Math.PI * home, true, 2, 0, 39 / (4 * 1.53))
  sprite(ctx, art, 'basket', bx, by, .87, .12 * Math.sin(t * 5) * (1 - home))
  receive(30 + (bx - 35) * offer, 124 - 12 * offer - 7 * take)
  give(bx + 5 + 31 * take, by - 8 + 16 * take)
  person(ctx, art, 'kid', 87 - 65 * run, 178, .85, t, run * .76, nod * .55, -1, 8 * Math.PI * run, false, 1, 0, 65 / (8 * .85))
  act({ lean: 11 * arc(t, 0, 4.8) - 8 * nod, bow: nod + .43 * arc(t, 12, 14.3), lift: arc(t, 1, 2.5) + .8 * arc(t, 13, 16.3), tilt: -.15 * welcome + .17 * take, smile: run > .8 })
}

function kitchen(ctx, art, t, day, act) {
  const smell = arc(t, 6.3, 8.3)
  const bow = arc(t, 8.2, 10.3)
  const uncover = smoothStep(t, 4.3, 5.55)
  const busy = Math.sin(t * 5)
  const gather = smoothStep(t, 10, 13)
  const folding = day === 3 && t < 5.55
  const press = day === 3 ? 1 - smoothStep(t, 4.92, 5.55) : 0
  const set = smoothStep(t, 1.5, 3.45)
  const lower = smoothStep(t, 1.6, 3)
  const stove = day === 7 && t >= 3.6 && t < 7.2
  const placing = day === 7 && t < 3.6
  const reach = day === 4 ? 12 + 14 * set : placing ? 34 : stove ? 15 : 0
  const cookX = 39 + (folding ? 31 * (1 - smoothStep(t, 2.3, 4.1)) : reach)
  const lean = day === 4 ? .58 * set * (1 - smoothStep(t, 3.6, 4.8)) : placing ? .7 * lower : .12 * busy + .68 * press
  const hand = person(ctx, art, day === 4 ? 'elder' : 'cook', cookX, 141, 1.63, t, .52 + .17 * busy,
    lean, 1, 0, folding || day === 4 || placing || stove, 1, .58 * press + (placing ? .56 * lower : 0))
  if (day === 7 && gather) person(ctx, art, 'man', -24 + 103 * gather, 141, 1.35, t, .47, .45 * arc(t, 13, 15), -1, 8 * Math.PI * gather, false, 1, 0, -103 / (8 * 1.35))
  if (day === 4 || stove) {
    sprite(ctx, art, 'stove', 56, 149, 1.12)
    const warmth = day === 4 ? smoothStep(t, 2.1, 5.1) : 1
    if (warmth > 0) {
      for (let i = 0; i < 3; i++) {
        const size = (.76 + .13 * Math.sin(t * 8 + i * 2)) * warmth
        sprite(ctx, art, 'ember', 46 + i * 9, 169 - 12 * size, size, .13 * Math.sin(t * 5 + i))
      }
    }
    sprite(ctx, art, 'glow', 55, 154, 2.5 * warmth + .01)
    sprite(ctx, art, 'wok', 56, 121, 1.32)
    if (day === 4) {
      const withdraw = smoothStep(t, 3.5, 4.45)
      box(ctx, 83, 119, 16, 5, '#6a3224')
      box(ctx, 83, 119, 16, 1, '#f6b35d')
      hand(63 + 23 * set - 16 * withdraw, 98 + 17 * set - 20 * withdraw)
      light(ctx, art, 68 + 23 * set, 96 + 17 * set, t, .75)
      if (t > 4.3) steam(ctx, 56, 106, t)
      if (gather) {
        sprite(ctx, art, 'glow', 57, 151, 3.2 * gather)
        for (let i = 0; i < 13; i++) {
          const k = (t * .41 + i / 13) % 1
          box(ctx, 58 + 19 * Math.sin(t + i) + k * 34, 150 - k * 112, 1, 2, `rgba(255,219,120,${gather * (1 - k)})`)
        }
      }
      act({ lean: 7 * (1 - set) - bow * 8, bow, tilt: -.1 * set + .22 * arc(t, 4, 7) + .37 * gather, gaze: arc(t, 4, 7) + gather, lift: arc(t, 11, 14.8) })
      return
    }
    const tip = arc(t, 3.6, 7.2)
    sprite(ctx, art, 'bowl', 84, 89, .63, -.4 - .72 * tip)
    hand(75, 94)
    for (let i = 0; i < 7; i++) {
      const drop = smoothStep(t, 3.65 + i * .34, 4.32 + i * .34)
      if (drop > 0) sprite(ctx, art, 'leaf' + i, 78 - drop * (39 - i * 5), 96 + drop * 15 - 3 * Math.sin(Math.PI * drop), .95, drop * 4)
    }
    steam(ctx, 54, 100, t)
  } else {
    sprite(ctx, art, 'desk', 55, 157)
    if (folding) {
      oval(ctx, 40, 141, 27, 11, '#ffdf96')
      for (let i = 0; i < 28 * smoothStep(t, .8, 2.6); i++) {
        box(ctx, 24 + i * 7 % 31, 136 + i * 3 % 8, 4, 3, i % 2 ? '#628141' : '#ac5d27')
      }
      const fold = smoothStep(t, 2.3, 4.1)
      const x = 86 - 46 * fold
      const y = 141 - 27 * Math.sin(Math.PI * fold)
      oval(ctx, x, y, 23, 10, '#e2964e')
      oval(ctx, x, y - 1, 23, 9, '#ffedbb')
      for (let i = 0; i < 14 * uncover; i++) box(ctx, 39 - 22 * Math.cos(i * .24), 139 + 8 * Math.sin(i * .24), 2, 3, '#c47b38')
      hand(x - 6 + 10 * busy * uncover + 14 * (1 - press), y - 8 - 26 * (1 - press))
    } else if (placing) {
      const withdraw = smoothStep(t, 3, 3.6)
      hand(89 - 12 * withdraw, 94 + 38 * lower - 22 * withdraw)
      for (let i = 0; i < 7; i++) {
        const x = 12 + i * 14
        oval(ctx, x, 143, 7, 4, '#f8eac3')
        sprite(ctx, art, 'leaf' + i, x, i === 6 ? 99 + 38 * lower : 137, .87)
      }
    } else {
      const serve = smoothStep(t, day === 7 ? 7.2 : 5.55, 8.5)
      dish(ctx, art, 32 + 28 * serve, 135 + 3 * serve, day === 7 ? 'leaf' : 'cake', t, 1.19)
    }
  }
  if (day === 3 && gather) {
    const take = person(ctx, art, 'kid', -18 + 41 * gather, 178, 1.11, t, .53 + .3 * Math.sin(t * 4), .24 * arc(t, 13, 15), 1, gather * 4 * Math.PI, true, 1, 0, 41 / (4 * 1.11))
    take(-9 + 42 * gather, 161 - 3 * gather)
    sprite(ctx, art, 'cake', -5 + 42 * gather, 158 - 3 * gather, .33, -.14)
  }
  const follow = day === 7 ? smoothStep(t, .3, 3) : arc(t, 1.5, 4.75)
  act({ lean: -11 + 10 * follow - 4 * smell, tilt: -.17 + .31 * smell + .1 * follow, bow: .56 * bow + (day === 7 ? .39 * arc(t, 13, 16) : .58 * arc(t, 10, 13)), lift: day === 7 ? arc(t, 2.2, 3.7) : .75 * arc(t, 12, 15.7), gaze: smell, smile: t > 7.2 })
}

function sweep(ctx, art, t, act) {
  const collect = smoothStep(t, 0, 3.5)
  const leave = smoothStep(t, 6.3, 8.7)
  const reach = arc(t, 3.9, 5.55)
  const flick = smoothStep(t, 4.88, 5.85)
  const x = 26 - 70 * leave
  const sweepHand = person(ctx, art, 'man', x, 153, 1.48, t, .36 + .13 * Math.sin(t * 4), .35 * collect, 1, -6 * Math.PI * leave, true, 1, 0, 70 / (6 * 1.48))
  const angle = .45 * Math.sin(t * 4) * (1 - collect) - .18
  sprite(ctx, art, 'broom', x + 14, 121, 1.16, angle)
  sweepHand(x + 14 - 4 * Math.sin(angle), 125)
  sprite(ctx, art, 'bin', x + 30, 160 - 28 * leave, 1.1, -.09 * leave)
  for (let i = 0; i < 6; i++) {
    if (t < 3.5) sprite(ctx, art, 'leaf' + i, 55 + (i * 8 - 15) * (1 - collect), 166 - 15 * collect, .46, i + t)
  }
  if (t < 5.85) {
    const wind = smoothStep(t, 1.8, 4.5)
    const paperX = 65 + 42 * wind - flick * 51
    const paperY = 108 + 48 * wind - 22 * Math.sin(flick * Math.PI) - 8 * flick
    box(ctx, paperX, paperY, 8, 5, '#af2926')
    box(ctx, paperX + 1, paperY + 1, 4, 2, '#ffcc64')
  }
  const chase = smoothStep(t, 10.3, 14.6)
  if (chase) {
    const leafX = 7 + 92 * chase + 8 * Math.sin(t * 3)
    sprite(ctx, art, 'leaf2', leafX, 149 - 52 * Math.sin(chase * Math.PI) + 2 * Math.sin(t * 4), .69, 7 * chase)
  }
  act({ lean: -10 * reach + 7 * chase, gaze: arc(t, 10.9, 14.1), blink: arc(t, 14.4, 14.93), bow: .64 * reach + .44 * arc(t, 8.9, 10.4), lift: .6 * arc(t, .7, 2.6) + .56 * reach,
    tilt: -.27 * reach + .2 * arc(t, 5, 6.3), stride: -20 * smoothStep(t, 7.3, 9) + 20 * chase, smile: flick === 1 })
}

function courtyard(ctx, art, t, day, act) {
  if (day === 8) {
    const look = smoothStep(t, 4, 7.4)
    if (look > 0) {
      for (let i = 0; i < 7; i++) {
        const x = 26 + i * 15
        const y = 57 - i * 6 + Math.round(6 * Math.sin(i * 1.35))
        const shine = smoothStep(look, i / 9, i / 9 + .25)
        if (!shine) continue
        sprite(ctx, art, 'glow', x, y, .64 * shine)
        box(ctx, x - 1, y, 3, 1, '#fff8cb')
        box(ctx, x, y - 2, 1, 5, '#fff8cb')
      }
    }
    for (let i = 0; i < 8; i++) {
      const x = 95 - i * 11
      const y = 160 - i * 9
      if (t > .32 + i * .55) light(ctx, art, x, y, t, 1.1 - .078 * i)
      else oval(ctx, x, y + 5, 6, 2, '#d45832')
    }
    for (let i = 0; i < 6; i++) {
      const shine = smoothStep(t, 9.7 + i * .64, 10.5 + i * .64)
      if (!shine) break
      const y = k => 57 - k * 6 + Math.round(6 * Math.sin(k * 1.35))
      line(ctx, 26 + i * 15, y(i), 26 + (i + shine) * 15, y(i) + shine * (y(i + 1) - y(i)), .65, '#fce6a4')
    }
    act({ lift: .84 * arc(t, 11, 15), lean: -10 * (1 - look), tilt: -.25 + .61 * look, bow: .43 * (1 - look), gaze: look, smile: t > 8 })
  } else {
    const salute = arc(t, 2.3, 5.8) + .75 * arc(t, 11.4, 15.8)
    const greet = arc(t, 6.8, 9.8)
    sprite(ctx, art, 'desk', 52, 127, .86)
    for (const x of [22, 80]) light(ctx, art, x, 104, t, .77)
    for (let i = 0; i < 5; i++) {
      const x = 42 + (i % 3) * 10 + (i >= 3 ? 5 : 0)
      const y = 112 - 7 * Math.floor(i / 3)
      oval(ctx, x, y, 5.5, 5, '#973b21')
      oval(ctx, x, y - .5, 4.7, 4.3, '#f5972d')
      box(ctx, x - 2, y - 3, 2, 2, '#ffe996')
      box(ctx, x + 1, y - 5, 3, 2, '#739136')
    }
    person(ctx, art, 'elder', 22, 163, 1.03, t, .5, salute)
    person(ctx, art, 'man', 75 + 11 * greet, 166, 1.16, t, .5, salute + .34 * greet, -1)
    act({ bow: greet + .8 * salute, lean: -6 * greet, tilt: .17 * arc(t, .5, 3.4), lift: .43 * arc(t, 5.7, 6.9) })
  }
}

// 糖画、纸样和竹骨沿同一条鱼形轮廓展开。尾鳍留给最后一笔。
const outline = [[0, 0], [4, -7], [14, -13], [28, -16], [44, -13], [58, -5], [74, -13], [68, 0],
  [75, 13], [58, 5], [42, 13], [29, 15], [13, 12], [4, 7], [0, 0], [9, -10], [19, -4], [19, 5], [12, 11]]

function traceFish(ctx, progress, color, width) {
  let tip = outline[0]
  for (let i = 1; i < outline.length; i++) {
    const part = Math.min(1, progress * (outline.length - 1) - i + 1)
    if (part <= 0) break
    const [x, y] = tip
    const [u, v] = outline[i]
    tip = [x + (u - x) * part, y + (v - y) * part]
    line(ctx, x, y, tip[0], tip[1], width, color)
  }
  if (progress > .92) oval(ctx, 10, -2, 2.8, 2.8, color)
  return tip
}

function workshop(ctx, art, t, day, act) {
  const progress = smoothStep(t, 1.1, 6.75)
  const raise = smoothStep(t, 7.2, 9.55)
  const support = smoothStep(t, 4, 5.35) * (1 - smoothStep(t, 7.05, 8.1))
  const sway = Math.sin(t * 4.5)
  const present = smoothStep(t, 10.4, 14.2)
  const reach = day === 10 ? arc(progress, 0, .71) : progress
  const stand = day === 12 ? raise : 0
  const changeGrip = smoothStep(t, 6.75, 7.28)
  const low = day === 10 ? changeGrip * (1 - raise) : day === 11 ? progress : 0
  const artisan = 33 + 28 * reach - 39 * stand + (day === 10 ? 4 * reach + 13 * changeGrip : 0)
  const hold = person(ctx, art, 'maker', artisan, 147, 1.59, t, .48 + .13 * Math.sin(t * 3),
    .1 * sway + .19 * reach + .48 * low, 1, 0, true, 1, .59 * low)
  sprite(ctx, art, 'desk', 58, 156, 1.13)
  box(ctx, 12, 119, 92, 33, day === 10 ? '#77443a' : '#ffe5a8')
  const lift = day === 11 ? 0 : raise
  const y = 135 - (day === 10 ? 28 : 39) * lift
  ctx.save()
  const angle = .09 * sway * lift
  const offset = 19 + 2 * lift * sway + 12 * stand
  let grip
  ctx.translate(offset, y)
  ctx.rotate(angle)
  if (day === 10) {
    if (progress === 1) line(ctx, 33, 0, 37, 41, 2, '#f6c26a')
    traceFish(ctx, progress, '#a84021', 3.2)
    const [x, v] = traceFish(ctx, progress, '#ffcb41', 1.9)
    for (let i = 0; i < 3 * smoothStep(t, 6.4, 7.1); i++) {
      line(ctx, 25 + i * 8, -10, 30 + i * 8, 0, 1.5, '#ffdb65')
      line(ctx, 30 + i * 8, 0, 25 + i * 8, 10, 1.5, '#ffdb65')
    }
    if (progress < 1) {
      line(ctx, x, v, x + 2, v - 18, 1, '#ffda62')
      const tilt = .78 - 1.56 * smoothStep(x, 7, 58)
      const dx = 27 * Math.sin(tilt)
      const dy = -27 * Math.cos(tilt)
      line(ctx, x + 2 + dx, v - 18 + dy, x + 2, v - 18, 2, '#cf8850')
      oval(ctx, x + 2, v - 19, 6, 4, '#ffe496')
      oval(ctx, x + 2, v - 21, 5, 2, '#ca6028')
      grip = [x + 2 + .76 * dx, v - 18 + .76 * dy]
    }
  } else if (day === 11) {
    traceFish(ctx, 1, '#bb7453', .75)
    for (let i = 0; i < 4; i++) line(ctx, 1, 19 + i * 2, 62, 17 + i * 2, 1, '#ebbc5b')
    for (let i = 0; i < 62; i++) {
      const v = -32 + 32 * progress - 15 * progress * Math.sin(i * Math.PI / 62)
      box(ctx, i, v, 2, 3, '#88421e')
      box(ctx, i, v, 2, 1, '#ffd45a')
    }
    grip = [12 + progress * 43, -31 + progress * 23]
    const curl = 9 * arc(t, 2.85, 5.3) * (1 - support)
    line(ctx, 72, 16, 85, 16 - curl, 2, '#fff5ce')
  } else {
    ctx.save()
    ctx.translate(0, -26 * (1 - smoothStep(t, .5, 3.6)))
    traceFish(ctx, 1, '#7f3c1f', 2.6)
    traceFish(ctx, 1, '#ffd76a', 1.3)
    for (let i = 0; i < 4 * progress; i++) {
      const x = 23 + i * 9
      const h = 14 - i * 1.6
      line(ctx, x, -h, x + 4, 0, 2, '#b46029')
      line(ctx, x + 4, 0, x, h, 2, '#c57b29')
      box(ctx, x, -h, 3, 3, '#bc352b')
    }
    ctx.restore()
    if (t < 7.2) {
      const x = 18 + progress * 40
      line(ctx, x, -7, x - 10, -34 + sway * 8, 1, '#b52229')
      grip = [x - 10, -33 + 8 * sway]
    }
    if (t > 6.48) box(ctx, 57, -6, 4, 12, '#d93424')
  }
  ctx.restore()
  if (!grip) {
    if (day === 10) {
      grip = [26 + 10 * changeGrip, -24 + 28 * changeGrip + 10 * lift]
    } else {
      const release = smoothStep(t, 7.2, 7.82)
      grip = [48 - 24 * release - 19 * stand, -33 + 8 * sway * (1 - release) + 24 * release]
    }
  }
  const [gx, gy] = grip
  hold(offset + gx * Math.cos(angle) - gy * Math.sin(angle), y + gx * Math.sin(angle) + gy * Math.cos(angle))
  if (present && day === 10) {
    person(ctx, art, 'kid', -18 + 39 * present, 177, 1.13, t, .79 + .16 * sway, -.36, 1, 4 * Math.PI * present, false, 1, 0, 39 / (4 * 1.13))
    sprite(ctx, art, 'glow', 66, 94, 1.15 * present)
  } else if (present && day === 11) {
    for (let i = 0; i < 3; i++) {
      const bend = smoothStep(t, 10.4 + i, 12 + i)
      for (let j = 0; j < 66; j++) {
        const curve = Math.sin(Math.PI * j / 65)
        box(ctx, 22 + j, 155 - 3 * i - bend * (19 + (14 - 10 * i) * curve), 2, 1.6, '#a75a22')
        box(ctx, 22 + j, 154 - 3 * i - bend * (19 + (14 - 10 * i) * curve), 2, .9, '#ffd367')
      }
    }
  } else if (present && day === 12) {
    ctx.save()
    ctx.globalAlpha = present
    sprite(ctx, art, 'fish', offset + 37, y, .91, angle)
    ctx.restore()
  }
  act({ lean: -9 + 12 * progress - 7 * support, tilt: -.23 + progress * .16 + lift * .33 + .07 * sway,
    lift: day === 10 ? .69 * arc(t, 11, 14.2) : support, gaze: lift, smile: t > 7, bow: .33 * arc(t, 3, 6) + (day === 11 ? .56 * arc(t, 12, 15) : 0) })
}

function shower(ctx, t) {
  for (let i = 0; i < 49; i++) {
    const y = (t * (86 + i % 4 * 16) + i * 51) % 193
    const x = (i * 43 + 23) % 237 - y * .09
    if (x < 105 || y < 40) box(ctx, x, y, 1, 3 + i % 4, '#d4f3ff99')
  }
  for (let i = 0; i < 7; i++) {
    const x = i * 31 % 96
    const y = 166 + i * 8 % 21
    const k = (t * .92 + i * .37) % 1
    box(ctx, x - k * 10, y - k * 2, 20 * k, 1, `rgba(190,228,255,${1 - k})`)
    box(ctx, x - k * 8, y + k * 2, 16 * k, 1, `rgba(255,183,119,${1 - k})`)
  }
}

function parade(ctx, art, t, day, act) {
  if (day === 14) {
    const shake = arc(t, 3.4, 3.98) - arc(t, 3.91, 4.52) + .5 * arc(t, 4.4, 4.92)
    const move = smoothStep(t, 5.1, 8.5)
    const carry = person(ctx, art, 'kid', 21 + 51 * move, 160, 1.12, t, .42, 0, 1, move * 6 * Math.PI, true, 1, 0, 51 / (6 * 1.12))
    const x = 37 + 49 * move
    line(ctx, x - 7, 130, x, 96 - 32 * .7, 2, '#ba783d')
    carry(x - 7, 130)
    lantern(ctx, art, x, 96, .7, t, t > 11.8)
    act({ tilt: -.16 + .37 * shake, lean: -12 * arc(t, 1, 4) + 9 * shake, lift: .83 * arc(t, 1.35, 3.6),
      stride: 10 * move, stepLength: 10, blink: arc(t, 3.04, 3.88), bow: .28 * arc(t, 2, 4.1) })
    ctx.save()
    ctx.globalAlpha = 1 - smoothStep(t, 9.5, 12.3)
    shower(ctx, t)
    ctx.restore()
    if (t > 11) {
      const clear = smoothStep(t, 11, 14.7)
      sprite(ctx, art, 'glow', 69, 24, 4.2 * clear)
      for (let i = 0; i < 13; i++) box(ctx, 76 + Math.sin(i * 3 + t) * 8, 170 + i * 1.6, 24 - i, 1, `rgba(255,181,72,${.64 * clear})`)
    }
    if (t < 3.4) {
      const drop = smoothStep(t, 2.42, 3.3)
      box(ctx, 116, 6 + 104 * drop, 2, 4, '#cdeaff')
    } else if (t < 4.32) {
      const fly = smoothStep(t, 3.4, 4.32)
      for (let i = 0; i < 6; i++) box(ctx, 118 - (10 + i * 8) * fly, 111 + 24 * fly - 32 * Math.sin(Math.PI * fly) + i * 2, 2, 2, '#d9f4ff')
    }
    return
  }
  if (day === 15 && t > 6.2 && t < 9.25) {
    person(ctx, art, 'elder', 44, 140, 1.48, t, .56, .56 * arc(t, 7.2, 8.65))
    sprite(ctx, art, 'desk', 56, 158)
    dish(ctx, art, 57, 120 + 18 * smoothStep(t, 6.2, 7.44), 'rice', t, 1.18)
    act({ bow: arc(t, 7.1, 9.1), lean: -7, smile: true })
    return
  }
  const travel = day === 15 ? smoothStep(t, 6.2, 9.25) : smoothStep(t, 4.5, 8.65)
  const march = day === 13 ? smoothStep(t, 9, 16.7) : 0
  const moonrise = day === 15 ? smoothStep(t, 9.3, 11.8) : 0
  const x = 65 - 20 * travel + 30 * march + 20 * moonrise
  const y = 81 - 22 * smoothStep(t, 1.8, 4.2) + 2 * Math.sin(t * 4)
  const answer = day === 15 ? smoothStep(t, 13.05, 13.95) : undefined
  if (day === 13 && t >= 4.5) {
    for (let i = 0; i < 4; i++) {
      const px = 16 + i * 38 + 20 * travel + 50 * march
      person(ctx, art, i % 2 ? 'man' : 'kid', px, 136 + i % 2 * 6, .59, t, .56, 0, 1, (4 * travel + 10 * march + i) * Math.PI, false, 1, 0, 5 / .59)
      lantern(ctx, art, px, 101, .33, t + i, true)
    }
  }
  const delight = day === 15 ? arc(t, 13.31, 14.67) : 0
  const carry = person(ctx, art, day === 13 ? 'elder' : 'kid', x - 16, 163, 1.12, t, .66 + .26 * delight,
    -.21 - .26 * delight, 1, (x - 65) / 10 * Math.PI, true, 1, .35 * delight, 10 / 1.12, delight > .48)
  const top = y - 32 * 1.08
  const handY = 136 + 2 * delight
  // 杆长固定，举灯时握点沿竹竿滑动。
  line(ctx, x - 8.4, top + 117, x, top, 2, '#dd944c')
  carry(x - (handY - top) * 8.4 / 117, handY)
  lantern(ctx, art, x, y, 1.08, t, t >= 1.75, answer)
  if (day === 15) {
    if (delight) sprite(ctx, art, 'glow', x - 10, 118, .94 * delight)
    for (let i = 0; i < 8; i++) {
      const rise = smoothStep(t, 10 + i * .55, 16 + i * .55)
      if (rise) light(ctx, art, 8 + i * 29 + Math.sin(t + i) * 5, 191 - rise * (120 + i % 3 * 19), t, .38)
    }
  }
  act({ x: 91, tilt: .09 + .15 * Math.sin(t * 3.6) + .15 * arc(t, 1, 4), gaze: 1, lean: -6 * arc(t, 0, 3.8),
    lift: arc(t, 2.3, 3.34), stride: -20 * travel + 20 * march + 20 * moonrise, smile: t > 4, blink: arc(t, 1.53, 1.93) })
}

// 各场第一镜的切出时刻、固定焦距和取景左上角。推近只在切镜时发生。
const openings = {
  2: [1.36, 2.12, 39, 87],    // 礼篮和小脚
  3: [2.2, 2.25, 5, 102],     // 案板落馅
  4: [1.6, 1.62, 12, 55],    // 灶前安灯
  7: [2.9, 1.78, 0, 48],     // 七碟菜
  8: [2.18, 1.72, 13, 79],   // 逐盏点灯
  9: [1.95, 1.45, 2, 43],     // 星空下的供桌
  10: [1.95, 2.25, 0, 63],    // 糖丝落勺
  11: [2.8, 1.62, 8, 58],    // 挑篾对样
  12: [1.9, 2.05, 2, 41],    // 悬起鱼骨
  13: [2.15, 1.55, 0, 32],   // 试灯
  14: [1.83, 1.42, 54, 53],   // 街雨
  15: [1.7, 1.78, 96, 0]    // 月上屋脊
}

function stage(ctx, art, day, t, act, street) {
  const outdoors = day === 8 || day === 9 || day === 13 && t >= 4.5 || day === 15 && !(t > 6.2 && t < 9.25)
  const streetView = day === 5 || day === 6 || day === 14
  ctx.save()
  // 特写只在切镜时调整一次倍率，避免密集的木格和瓦片在缩放中起波纹。
  const opening = openings[day]
  if (opening && t < opening[0]) {
    const [, zoom, left, top] = opening
    ctx.scale(zoom, zoom)
    ctx.translate(-left, -top)
  } else if ((day === 3 && t >= 11.6) || (day === 10 && t >= 12.6)) {
    ctx.scale(1.15, 1.15)
    ctx.translate(-2, -23)
  } else if (t >= 2.25 && t < 6.2 && [2, 4, 5, 9, 10, 12, 15].includes(day)) {
    const closeUp = day === 15 ? 1.08 : 1.2
    ctx.translate(-7, day === 15 ? -8 : -28)
    ctx.scale(closeUp, closeUp)
  }
  if (outdoors) nightSky(ctx, art, t, day === 15)
  else if (streetView) street()
  else if (day >= 10 && day <= 13) {
    sprite(ctx, art, 'shop', 112, 95.5, 2)
    for (const x of [17, 196]) {
      const sway = 2 * Math.sin(t * 3 + x)
      line(ctx, x, 17, x + sway, 49, 1, '#562127')
      ctx.drawImage(art.details, 176, 0, 42, 74, x - 10 + sway, 32, 20, 36)
      sprite(ctx, art, 'glow', x + sway, 45, 1.2)
    }
  } else hall(ctx, art, t)
  if (day === 14) {
    box(ctx, 0, 0, 224, 191, `rgba(25,57,96,${.47 * (1 - smoothStep(t, 9.5, 13))})`)
    for (let i = 0; i < 16; i++) {
      const x = 7 + i * 29 % 90
      box(ctx, x, 169 + (i * 13) % 22, 6 + 3 * Math.sin(t * 4 + i), 1, '#9ac9e555')
    }
  }
  if (day === 2) family(ctx, art, t, act)
  else if (day === 3 || day === 4 || day === 7) kitchen(ctx, art, t, day, act)
  else if (day === 5) {
    for (let i = 0; i < 3; i++) {
      const open = smoothStep(t, i * .68, i * .68 + 1.7)
      sprite(ctx, art, 'gate', 18 + 34 * i - (42 + 34 * i) * open, 85)
      if (open > .5) sprite(ctx, art, 'glow', 13 + i * 29, 71, 1.8 * open)
    }
    sprite(ctx, art, 'banner', 38, 35, .85, .05 * Math.sin(t * 2))
    const serve = smoothStep(t, 2.9, 5.45)
    if (serve > 0) {
      const x = -52 + serve * 78
      const hand = person(ctx, art, 'maker', x, 165, 1.64, t, .52 + .12 * Math.sin(t * 5), .21 * arc(t, 5.8, 8.1), 1, 6 * Math.PI * serve, true, 1, 0, 78 / (6 * 1.64))
      dish(ctx, art, x + 36, 136, 'dumpling', t, .98)
      hand(x + 15, 139)
    }
    act({ tilt: .18 * arc(t, .2, 3.5), lean: -14 * serve, blink: arc(t, 5.1, 5.57), bow: arc(t, 6, 8.1), smile: t > 6 })
  } else if (day === 6) sweep(ctx, art, t, act)
  else if (day === 8 || day === 9) courtyard(ctx, art, t, day, act)
  else if (day <= 12) workshop(ctx, art, t, day, act)
  else parade(ctx, art, t, day, act)
  ctx.restore()
}

module.exports = { days, today, stage, sprite, jointAt, footstep, person, dish, light, line, oval, box, arc, ramp: smoothStep }

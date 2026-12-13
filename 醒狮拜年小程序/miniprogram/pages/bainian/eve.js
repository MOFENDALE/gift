// 除夕《给你留一盏灯》。镜头按秒定位，挂带与回放也能从任意一帧直接开始。
const eveArt = require('./festival')

function midnight(ctx, art, t) {
  const { box, sprite } = eveArt
  ctx.drawImage(art.eve, 0, 0, 224, 191, 0, 0, 224, 191)
  for (const [x, y, start, hue] of [[62, 32, .3, '#ffc25d'], [167, 29, 1.18, '#ff786a'], [114, 18, 1.9, '#ffdf73']]) {
    const age = (t - start) / 1.52
    if (age <= -.19 || age >= 1) continue
    if (age < 0) {
      box(ctx, x, y - 220 * age, 1, 5, '#ffefad')
      continue
    }
    ctx.save()
    ctx.globalAlpha = 1 - age * age
    sprite(ctx, art, 'glow', x, y, 1.35 - age)
    for (let i = 0; i < 34; i++) {
      const a = i * Math.PI / 17
      const r = (i % 2 ? 19 : 28) * Math.sqrt(age)
      for (let j = 0; j < 3; j++) {
        const d = r * (1 - j * .1)
        box(ctx, x + Math.cos(a) * d, y + Math.sin(a) * d + 14 * age * age, 1.15, 1.15, j ? hue : '#fff8cc')
      }
    }
    ctx.restore()
  }
  for (let i = 0; i < 28; i++) {
    const y = 154 + i * 1.4
    box(ctx, 110 - (y - 154) * .56 + 8 * Math.sin(i * 91 + t), y, 2 + i % 5, 1, i % 4 ? '#d3865777' : '#ffeb9cbb')
  }
  for (const [x, y] of [[17, 93], [51, 90], [92, 90], [193, 101], [221, 93], [152, 150]]) {
    sprite(ctx, art, 'glow', x, y, .77 + .16 * Math.sin(4 * t + x))
  }
}

function doorLeaves(ctx, art, open) {
  const width = 44 - 40 * open
  for (const side of [0, 1]) {
    ctx.drawImage(art.eve, 451 + 88 * side, 0, 88, 231, side ? 156 - width : 68, 22.5, width, 115.5)
  }
}

function doorway(ctx, art, t, open) {
  const { sprite, box } = eveArt
  if (open > 0) {
    ctx.save()
    ctx.beginPath()
    ctx.rect(67, 22, 90, 117)
    ctx.clip()
    ctx.translate(1, 18)
    midnight(ctx, art, t % 7)
    ctx.drawImage(art.eve, 241, 162, 176, 36, 67, 102, 88, 18)
    ctx.restore()
  }
  ctx.drawImage(art.eve, 0, 200, 448, 382, 0, 0, 224, 191)
  for (const side of [0, 1]) {
    const x = 25 + side * 174
    const sway = .075 * Math.sin(2.1 * t + side)
    ctx.save()
    ctx.translate(x, 6)
    ctx.rotate(sway)
    sprite(ctx, art, 'glow', 0, 30, 2.1 + .16 * Math.sin(t * 6))
    ctx.drawImage(art.details, 176, 0, 42, 74, -15, 0, 30, 53)
    ctx.restore()
  }
  if (open > 0) {
    for (let i = 0; i < 46; i++) {
      const w = open * (38 + i * .98)
      box(ctx, 112 - w, 141 + i, 2 * w, 1, `rgba(138,147,222,${open * (46 - i) / 275})`)
    }
  }
}

function dinner(ctx, art, t, act) {
  const { person, sprite, dish, arc, ramp, light, line } = eveArt
  const together = t >= 17
  const set = ramp(t, 5, 6.34)
  const look = ramp(t, 6.45, 7.34)
  const lean = ramp(t, 5.04, 6.28) * (1 - ramp(t, 6.5, 7.34))
  const elder = person(ctx, art, 'elder', 36, 151, 1.86, t, .26, .64 * lean, 1, 0, true,
    together ? 1 : 1 + Math.round(look), .36 * lean, 0, together && t < 18.42)
  if (together) person(ctx, art, 'man', 83, 147, 1.78, t, .38, .34 * arc(t, 17, 18.6), -1, 0, false, 1, 0, 0, t > 17.72 && t < 18.66)
  sprite(ctx, art, 'desk', 66, 164, 1.24)
  ctx.drawImage(art.eve, 450, 525, 182, 50, 21, 142, 91, 25)
  dish(ctx, art, 33, 149, 'dumpling', t, .77)
  dish(ctx, art, 89, 153, 'leaf', t, .73)
  const bx = 56 + 13 * set
  const by = 111 + 23 * set - 3 * Math.sin(set * Math.PI)
  eveArt.oval(ctx, bx, 142, 9 + 4 * set, 2, '#511c2988')
  ctx.drawImage(art.eve, 451, 235, 95, 44, bx - 16, by - 8, 32, 15)
  for (let i = 0; i < 2; i++) {
    line(ctx, bx - 14, by - 6 + i * 2, bx + 13, by - 8 + i * 2, 1.5, '#67231b')
    line(ctx, bx - 12, by - 6 + i * 2, bx - 9, by - 6 + i * 2, 1, '#ffbb50')
  }
  const withdraw = ramp(t, 6.37, 7.15)
  elder(bx - 13 - 18 * withdraw, by - 12 * withdraw - 4 * Math.sin(withdraw * Math.PI))
  light(ctx, art, 109, 133, t, .85)
  if (!together) {
    person(ctx, art, 'kid', 177, 164, 1.5, t, .32, -.13 * look, -1, 0, false, 1 + Math.round(2 * look))
    return
  }
  const sniff = arc(t, 17, 18.55)
  const feed = ramp(t, 18, 19.16)
  const bite = ramp(t, 19.14, 19.55)
  const lip = act({ x: 107, lean: -12 * sniff - 6 * feed, bow: .54 * sniff + .4 * feed - .35 * bite,
    tilt: .22 * bite, lift: .55 * arc(t, 17.9, 19.6), smile: true, jaw: .63 * feed - 1.1 * bite, blink: arc(t, 19.27, 19.96) })
  const hand = person(ctx, art, 'kid', 72 + 42 * feed, 177, 1.22, t, .39, .17 * feed, 1,
    feed * Math.PI * 4, true, 2, 0, 42 / (4 * 1.22), bite > .8)
  const x = 82 + (lip.x - 82) * feed
  const y = 142 + (lip.y - 142) * feed - 3 * Math.sin(feed * Math.PI)
  hand(x - 7 + (119 - x) * bite, y + 6 + (144 - y) * bite)
  if (bite < 1) sprite(ctx, art, 'dumpling', x, y, .88 * (1 - bite), -.15)
}

function reunion(ctx, art, t, open, act) {
  const { person, sprite, ramp, arc } = eveArt
  const enter = ramp(t, 12.46, 14.1)
  const kneel = ramp(t, 13.45, 14.94)
  const run = ramp(t, 12.44, 14.8)
  const hug = ramp(t, 14.55, 15.4)
  const spring = Math.max(0, Math.min(1, (t - 14.51) / .53))
  const bounce = 4 * spring * (1 - spring)
  const manX = 115 + 11 * enter
  const manY = 134 + 20 * enter
  const size = t < 12.46 ? 1.46 : 1.83
  const outside = t < 12.46
  if (outside) {
    ctx.save()
    ctx.beginPath()
    ctx.rect(68, 22.5, 88, 115.5)
    ctx.clip()
  }
  if (!outside) doorLeaves(ctx, art, 1)
  const take = person(ctx, art, 'man', manX, manY, size, t, .24 + .48 * hug, .45 * kneel + .22 * hug, -1,
    enter * Math.PI * 2, true, Math.round(ramp(t, 11.92, 12.44)), kneel - .35 * hug, -11 / (2 * size), hug > .68)
  const putDown = ramp(t, 13.42, 14.31)
  const basketX = manX + 15 + 11 * putDown + 2 * Math.sin(enter * Math.PI * 2)
  const basketY = manY - 16 + 13 * putDown - 1.5 * Math.sin(enter * Math.PI * 4)
  eveArt.oval(ctx, basketX, manY + 11, 14 * putDown, 2.2, '#44203288')
  sprite(ctx, art, 'basket', basketX, basketY, outside ? .68 : .86, Math.sin(t * 8) * .09 * (1 - enter))
  if (outside) {
    take(basketX, basketY - 9)
    ctx.restore()
    doorLeaves(ctx, art, open)
    return
  }
  const childX = 36 + 60 * run
  const childY = 163 - 5 * bounce
  const view = 2 + 1.2 * ramp(t, 14.55, 15.12)
  person(ctx, art, 'kid', childX, childY, 1.23, t, .42 + .48 * run, .26 * arc(t, 12.4, 14.7), 1,
    run * Math.PI * 6, false, view, .24 * arc(t, 14.24, 14.58), 60 / (6 * 1.23))
  const release = ramp(t, 14.32, 15.19)
  take(basketX + (childX + 7 - basketX) * release,
    basketY - 9 + (childY - 19 - basketY) * release + 8 * Math.sin(Math.PI * release))
  ctx.save()
  ctx.translate(94, 55)
  ctx.scale(.68, .68)
  act({ x: 74, lean: -7 * enter, bow: .45 * arc(t, 14.6, 16), lift: arc(t, 11.5, 13.4),
    tilt: .17 * Math.sin(t * 4) * enter, blink: arc(t, 15.28, 15.86), smile: true })
  ctx.restore()
}

function nameLamp(ctx, art, recipient, t, x, y, size, swing) {
  const { sprite, line } = eveArt
  const letters = Array.from((recipient || '').trim() || '朋友').slice(0, 12)
  const wide = letters.length > 3
  const split = letters.length > 6 ? Math.ceil(letters.length / 2) : letters.length
  const rows = [letters.slice(0, split).join('')]
  if (split < letters.length) rows.push(letters.slice(split).join(''))
  ctx.save()
  ctx.translate(x, y)
  ctx.rotate(swing)
  ctx.scale(size, size)
  const width = wide ? 104 : 70
  const half = width * .23
  line(ctx, 0, 0, -half, 10, 1, '#ffdc7c')
  line(ctx, 0, 0, half, 10, 1, '#ffdc7c')
  sprite(ctx, art, 'glow', 0, 36, 3.55 + .15 * Math.sin(t * 5))
  ctx.drawImage(art.eve, 241, 17, 158, 141, -width / 2, 9, width, 56)
  ctx.save()
  ctx.translate(0, 63)
  ctx.rotate(.13 * Math.sin(t * 4) + swing * .6)
  ctx.drawImage(art.eve, 568, 232, 24, 47, -5, 0, 10, 20)
  ctx.restore()
  // 字在高分辨率画布上排版；长昵称分两行，保留原称呼。
  ctx.translate(0, 37)
  ctx.scale(.25, .25)
  const fontSize = Math.min(68, Math.floor(width * 2.25 / split))
  ctx.font = `bold ${fontSize}px STKaiti, KaiTi, SimSun, serif`
  ctx.fillStyle = '#87251a'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  rows.forEach((row, i) => ctx.fillText(row, 0, (i - (rows.length - 1) / 2) * (fontSize + 6) + 2, width * 2.25))
  ctx.restore()
}

function bringLight(ctx, art, t, options, act) {
  const { ramp, arc, sprite, oval } = eveArt
  const approach = ramp(t, 20, 22.82)
  const lower = ramp(t, 22.62, 23.62)
  const release = ramp(t, 23.62, 24.47)
  const move = arc(t, 20, 22.8)
  const size = .77 + .34 * approach
  const floor = 128 + 29 * approach
  const center = 113 + 2 * move * Math.sin(t * 6)
  const nuzzle = arc(t, 24.36, 25.56)
  const lampScale = .53 + .37 * approach
  ctx.save()
  ctx.translate(center - 112 * size, floor - 175 * size)
  ctx.scale(size, size)
  const lip = act({ x: 64, front: 10000 + 330 * ramp(t, 20.14, 21.38) + 390 * ramp(t, 21.38, 22.74),
    tilt: -.05 + .06 * move * Math.sin(t * 6) - .096 * release, lean: -12 * lower + 17 * release - 5 * nuzzle,
    drop: -10 * approach + 10 * lower + 3 * nuzzle, jaw: -5 * (1 - release),
    settle: release,
    gripPoint: { x: 112 + (91 - center) / size, y: 175 + (110 - floor) / size, weight: lower * (1 - release) },
    blink: arc(t, 23.27, 23.88) + arc(t, 24.78, 25.28), smile: release > .4 })
  ctx.restore()
  // 灯座触地才松口，之后连挂带页也沿用同一落点。
  const lampX = lower === 1 ? 91 : center + (lip.x - 112) * size
  const lampY = lower === 1 ? 110 : floor + (lip.y - 175) * size
  oval(ctx, lampX, 174, 28 * approach, 4 * approach, '#51242b88')
  sprite(ctx, art, 'glow', lampX + 9, lampY + 4, 1.42 + .14 * Math.sin(t * 4))
  nameLamp(ctx, art, options.recipient, t, lampX, lampY, lampScale, .13 * move * Math.sin(t * 6 - .7))
  sprite(ctx, art, 'glow', lampX, lampY + 13, 1.06 + .08 * Math.sin(t * 7))
}

function shutters(ctx, art, slide) {
  for (const side of [-1, 1]) {
    const x = side < 0 ? -6 - 113 * slide : 112 + 113 * slide
    for (let i = 0; i < 2; i++) ctx.drawImage(art.eve, 0, 226, 98, 249, x + i * 59, -5, 59, 201)
  }
}

function newYearEve(ctx, art, clock, options, act) {
  const { ramp, arc, sprite, box, person } = eveArt
  const t = options.cover ? 25.6 + clock : clock
  if (t < 3) {
    midnight(ctx, art, t)
    ctx.drawImage(art.eve, 448, 290, 192, 230, -13 + 5 * Math.sin(t), 5, 75, 90)
    for (let i = 0; i < 9; i++) {
      const x = 9 + (i * 137) % 207 + 3 * Math.sin(i + t)
      const y = 155 - (i * 59 + (8 + i % 5) * t) % 174
      sprite(ctx, art, 'glow', x, y, .42)
      ctx.drawImage(art.details, 176, 0, 42, 74, x - 3.5, y - 6, 7, 12)
    }
    if (t > 2.5) shutters(ctx, art, 1 - ramp(t, 2.5, 3))
    return
  }
  ctx.save()
  if (t >= 5 && t < 8) {
    ctx.scale(1.55, 1.55)
    ctx.translate(-2, -41)
  } else if (t >= 8 && t < 9.25) {
    ctx.scale(1.5, 1.5)
    ctx.translate(-74, -45)
  } else if (t >= 11 && t < 12.46) {
    ctx.scale(2.25, 2.25)
    ctx.translate(-62, -46)
  } else if (t >= 14.32 && t < 17) {
    // 放稳礼篮再切近景，保留孩子和大人的接触位置。
    ctx.scale(1.5, 1.5)
    ctx.translate(-39, -52)
  }
  const open = ramp(t, 11.04, 12.46) * (1 - ramp(t, 17, 17.76)) + ramp(t, 19.3, 20.1)
  doorway(ctx, art, t, open)
  if (t < 11 || t >= 17) doorLeaves(ctx, art, open)
  if (t < 8 || (t >= 17 && t < 20)) {
    dinner(ctx, art, t, act)
  } else if (t < 11) {
    const first = ramp(t, 9.31, 10.02)
    const second = ramp(t, 10.02, 10.91)
    const bound = arc(t, 9.31, 10.02) + arc(t, 10.02, 10.91)
    const turn = ramp(t, 8.58, 9.24)
    person(ctx, art, 'kid', 35, 166, 1.32, t, .52, -.12, 1, 0, false, 1 + 3 * turn)
    ctx.save()
    if (t < 9.25) {
      ctx.translate(-16, -4)
    } else {
      ctx.translate(73, 55)
      ctx.scale(.68, .68)
    }
    act({ x: first < 1 ? 114 : 94, stride: -20 * (first < 1 ? first : second),
      lean: 5 * turn - 9 * bound, lift: bound, tilt: .26 * arc(t, 8, 9.3) - .12 * bound,
      drop: -8 * bound, ear: .69 * arc(t, 8.14, 8.8), gaze: turn, bow: .6 * arc(t, 8.95, 9.48) })
    ctx.restore()
  } else if (t < 17) {
    reunion(ctx, art, t, open, act)
  } else {
    box(ctx, 0, 0, 224, 191, '#2415334f')
    bringLight(ctx, art, t, options, act)
  }
  ctx.restore()
  // 木窗横移遮住换景，镜头内保持固定倍率，瓦片和窗棂不随时间缩放。
  if (t < 5) shutters(ctx, art, ramp(t, 3, 4.68))
  if (t >= 16.63 && t < 17.37) {
    const slide = ramp(t, 16.63, 17.37)
    const x = Math.round(224 - 460 * slide)
    for (let i = 0; i < 4; i++) ctx.drawImage(art.eve, 0, 226, 98, 249, x + i * 59, -5, 59, 201)
  }
  if (t >= 20) {
    ctx.drawImage(art.eve, 448, 290, 192, 230, -18, 97, 89, 107)
    for (let i = 0; i < 20; i++) {
      const y = (clock * 11 + i * 67) % 206
      const x = 10 + i * 71 % 209 + 6 * Math.sin(clock * 2 + i)
      if (x < 51 || x > 176) box(ctx, x, y, 1.4, 2, i % 3 ? '#ffdea3' : '#fd7868')
    }
  }
  // 前景灯笼经过时从桌边切到衔灯的正面，避免整屏闪白。
  if (t > 19.56 && t < 20.44) {
    const x = 112 + (t - 20) * 690
    sprite(ctx, art, 'glow', x, 98, 8)
    ctx.drawImage(art.eve, 241, 17, 158, 141, x - 175, -44, 350, 286)
  }
}

module.exports = newYearEve

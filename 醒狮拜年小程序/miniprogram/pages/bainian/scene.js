const festival = require('./festival')
const drawEve = require('./eve')
const { pounce } = require('./exposure')
const { ramp, jointAt: lionJoint } = festival
const WIDTH = 224
const HEIGHT = 191
const DURATION = 18000
const WIDE_UNTIL = 2000
const IDLE_PERIOD = 14800
const TAKEOFF_AT = 5080
const CATCH_AT = 5550
const FRONT_LAND_AT = 5960
const LAND_AT = 6070
const SET_GREENS_AT = 7320
const GREENS_REST_AT = 7730
const TURN_AT = 7830
const FRONT_VIEW_AT = 8370
const BOW_AT = 9490
const BOW_END = 10000
const SCROLL_AT = 12500
const BLESSING_AT = 13500
const MUSIC = 'spring.mp3'
function durationFor(day) {
  return festival.days[day].duration || DURATION
}
function blessingFor(day) {
  return festival.days[day].blessingAt || BLESSING_AT
}
function musicFor(day) {
  if (day === 0) return 'eve.mp3'
  return [3, 4, 7, 8, 9, 11, 12, 14].includes(day) ? 'lantern.mp3' : MUSIC
}
const ART_WIDTH = 112
const ART_HEIGHT = 124
const LAYER_WIDTH = 168
const LAYER_HEIGHT = 186
const HEAD_PIVOT_X = 49
const HEAD_PIVOT_Y = 71
const MOUTH_X = 34
const MOUTH_Y = 68
const DRUM_BEATS = [
  8, 445, 865, 1280, 1700, 2090, 2400, 2840, 3200,
  4040, 4420, 4660, 4810, 4930, 5010, TAKEOFF_AT, CATCH_AT, LAND_AT, 6390, 6650,
  6930, 7360, 7770, 8190, 8640, 9000, BOW_AT, 9890, 10300, 10700, 11100, 11300, 11500,
  11900, 12100, 12240, 12360, SCROLL_AT, 12900, BLESSING_AT, 15500, 17100
]
// 先露出鼻尖和近耳，再转过侧脸。侧面多留一拍，让脚步跟上头。
const BRIDGE_TURNS = [
  { until: 200, head: 0, rump: 3, away: true },
  { until: 320, head: 1, rump: 3, away: true },
  { until: 430, head: 12, rump: 3, away: true },
  { until: 550, head: 13, rump: 14, away: true },
  { until: 705, head: 9, rump: 14 },
  { until: 945, head: 2 },
  { until: 1080, head: 19 },
  { until: 1190, head: 10 },
  { until: 1300, head: 20 },
  { until: 1500, head: 11 },
  { until: WIDE_UNTIL, head: 4 }
]
const FACE_TURNS = [4, 15, 5, 16, 6, 17, 7, 18, 8]
const FOREPAW = { offset: 20, front: true, second: true }
const HIND_FEET = [
  { x: 72, y: 115, offset: 230, front: false, second: true },
  { x: 98, y: 119, offset: 45, front: false }
]
const FAR_PAW = { offset: 310, front: true }
const FEET = [...HIND_FEET, FAR_PAW]

const BRIDGE_FEET = [FOREPAW, ...FEET]

// 1、1.5 和 2 倍素材在静止时分别对应 6、4 和 3 个采样点。
const RENDER_SCALE = 6
function prepareCanvas(canvas) {
  canvas.width = WIDTH * RENDER_SCALE
  canvas.height = HEIGHT * RENDER_SCALE
  const ctx = canvas.getContext('2d')
  ctx.scale(RENDER_SCALE, RENDER_SCALE)
  ctx.imageSmoothingEnabled = false
  return ctx
}

function pulse(time, start, peak, end) {
  return ramp(time, start, peak) * (1 - ramp(time, peak, end))
}

function frontView(time, performing) {
  return performing && time >= FRONT_VIEW_AT
}

function shotAt(time, performing) {
  if (!performing) return 'parlor'
  if (frontView(time, performing)) return 'front'
  return time < WIDE_UNTIL ? 'canal' : 'door'
}

function entranceAt(time) {
  return 140 - 62 * ramp(time, 0, WIDE_UNTIL)
}

function walkBob(time) {
  return 2 * Math.sin(time / 89) * (1 - ramp(time, 1690, WIDE_UNTIL))
}

function blinkAt(time, start, hold = 48, close = 82, open = 142) {
  const age = time - start
  if (age < 0 || age >= close + hold + open) return 0
  return ramp(age, 0, close) * (1 - ramp(age, close + hold, close + hold + open))
}

// 伏低、起身和回落分别经过相邻的狮被帧。
const STANCE_TIMES = [4690, 5020, 5260, 5790, 6040, 6340]
function retreatAt(time) {
  return 9 * ramp(time, 3940, 4250) + 9 * ramp(time, 4310, 4550)
}

function idlePose(time, patAge) {
  const t = time % IDLE_PERIOD
  const breath = Math.sin(10 * Math.PI * t / IDLE_PERIOD)
  const twitch = pulse(t, 9690, 9810, 9990)
  const wash = ramp(t, 6140, 6680) * (1 - ramp(t, 7730, 8350))
  const rub = pulse(t, 6650, 6940, 7220) + pulse(t, 7230, 7470, 7760)
  const stretch = pulse(t, 10600, 11550, 12750)
  const pat = pulse(patAge, 0, 310, 980)
  const nuzzle = pulse(patAge, 10, 155, 350) - pulse(patAge, 310, 490, 790)
  const smile = Math.max(blinkAt(t, 6520, 965, 155, 260), blinkAt(t, 10950, 765, 220, 325),
    blinkAt(patAge, 35, 425, 134, 255))
  const blink = Math.max(smile, blinkAt(t, 370, 65), blinkAt(t, 13960))
  const yawn = pulse(t, 10730, 11460, 12200)
  // 揉完脸轻扣下颌，松开时先回弹，再落回自然张口的位置。
  const click = pulse(t, 7530, 7730, 8080)
  const contact = ramp(t, 6350, 6720) * (1 - ramp(t, 7720, 8190))
  const headX = 6 * wash - 5 * rub - 6 * stretch + 5 * pat - 3 * nuzzle
  const headY = 1.3 * breath + 6 * wash + 4 * rub + 15 * stretch - 4 * pat + 1.6 * blink + 2 * nuzzle
  const turn = .024 * breath - .12 * wash - .08 * rub - .18 * stretch + .22 * pat - .08 * nuzzle
  // 揉脸用狮头局部坐标，轻拍和歪头时爪心也会沿脸颊擦过。
  const dx = 10 + 7 * rub - HEAD_PIVOT_X
  const dy = 66 - 21 * rub - HEAD_PIVOT_Y
  const cheekX = headX + HEAD_PIVOT_X + dx * Math.cos(turn) - dy * Math.sin(turn)
  const cheekY = headY + HEAD_PIVOT_Y + dx * Math.sin(turn) + dy * Math.cos(turn)
  const pawX = 21 - 12 * wash - 4 * stretch - 5 * Math.sin(Math.PI * wash)
  const pawY = 110 - 36 * wash + 2 * stretch
  const pose = {
    idle: true, x: 56, y: 54, rise: 0, turnProgress: 0, stance: 0, coat: 0,
    headX, headY, turn, contact,
    ear: .32 * twitch - .17 * stretch + .23 * pat + .17 * blink + .22 * pulse(patAge, 510, 670, 860),
    jaw: -.06 + .075 * breath - .1 * wash + .13 * rub + .83 * yawn +
      .13 * pat - .79 * click + .26 * pulse(t, 7970, 8110, 8370),
    swing: .12 * breath + .18 * rub + .23 * pat - .19 * pulse(t, 7610, 7810, 8160),
    gaze: 0,
    blink,
    smile: smile > 0,
    probe: wash,
    pawX: pawX + (cheekX - pawX) * contact,
    pawY: pawY + (cheekY - pawY) * contact,
    pawTurn: .92 * wash + .4 * rub + turn * contact - .23 * stretch,
    back: .025 * breath - .23 * stretch,
    knead: pulse(t, 12100, 12390, 12670) - pulse(t, 12670, 12950, 13230)
  }
  if (t >= pounce[0][0] && t < pounce[pounce.length - 1][0]) {
    let i = 0
    while (pounce[i + 1][0] <= t) i++
    const [, frame, x, y, angle, jaw, ear, gaze, lid, hipX, hipY, pawX, pawY] = pounce[i]
    pose.pounce = { frame, hipX, hipY }
    pose.pawX = pawX
    pose.pawY = pawY
    pose.headX += x
    pose.headY += y
    pose.turn += angle * Math.PI / 180
    pose.jaw += jaw / 10
    pose.ear += ear / 10
    pose.gaze = Math.max(0, gaze) / 4 * (1 - pat)
    pose.lookDown = gaze < 0 && pat < .5
    pose.blink = Math.max(blink, Math.abs(lid) / 6)
    pose.smile = pose.smile || lid < 0
  }
  return pose
}

function poseAt(time, performing, patAge = Infinity) {
  if (!performing) return idlePose(time, patAge)
  const lookout = pulse(time, 2210, 2640, 3210)
  const twitch = pulse(time, 2320, 2450, 2570) - pulse(time, 2510, 2640, 2820)
  // 试探时停在青菜下方，停鼓、眨眼，再迈步退开。
  const probe = ramp(time, 2940, 3360) * (1 - ramp(time, 3530, 3910))
  const doubt = pulse(time, 3480, 3770, 4110)
  const backStep = Math.sin(Math.PI * retreatAt(time) / 9)
  const brace = pulse(time, 4550, 4910, 5190)
  // 后脚先并步托住狮身，狮头领起，咬住以后才收势。
  const rise = ramp(time, 5010, 5360) * (1 - ramp(time, 5740, FRONT_LAND_AT + 70))
  const reach = pulse(time, 5310, CATCH_AT, 5810)
  const snap = pulse(time, CATCH_AT, 5660, 5820)
  const land = pulse(time, FRONT_LAND_AT, LAND_AT + 75, 6520)
  const shake = pulse(time, 6350, 6540, 6720) - pulse(time, 6700, 6860, 7070)
  const offer = pulse(time, 7040, SET_GREENS_AT, 7720)
  const turn = ramp(time, TURN_AT, FRONT_VIEW_AT)
  const bow = blinkAt(time, BOW_AT - 172, 176, 138, 218)
  // 两步踩鼓后抖毛，缩颈蓄力，再抬头衔出贺卷。
  const prance = pulse(time, BOW_END, 10170, 10390) - pulse(time, 10360, 10570, 10860)
  const toss = pulse(time, 10910, 11100, 11290) - pulse(time, 11200, 11360, 11540) + .55 * pulse(time, 11460, 11620, 11820)
  const crouch = pulse(time, 11820, 12260, 12560)
  const present = pulse(time, 12280, SCROLL_AT + 120, 13100)
  const nod = pulse(time, 15030, 15450, 15970) + .7 * pulse(time, 16870, 17150, 17590)
  const blink = Math.max(blinkAt(time, 2020), blinkAt(time, 3600, 84), blinkAt(time, LAND_AT, 50, 67),
    blinkAt(time, 7450, 52), bow, blinkAt(time, 11130, 90, 125, 212), blinkAt(time, 12070, 135, 140, 190),
    blinkAt(time, 15300, 160, 140, 240), blinkAt(time, 17020, 90, 100, 185))
  const next = STANCE_TIMES.findIndex(at => time < at)
  const stance = next === -1 ? 0 : next
  const transition = STANCE_TIMES.findIndex(at => Math.abs(time - at) < 55)
  return {
    x: entranceAt(time) + retreatAt(time) - 34 * ramp(time, 4550, 5050) - 8 * ramp(time, 5980, 6390),
    y: 55 + walkBob(time) - 3 * Math.abs(backStep),
    headX: 5 * prance + 7 * toss - 7 * lookout - 9 * probe + 5 * doubt + 15 * brace + 6 * rise - 20 * reach - 5 * land + 4 * shake - 6 * offer,
    headY: -5 * lookout - 10 * probe + 2 * doubt + 19 * brace + 14 * land - 4 * Math.abs(shake) + 13 * offer -
      45 * rise - 2 * reach + 3 * snap + 1.2 * blink + 9 * crouch - 5 * present + 3 * nod - 2 * Math.abs(toss),
    turn: .20 * lookout + .08 * twitch + .25 * probe - .15 * doubt + .09 * backStep - .28 * brace +
      .09 * rise + .16 * reach - .12 * snap - .18 * land + .18 * shake - .24 * offer + .13 * prance + .22 * toss - .07 * crouch + .055 * nod,
    back: -.17 * pulse(time, 4630, 4930, 5170) + .15 * pulse(time, 5160, 5380, 5630) -
      .17 * pulse(time, FRONT_LAND_AT, 6180, 6490) + .045 * shake - .10 * offer,
    stance,
    coat: transition === -1 ? stance : 6 + transition,
    probe,
    turnProgress: turn,
    pawX: 21 - 14 * probe + 4 * brace + 7 * rise - 5 * land,
    pawY: 110 - 26 * probe + 3 * brace + 3 * land,
    pawTurn: -.36 * rise - .12 * land + .16 * probe,
    ear: .28 * snap + .31 * twitch + .22 * doubt - .16 * brace + .21 * land + .13 * shake + .12 * blink,
    jaw: -.12 + .24 * lookout + .4 * probe - .26 * doubt - .51 * brace +
      .94 * pulse(time, 5100, CATCH_AT - 50, CATCH_AT + 95) - .79 * pulse(time, CATCH_AT, CATCH_AT + 115, 6030) + .66 * offer,
    rise,
    swing: Math.sin(time / 119) * (.11 + .22 * rise + .12 * land) + .19 * shake + .34 * toss + .2 * present,
    gaze: ramp(time, 2080, 2300) * (1 - ramp(time, 5040, 5350)) + pulse(time, 8310, 8570, 9140),
    blink,
    smile: bow > 0 || time > BOW_END
  }
}

function footAt(time, foot, rise, performing) {
  if (!performing) return { x: 0, y: 0, turn: 0 }
  if (time >= 3900 && time < 4550) {
    const step = foot.second ? ramp(time, 4270, 4550) : ramp(time, 3900, 4270)
    const lift = Math.sin(Math.PI * step)
    return {
      x: 18 * step - retreatAt(time),
      y: 3 * Math.abs(Math.sin(Math.PI * retreatAt(time) / 9)) - 8 * lift,
      turn: .2 * lift
    }
  }
  if (time >= 4550) {
    const gather = ramp(time, 4550, 5050)
    const settle = ramp(time, 5980, 6390)
    if (foot.front) {
      const press = foot.second ? ramp(time, 4550, 4910) : ramp(time, 4660, 5050)
      const fold = ramp(time, foot.second ? 5050 : 5100, 5390) *
        (1 - ramp(time, 5720, foot.second ? FRONT_LAND_AT : LAND_AT))
      return {
        x: 34 * (gather - press) + (foot.second ? 0 : 9) * rise + 8 * (settle - ramp(time, 5740, 5980)),
        y: -5 * Math.sin(Math.PI * press) - (foot.second ? 59 : 52) * fold,
        turn: -.32 * fold
      }
    }
    const step = foot.second ? ramp(time, 4550, 4920) : ramp(time, 4700, 5050)
    const reset = foot.second ? ramp(time, 6080, 6240) : ramp(time, 6240, 6390)
    return {
      x: 34 * gather - 51 * step + 8 * settle + 9 * reset,
      y: -8 * Math.sin(Math.PI * step) - 4 * Math.sin(Math.PI * reset),
      turn: .19 * Math.sin(Math.PI * step)
    }
  }
  const phase = (time + foot.offset) % 550
  const cycleStart = time - phase
  const walk = 1 - ramp(time, 1690, WIDE_UNTIL)
  const swing = ramp(phase, 320, 550)
  // 支撑期以地面坐标为准，身体向前时脚掌保持原地。
  const planted = entranceAt(cycleStart) - 7
  const next = entranceAt(cycleStart + 550) - 7
  const stride = planted + (next - planted) * swing - entranceAt(time)
  return {
    x: walk * stride,
    y: -walkBob(time) - 8 * walk * Math.sin(swing * Math.PI),
    turn: -.17 * Math.sin(swing * Math.PI) * walk
  }
}

function polygon(ctx, points, color) {
  ctx.fillStyle = color
  ctx.beginPath()
  ctx.moveTo(points[0][0], points[0][1])
  points.slice(1).forEach(([x, y]) => ctx.lineTo(x, y))
  ctx.closePath()
  ctx.fill()
}

function mouth(pose) {
  const dx = MOUTH_X - HEAD_PIVOT_X
  const dy = MOUTH_Y - HEAD_PIVOT_Y
  return {
    x: pose.x + pose.headX + HEAD_PIVOT_X + dx * Math.cos(pose.turn) - dy * Math.sin(pose.turn),
    y: pose.y + pose.headY + HEAD_PIVOT_Y + dx * Math.sin(pose.turn) + dy * Math.cos(pose.turn)
  }
}

const hangingGreens = mouth(poseAt(CATCH_AT, true))
const offerPose = poseAt(SET_GREENS_AT, true)
const offeredGreens = mouth(offerPose)
const tray = { x: 40, y: 171 }

function greens(ctx, props, x, y, angle) {
  ctx.save()
  ctx.translate(x, y)
  ctx.rotate(angle)
  ctx.drawImage(props, 0, 0, 60, 70, -22, -23, 26, 30)
  ctx.restore()
}

function ribbon(ctx, art, x, y, angle, index, age = Infinity, scale = 1) {
  const tying = 1 - ramp(age, 0, 850)
  const settle = age < 850 ? Math.sin(age / 72) * tying * .61 : 0
  const size = (.89 + .46 * tying) * scale
  festival.sprite(ctx, art, 'knot' + index, x, y + 4 - 19 * tying, size, angle + settle)
  if (age < 850) {
    for (let i = 0; i < 9; i++) {
      const direction = i * Math.PI * 2 / 9
      ctx.fillStyle = i % 2 ? '#ffcf58' : '#fffec6'
      ctx.fillRect(x + Math.cos(direction) * (28 - 22 * tying), y + Math.sin(direction) * (28 - 22 * tying), 2 * tying, 3 * tying)
    }
  }
}

// 以原画中的关节为轴。街景是两倍图，石桥远景是一倍图。
function detail(ctx, art, sx, sy, width, height, x, y, pivotX, pivotY, angle, scale = .5) {
  ctx.save()
  ctx.translate(x + pivotX * scale, y + pivotY * scale)
  ctx.rotate(angle)
  ctx.drawImage(art.details, sx, sy, width, height, -pivotX * scale, -pivotY * scale, width * scale, height * scale)
  ctx.restore()
}

function strikeAt(time, delay = 0, hand) {
  let strike = 0
  for (const [i, beat] of DRUM_BEATS.entries()) {
    if (hand !== undefined && i % 2 !== hand && beat !== CATCH_AT && beat !== LAND_AT && beat !== BOW_AT && beat !== SCROLL_AT) continue
    const age = time - beat - delay
    if (age > -135 && age < 170) strike = Math.max(strike, pulse(age, -135, 0, 170))
  }
  return strike
}

function drawStreet(ctx, art, time, withTray = true) {
  ctx.drawImage(art.street, 0, 0, WIDTH, HEIGHT)
  const beat = strikeAt(time)
  const echo = strikeAt(time, 66)
  const gong = pulse(time, 5290, CATCH_AT, 5930) + pulse(time, 7540, 7770, 8070) + pulse(time, 9270, BOW_AT, 9810) +
    pulse(time, 12260, SCROLL_AT, 12800) + pulse(time, 13300, BLESSING_AT, 13750)
  const cheer = pulse(time, CATCH_AT, 5850, 6340) + pulse(time, 6490, 6690, 7010) +
    pulse(time, 12400, 12780, 13250) + pulse(time, 13380, 13720, 14200)
  const elder = pulse(time, 5750, 6110, 6550) + pulse(time, 12610, 13100, 13620) + pulse(time, 13650, 14010, 14500)
  const watch = pulse(time, 2180, 2990, 3840) * .5 + pulse(time, 4960, 5450, 6120)
  const bow = pulse(time, 9180, 9620, 10180) + pulse(time, 15240, 15620, 16100)
  const breath = Math.sin(time / 530)
  detail(ctx, art, 0, 158, 44, 64, 3, 56.5, 21, 4, .083 * Math.sin(time / 488))
  detail(ctx, art, 46, 158, 46, 75, 201, 62.5, 23, 4, .072 * Math.sin(time / 610 + .6))
  // 家人先仰头追青，再跟着孩子笑，最后回礼。
  detail(ctx, art, 94, 158, 30, 36, 14.5, 79 + .32 * breath + bow + 1.4 * elder, 16, 31, -.16 * watch + .18 * bow + .05 * breath + .12 * elder)
  detail(ctx, art, 125, 158, 31, 43, 28 + .6 * watch, 69.5 + .8 * cheer + 1.2 * bow, 16, 37,
    -.22 * watch + .19 * bow + .12 * cheer - .03 * breath)
  // 先送槌，再压肩。两位锣钹手交错收腕，重音时一同合击。
  detail(ctx, art, 190, 158, 35, 26, 151.5, 102 + echo, 21, 23, .14 * echo - .11 * watch)
  detail(ctx, art, 227, 158, 39, 31, 159, 110, 5, 19, -.42 * gong + .18 * echo)
  detail(ctx, art, 268, 158, 29, 30, 191, 81 + beat, 15, 24, -.17 * beat + .08 * breath)
  detail(ctx, art, 299, 158, 38, 41, 194, 84, 6, 28, .31 * gong - .14 * echo)
  detail(ctx, art, 158, 158, 30, 47, 171 + beat, 87.5 + 1.6 * echo, 15, 41, .12 * beat - .07 * watch)
  for (const right of [false, true]) {
    const hand = Number(right)
    const hit = strikeAt(time, 0, hand)
    const rebound = strikeAt(time, 113, hand)
    ctx.save()
    // 上臂绕肩送出，鼓槌另绕手心挥落。槌尖落点在鼓皮内。
    ctx.translate((right ? 180 : 174) + beat, 101 + echo)
    const swing = (right ? .43 : 1.72) + .83 * hit - .13 * rebound
    ctx.rotate(swing)
    ctx.drawImage(art.props, right ? 43 : 0, 102, 42, 26, right ? -3 : -16, -8.6, 19, 11.8)
    ctx.translate(right ? 7.6 : -8.3, -6.4)
    ctx.rotate((right ? .58 : -.74) + 1.15 * hit - .24 * rebound)
    ctx.drawImage(art.props, right ? 53 : 14, 82, 17, 23, right ? -6.1 : -1.2, -11.5, 8.5, 11.5)
    ctx.restore()
  }
  if (withTray) ctx.drawImage(art.props, 70, 21, 80, 39, tray.x - 19, tray.y - 10, 38, 18)
  ctx.save()
  ctx.translate(132, 49)
  ctx.rotate(.05 * Math.sin(time / 490) + .06 * cheer)
  ctx.drawImage(art.details, 176, 0, 42, 74, -11, -1.5, 21, 37)
  ctx.restore()
  ctx.save()
  ctx.translate(39, 95)
  ctx.rotate(-.54 * cheer - .16 * pulse(time, 2620, 3070, 3550))
  ctx.drawImage(art.details, 226, 81, 38, 34, -2, -7.5, 19, 17)
  ctx.restore()
  const wave = pulse(time, 2500, 2890, 3320) + cheer + pulse(time, 9230, 9610, 10040)
  const childY = 95 - 4 * cheer + 1.4 * pulse(time, 5210, 5480, 5690) + .4 * breath
  detail(ctx, art, 274, 2, 48, 44, 18, childY, 23, 41, -.17 * watch + .1 * cheer)
  ctx.save()
  ctx.translate(30, childY + 13)
  ctx.rotate(-.60 * wave)
  ctx.drawImage(art.details, 170, 110, 48, 44, -12, -13, 24, 22)
  ctx.restore()
  // 鼓手敲下重拍，门边的小孩和家人笑得眯起眼睛。
  if (cheer > .47 || wave > .88) {
    ctx.fillStyle = '#e6ad7c'
    ctx.fillRect(25, childY + 5, 6, 2.4)
    ctx.fillStyle = '#4b271d'
    ctx.fillRect(25.5, childY + 5.5, 2, .8)
    ctx.fillRect(29, childY + 5.5, 2, .8)
  }
}

function drawPaper(ctx, time) {
  const age = time - (time >= SCROLL_AT ? SCROLL_AT : CATCH_AT)
  if (age < 0 || age > 2550) return
  for (let i = 0; i < 22; i += 1) {
    const progress = (age - i * 34) / 1800
    if (progress < 0 || progress > 1) continue
    const x = 12 + i * 53 % 202 + Math.sin(9 * progress + i) * 9
    const y = 12 + progress * 158
    ctx.fillStyle = i % 3 ? '#df4331' : '#ffcf6a'
    ctx.fillRect(Math.round(x), Math.round(y), Math.cos(progress * 17 + i) > 0 ? 3 : 1, 2)
  }
}

function drawCanal(ctx, art, time) {
  ctx.drawImage(art.lane, 0, 0, WIDTH, HEIGHT, 0, 0, WIDTH, HEIGHT)
  const beat = strikeAt(time)
  const echo = strikeAt(time, 74)
  const cheer = pulse(time, 140, 490, 890) + pulse(time, 1060, 1360, 1780)
  const travel = time / WIDE_UNTIL
  detail(ctx, art, 0, 237, 49, 39, 43 - 5 * travel, 132 + 2 * travel + .6 * Math.sin(time / 270), 26, 22,
    .033 * Math.sin(time / 345), 1)
  detail(ctx, art, 148, 237, 18, 26, 169 - travel * 2, 84 - 3 * travel + .55 * Math.sin(time / 58), 8, 20, .03 * Math.sin(time / 128), 1)
  detail(ctx, art, 169, 237, 18, 23, 43, 98 + .55 * Math.sin(time / 192), 9, 19, -.09 * cheer, 1)
  detail(ctx, art, 51, 237, 24, 36, 154, 125 - 2 * cheer, 11, 24, .12 * Math.sin(time / 155), 1)
  detail(ctx, art, 77, 237, 30, 27, 174, 140 + 2 * beat, 14, 24, -.14 * beat, 1)
  detail(ctx, art, 109, 237, 16, 15, 181, 143 + 2 * beat, 7, 12, .18 * echo, 1)
  detail(ctx, art, 127, 237, 19, 17, 169, 167, 3, 12, -.38 * echo, 1)
  detail(ctx, art, 189, 237, 15, 16, 201, 135 + echo, 8, 14, -.16 * echo, 1)
  detail(ctx, art, 206, 237, 19, 23, 205, 136, 4, 17, .33 * beat, 1)
  // 水光沿河道断续漂移，岸边的火星跟着孩子的手升起。
  for (let i = 0; i < 23; i++) {
    const y = 116 + i * 3
    const x = 98 - (y - 120) * .42 + i * 19 % 28 - 12
    ctx.fillStyle = i % 3 ? '#e9ad7288' : '#c6d6ca66'
    ctx.fillRect(Math.round(x + 3 * Math.sin(time / 234 + i)), y, 2 + i % 5, 1)
    const flicker = (time / 410 + i * .37) % 1
    ctx.fillStyle = i % 2 ? '#fff5af' : '#ffbf52'
    ctx.fillRect(Math.round((i % 2 ? 154 : 176) + flicker * 6 * Math.cos(i * 5)), Math.round(133 - 3 * cheer - 9 * flicker), 1, 1)
  }
  for (const [x, y, start] of [[104, 3, -410], [177, 2, 170], [197, 9, 1000]]) {
    const age = (time - start) / 1080
    if (age <= 0 || age >= 1) continue
    for (let i = 0; i < 16; i++) {
      const angle = Math.PI * i / 8
      const radius = (i % 2 ? 13 : 19) * Math.sqrt(age)
      ctx.fillStyle = age < .58 ? '#fff4bb' : '#f79d66'
      ctx.fillRect(Math.round(x + radius * Math.cos(angle)), Math.round(y + radius * Math.sin(angle) + 5 * age * age), 1, age < .65 ? 2 : 1)
    }
  }
}

// 每帧由同一条时间轴采样。回放、跳过、切后台后无需逐帧积分。
function tailAt(time, idle, patAge) {
  if (idle) {
    const t = (time + IDLE_PERIOD) % IDLE_PERIOD
    const flick = pulse(t, 2320, 2670, 3100) + pulse(t, 9880, 10080, 10440)
    const wash = pulse(t, 5990, 6600, 8140)
    return .19 * Math.sin(10 * Math.PI * t / IDLE_PERIOD) + .61 * flick - .24 * pulse(t, 2940, 3300, 3950) - .46 * pulse(t, 10600, 11550, 12750) +
      .33 * pulse(patAge, 0, 310, 980) + wash * (.25 + .19 * Math.sin((t - 6550) / 91))
  }
  if (time < 2070) {
    return .25 * Math.sin(time / 150) * (1 - ramp(time, 1650, 2070)) + .34 * pulse(time, 470, 820, 1240) -
      .22 * pulse(time, 730, 960, 1330)
  }
  if (time < 4550) return .31 * pulse(time, 2940, 3460, 4010) + .19 * Math.sin(Math.PI * retreatAt(time) / 9)
  if (time < TURN_AT) {
    const shake = pulse(time, 6350, 6540, 6720) - pulse(time, 6700, 6860, 7070)
    return -.39 * pulse(time, 4550, 4910, 5190) + .74 * pulse(time, TAKEOFF_AT, 5490, 6060) -
      .35 * pulse(time, FRONT_LAND_AT, LAND_AT + 75, 6520) + .35 * shake
  }
  if (time < BOW_END) {
    return -.28 * pulse(time, 7950, 8120, 8360) + .37 * pulse(time, 8210, 8380, 8560) +
      .22 * pulse(time, 8490, 8720, 9050) + .39 * pulse(time, 9120, BOW_AT, BOW_END)
  }
  if (time < BLESSING_AT) {
    return .29 * Math.sin((time - BOW_END) / 143) * (1 - ramp(time, 11500, 11840)) -
      .38 * pulse(time, 11820, 12260, 12560) + .59 * pulse(time, 12320, 12780, BLESSING_AT)
  }
  return .2 * Math.sin((time - BLESSING_AT) / 420) + .32 * pulse(patAge, 0, 260, 920)
}

function spineAt(pose, time, patAge = Infinity) {
  const t = pose.idle ? time % IDLE_PERIOD : time
  const load = pose.idle ? pulse(t, 1460, 1840, 2730) + ramp(t, 5840, 6350) * (1 - ramp(t, 7750, 8500)) :
    pulse(t, 2730, 3200, 3890) + pulse(t, TURN_AT, 8090, 8450)
  const stretch = pose.idle ? pulse(t, 10600, 11550, 12750) : 0
  const rub = pose.idle ? pulse(t, 6690, 6990, 7270) + pulse(t, 7290, 7530, 7890) : 0
  const bow = pose.idle ? 0 : pulse(t, 9170, BOW_AT + 80, BOW_END)
  const pitch = pose.headY + 45 * pose.rise
  const knead = pose.idle ? pose.knead : 0
  const shoulderX = pose.headX * .52 + 4 * load - 2.4 * rub - 2 * bow + 3 * knead
  const shoulderY = .52 * pitch + 2.7 * load + 2 * rub + 5 * bow + 1.7 * Math.abs(knead)
  const shift = pose.idle ? pulse(t, 1630, 2160, 3290) + pulse(t, 6080, 6820, 8560) :
    pulse(t, 3070, 3550, 4160) - pulse(t, 6340, 6600, 6800) + pulse(t, 6760, 6960, 7150)
  const hipX = .22 * pose.headX + 3.6 * shift + 2 * stretch - 2.4 * bow - 1.5 * knead
  const hipY = .18 * pitch + 2.2 * shift - 6.5 * stretch - 2 * bow + .55 * rub
  const tail = [0, 85, 170, 255].map(lag => tailAt(time - lag, pose.idle, patAge - lag))
  // 衣摆和胡须在躯干换向之后才收住，根部始终跟随肩胯。
  const flutter = 2.4 * (tail[0] - tail[2]) + 1.5 * pose.swing + pose.turn
  return { shoulderX, shoulderY, hipX, hipY, tail, flutter }
}

function sleeve(ctx, art, x, y, toX, toY, shadow) {
  const dx = toX - x
  const dy = toY - y
  ctx.save()
  ctx.translate(x, y)
  ctx.rotate(Math.atan2(-dx, dy))
  const width = shadow ? 17 : 19
  // 同一块绣纹保持固定像素密度，屈腿时多余部分收进袖口。
  const height = Math.min(28, Math.hypot(dx, dy) + 12)
  ctx.drawImage(art.parts, shadow ? 374 : 338, 255, 32, height * 1.25, -width / 2, -6, width, height)
  ctx.restore()
}

// 图集矩形、掌心到腕口的偏移。翻掌两帧另指定掌心相对画面的位置。
const PAW_SIDE = [338, 188, 40, 34, 6, -7]
const PAW_FAR = [381, 188, 40, 32, 5, -7]
const PAW_ROLL = [407, 257, 40, 32, 8, -5, -11, -12.5]
const PAW_PAD = [424, 188, 40, 31, 9, -3, -9, -10]
const PAW_FRONT = [464, 188, 39, 28, 1, -7]
const PAW_REAR = [370, 224, 34, 26, -2, -7]
const PAW_SHADE = [338, 224, 29, 24, 0, -6]

function leg(ctx, art, rootX, rootY, x, y, angle, paw, bend, flip = false, face) {
  const [sx, sy, w, h, offsetX, offsetY, left = -w / 3, top = 5.5 - h / 1.5] = paw
  const shadow = paw === PAW_SHADE
  const dx = flip ? -offsetX : offsetX
  const wristX = x + dx * Math.cos(angle) - offsetY * Math.sin(angle)
  const wristY = y + dx * Math.sin(angle) + offsetY * Math.cos(angle)
  // 保留已着地的掌心和贴脸位置。若超出臂展，让肩胛贴着狮被向腕口移近。
  const bone = paw === PAW_REAR || shadow ? 13.5 : 16
  const distance = Math.hypot(wristX - rootX, wristY - rootY)
  if (distance > 2 * bone) {
    const reach = 2 * bone / distance
    rootX = wristX + (rootX - wristX) * reach
    rootY = wristY + (rootY - wristY) * reach
  }
  const joint = lionJoint(rootX, rootY, wristX, wristY, bend, bone)
  const contact = (face && face.contact) || 0
  sleeve(ctx, art, rootX, rootY, joint.x, joint.y, shadow)
  if (contact > .24) drawHead(ctx, art, face)
  sleeve(ctx, art, joint.x, joint.y, wristX, wristY, shadow)
  ctx.save()
  ctx.translate(x, y)
  ctx.rotate(angle)
  if (flip) ctx.scale(-1, 1)
  ctx.drawImage(art.parts, sx, sy, w, h, left, top, w / 1.5, h / 1.5)
  ctx.restore()
  if (face && contact <= .24) drawHead(ctx, art, face)
}

// 接触影留在地面，抬掌时逐渐收窄消失。
function pawShadow(ctx, x, y, lift) {
  const contact = 1 - ramp(lift, 0, 8)
  if (!contact) return
  ctx.fillStyle = 'rgba(65,26,18,' + .26 * contact + ')'
  ctx.beginPath()
  ctx.ellipse(x, y + 2.5, 10 * contact, 2, 0, 0, Math.PI * 2)
  ctx.fill()
}

function hindLeg(ctx, art, hipX, hipY, foot, x, y, angle, groundY) {
  const far = foot.second
  pawShadow(ctx, x + foot.x, groundY + foot.y - 1, groundY - y)
  leg(ctx, art, hipX + (far ? 74 : 87), hipY + (far ? 88 : 91), x + foot.x, y + foot.y - 2,
    angle, far ? PAW_SHADE : PAW_REAR, far ? -4 : -5)
}

function drawTail(ctx, art, pose, x, y, turn) {
  const [root, middle, end, plume] = pose.spine.tail
  ctx.save()
  ctx.translate(x + 90, y + 82)
  ctx.rotate(turn)
  // 绝对角度逐节滞后，让尾梢在换向时仍沿原先的方向送出去。
  for (const [angle, length, collar] of [[1.05 + root * .57, 8, false], [.68 + middle * .9, 8, false], [.28 + end, 7, true]]) {
    ctx.save()
    ctx.rotate(angle)
    ctx.drawImage(art.parts, collar ? 465 : 442, 225, 18, 23, -5.5, -length - 4, 11, length + 8)
    ctx.restore()
    ctx.translate(Math.sin(angle) * length, -Math.cos(angle) * length)
  }
  ctx.rotate(.05 + plume + .4 * (plume - end))
  ctx.drawImage(art.parts, 410, 222, 24, 33, -7, -18, 16, 22)
  ctx.restore()
}

function drawBridge(ctx, art, pose, time, options) {
  ctx.save()
  // 桥栏和街景一起平移，保持瓦片落在固定的采样网格上。
  const pan = Math.round(11 * RENDER_SCALE * ramp(time, 0, WIDE_UNTIL)) / RENDER_SCALE
  ctx.translate(-11 + pan, -5)
  ctx.scale(1.05, 1.05)
  drawCanal(ctx, art, time)
  ctx.save()
  ctx.translate(39, 34)
  ctx.scale(.38, .38)
  // 狮头先回望，后脚蹬地迈向左侧。尾根跟紧后胯。
  const turn = ramp(time, 290, 970)
  const coil = pulse(time, 0, 184, 370)
  const sweep = pulse(time, 180, 540, 940)
  const settle = pulse(time, 690, 960, 1330)
  const y = pose.y + 7 * (1 - ramp(time, 0, 930)) + 11 * ramp(time, 1300, WIDE_UNTIL)
  const hip = pose.x + pose.spine.hipX + 60 + 31 * turn + 4 * pulse(time, 280, 610, 920) - 3 * settle
  const headX = pose.x + 4 + 4 * coil - 17 * sweep - 6 * settle - 4 * pulse(time, 1030, 1270, 1690)
  const headY = y + 5 * coil - 9 * sweep + 4 * settle + 2.5 * Math.sin(time / 89)
  const { head, rump, away } = BRIDGE_TURNS.find(frame => time < frame.until)
  const headTurn = .05 * Math.sin(time / 105) - .14 * coil + .14 * sweep - .11 * settle
  if (away) {
    // 回头探肩时胸襟仍连接下颌和前腿，随后藏到后胯后面。
    const shoulder = ramp(time, 210, 460)
    drawLayer(ctx, art.front, headX + 7 - 9 * shoulder, y - 5 - 6 * shoulder, 56, 94, .09 * sweep, 3)
    drawLayer(ctx, art.turns, headX, headY, 56, 75, headTurn, head)
  }
  for (const foot of BRIDGE_FEET) {
    const step = footAt(time, foot, 0, true)
    const stride = step.x * turn
    if (foot.front) {
      const footX = pose.x + (foot.second ? 20 : 48) + stride + 20 * (1 - turn)
      const rootX = pose.x + (foot.second ? 32 : 54) + 14 * (1 - turn)
      leg(ctx, art, rootX, y + 83 - 3 * sweep, footX, y + step.y + 111, step.turn, PAW_FRONT, 7)
    } else {
      hindLeg(ctx, art, hip - 86, y, foot, hip - 86 + stride, y + step.y, step.turn, y - walkBob(time))
    }
  }
  const tailX = hip - 87 - 9 * (1 - turn)
  const tailY = y + 6 * (1 - turn)
  const tailTurn = -.68 * (1 - turn)
  if (!away) drawTail(ctx, art, pose, tailX, tailY, tailTurn)
  if (rump != null) {
    ctx.save()
    ctx.translate(hip, y + 85)
    ctx.scale(1 - .09 * pulse(time, 225, 430, 780), 1 - .035 * coil + .03 * sweep)
    drawLayer(ctx, art.turns, -56, -82, 56, 82, -.13 * sweep + .04 * Math.sin(time / 115), rump)
    ctx.restore()
  } else {
    drawLayer(ctx, art.body, hip - 87, y + 2, 87, 88, .045 * Math.sin(time / 100), 0)
  }
  if (away) {
    drawTail(ctx, art, pose, tailX, tailY, tailTurn)
  } else {
    drawLayer(ctx, art.front, headX - 6, y - 3, 56, 94, .03 * Math.sin(time / 83), 3)
    drawLayer(ctx, art.turns, headX, headY, 56, 75, headTurn, head)
  }
  for (let i = 0; i < Math.min(options.count, 3); i += 1) {
    ribbon(ctx, art, hip - 12 + 12 * i, y + 83 + 6 * (i % 2), pose.swing, i, i === options.count - 1 ? options.ribbonAge : Infinity)
  }
  ctx.restore()
  ctx.drawImage(art.lane, 0, HEIGHT, WIDTH, HEIGHT, 0, 0, WIDTH, HEIGHT)
  ctx.restore()
}

function drawLayer(ctx, bitmap, x, y, pivotX, pivotY, turn, part, flutter = 0) {
  ctx.save()
  ctx.translate(x + pivotX, y + pivotY)
  ctx.rotate(turn)
  const sx = part % 3 * LAYER_WIDTH
  const sy = Math.floor(part / 3) * LAYER_HEIGHT
  if (Math.abs(flutter) < .08) {
    ctx.drawImage(bitmap, sx, sy, LAYER_WIDTH, LAYER_HEIGHT, -pivotX, -pivotY, ART_WIDTH, ART_HEIGHT)
  } else {
    // 按原画像素分段，越靠近绒边，横向形变量越大。
    const hem = part === 7 ? 114 : 126
    ctx.drawImage(bitmap, sx, sy, LAYER_WIDTH, hem, -pivotX, -pivotY, ART_WIDTH, hem / 1.5)
    for (let row = hem; row < LAYER_HEIGHT; row += 6) {
      const offset = flutter * ramp(row, hem - 6, hem + 36)
      ctx.drawImage(bitmap, sx, sy + row, LAYER_WIDTH, 6, -pivotX + offset, row / 1.5 - pivotY, ART_WIDTH, 4)
    }
  }
  ctx.restore()
}

// 先画视线，再盖上眼睑和长绒睫。第零列是睁眼，后六列逐步闭合。
function drawEyes(ctx, art, pose, front) {
  const gaze = Math.round(Math.min(1, pose.gaze) * 4)
  const closed = Math.round(pose.blink * 6)
  if (pose.lookDown && closed < 6) {
    ctx.drawImage(art.pounce, 4 * 192, 5 * 123, 132, 48, 10, 24, 88, 32)
  } else if (gaze && closed < 6) {
    ctx.drawImage(art.gaze, (gaze - 1) * 132, front ? 48 : 0, 132, 48, 10, 24, 88, 32)
  }
  const row = (front ? 2 : 0) + (pose.smile ? 1 : 0)
  ctx.drawImage(art.eyes, closed * 144, row * 66, 144, 66, 4, 12, 96, 44)
}

function drawFront(ctx, art, pose, time, count, ribbonAge) {
  // 头转正、身子斜留在后方，前后两对脚各自落地。
  const pivot = pose.turnProgress
  const lead = ramp(time, TURN_AT, 8320)
  const windup = pulse(time, TURN_AT, 7930, 8070)
  const sweep = pulse(time, 7950, 8120, 8360)
  const recover = pulse(time, 8210, 8380, 8560)
  const stepAcross = ramp(pivot, .09, .87)
  const pivotLift = Math.sin(Math.PI * stepAcross)
  const follow = ramp(pivot, .35, 1)
  const followLift = Math.sin(Math.PI * follow)
  const leftStep = ramp(time, FRONT_VIEW_AT, 8700)
  const rightStep = ramp(time, 8700, 9010)
  const leftStamp = pulse(time, BOW_END, 10140, 10300)
  const rightStamp = pulse(time, 10340, 10510, 10700)
  const leftLift = Math.sin(Math.PI * leftStep) + 1.6 * leftStamp
  const rightLift = Math.sin(Math.PI * rightStep) + 1.6 * rightStamp
  const greeting = pulse(time, 9120, BOW_AT, BOW_END)
  const shift = rightLift - leftLift
  const glance = pulse(time, 8420, 8680, 9010)
  const chestX = pose.x + pose.spine.shoulderX * pivot - 10 * pivot + 2 * leftStep + 2 * shift
  const chestY = pose.y + pose.spine.shoulderY * pivot + 1.5 * (leftStep + rightStep) + 2 * greeting
  let x = chestX + pose.headX - 3 * windup + 4 * sweep + 6 * glance - 2 * greeting
  let headY = chestY + 4 * windup - 6 * sweep + 2 * recover - 3 * glance + 11 * greeting - 3 * (leftLift + rightLift) + pose.headY
  const headTurn = pose.turn - .10 * windup + .11 * sweep - .065 * recover - .095 * glance + .075 * shift - .085 * greeting - .035 * rightStep
  const haunchX = pose.x + pose.spine.hipX + 11 * ramp(pivot, .23, 1) + 1.8 * shift
  const haunchY = pose.y + pose.spine.hipY - 6 * stepAcross - 1.5 * greeting + 2 * Math.abs(shift)
  const rearStep = ramp(pivot, .15, .71)

  ctx.fillStyle = 'rgba(33,24,22,' + (.38 - .09 * pivot) + ')'
  ctx.beginPath()
  ctx.ellipse(pose.x + 58 + 6 * pivot, 174 + 2 * leftStep, 51 - pivot, 7, -.09 * pivot, 0, Math.PI * 2)
  ctx.fill()
  ctx.fillStyle = 'rgba(33,24,22,' + .29 * stepAcross + ')'
  ctx.beginPath()
  ctx.ellipse(haunchX + 88, haunchY + 118, 22, 4, .04, 0, Math.PI * 2)
  ctx.fill()
  hindLeg(ctx, art, haunchX, haunchY, HIND_FEET[0], pose.x + 13 * rearStep,
    pose.y - 6 * rearStep - 5 * Math.sin(Math.PI * rearStep), -.1 * pivotLift, pose.y - 6 * rearStep)
  hindLeg(ctx, art, haunchX, haunchY, HIND_FEET[1], pose.x + 11 * follow,
    pose.y - 6 * follow - 4 * followLift, .08 * followLift, pose.y - 6 * follow)
  drawTail(ctx, art, pose, haunchX, haunchY, -.05 * shift - .08 * greeting)

  // 跨步时肩先内收，肘和腕在脚掌接触地面前回正。
  const settle = pose.settle || 0
  const kneelLeft = ramp(settle, 0, .55)
  const kneelRight = ramp(settle, .45, 1)
  const nearX = pose.x + 21 + 8 * follow + 4 * leftStep - 6 * leftStamp - 6 * kneelLeft
  const nearGround = pose.y + 110 + 5 * follow + 4 * leftStep
  const nearY = nearGround - 5 * followLift - 9 * leftLift - 4 * Math.sin(Math.PI * kneelLeft)
  const farX = pose.x + 45 + 20 * stepAcross + rightStep + 6 * rightStamp + 5 * kneelRight
  const farGround = pose.y + 108 + 8 * stepAcross + 3 * rightStep
  const farY = farGround - 6 * pivotLift - 9 * rightLift - 4 * Math.sin(Math.PI * kneelRight)
  pawShadow(ctx, farX, farGround, farGround - farY)
  pawShadow(ctx, nearX, nearGround, nearGround - nearY)
  const stamp = Math.max(leftStamp, rightStamp)
  const raised = stamp > .25
  if (!raised || !rightStamp) {
    leg(ctx, art, chestX + 51 + 13 * stepAcross, chestY + 83, farX, farY, .14 * pivotLift + .16 * rightLift,
      stepAcross < .5 ? PAW_FAR : PAW_FRONT, 8 - 15 * stepAcross, stepAcross >= .5)
  }
  drawLayer(ctx, art.body, haunchX, haunchY, 88, 87, -.05 * shift - .08 * greeting, 0, pose.spine.flutter)
  if (!raised || !leftStamp) {
    leg(ctx, art, chestX + 32 + 8 * follow, chestY + 83, nearX, nearY, -.15 * followLift - .18 * leftLift,
      follow < .5 ? PAW_SIDE : PAW_FRONT, 5 + 3 * follow)
  }
  // 胸襟从下颌后展开，回望时随肩膀朝右收拢。
  const tuck = 1 - stepAcross
  ctx.save()
  ctx.translate(chestX + 56 - 12 * tuck + 5 * glance, chestY + 89 - 34 * tuck)
  ctx.scale(1 - .32 * tuck - .15 * glance, 1 - .6 * tuck)
  drawLayer(ctx, art.front, -56, -94, 56, 94, .05 * shift, 3, pose.spine.flutter)
  ctx.restore()
  // 踩鼓时前爪越过胸前的绒边，掌底朝前，落地前把脚腕转回。
  if (raised) {
    const right = rightStamp > 0
    const palm = stamp < .33 ? PAW_FRONT : stamp < .69 ? PAW_ROLL : PAW_PAD
    const angle = (right ? 1 : -1) * stamp * 1.18
    leg(ctx, art, chestX + (right ? 64 : 40), chestY + 83, right ? farX : nearX, right ? farY : nearY,
      angle, palm, right ? -7 : 8, right)
  }
  for (let index = 0; index < Math.min(count, 3); index += 1) {
    const knotX = haunchX + 81 + index * 9 - 3 * stepAcross
    const knotY = haunchY + 84 + 6 * index - (index === 1 ? 0 : 8) * stepAcross
    ribbon(ctx, art, knotX, knotY, pose.swing + .10 * (shift + index * (1 - stepAcross)), index, index === Math.min(count, 3) - 1 ? ribbonAge : Infinity)
  }
  if (lead < .055) {
    drawHead(ctx, art, { ...pose, x: x - pose.headX, y: headY - pose.headY, turn: headTurn })
    return
  }
  if (lead < .945 || glance > .065) {
    // 鼻尖在两格间继续走弧线，正脸是往返共用的中间姿势。
    const right = glance > .065
    const angle = (right ? 1 - glance : lead) * 8
    const frame = Math.round(angle)
    const drift = 1.8 * (angle - frame)
    ctx.save()
    ctx.translate(x + 56, headY + HEAD_PIVOT_Y)
    ctx.rotate(headTurn)
    if (right) ctx.scale(-1, 1)
    drawLayer(ctx, art.turns, -56 + drift, -HEAD_PIVOT_Y, 56, HEAD_PIVOT_Y, 0, FACE_TURNS[frame])
    ctx.restore()
  } else {
    const beardSwing = .14 * pulse(time, 9250, 9570, 9850) - .10 * pulse(time, 9720, 9940, 10280)
    const grip = ramp(time, 11900, 12270) * (1 - ramp(time, 16600, 17180))
    const chin = (pose.frontJaw || 0) - 7.7 * pulse(time, 9210, BOW_AT, 9860) + .7 * pose.swing - 5.7 * grip + 2 * Math.abs(shift)
    const lip = 72 + chin * .55 - HEAD_PIVOT_Y
    const mouthX = 56 - Math.sin(headTurn) * lip
    const mouthY = HEAD_PIVOT_Y + Math.cos(headTurn) * lip
    if (pose.gripPoint) {
      const target = pose.gripPoint
      x += (target.x - x - mouthX) * target.weight
      headY += (target.y - headY - mouthY) * target.weight
    }
    drawLayer(ctx, art.front, x, headY + chin * .96, 56, 78, headTurn + beardSwing + pose.swing * .18, 7, 1.8 * pose.spine.flutter)
    ctx.save()
    ctx.translate(x + 56, headY + HEAD_PIVOT_Y)
    ctx.rotate(headTurn)
    ctx.translate(-56, -HEAD_PIVOT_Y)
    polygon(ctx, [[37, 64], [72, 64], [72, 71 + chin * .5], [56, 77 + chin], [37, 72 + chin * .5]], '#56222a')
    drawLayer(ctx, art.front, 0, chin, 0, 0, 0, 1)
    // 正面绒球绕帽顶回摆，绒球下缘与额头重叠两行。
    ctx.drawImage(art.front, 0, 16, LAYER_WIDTH, LAYER_HEIGHT - 16, 0, 16 / 1.5, ART_WIDTH, ART_HEIGHT - 16 / 1.5)
    ctx.save()
    ctx.translate(56, 11)
    ctx.rotate(-.17 * pose.spine.flutter + .14 * pose.swing)
    ctx.drawImage(art.front, 65, 0, 38, 18, -19 / 1.5, -11, 38 / 1.5, 12)
    ctx.restore()
    drawEyes(ctx, art, pose, true)
    ctx.restore()
    if (grip) drawScroll(ctx, art.scroll, pose.day, time, x + mouthX, headY + mouthY, headTurn)
    return { x: x + mouthX, y: headY + mouthY }
  }
}

// 挂绳从齿间落下，卷轴向两边滚开。卷面按宽度裁切，金字保持原比例。
function drawScroll(ctx, scroll, day, time, x, y, turn) {
  const drop = ramp(time, 12240, 12600) * (1 - ramp(time, 16840, 17180))
  if (!drop) return
  const open = ramp(time, 12600, BLESSING_AT) * (1 - ramp(time, 16400, 16920))
  const half = Math.round(116 * open)
  const sway = .08 * pulse(time, 12420, 12750, 13080) - .05 * pulse(time, 13010, 13280, 13680)
  ctx.save()
  ctx.translate(x, y)
  ctx.rotate(.35 * turn + sway)
  ctx.scale(.89 * drop, .89 * drop)
  const tie = 2 + 15 * open
  const top = 7 + 5 * open
  for (const side of [-1, 1]) {
    polygon(ctx, [[-1, 0], [1, 0], [side * tie + 1, top + 4], [side * tie - 1, top + 4]], '#78231b')
    polygon(ctx, [[-.45, 0], [.45, 0], [side * tie + .45, top + 4], [side * tie - .45, top + 4]], '#ffbb43')
  }
  if (half) ctx.drawImage(scroll, 116 - half, 84 * day, 2 * half, 68, -half / 2, top, half, 34)
  for (const side of [-1, 1]) ctx.drawImage(scroll, 232, 0, 15, 84, side * (half / 2 + 2.8) - 3.75, top, 7.5, 42)
  ctx.restore()
}

function drawHead(ctx, art, pose) {
  const x = pose.x + pose.headX
  const y = pose.y + pose.headY
  ctx.save()
  ctx.translate(x + HEAD_PIVOT_X, y + HEAD_PIVOT_Y)
  ctx.rotate(pose.turn)
  ctx.translate(-HEAD_PIVOT_X, -HEAD_PIVOT_Y)
  // 耳根、绒球和下巴各绕自己的挂点转，狮须滞后半拍。
  ctx.save()
  ctx.translate(28, 23)
  ctx.rotate(pose.ear)
  ctx.drawImage(art.details, 18, 8, 41, 34, -16, -18, 28, 24)
  ctx.restore()
  ctx.save()
  ctx.translate(75, 31)
  ctx.rotate(-pose.ear)
  ctx.drawImage(art.details, 97, 14, 42, 50, -11, -22, 29, 34)
  ctx.restore()
  ctx.save()
  ctx.translate(50, 14)
  ctx.rotate(-.13 * pose.spine.flutter + .2 * pose.swing)
  ctx.drawImage(art.details, 52, 0, 30, 24, -16, -14, 21, 17)
  ctx.restore()
  ctx.save()
  // 下齿和舌头随下颌一起抬进上颚后面，狮须从颌底跟随。
  const chin = pose.jaw < 0 ? pose.jaw * 10 : pose.jaw * 4
  ctx.translate(45, 82 + .95 * chin)
  ctx.rotate(pose.swing * .28 + pose.jaw * .07 + .035 * pose.spine.flutter)
  ctx.scale(1 + .04 * Math.abs(pose.spine.flutter), 1 - .075 * pose.spine.flutter)
  ctx.drawImage(art.details, 38, 112, 68, 36, -20, -8, 46, 25)
  ctx.restore()
  polygon(ctx, [[21, 63], [57, 63], [59, 73 + chin * .35], [43, 77 + chin], [23, 72 + chin * .64]], '#56222a')
  drawLayer(ctx, art.parts, 0, chin, 42, 71, -.04 * pose.jaw, 4)
  ctx.drawImage(art.head, 0, 0, ART_WIDTH, ART_HEIGHT)
  drawEyes(ctx, art, pose, false)
  ctx.restore()
}

// 常驻的三个结沿狮被分开，最外侧略小；换回活动腿时仍沿用这组三个挂点。
function parlorRibbons(ctx, art, pose, x, y, count, age) {
  const n = Math.min(3, count)
  for (let i = 0; i < n; i++) {
    ribbon(ctx, art, x + 67 + i * 16, y + 81 + (i === 1 ? -5 : 3), pose.swing + i * .1,
      i, i === n - 1 ? age : Infinity, i === 2 ? .64 : .72)
  }
}

function drawLion(ctx, art, pose, time, count, ribbonAge) {
  const rise = pose.rise
  ctx.fillStyle = pose.idle ? 'rgba(184,111,35,.25)' : 'rgba(33,24,22,.38)'
  ctx.beginPath()
  ctx.ellipse(pose.x + 58 + 8 * rise, pose.idle ? 170 : 174, 51 - 16 * rise, pose.idle ? 10 : 7, 0, 0, Math.PI * 2)
  ctx.fill()

  if (pose.pounce) {
    const { frame, hipX, hipY } = pose.pounce
    const x = pose.x + hipX
    const y = pose.y + hipY
    drawTail(ctx, art, pose, x, y, pose.back)
    ctx.drawImage(art.pounce, frame % 6 * 192, Math.floor(frame / 6) * 123, 192, 123,
      pose.x - 12, pose.y + 44, 128, 82)
    parlorRibbons(ctx, art, pose, x, y, count, ribbonAge)
    drawHead(ctx, art, pose)
    return
  }
  const spine = pose.spine
  const footPosition = foot => {
    if (!pose.stride) return footAt(time, foot, rise, !pose.idle)
    const phase = 2 * Math.abs(pose.stride) / pose.stepLength
    const step = ramp(phase, foot.second ? 1 : 0, foot.second ? 2 : 1)
    const lift = Math.sin(Math.PI * step)
    return { x: Math.sign(pose.stride) * pose.stepLength * step - pose.stride, y: -8 * lift, turn: .18 * lift }
  }
  const paw = footPosition(FOREPAW)
  const step = footPosition(FAR_PAW)
  if (pose.idle) {
    paw.y = -6 * Math.max(0, pose.knead)
    step.y = 6 * Math.min(0, pose.knead)
  }
  const shoulderX = pose.x + spine.shoulderX
  const shoulderY = pose.y + 83 + spine.shoulderY - 42 * rise
  // 收爪后肩膀带着双腕探向青菜，前爪落地时解除牵引。
  const reach = rise * spine.shoulderX
  const lift = rise * spine.shoulderY
  const farX = pose.x + step.x + 45 + .68 * reach
  const farY = pose.y + step.y + 108 + lift
  const pawX = pose.x + paw.x + pose.pawX + reach
  const pawY = pose.y + paw.y + pose.pawY + lift
  const palm = pose.probe < .37 ? PAW_SIDE : pose.probe < .7 ? PAW_ROLL : PAW_PAD
  const rub = pose.contact || 0
  const armX = shoulderX + 32 - 5 * pose.probe - 3 * rub
  const armY = shoulderY - 7 * rub + 4 * pose.probe
  const pawTurn = paw.turn + pose.pawTurn
  const hind = footPosition(HIND_FEET[1])
  const farHind = footPosition(HIND_FEET[0])
  const hipX = pose.x + spine.hipX + (time >= 4550 && time < 6390 ? (hind.x + farHind.x) / 2 : 0)
  const hipY = pose.y + spine.hipY
  const groundY = pose.idle ? pose.y : 55
  for (const foot of HIND_FEET) {
    const rear = foot.second ? farHind : hind
    hindLeg(ctx, art, hipX, hipY, foot, pose.x + rear.x, pose.y + rear.y, rear.turn, groundY)
  }
  pawShadow(ctx, farX, groundY + 108, groundY + 108 - farY)
  pawShadow(ctx, pawX, groundY + 110, groundY + 110 - pawY)
  if (!rise) leg(ctx, art, shoulderX + 51, shoulderY, farX, farY, step.turn, PAW_FAR, 8)
  const gather = pose.idle ? 0 : ramp(time, 4550, 5050) * (1 - ramp(time, 5980, 6390))
  drawTail(ctx, art, pose, hipX, hipY - 5 * rise, .3 * rise + pose.back)
  // 肩端随狮头起伏，胯端受后腿约束，背上的绳结和狮被共享同一变换。
  ctx.save()
  ctx.translate(hipX + 87, hipY + 102)
  const length = 1 + .045 * Math.tanh((spine.hipX - spine.shoulderX) / 6) - .08 * gather
  // 横披向髋部内收，叠进竖披下摆，保留整圈绒边。
  ctx.scale(length * (1 - .62 * rise), 1 - .15 * rise)
  const tilt = pose.back * .56 + (spine.hipY - spine.shoulderY) / 67
  drawLayer(ctx, art.body, -87, -102, 88, 87, tilt, pose.coat, spine.flutter)
  ctx.restore()
  if (rise > 0) {
    const lean = -.13 * rise + pose.turn * .48
    ctx.save()
    ctx.translate(pose.x + 59 + spine.hipX, hipY + 102)
    ctx.beginPath()
    ctx.rect(-60, -78 * rise, 120, 78 * rise + 2)
    ctx.clip()
    drawLayer(ctx, art.front, -56, -102, 56, 102, lean, 2, 2.2 * spine.flutter)
    ctx.restore()
    ctx.save()
    ctx.translate(shoulderX + 56 - 5 * rise, shoulderY + 9 - 3 * rise)
    ctx.scale(.87 + .13 * rise, .82 + .18 * rise)
    drawLayer(ctx, art.front, -56, -92, 56, 92, .08 * rise, 3, spine.flutter)
    ctx.restore()
    leg(ctx, art, shoulderX + 57, shoulderY, farX, farY, step.turn, PAW_FAR, 7)
  }
  if (pose.idle) parlorRibbons(ctx, art, pose, hipX, hipY, count, ribbonAge)
  else for (let index = 0; index < Math.min(count, 3); index += 1) {
    const dx = index * 9 - 7
    const dy = index * 6 - 3
    const x = hipX + 88 + (dx * Math.cos(tilt) - dy * Math.sin(tilt)) * length
    const y = hipY + 87 + dx * Math.sin(tilt) + dy * Math.cos(tilt)
    ribbon(ctx, art, x + (pose.x + 64 + index * 3 - x) * rise, y + (pose.y + 67 + index * 9 - y) * rise,
      pose.swing + index * .10 + tilt * .5, index, index === Math.min(count, 3) - 1 ? ribbonAge : Infinity)
  }
  // 爪心贴上脸颊后才越过狮须，腕口和肘始终相连。
  leg(ctx, art, armX, armY, pawX, pawY, pawTurn, palm, 5 + 9 * rub, false, pose)
}

function drawParlor(ctx, art, pose, time, options) {
  ctx.drawImage(art.parlor, 0, 0, 448, 382, 0, 0, WIDTH, HEIGHT)
  // 扑空没有碰撞冲量，球按自己的摆期通过爪前。
  const t = time % IDLE_PERIOD
  const phase = 2 * Math.PI * t / IDLE_PERIOD
  detail(ctx, art, 0, 279, 74, 28, 161.5 + 8 * Math.sin(phase), 39, 0, 0, 0)
  detail(ctx, art, 77, 279, 68, 31, 17.5 + 5 * Math.sin(phase + 2), 116, 0, 0, 0)
  detail(ctx, art, 148, 279, 65, 32, 176 + 6 * Math.cos(phase), 133, 0, 0, 0)
  const paper = [[42, 17], [176, 61], [17, 100], [193, 108], [54, 147], [155, 159]]
  paper.forEach(([x, y], i) => {
    const drift = 2 * phase + i * 1.7
    detail(ctx, art, 218 + i * 19, 279, 18, 19, x + 3 * Math.sin(drift), y + 5 * Math.cos(drift), 9, 9, .6 * Math.sin(2 * drift))
  })
  const sway = .056 * Math.cos(6 * phase - 1.04)
  ctx.save()
  ctx.translate(25, 8)
  ctx.rotate(sway)
  ctx.fillStyle = '#ac4622'
  ctx.fillRect(-.65, 0, 1.3, 64)
  ctx.drawImage(art.parlor, 3, 385, 45, 78, -11.25, 61, 22.5, 39)
  ctx.restore()
  ctx.save()
  ctx.translate(112, 171)
  ctx.scale(1.25, 1.25)
  ctx.translate(-112, -175)
  drawLion(ctx, art, pose, time, options.count, options.ribbonAge)
  ctx.restore()
}

// 年俗段用相同骨架表演。肩、胯、绒尾仍从头部姿势和承重脚推算。
function drawGuestLion(ctx, art, t, day, options, motion) {
  const { lean = 0, bow = 0, tilt = 0, lift = 0, gaze = 0, stride = 0, blink = 0, smile = false } = motion
  const pat = pulse(options.patAge ?? Infinity, 0, 260, 920)
  const breath = Math.sin(t / 388 + day)
  const pose = poseAt(2600, true)
  pose.x = (motion.x ?? 96) + stride
  pose.stride = stride
  pose.stepLength = motion.stepLength || 20
  pose.headX = lean - 4 * bow + 1.5 * breath
  pose.headY = (motion.drop || 0) - 5 * pat + 18 * bow - 11 * tilt - 3 * lift + 2 * breath
  pose.turn = .17 * pat + tilt - .2 * bow + .029 * breath
  pose.back = -.13 * bow + .05 * lift
  pose.ear = (motion.ear || 0) + .12 * Math.sin(t / 194) + .19 * tilt
  pose.probe = lift
  pose.pawX = 21 - 17 * lift
  pose.pawY = 110 - 28 * lift
  pose.pawTurn = .36 * lift
  pose.swing = .19 * Math.sin(t / 198) + .32 * tilt
  pose.gaze = gaze
  pose.jaw = (motion.jaw || 0) - .19 - .5 * bow + .16 * breath + .12 * smile
  pose.blink = Math.max(pat, blink, ramp(bow, .75, 1), blinkAt((t + day * 121) % 3030, 1330, 81))
  pose.smile = smile || bow > .6
  pose.spine = spineAt(pose, 2650 + 725 * lift)
  pose.spine.tail = [0, 85, 170, 255].map(lag => .27 * Math.sin((t - lag) / 305) + .36 * tilt - .23 * bow)
  pose.spine.flutter += pose.spine.tail[0] - pose.spine.tail[3]
  if (motion.front) {
    pose.turnProgress = 1
    pose.frontJaw = motion.jaw
    pose.gripPoint = motion.gripPoint
    pose.settle = motion.settle || 0
    pose.spine.shoulderY += 6 * pose.settle
    return drawFront(ctx, art, pose, motion.front, options.count, options.ribbonAge)
  }
  // 读到“牛尾巴”时先收爪，回望自己的尾梢，再转回谜笺。
  const actionTime = options.cover ? portraits[day] : t
  const glanceBack = !options.cover && day === 15 && t >= 3340 && t < 5820
  const faceGuest = day === 2 || day === 7 || day === 12 || day === 15
  if (glanceBack || (faceGuest && actionTime >= 11800)) {
    const glance = glanceBack ? ramp(t, 3340, 4310) * (1 - ramp(t, 4810, 5820)) : ramp(actionTime, 11800, 13200)
    const turnTime = TURN_AT + ((glanceBack ? 8680 : 9010) - TURN_AT) * glance
    pose.turnProgress = ramp(turnTime, TURN_AT, FRONT_VIEW_AT)
    pose.turn *= 1 - .78 * glance
    pose.headX -= 4 * glance
    pose.headY -= 3 * glance
    drawFront(ctx, art, pose, turnTime, options.count, options.ribbonAge)
    return
  }
  drawLion(ctx, art, pose, 2600, options.count, options.ribbonAge)
  return mouth(pose)
}

function render(ctx, art, time, options) {
  const performing = options.playing || options.finished
  const day = festival.days[options.day] ? options.day : 1
  const age = options.finished ? durationFor(day) : time
  const clock = options.finished ? age + time : time
  if (day === 0 && (performing || options.cover)) {
    drawEve(ctx, art, clock / 1000, options, motion => drawGuestLion(ctx, art, clock, day, options, motion))
    return
  }
  // 收卡时人物停留在当日的代表动作，眨眼、狮尾和轻拍使用实时钟。初一保留拨绣球的常驻动作。
  const daily = performing && day !== 1
  const shot = shotAt(age, performing)
  const { patAge = Infinity } = options
  // 初一采青、初五开市衔卷。其他场在原地把当日的动作做完，挂带时仍留在同一镜头。
  if ((options.cover && day !== 1) || (daily && (day !== 5 || age < 10600))) {
    const instant = options.cover ? portraits[day] + 175 * Math.sin(time / 950) : clock
    festival.stage(ctx, art, day, instant / 1000,
      motion => drawGuestLion(ctx, art, clock, day, options, motion),
      () => drawStreet(ctx, art, clock, false))
    return
  }
  const greeting = daily && age < 11820
  const poseTime = greeting ? TURN_AT + (BOW_END - TURN_AT) * (age - 10600) / 1220 : age
  const pose = poseAt(poseTime, performing, patAge)
  pose.day = day
  if (performing && age >= BLESSING_AT) {
    // 挂带页的时钟从零开始，延续送福时的呼吸和尾摆。
    const rest = clock - BLESSING_AT
    const pat = pulse(patAge, 0, 260, 920)
    pose.turn += .022 * Math.sin(rest / 830) + .16 * pat
    pose.headY += 1.4 * Math.sin(rest / 460) - 4 * pat
    pose.swing += .08 * Math.sin(rest / 365) + .16 * pat
    if (options.finished) {
      pose.blink = Math.max(blinkAt(time % 4380, 3690, 92, 118, 212), blinkAt(patAge, 35, 425, 134, 255))
      pose.smile = patAge < 920
    }
  }
  pose.spine = spineAt(pose, greeting ? poseTime : clock, patAge)
  if (shot === 'parlor') {
    drawParlor(ctx, art, pose, time, options)
    return
  }
  if (shot === 'canal') {
    drawBridge(ctx, art, pose, age, options)
    return
  }

  // 瓦片和窗格固定在同一组采样点上，狮子迈向观众时只推进角色。
  drawStreet(ctx, art, clock, !daily)
  if (!daily || age >= SCROLL_AT) drawPaper(ctx, age)
  const target = hangingGreens
  const caught = age >= CATCH_AT
  // 青菜落盘后放回街景层，卷轴从它前方展开。
  if (!daily && age >= GREENS_REST_AT) greens(ctx, art.props, tray.x + 9, tray.y, -.25)
  if (shot === 'door' && age < CATCH_AT + 330) {
    const release = ramp(age, CATCH_AT, CATCH_AT + 330)
    const length = (target.y - 32) * (1 - release)
    ctx.fillStyle = '#7d3022'
    ctx.fillRect(Math.round(target.x - 15), 24, 2, Math.round(length))
    ctx.fillStyle = '#ffc55e'
    ctx.fillRect(Math.round(target.x - 15), 24, 1, Math.round(length))
  }

  ctx.save()
  const zoom = 1 + .27 * ramp(poseTime, TURN_AT, 9080)
  ctx.translate(112, 181)
  ctx.scale(zoom, zoom)
  ctx.translate(-112, -181)
  if (age >= TURN_AT) {
    drawFront(ctx, art, pose, poseTime, options.count, options.ribbonAge)
  } else {
    drawLion(ctx, art, pose, age, options.count, options.ribbonAge)
  }
  ctx.restore()
  if (!caught && shot === 'door') {
    greens(ctx, art.props, target.x, target.y, -.1 + Math.sin(time / 310) * .10)
  }
  if (caught && age < GREENS_REST_AT) {
    if (age < SET_GREENS_AT) {
      const grabbed = mouth(pose)
      greens(ctx, art.props, grabbed.x, grabbed.y, -.10 - ramp(age, CATCH_AT, CATCH_AT + 240) + pose.turn * .3)
    } else {
      const setDown = ramp(age, SET_GREENS_AT, GREENS_REST_AT)
      const greenX = offeredGreens.x + (tray.x + 9 - offeredGreens.x) * setDown
      const greenY = offeredGreens.y + (tray.y - offeredGreens.y) * setDown - 8 * Math.sin(Math.PI * setDown)
      const angle = -1.10 + offerPose.turn * .3
      greens(ctx, art.props, greenX, greenY, angle + (-.25 - angle) * setDown)
    }
  }
  if (age > 12300 && age < DURATION) {
    ctx.fillStyle = 'rgba(255,179,66,' + .075 * pulse(age, 12300, BLESSING_AT, DURATION) + ')'
    ctx.fillRect(0, 0, WIDTH, HEIGHT)
  }
}

// 年画保留当日最有辨识度的瞬间，和演出共用图层与挂带。
const portraits = [24650, 5550, 7920, 14380, 7350, 8200, 4700, 14400, 14700, 8520, 14700, 5740, 15200, 10300, 14500, 5950]

function drawPostcard(canvas, art, card) {
  const show = festival.days[card.day]
  const ctx = canvas.getContext('2d')
  const font = 'STKaiti, KaiTi, SimSun, serif'
  const size = 46
  ctx.font = `${size}px ${font}`
  const lines = []
  // 手写祝福允许换行。按实测字宽排版，并给句末标点留一格。
  for (const paragraph of card.blessing.split(/\r?\n/)) {
    let line = ''
    for (const char of paragraph) {
      const width = ctx.measureText(line + char).width
      if (width > 846 || (width > 792 && !'，。！？、；：」”'.includes(char))) {
        lines.push(line)
        line = ''
      }
      line += char
    }
    if (line.trim()) lines.push(line)
  }
  canvas.width = 968
  canvas.height = 1172 + 65 * lines.length
  const bottom = canvas.height
  function rect(x, y, w, h, color) {
    ctx.fillStyle = color
    ctx.fillRect(x, y, w, h)
  }
  function text(str, x, y, style, align = 'left', color = '#79291e') {
    ctx.font = `${style} ${font}`
    ctx.fillStyle = color
    ctx.textAlign = align
    ctx.fillText(str, x, y)
  }
  rect(0, 0, 968, bottom, '#8c241d')
  rect(11, 11, 946, bottom - 22, '#e7af60')
  rect(15, 15, 938, bottom - 30, '#fff0ce')
  text(show.motto, 48, 91, 'bold 65px')
  text('二〇二七  ·  ' + show.title.split(' · ')[0], 918, 84, '34px', 'right')
  rect(33, 119, 902, 770, '#b57735')
  ctx.save()
  ctx.translate(36, 122)
  ctx.scale(4, 4)
  ctx.beginPath()
  ctx.rect(0, 0, WIDTH, HEIGHT)
  ctx.clip()
  ctx.imageSmoothingEnabled = false
  render(ctx, art, portraits[card.day], { day: card.day, playing: true, count: card.ribbons.length, recipient: card.guests[card.guestId] })
  ctx.restore()
  text('致 ' + card.guests[card.guestId], 62, 981, 'bold 52px')
  lines.forEach((line, i) => text(line, 62, 1064 + 65 * i, `${size}px`, 'left', '#562e26'))
  text(card.name + ' 敬贺', 831, bottom - 71, '39px', 'right')
  rect(850, bottom - 119, 62, 62, '#b02b20')
  text('福', 881, bottom - 70, 'bold 45px', 'center', '#fff0c6')
}

const EVE_CAST = ['supper', 'reunion', 'offer']
const ART = ['parlor', 'lane', 'street', 'body', 'head', 'eyes', 'gaze', 'parts', 'front', 'props', 'details', 'turns', 'scroll', 'festival', 'people', 'eve', 'pounce', ...EVE_CAST]
module.exports = {
  days: festival.days, today: festival.today, musicFor, durationFor, blessingFor, drawPostcard,
  WIDTH, HEIGHT, DURATION, IDLE_PERIOD, BOW_AT, BLESSING_AT, TAKEOFF_AT, CATCH_AT, FRONT_LAND_AT, LAND_AT, DRUM_BEATS,
  MUSIC, SCROLL_AT, ART, EVE_CAST, FEET, jointAt: lionJoint, spineAt, prepareCanvas, poseAt, footAt, frontView, shotAt, render
}

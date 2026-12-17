// 独立候选。只读加载 O 原画台，不执行铺图集或写 motion.js 的入口。
const { compileFunction } = require('node:vm')
const { createRequire } = require('node:module')
const path = require('node:path')
const fs = require('node:fs')
const assert = require('node:assert/strict')
const { execFileSync } = require('node:child_process')
const { createCanvas } = require('@napi-rs/canvas')
const { sin, cos, abs, round, PI } = Math
const R = PI / 180,
  W = 320,
  H = 240,
  SS = 3,
  N = 210,
  SCALE = 4 / 3
const X = W / 2,
  Y = 200
const frames = path.resolve(process.argv[2] || '')
const actor = path.resolve(__dirname, '../../../actor')
async function original() {
  const file = path.join(actor, 'bake.cjs')
  const src = fs.readFileSync(file, 'utf8').replace(/\r/g, '')
  const end = src.indexOf('const frames=Array(90)')
  assert(end > 0 && src.indexOf('retouch(art)\n  const frames') > 0)
  const ready = compileFunction(
    src.slice(0, end) +
      `
    art.front=await loadImage(path.join(mp,'miniprogram/assets/front.png'))
    return {art,scene,tie,sample,ease,pulse,face,createCanvas}
  }
  return main()`,
    ['require', '__dirname'],
    { filename: file },
  )
  return ready(createRequire(file), actor)
}

// 0° 正面，90° 朝画左。先望、再转肩、最后髋跟；停顿给四足补齐。
// f    胯   肩   头   歪头   提头   耳   睑
// prettier-ignore
const cues=[
 [0,   59, 59, 30,  0, 0,   0,0],
 [6,   59, 59, 31,  0, 0,.13,0],
 [11,  59, 60, 42, -3,-2,  0,0],
 [22,  78, 83, 90,  1, 2,  0,0],
 [33, 105,112,120,  4, 3,  0,0],
 [47, 139,149,158, -1, 0,  0,0],
 [58, 169,175,180, -3,-2,  0,0],
 [65, 180,180,182,  0, 0,  0,0],
 [74, 180,181,194,  4, 2,  0,0],
 [86, 203,211,225,  3, 1,  0,0],
 [101,234,241,251,  0, 0,  0,0],
 [114,260,268,277, -4, 2,  0,0],
 [131,296,304,314, -1, 0,  0,0],
 [149,336,343,353,  4, 1,  0,0],
 [156,354,358,360,  3, 2,  0,0],
 [162,360,360,360,  0, 0,  0,0],
 [166,360,360,360,  0,-3,  0,6],
 [167,360,360,360,  0,-3,  0,6],
 [172,360,360,360,  1, 1,  0,0],
 [181,372,380,383, -1, 1,  0,0],
 [193,404,412,390, -4,-2,  0,0],
 [200,419,419,390,  2, 2,.12,0],
 [209,419,419,390,  0, 0,  0,0],
]
// 交替对角换撑。给的是脚掌落位时的足印方位，不是用身体旋转带动四条腿。
// 同对角的后足晚一格提，前脚先接地。正背两次停留，四个锚都落回地面。
// prettier-ignore
const marks=[
 [[12,19,85],[30,38,130],[48,55,166],[62,69,180],
  [82,90,223],[101,109,261],[121,129,305],[141,149,352],[157,164,360],
  [181,188,402],[197,203,419]],
 [[21,28,104],[39,46,148],[56,61,180],
  [73,80,201],[92,99,240],[111,119,283],[131,139,335],[150,156,360],
  [172,179,384],[189,195,419]]
]
// prettier-ignore
const feet=[['LF',1,1],['RF',1,-1],['LH',-1,1],['RH',-1,-1]]
const lerp = (a, b, k) => a + (b - a) * k
function printAt(a, fore, side) {
  const r = a * R,
    d = fore * 35,
    w = side * 21
  // 斜后接重，近后掌多让出四粒足侧。
  const room =
    fore < 0 && side > 0 ? round(4 * Math.max(0, 1 - Math.min(abs(a - 148), abs(a - 201)) / 19)) : 0
  const x = X + round(-d * sin(r) + w * cos(r)) - room,
    depth = d * cos(r) + w * sin(r)
  return { x, depth, y: Y + round(depth * 0.23), a }
}
function step(f, [id, fore, side], ease) {
  let from = printAt(59, fore, side)
  for (const [start, end, a] of marks[fore === side ? 0 : 1]) {
    const t = f - Number(fore < 0)
    if (t <= start) break
    const to = printAt(a, fore, side)
    if (t >= end) {
      from = to
      continue
    }
    const k = ease(t, start, end),
      s = sin((PI * (t - start)) / (end - start))
    const dir = lerp(from.a, to.a, k),
      loc = printAt(dir, fore, side)
    const lift = round((fore > 0 ? 11 : 8) * s)
    return {
      ...loc,
      x: loc.x + round(2 * s * cos(dir * R) * side),
      lift,
      roll: -s * sin(dir * R) * fore * 0.24,
      stamp: k < 0.5 ? from.a : a,
      fore,
      side,
      id,
    }
  }
  return { ...from, lift: 0, roll: 0, stamp: from.a, fore, side, id }
}

function leg(g, api, p, foot) {
  const { scene, art } = api
  const { x, y, roll, lift, fore, side, stamp } = foot
  const a = stamp * R,
    front = fore > 0
  const near = sin(a) * side >= 0,
    forward = abs(sin(a)) < 0.52
  const flip = forward ? (cos(a) > 0 ? side > 0 : side < 0) : sin(a) < 0
  const paw = front
    ? forward
      ? [464, 188, 39, 28, 1, -7]
      : near
        ? scene.PAW_SIDE
        : scene.PAW_FAR
    : near || forward
      ? scene.PAW_REAR
      : scene.PAW_SHADE
  const toe = front ? (forward ? 3.5 : near ? 3.5 : 2.83) : near || forward ? 4.17 : 3.5
  const b = (front ? p.shoulder : p.hip) * R
  const rootX = X - fore * (front ? 22 : 32) * sin(b) + side * 15 * cos(b)
  const rootY = Y - (front ? 45 : 36) + fore * 5 * cos(b) + p.drop
  g.save()
  g.translate(x, y - lift)
  g.scale(SCALE, SCALE)
  scene.leg(
    g,
    art,
    (rootX - x) / SCALE,
    (rootY - y + lift) / SCALE,
    0,
    -toe,
    roll,
    paw,
    (flip ? -6 : 6) * fore,
    flip,
  )
  g.restore()
}

function profile(g, api, p) {
  const { scene, art, tie } = api,
    a = p.hip * R,
    direction = sin(a),
    back = cos(a) < 0
  const cx = X + 34 * direction,
    cy = Y - 45 - 6 * cos(a) + p.drop
  const flutter = p.swing * 0.6
  const rear = -cos(a)
  function tail() {
    const [base, middle, end, brush] = p.tail
    const ta = [(base - 1.05) / 0.57, (middle - 0.68) / 0.9, end - 0.28, brush]
    g.save()
    g.translate(cx + 7 * direction, cy - 6 + 15 * api.ease(rear, 0, 1))
    g.scale(SCALE, SCALE)
    scene.drawTail(g, art, { spine: { tail: ta } }, -90, -82, 0)
    g.restore()
  }
  function knot() {
    const x = cx + 23 * cos(a),
      y = cy - 3 + 3 * direction
    g.save()
    g.translate(x, y - 4)
    g.scale(SCALE, SCALE)
    tie(g, art, 400 + (p.f * 52 * PI) / 209, -85, -81, p.swing)
    g.restore()
  }
  // 结在左腰。越到身后先收进被边，不在正背换向帧突然消失。
  const flank = direction + 0.46 * rear
  if (rear < 0) tail()
  if (flank < 0.45) knot()
  // 后腰在前后两张绣被之间经过；沿着绒毛弧边交接，近侧垂片不穿远胯。
  g.save()
  g.translate(cx, cy)
  g.scale(direction >= 0 ? SCALE : -SCALE, SCALE)
  const width = 24 + 20 * abs(direction)
  g.beginPath()
  g.rect(-width, -60, width + 16, 100)
  g.clip()
  scene.drawLayer(g, art.body, -87, -87, 87, 87, -0.035 * p.drop, 0, flutter)
  g.restore()
  if (abs(direction) < 1) {
    const unfold = api.ease(abs(rear), 0.03, 0.98)
    const h = back ? 43 : 42
    const x = X + (back ? 29 : -19) * direction
    g.save()
    g.translate(x, Y - 38 + p.drop + (back ? 6 : 0))
    g.scale(SCALE, SCALE)
    // 随换面在外侧掀开下摆；主绣花保持固有宽度，边缘从侧片后露出。
    const w = round(h * unfold)
    g.beginPath()
    g.ellipse(0, -1, Math.max(1, w), 9 + 23 * unfold, 0, 0, 2 * PI)
    g.clip()
    scene.drawLayer(g, back ? art.turns : art.front, -56, -95, 56, 95, 0.08 * direction, 3, flutter)
    g.restore()
  }
  if (flank > 0.05) {
    g.save()
    if (flank < 0.45) {
      const end = cx + 23 * cos(a),
        reach = 45 * api.ease(flank, 0.05, 0.45) - 22
      g.beginPath()
      g.rect(end + (back ? 1 : -1) * reach, cy - 32, (back ? -1 : 1) * 52, 92)
      g.clip()
    }
    knot()
    g.restore()
  }
  if (rear >= 0 && rear <= 0.45) tail()
  return () => {
    if (rear > 0.45) tail()
  }
}
function pose(api, f) {
  const [hip, shoulder, head, tilt, rise, ear, lid] = api.sample(cues, f)
  const paws = feet.map((key) => step(f, key, api.ease))
  const air = Math.max(...paws.map((p) => p.lift))
  const drop = 1 - air * 0.19 + 2 * api.pulse(f, 160, 166, 172)
  const swing = (0.31 * sin(f * 0.32) * air) / 11 - 0.22 * sin(hip * R)
  const tail = [0, 3, 5, 8].map((lag, i) => {
    const a = api.sample(cues, f - lag)[0] * R
    return (
      (sin(a) + 0.24 * cos(a)) * [1.05, 0.68, 0.28, 0.12][i] +
      0.21 * sin(((f - lag) * PI * 14) / 209) +
      0.13 * sin(((f - lag) * PI * 4) / 209)
    )
  })
  return { hip, shoulder, head, tilt, rise, ear, lid, paws, drop, swing, tail, f }
}

function stage(g, p) {
  g.fillStyle = '#2b3449'
  g.fillRect(0, 0, W, H)
  g.fillStyle = '#37425a'
  g.fillRect(0, 166, W, 74)
  g.fillStyle = '#48536a'
  g.fillRect(0, 166, W, 1)
  for (const [y, x] of [
    [180, 62],
    [211, 4],
  ]) {
    g.fillStyle = '#303951'
    g.fillRect(0, y, W, 1)
    g.fillStyle = '#434e66'
    g.fillRect(0, y + 1, W, 1)
    for (let i = x; i < W; i += 120) g.fillRect(i, y + 2, 1, 10)
  }
  function shadow(x, y, rx, ry, color) {
    g.fillStyle = color
    g.beginPath()
    g.ellipse(x, y, rx, ry, 0, 0, PI * 2)
    g.fill()
  }
  shadow(X, Y - 3, 58 + abs(sin(p.hip * R)) * 12, 13, '#161a343f')
  for (const { x, y, lift } of p.paws)
    shadow(x, y, 15 - lift * 0.38, 3.6, `rgba(11,15,37,${0.55 - 0.042 * lift})`)
}

function render(api, p) {
  const c = createCanvas(W * SS, H * SS),
    g = c.getContext('2d')
  g.imageSmoothingEnabled = false
  g.scale(SS, SS)
  stage(g, p)
  for (const foot of [...p.paws].sort((a, b) => a.depth - b.depth)) leg(g, api, p, foot)
  const finish = profile(g, api, p)
  api.drawFace(g, p)
  finish()
  const raw = c.data(),
    out = Buffer.alloc(W * H * 3)
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      let r = 0,
        b = 0,
        green = 0
      for (let v = 0; v < SS; v++)
        for (let u = 0; u < SS; u++) {
          const j = ((y * SS + v) * W * SS + x * SS + u) * 4
          r += raw[j]
          green += raw[j + 1]
          b += raw[j + 2]
        }
      let k = (y * W + x) * 3
      out[k] = round(r / 9)
      out[k + 1] = round(green / 9)
      out[k + 2] = round(b / 9)
    }
  return out
}

async function build() {
  const rel = path.relative(path.resolve(actor, '../..'), frames)
  assert(
    process.argv[2] && (rel.startsWith('..' + path.sep) || path.isAbsolute(rel)),
    '请给独立仓库外临时目录',
  )
  fs.mkdirSync(frames, { recursive: true })
  const api = await original()
  api.drawFace = require('./faces.cjs')(api, X, Y)
  const csv = [
    [
      'frame',
      'hip',
      'shoulder',
      'head',
      'drop',
      ...feet.flatMap(([id]) => ['x', 'y', 'lift'].map((k) => id + k)),
    ],
  ]
  let last, first
  const stream = fs.openSync(path.join(frames, 'test.rgb'), 'w')
  for (let f = 0; f < N; f++) {
    const p = pose(api, f)
    assert(p.paws.some((q) => !q.lift && q.fore > 0) && p.paws.some((q) => !q.lift && q.fore < 0))
    csv.push([
      f,
      ...[p.hip, p.shoulder, p.head, p.drop].map((x) => x.toFixed(2)),
      ...p.paws.flatMap((q) => [q.x, q.y, q.lift]),
    ])
    for (const [i, q] of p.paws.entries()) {
      const prev = last?.[i]
      if (prev && !prev.lift && !q.lift)
        assert(q.x === prev.x && q.y === prev.y, `${q.id} F${f} 着地滑步`)
    }
    last = p.paws
    const rgb = render(api, p)
    if (f === 0) first = rgb
    if (f === N - 1) assert(rgb.equals(first), '首末画面不同')
    fs.writeSync(stream, rgb)
  }
  fs.closeSync(stream)
  const out = process.argv.includes('--draft') ? frames : __dirname
  fs.writeFileSync(path.join(out, 'turn.csv'), csv.map((row) => row.join(',')).join('\n') + '\n')
  execFileSync(process.env.FFMPEG || 'ffmpeg', [
    '-v',
    'error',
    '-y',
    '-f',
    'rawvideo',
    '-pixel_format',
    'rgb24',
    '-video_size',
    W + 'x' + H,
    '-framerate',
    '30',
    '-i',
    path.join(frames, 'test.rgb'),
    '-vf',
    'scale=1280:960:flags=neighbor',
    '-c:v',
    'libx264',
    '-threads',
    '4',
    '-crf',
    '14',
    '-preset',
    'fast',
    '-pix_fmt',
    'yuv420p',
    '-movflags',
    '+faststart',
    path.join(out, 'turn.mp4'),
  ])
}
build().catch((e) => {
  console.error(e)
  process.exitCode = 1
})

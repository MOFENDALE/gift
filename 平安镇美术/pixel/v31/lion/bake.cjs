// 独立画台；借 V2.7 材质与画笔，不复用旧动作帧。
const assert = require('node:assert/strict')
const fs = require('node:fs'),
  path = require('node:path')
const sharp = require('sharp')
const { createCanvas } = require('@napi-rs/canvas')
const { studio } = require('../../v27/lion/studio.cjs')
const { score, K, names, floor } = require('./gait.cjs')
const { round } = Math
const source = (i) => Math.floor((i + 0.5) / K)
const alpha = (raw, i, j) => raw[(source(j) * 192 + source(i)) * 4 + 3]
function cheek(raw, row) {
  const { p, x } = row
  // 站姿的须毛深处在成片局部 y=138，随头俯仰绕颈枢转。
  const v = round(138 + (p[2] * K * 4) / 3 - p[3] * 0.84)
  let i = 0
  while (i < 250 && !alpha(raw, i, v)) i++
  assert(i < 115)
  return [x - 125 + i, 125 + v, 125 + v - 5, 125 + v + 5]
}
// 斜脸底图远瞳原本靠鼻，近瞳偏左。以眶为准重置两瞳，留右侧眼白，焦点由掌心移向女孩。
function look(api, gaze) {
  const c = createCanvas(132, 48),
    g = c.getContext('2d')
  g.imageSmoothingEnabled = false
  g.translate(-15, -36)
  const dy = round(-gaze * (gaze > 0 ? 2 : 4))
  for (const [x, y, w, h, left, edge] of [
    [
      30,
      50,
      13,
      20,
      5,
      [
        [29, 57],
        [31, 53],
        [35, 51],
        [41, 52],
        [44, 57],
        [44, 65],
        [41, 69],
        [35, 69],
        [31, 67],
        [29, 64],
      ],
    ],
    [
      82,
      55,
      18,
      21,
      2,
      [
        [82, 60],
        [87, 55],
        [93, 53],
        [97, 54],
        [101, 58],
        [102, 63],
        [101, 68],
        [98, 72],
        [92, 75],
        [86, 73],
        [82, 69],
      ],
    ],
  ]) {
    g.save()
    api.scene.polygon(g, edge, '#e1cfbc')
    g.clip()
    g.drawImage(api.art.gaze, x - 15, y - 36, w, h, x - left, y + dy, w, h)
    g.restore()
  }
  return c
}
function setup(api, rows) {
  const { scene } = api
  // 收颌时须根转角和颌绒错开；只补内侧的短绒底色，不挪动原来的须尖。
  const beard = api.art.details.getContext('2d')
  beard.save()
  beard.globalCompositeOperation = 'destination-over'
  scene.polygon(
    beard,
    [
      [44, 123],
      [51, 118],
      [70, 117],
      [80, 121],
      [76, 129],
      [55, 131],
    ],
    '#d3a09a',
  )
  beard.restore()
  // 合口时下齿收进唇内，留下舌尖暖光；只在原下颌图层内处理。
  const jaw = api.art.parts.getContext('2d'),
    teeth = jaw.getImageData(205, 285, 44, 15)
  const head = scene.drawHead
  scene.drawHead = (ctx, art, p) => {
    jaw.putImageData(teeth, 205, 285)
    jaw.save()
    jaw.globalAlpha = Math.min(1, Math.max(0, (-p.jaw - 0.48) / 0.33))
    scene.polygon(
      jaw,
      [
        [206, 286],
        [212, 290],
        [232, 291],
        [243, 292],
        [248, 289],
        [244, 296],
        [235, 299],
        [224, 299],
        [215, 298],
        [210, 295],
      ],
      '#742932',
    )
    scene.polygon(
      jaw,
      [
        [212, 291],
        [220, 288],
        [231, 290],
        [242, 292],
        [237, 297],
        [224, 298],
        [216, 296],
      ],
      '#c54747',
    )
    scene.polygon(
      jaw,
      [
        [217, 293],
        [221, 291],
        [234, 292],
        [238, 294],
        [234, 296],
        [224, 296],
      ],
      '#f18572',
    )
    jaw.restore()
    head(ctx, { ...art, gaze: look(api, p.focus) }, { ...p, gaze: 0.25 })
  }
  const kinds = [scene.PAW_SIDE, scene.PAW_FAR, scene.PAW_REAR, scene.PAW_SHADE]
  const frames = rows.map((r) => [null, r.p, r.feet.map(([x, h, angle]) => [(x - r.x) / K, h / K, angle])])
  const drawLeg = scene.leg
  let row
  // 画台按旧序号取过往值，9/2 实为耳、头Y。只在它查延迟时送真正的尾和头X。
  api.install((t) => {
    if (t === 400) return row.p
    const previous = rows[Math.max(0, row.f + t - 400)].p
    const history = previous.slice()
    history[9] = previous[8]
    history[2] = previous[1]
    return history
  })
  scene.leg = (ctx, art, sx, sy, x, y, a, paw, bend) => {
    const i = kinds.indexOf(paw),
      [slide, lift] = row.blades[i]
    const [world, h] = row.feet[i]
    const u = 58 + Math.round((world - row.x) / K) / (4 / 3)
    // 掌背翻转时最低点偏离腕铰，提掌补高；支撑格不受该项影响。
    const roll = Math.abs(Math.sin(a)) * 7.5
    drawLeg(ctx, art, sx + slide, Math.min(sy + lift, i < 2 ? 99 : 101), u, y - roll, a, paw, bend * (1 + h / 48))
  }
  return (f) => {
    row = rows[f]
    return api.draw(frames, f)
  }
}
async function bake(name, folder, target, scoreMotion = score) {
  const api = await studio(),
    rows = scoreMotion(api, name),
    render = setup(api, rows)
  const csv = [
    [
      'frame',
      'x',
      'y',
      ...names.flatMap((k) => [k + 'X', k + 'Y', k + 'Lift']),
      'cheekX',
      'cheekY',
      'cheekTop',
      'cheekBottom',
      'headX',
      'headY',
      'deg',
      'sx',
      'sy',
      'hx',
      'hy',
      'tail',
      'ear',
      'jaw',
      'lid',
      'gaze',
    ],
  ]
  fs.mkdirSync(folder, { recursive: true })
  for (const row of rows) {
    const { f, x, p, feet } = row
    let raw
    try {
      raw = render(f)
    } catch (e) {
      console.log(name, row)
      throw e
    }
    // 同侧掌不得前后交叉；前、后身始终各有支撑，落地期间掌轴世界坐标固定。
    for (const i of [0, 1]) assert(feet[i + 2][0] - feet[i][0] >= 32)
    for (const i of [0, 2]) assert(!feet[i][1] || !feet[i + 1][1])
    feet.forEach(([u, h], i) => {
      if (h) return
      assert(alpha(raw, u - x + 125, floor[i] - 126), `${name} ${f} ${names[i]} 踩空`)
      if (f && !rows[f - 1].feet[i][1]) assert.equal(u, rows[f - 1].feet[i][0])
    })
    if (name === 'nuzzle') {
      assert(!feet[0][1] || !feet[2][1], `F${f} 近侧双掌离地`)
      if (64 <= f && f <= 74) assert(feet[2][0] - feet[1][0] >= 40)
      if (89 <= f && f <= 146) assert.equal(feet[0][1], 0)
      if ([103, 110, 130, 146].includes(f)) assert.equal(round(p[11]), -6)
    }
    const pt = cheek(raw, row)
    csv.push([
      f,
      x,
      372,
      ...feet.flatMap(([u, h], i) => [u, floor[i], h]),
      ...pt,
      ...p.slice(1).map((k) => +k.toFixed(4)),
    ])
    await sharp(raw, { raw: { width: 192, height: 192, channels: 4 } })
      .png({ compressionLevel: 1 })
      .toFile(path.join(folder, `${String(f).padStart(3, '0')}.png`))
  }
  fs.writeFileSync(path.join(target, name + '.csv'), csv.map((r) => r.join(',')).join('\n') + '\n')
}
async function run(work) {
  const root = path.resolve(work)
  assert(path.relative(path.resolve(__dirname, '../../../..'), root).startsWith('..' + path.sep))
  for (const name of ['lion', 'nuzzle']) await bake(name, path.join(root, name), process.argv[3] ? root : __dirname)
}
module.exports = { bake }
if (require.main === module) run(process.argv[2]).catch((e) => {
  console.error(e)
  process.exitCode = 1
})
